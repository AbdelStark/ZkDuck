#!/usr/bin/env python3
"""ZK-Duck, on the robot: scan a card, check its proof here, and act only if FlashProve says yes.

    zkduck.py run             scan with the head camera, for ever
    zkduck.py card ID         one card without the camera; it still moves the robot
    zkduck.py selftest        check every installed card, move nothing, print verdicts, time and memory

A card's QR says `zkduck:1:ID`. ID is the start of a SHA-256 over the answer and its proof, which lie in
cards/ID (a proof is 23 MB, a QR holds 3 KB). The question, seed and limits are the duck's own
(trust/question.json); from the card come only the reply and the proof. Any failure of the check is
a refusal. Standard library only. See docs/SPEC.md.
"""

import hashlib
import json
import re
import resource
import socket
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TRUST, CARDS, WORK, FP = ROOT / "trust", ROOT / "cards", ROOT / "work", ROOT / "fp"
ROBOTD, MEDIAD = "/run/robotd.sock", "/run/mediad/media.sock"
CARD = re.compile(r"zkduck:1:([0-9a-f]{16})")
CHECK_SECONDS = 180
AGAIN_SECONDS = 5  # how long a card must be out of view before it is read again

# Marks in a PASSED line that take the trust away (SPEC section 3). The second group is what --unkept leaves
# out: a question may accept it, and then the journal and the screen say so.
NEVER = "toys allowed", "the commit proofs alone"
UNKEPT = "not shown sound", "without the proved verifier"

# Seconds each shipped emotion holds the robot: the last keyframe of microduck robotd/emotions/NAME.json.
EMOTIONS = {"curious": 2.9, "yes": 1.4, "excited": 3.3, "no": 1.7, "sad": 7.5}
# The only orders the duck takes, each as twists (vx m/s, vyaw rad/s, seconds) or one skill.
# shortcut: open loop, not yet tuned on a robot; set speeds and times on the demo table.
ACTIONS = {
    "WALK_FORWARD": [(0.15, 0.0, 1.5)],
    "BACK_UP": [(-0.15, 0.0, 1.5)],
    "TURN_LEFT": [(0.0, 0.8, 1.5)],
    "TURN_RIGHT": [(0.0, -0.8, 1.5)],
    "DANCE": [(0.0, 1.0, 0.6), (0.0, -1.0, 0.6)] * 2,
    "SIT": "sit_toggle",
    "STAY": [],
}
MOST = 3  # orders in one reply


class Refused(Exception):
    """Why the duck won't act, in words for the journal."""


def say(*words):
    print(time.strftime("%H:%M:%S"), *words, flush=True)


# ---- the robot's daemons: JSON-RPC 2.0, one object a line (microduck docs/design/architecture.md)


class Daemon:
    def __init__(self, path):
        self.socket = socket.socket(socket.AF_UNIX)
        self.socket.settimeout(5)
        self.socket.connect(path)
        self.lines, self.number = self.socket.makefile("rb"), 0

    def tell(self, method, **params):
        self.socket.sendall(json.dumps({"jsonrpc": "2.0", "method": method, "params": params}).encode() + b"\n")

    def ask(self, method, **params):
        self.number += 1
        call = {"jsonrpc": "2.0", "id": self.number, "method": method} | ({"params": params} if params else {})
        self.socket.sendall(json.dumps(call).encode() + b"\n")
        answer = json.loads(self.lines.readline(65536) or b'{"error": {"message": "the connection closed"}}')
        if "error" in answer:
            raise OSError(f"{method}: {answer['error'].get('message')}")
        return answer["result"]

    def close(self):
        self.lines.close()
        self.socket.close()


class Robot:
    """Sends intents alone; robotd's safety layer decides what runs. Never stands the robot up: Start on the pad does."""

    def __init__(self, path=ROBOTD):
        self.daemon = Daemon(path)
        self.daemon.ask("hello", api_version=79, client="zkduck")

    def light(self, color=None):
        self.daemon.ask("robot.flashlight", on=bool(color), **({"color": color} if color else {}))

    def skill(self, name):
        answer = self.daemon.ask("robot.do", skill=name)
        if not answer["accepted"]:
            say(f"the robot won't do {name}: {answer.get('reason')}")
        else:
            time.sleep(EMOTIONS.get(name, 4.0) + 0.3)
        return answer["accepted"]

    def drive(self, vx, vyaw, seconds):
        end = time.monotonic() + seconds
        try:
            while time.monotonic() < end:  # robotd stops the robot if these cease ([safety] deadman_ms)
                self.daemon.tell("robot.move", vx=vx, vy=0.0, vyaw=vyaw)
                time.sleep(0.05)
        finally:
            self.daemon.ask("robot.stop")

    def act(self, action):
        steps = ACTIONS[action]
        if isinstance(steps, str):
            return self.skill(steps)
        for step in steps:
            self.drive(*step)


def frame(path=MEDIAD):
    """One camera frame: width, height, brightness. UYVY keeps brightness in every second byte."""
    camera = Daemon(path)
    try:
        head = camera.ask("media.frame")
        width, height, size = head["width"], head["height"], head["bytes"]
        if head["format"] != "UYVY" or size != 2 * width * height or size > 16 << 20:
            raise OSError(f"media.frame: not a UYVY frame: {head}")
        pixels = camera.lines.read(size)
        if len(pixels) != size:
            raise OSError("media.frame: the frame is cut")
        return width, height, pixels[1::2]
    finally:
        camera.close()


def codes(width, height, luma):
    done = subprocess.run([ROOT / "qrscan", str(width), str(height)], input=luma, capture_output=True, timeout=10)
    return done.stdout.decode("ascii", "replace").splitlines()


# ---- the check


def load(card):
    """A card's reply, as token numbers, and its proof. Both are strangers' data until the check says yes."""
    folder = CARDS / card / "folder"
    try:
        reply = (CARDS / card / "reply.json").read_bytes()
        name = hashlib.sha256(hashlib.sha256(reply).digest() + hashlib.sha256((folder / "proof").read_bytes()).digest())
        tokens = json.loads(reply)
    except (OSError, ValueError) as why:
        raise Refused(f"no readable proof for this card: {why}") from None
    if name.hexdigest()[:16] != card:
        raise Refused("the answer and proof stored here aren't those the card names")
    if type(tokens) is not list or not 0 < len(tokens) <= 4096 or not all(type(x) is int and 0 <= x < 2**32 for x in tokens):
        raise Refused("the reply isn't a list of tokens")
    return tokens, folder


# The check yields to the robot's 50 Hz loop, and is the first to go if memory runs out.
GENTLY = ["sh", "-c", 'echo 1000 > /proc/self/oom_score_adj; exec nice -n 10 "$@"', "check"]


def verify(question, tokens, folder):
    """Runs FlashProve's own client on the duck's question with the card's reply. Returns its exit code and last line."""
    WORK.mkdir(mode=0o700, exist_ok=True)
    (requests := WORK / "requests.jsonl").write_text(json.dumps(question["request"] | {"reply": tokens}) + "\n")
    words: list[str | Path] = [*GENTLY, sys.executable, "-I", FP / "check.py", TRUST / "kit.txz", TRUST / "commitments.json", folder]
    words += ["--requests", requests, "--text", TRUST / "text", "--exact", *["--unkept"] * question["unkept"]]
    own = {
        "PATH": "/usr/bin:/bin",
        "HOME": str(WORK),
        "XDG_CACHE_HOME": str(ROOT / "cache"),
        "XDG_STATE_HOME": str(ROOT / "state"),
        "TMPDIR": str(WORK),
    }
    try:
        done = subprocess.run(
            words, cwd=FP, env=own, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=CHECK_SECONDS
        )
    except (OSError, subprocess.SubprocessError) as why:
        return None, f"the check didn't end: {why}"
    return done.returncode, (done.stdout.decode("utf-8", "replace").splitlines() or [""])[-1]


def trusted(code, last, unkept):
    """Exit 0 and PASSED, without a mark that takes the trust away. Raises on anything else."""
    if code != 0 or not re.match(r"PASSED\b", last):
        raise Refused("the proof isn't valid" if code == 1 else "the check gave no yes")
    if marks := [x for x in NEVER + UNKEPT * (not unkept) if x in last]:
        raise Refused(f"the yes is marked: {', '.join(marks)}")


def orders(question, tokens):
    """What to do. Read only behind a trusted check."""
    if question.get("fixed_plan"):  # The dev proof's text holds no order, so the duck brings its own.
        return question["fixed_plan"], "the duck's own, since this proof's text holds no order"
    if tokens[-1] not in question["request"]["stops"]:
        raise Refused("proved, but the reply doesn't end")
    text = "".join(question["words"].get(str(x), "?") for x in tokens[:-1]).strip()
    plan = [x.strip() for x in text.split(",")]
    if len(plan) > MOST or not all(x in ACTIONS for x in plan):
        raise Refused(f"proved, but not something I can do: {text!r}")
    return plan, "the proved reply"


def decide(card):
    """The whole decision on a card, as a journal line. Only "verdict": "trusted" has a plan."""
    began, line = time.monotonic(), {"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "card": card, "verdict": "refused", "plan": []}
    try:
        question = json.loads((TRUST / "question.json").read_text())
        line |= {"mode": question["mode"], "unkept": question["unkept"]}
        tokens, folder = load(card)
        code, last = verify(question, tokens, folder)
        line |= {"exit": code, "last_line": last}
        trusted(code, last, question["unkept"])
        plan, source = orders(question, tokens)
        line |= {"verdict": "trusted", "plan": plan, "plan_from": source}
    except Refused as why:
        line["reason"] = str(why)
    except Exception as why:  # Whatever breaks, the answer is no.
        line["reason"] = f"broken: {type(why).__name__}: {why}"
    line["verify_s"] = round(time.monotonic() - began, 2)
    line["peak_mb"] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss // 1024  # the largest child so far
    with (ROOT / "journal.jsonl").open("a") as journal:
        journal.write(json.dumps(line, ensure_ascii=False) + "\n")
    return line


# ---- the show


def perform(robot, card):
    say(f"card {card}: checking its proof here, on the duck")
    robot.light("blue")
    with ThreadPoolExecutor(1) as pool:
        job = pool.submit(decide, card)
        while not job.done():
            if not robot.skill("curious"):
                time.sleep(1)
    line = job.result()
    say(f"[{line.get('mode')}] {line.get('last_line', '')}")
    if line["verdict"] == "trusted":
        say(f"YES in {line['verify_s']} s. Plan: {', '.join(line['plan'])} ({line['plan_from']})")
        robot.light("green"), robot.skill("yes"), robot.skill("excited")
        [robot.act(x) for x in line["plan"]]
    else:
        say(f"NO in {line['verify_s']} s: {line['reason']}")
        robot.light("red"), robot.skill("no"), robot.skill("sad")
    robot.light()
    return line


def scan(robot):
    say("show me a card")
    seen, last = None, 0.0
    while True:
        try:
            found = [x[1] for x in map(CARD.fullmatch, codes(*frame())) if x]
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as why:
            say(f"no picture: {why}")
            time.sleep(1)
            continue
        if len(set(found)) == 1:  # Two cards in view say nothing about which is meant.
            if found[0] != seen or time.monotonic() - last > AGAIN_SECONDS:
                perform(robot, found[0])
            seen, last = found[0], time.monotonic()
        time.sleep(0.2)


def main(words):
    match words:
        case ["run"]:
            scan(Robot())
        case ["card", card]:
            perform(Robot(), card)
        case ["selftest"]:
            lines = [decide(x.name) for x in sorted(CARDS.iterdir())]
            [print(json.dumps(x, indent=1, ensure_ascii=False)) for x in lines]
        case _:
            sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
