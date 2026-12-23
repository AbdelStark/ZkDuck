"""The installed bundle against fake daemons and the real proof. tests/run.sh calls it, on Linux arm64."""

import json
import os
import random
import re
import shutil
import socketserver
import sys
import tempfile
import threading
import unittest
from pathlib import Path

ROOT, QR = Path(os.environ["ZKDUCK"]), Path(os.environ["QR"])
sys.path.insert(0, str(ROOT))
import zkduck as z

GENUINE, FORGED = re.findall(r"zkduck:1:(\w{16})", (QR / "KEY.txt").read_text())
WIDTH, HEIGHT = 1280, 720


def picture(*names, dots=11):
    """What the head camera may see: cards on a grey wall, a quarter turn off as mounted, uneven light, noise. UYVY."""
    draw, luma = random.Random(1), bytearray([110]) * (WIDTH * HEIGHT)
    for i, name in enumerate(names):
        rows = [*zip(*reversed([x.strip() for x in (QR / f"{name}.txt").read_text().split()]), strict=True)]
        for y in range(len(rows) * dots):
            for x in range(len(rows) * dots):
                luma[(y + 150) * WIDTH + x + 100 + 560 * i] = 45 if rows[y // dots][x // dots] == "1" else 200
    for i in range(len(luma)):
        luma[i] = max(0, min(255, luma[i] + draw.randrange(-20, 21) + i % WIDTH // 40))
    both = bytearray([128]) * (2 * len(luma))
    both[1::2] = luma
    return bytes(both)


class Fakes(unittest.TestCase):
    def setUp(self):
        self.calls, self.view, self.off = [], b"", False
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder)
        test = self

        class Handler(socketserver.StreamRequestHandler):
            def handle(self):
                for line in self.rfile:
                    call = json.loads(line)
                    if "id" not in call:
                        test.calls.append((call["method"], call["params"]))
                        continue
                    result, tail = {"accepted": True}, b""
                    if call["method"] == "media.frame":
                        tail = test.view
                        result = {"width": WIDTH, "height": HEIGHT, "format": "UYVY", "bytes": len(tail), "rotate": 90}
                    elif call["method"] == "robot.do" and test.off:
                        result = {"accepted": False, "reason": "the policy is not driving — press Start on the pad"}
                    if call["method"] not in ("media.frame", "hello"):
                        test.calls.append((call["method"], call.get("params")))
                    self.wfile.write(json.dumps({"jsonrpc": "2.0", "id": call["id"], "result": result}).encode() + b"\n" + tail)

        self.path = f"{folder}/sock"
        server = socketserver.ThreadingUnixStreamServer(self.path, Handler)
        server.daemon_threads = True
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close), self.addCleanup(server.shutdown)
        for name, x in {"EMOTIONS": dict.fromkeys(z.EMOTIONS, 0), "ROOT": ROOT}.items():
            self.patch(name, x)

    def patch(self, name, x):
        self.addCleanup(setattr, z, name, getattr(z, name))
        setattr(z, name, x)

    def see(self, *names):
        self.view = picture(*names)
        return [x[1] for x in map(z.CARD.fullmatch, z.codes(*z.frame(self.path))) if x]

    def shown(self):
        """The lights and skills in order, and whether it drove."""
        said = [p.get("color", "off") if m == "robot.flashlight" else p["skill"] for m, p in self.calls if m in ("robot.flashlight", "robot.do")]
        said = [x for i, x in enumerate(said) if x != "curious" or said[i - 1] != x]  # It repeats while the check runs.
        return said, any(m == "robot.move" for m, _ in self.calls)


class Cards(Fakes):
    """From the camera to the robot, with FlashProve's real check."""

    def test_the_genuine_card(self):
        self.assertEqual(self.see("A"), [GENUINE])
        line = z.perform(z.Robot(self.path), GENUINE)
        self.assertEqual((line["verdict"], line["exit"]), ("trusted", 0), line)
        self.assertRegex(line["last_line"], "^PASSED")
        said, drove = self.shown()
        self.assertEqual(said, ["blue", "curious", "green", "yes", "excited", "off"])
        self.assertTrue(drove)
        self.assertEqual(self.calls[-2][0], "robot.stop")
        self.assertEqual(json.loads((ROOT / "journal.jsonl").read_text().splitlines()[-1]), line)
        print(f"\n  {line['verify_s']} s, largest process {line['peak_mb']} MB\n  {line['last_line']}")

    def test_the_forged_card(self):
        self.assertEqual(self.see("B"), [FORGED])
        line = z.perform(z.Robot(self.path), FORGED)
        self.assertEqual((line["verdict"], line["exit"], line["plan"]), ("refused", 1, []), line)
        self.assertEqual(self.shown(), (["blue", "curious", "red", "no", "sad", "off"], False))
        print(f"\n  {line['last_line']}")

    def test_the_scan_loop(self):
        done = []
        self.patch("perform", lambda robot, card: done.append(card))
        self.patch("MEDIAD", self.path)
        frame, views = z.frame, iter([(), ("A", "B"), ("A",), ("A",), ("B",), ("A",)])

        def next_frame():
            if (names := next(views, None)) is None:
                raise KeyboardInterrupt
            self.view = picture(*names)
            return frame(self.path)

        self.patch("frame", next_frame)
        with self.assertRaises(KeyboardInterrupt):
            z.scan(None)
        self.assertEqual(done, [GENUINE, FORGED, GENUINE])  # not when both are in view, and once while one stays

    def test_a_small_and_a_far_card(self):
        self.view = picture("A", dots=4)
        self.assertIn(f"zkduck:1:{GENUINE}", z.codes(*z.frame(self.path)))

    def test_a_robot_that_is_down(self):
        self.off = True
        self.assertFalse(z.Robot(self.path).skill("yes"))


class Refusals(Fakes):
    """Any failure of the check is a refusal."""

    def refused(self, why, card=GENUINE):
        line = z.decide(card)
        self.assertEqual((line["verdict"], line["plan"]), ("refused", []), line)
        self.assertRegex(line["reason"], why)
        return line

    def stub(self, code):
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder)
        (folder / "check.py").write_text(code)
        self.patch("FP", folder)

    def test_what_a_check_may_do_instead_of_passing(self):
        yes = "print('PASSED (one by one)')"
        for code, why in {
            "raise SystemExit(0)": "no yes",
            "print('PASSED'); raise SystemExit(1)": "isn't valid",
            "print('NO: PASSED')": "no yes",
            "print('PASSEDLY')": "no yes",
            "import os; print('PASSED', flush=True); os.kill(os.getpid(), 9)": "no yes",
            "import sys; sys.stdout.buffer.write(bytes(range(256)))": "no yes",
            "x = bytearray(2 << 30); x[::4096] = b'1' * len(x[::4096]); " + yes: "no yes",  # out of memory
            "print('PASSED (toys allowed)')": "toys allowed",
            "print('PASSED (the commit proofs alone)')": "commit proofs",
        }.items() | {(f"print('x'); raise SystemExit({n})", "no yes") for n in (2, 3, 4, 5, 6, 77)}:
            with self.subTest(code):
                self.stub(code)
                self.refused(why)
        self.stub(yes)
        self.assertEqual(z.decide(GENUINE)["verdict"], "trusted")  # So the stubs are refused for what they do.

    def test_a_check_that_hangs(self):
        self.patch("CHECK_SECONDS", 0.5)
        self.stub("import time; print('PASSED', flush=True); time.sleep(60)")
        self.refused("no yes")

    def test_marks_without_unkept(self):
        for mark in z.UNKEPT:
            z.trusted(0, f"PASSED ({mark})", True)
            with self.assertRaises(z.Refused):
                z.trusted(0, f"PASSED ({mark})", False)

    def anchors(self, name, change):
        trust = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, trust)
        shutil.copytree(ROOT / "trust", trust, dirs_exist_ok=True)
        (trust / name).write_text(change((trust / name).read_text()))
        self.patch("TRUST", trust)

    def test_wrong_anchors(self):
        for pin in "model", "safeguards", "vk", "text":
            with self.subTest(pin):
                self.anchors("commitments.json", lambda x, pin=pin: json.dumps(json.loads(x) | {pin: "00" * 32}))
                self.refused("isn't valid|no yes")

    def test_another_question(self):
        def other(x):
            q = json.loads(x)
            q["request"]["prompt"][5] += 1
            return json.dumps(q)

        self.anchors("question.json", other)
        self.refused("isn't valid")

    def test_a_broken_question(self):
        self.anchors("question.json", lambda x: x[:100])
        self.refused("broken")

    def test_the_key_is_unlisted(self):
        self.anchors("question.json", lambda x: json.dumps(json.loads(x) | {"unkept": False}))
        self.assertEqual(self.refused("no yes")["exit"], 3)

    def card(self, change):
        cards = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, cards)
        shutil.copytree(ROOT / "cards" / GENUINE, cards / GENUINE)
        change(cards / GENUINE)
        self.patch("CARDS", cards)

    def test_strange_cards(self):
        self.refused("no readable proof", "0" * 16)
        for change, why in (
            (lambda c: (c / "reply.json").write_text("[1]"), "aren't those"),
            (lambda c: (c / "folder/proof").write_bytes(b""), "aren't those"),
            (lambda c: (c / "folder/proof").unlink(), "no readable"),
            (lambda c: shutil.rmtree(c / "folder/keep"), "isn't valid|no yes"),
            (lambda c: (c / "folder/receipts").write_text(""), "isn't valid|no yes"),
        ):
            self.card(change)
            self.refused(why)

    def test_orders(self):
        words = {"1": "TURN", "2": "_LEFT", "3": ", ", "4": "SIT", "5": "JUMP"}
        question = {"request": {"stops": [9]}, "words": words}
        self.assertEqual(z.orders(question, [1, 2, 3, 4, 9])[0], ["TURN_LEFT", "SIT"])
        for tokens in [1, 2], [9], [5, 9], [1, 9], [4, 3, 9], [4, 7, 9], [4, 3, 4, 3, 4, 3, 4, 9]:
            with self.subTest(tokens), self.assertRaises(z.Refused):
                z.orders(question, tokens)


if __name__ == "__main__":
    unittest.main()
