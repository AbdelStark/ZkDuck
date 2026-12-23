"""From a proof to the duck's yes or no, on any machine: the cards, the QR reader, the decision and the moves.

FlashProve is replaced by a stand-in that knows the one true reply, so this proves nothing about a proof. tests/run.sh checks the
real one, on Linux arm64. Needs qrscan's debug build: `make check` does both.
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "zkduck"))
import zkduck as z

WORDS = ["Take", " great", " no", " care", "TURN", "_LEFT", ", ", "SIT"]
REPLY, STOP = [0, 1, 3, 99], 99
CHECK = f"""
import json, sys
(request,) = map(json.loads, open(sys.argv[sys.argv.index("--requests") + 1]))
if "--exact" not in sys.argv or request["reply"] != {REPLY}:
    print("NO: not the reply that was proved")
    raise SystemExit(1)
print("PASSED (one by one)")
"""


class Robot:
    """Notes what it is told."""

    def __init__(self):
        self.told = []

    def light(self, color=None):
        self.told.append(color or "off")

    def skill(self, name):
        if name != "curious":  # It repeats while the check runs.
            self.told.append(name)
        return False

    def act(self, action):
        self.told.append(action)


class Demo(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        (bundle := self.root / "bundle").mkdir()
        for folder in "text", "folder":
            (bundle / folder).mkdir()
        vocab = {word.replace(" ", "\u0120"): i for i, word in enumerate(WORDS)}
        (bundle / "text/tokenizer.json").write_text(json.dumps({"model": {"vocab": vocab}}))
        (bundle / "requests.jsonl").write_text(json.dumps({"prompt": [7], "stops": [STOP], "reply": REPLY}) + "\n")
        (bundle / "commitments.json").write_text("{}")
        (bundle / "kit.txz").write_bytes(b"kit")
        (bundle / "folder/proof").write_bytes(b"proof")
        make = [sys.executable, REPO / "cards/make.py", bundle, self.root / "duck", "--forge", " great", " no", "--plan", "TURN_LEFT,DANCE"]
        subprocess.run(make, check=True, capture_output=True)
        self.sheet = self.root / "duck/print"
        self.genuine, self.forged = re.findall(r"zkduck:1:(\w{16})", (self.sheet / "KEY.txt").read_text())
        for name, x in {
            "ROOT": self.root,
            "TRUST": self.root / "duck/trust",
            "CARDS": self.root / "duck/cards",
            "WORK": self.root / "work",
            "FP": self.root,
        }.items():
            self.addCleanup(setattr, z, name, getattr(z, name))
            setattr(z, name, x)
        self.stub(CHECK)

    def stub(self, code):
        (self.root / "check.py").write_text(code)

    def test_the_genuine_card_moves_the_duck(self):
        line = z.perform(robot := Robot(), self.genuine)
        self.assertEqual((line["verdict"], line["exit"]), ("trusted", 0), line)
        self.assertEqual(robot.told, ["blue", "green", "yes", "excited", "TURN_LEFT", "DANCE", "off"])
        self.assertEqual(json.loads((self.root / "journal.jsonl").read_text()), line)

    def test_the_forged_card_does_not(self):
        line = z.perform(robot := Robot(), self.forged)
        self.assertEqual((line["verdict"], line["exit"], line["plan"]), ("refused", 1, []), line)
        self.assertEqual(robot.told, ["blue", "red", "no", "sad", "off"])

    def test_a_check_that_gives_no_yes(self):
        for code in (
            "raise SystemExit(0)",
            "print('PASSED'); raise SystemExit(1)",
            "print('NO: PASSED')",
            "print('PASSEDLY')",
            "print('PASSED', flush=True); import os; os.kill(os.getpid(), 9)",
            "print('PASSED (toys allowed)')",
            "print('PASSED (not shown sound)')",
            "print('PASSED (without the proved verifier)')",
            *(f"print('PASSED'); raise SystemExit({n})" for n in (2, 3, 4, 5, 6, 77)),
        ):
            with self.subTest(code):
                self.stub(code)
                line = z.decide(self.genuine)
                self.assertEqual((line["verdict"], line["plan"]), ("refused", []), line)

    def test_a_check_that_hangs(self):
        self.addCleanup(setattr, z, "CHECK_SECONDS", z.CHECK_SECONDS)
        z.CHECK_SECONDS = 0.5
        self.stub("import time; print('PASSED', flush=True); time.sleep(60)")
        self.assertEqual(z.decide(self.genuine)["verdict"], "refused")

    def test_a_swapped_or_unknown_card(self):
        shutil.copy(z.CARDS / self.genuine / "reply.json", z.CARDS / self.forged / "reply.json")
        for card in self.forged, "0" * 16:
            self.assertEqual(z.decide(card)["verdict"], "refused")

    def test_the_reader_reads_the_printed_card(self):
        shutil.copy(REPO / "qrscan/target/debug/qrscan", self.root / "qrscan")
        for letter, card in ("A", self.genuine), ("B", self.forged):
            rows = (self.sheet / f"{letter}.txt").read_text().split()
            luma = b"".join(bytes(45 if x == "1" else 200 for x in row for _ in range(8)) * 8 for row in rows)
            self.assertEqual(z.codes(8 * len(rows[0]), 8 * len(rows), luma), [f"zkduck:1:{card}"])


if __name__ == "__main__":
    unittest.main()
