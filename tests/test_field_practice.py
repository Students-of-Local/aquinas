import json
import subprocess
import sys
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "scripts/field_practice.py"


class FieldPractice(unittest.TestCase):
    def compare(self, mode, ref, attempt, valid=True, reason=None):
        raw = json.dumps(dict(reference=ref, attempt=attempt)) if ref is not None else attempt
        p = subprocess.run([sys.executable, "-IB", str(TOOL), mode], input=raw,
                           capture_output=True, text=True, timeout=5)
        if valid:
            self.assertEqual(p.returncode, 0, p.stderr)
            return json.loads(p.stdout)
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(p.stdout, "")
        self.assertIn("Cannot compare", p.stderr)
        self.assertNotIn("Traceback", p.stderr)
        if reason:
            self.assertIn(reason, p.stderr)

    def test_landmarks(self):
        ref = [[1, 2], [4, 6], [5, 4], [3, 3]]
        for s in (2, 9, 21):
            copy = [[s*x-10, s*y+8] for x, y in ref]
            self.assertEqual(self.compare("shape", ref, copy)["offsets_per_100"], [[0, 0]]*3)
            copy[2][1] -= s
            self.assertEqual(self.compare("shape", ref, copy)["offsets_per_100"][1], [0, -20])
        self.assertNotEqual(self.compare("shape", ref, [[-x, y] for x, y in ref])["offsets_per_100"][0], [0, 0])
        self.compare("shape", ref, ref[:-1]+[[False, 1]], False, "whole coordinate units")
        for bad in (ref[1:], [ref[0]]*4):
            self.compare("shape", ref, bad, False)

    def test_independent_clock(self):
        ref = [900, 1400, 1650, 1900, 2400]
        self.assertEqual(self.compare("timing", ref, [0, 500, 750, 1000, 1500])["by_position_ms"], [0]*4)
        drift = self.compare("timing", ref, [20, 512, 777, 1036, 1545])
        self.assertEqual(drift["by_position_ms"], [-8, 7, 16, 25])
        for n in (1, 3, 5):
            r = self.compare("timing", ref, [100*i for i in range(n+1)])
            self.assertEqual(r["net_extra"], n-4)
            self.assertNotIn("by_position_ms", r)
        for bad in ([10, 10], [0, 201, 100], [400], [0, True]):
            self.compare("timing", ref, bad, False)

    def test_agent_readback(self):
        ref = [["A", 3, 70, "confirmed"], ["B", 2, 105, "confirmed"], ["C", 2, None, "confirmed"],
               ["D", 0, 20, "pending"], ["E", 1, 80, "cancelled"], ["F", 2, 0, "confirmed"]]
        good = [["B", "include", 210], ["A", "include", 210], ["E", "exclude", 0],
                ["D", "hold", None], ["C", "hold", None], ["F", "include", 0]]
        self.assertEqual(self.compare("orders", ref, good),
                         dict(missing=[], extra=[], recheck=[], on_hold=["C", "D"]))
        wrong = [["X", "include", 210], *good[1:4], ["C", "include", 0], ["F", "exclude", 0]]
        self.assertEqual(self.compare("orders", ref, wrong),
                         dict(missing=["B"], extra=["X"], recheck=["C", "F"], on_hold=["C", "D"]))
        for a, b in [(ref, [good[0], *good[2:], good[0]]), (ref+ref, good),
                     (ref, [["A", "include", True]]), ([["A", 1, -2, "pending"]], good)]:
            self.compare("orders", a, b, False)

    def test_malformed(self):
        for sample in ('{"reference":[],"attempt":[],"attempt":[]}', "{}", "[]", "["*8000, " "*65537):
            self.compare("shape", None, sample, False)

    def test_readable_observations(self):
        def report(mode, reference, attempt, ok=True):
            p = subprocess.run([sys.executable, "-IB", str(TOOL), mode, "--feedback"],
                               input=json.dumps(dict(reference=reference, attempt=attempt)),
                               capture_output=True, text=True, timeout=5)
            self.assertEqual(p.returncode == 0, ok)
            return p.stdout
        marks = [[2, 0], [6, 0], [8, 4]]
        self.assertIn("Point 3 is 25 left and 50 above", report("shape", marks, marks[:2]+[[7, 6]]))
        self.assertIn("contours", report("shape", marks, marks))
        self.assertIn("Attack 2 lands 31 ms early", report("timing", [0, 100, 200], [10, 111, 179]))
        mismatch = report("timing", [0, 100, 200], [10, 111])
        self.assertNotIn("ms", mismatch)
        self.assertIn("counted 1", mismatch)
        self.assertEqual("", report("timing", [1], [1], False))
        text = report("orders", [["G", 5, None, "confirmed"], ["K", 5, 0, "confirmed"]],
                      [["G", "include", 0], ["Z", "include", 0]])
        for part in ("Missing K.", "Unexpected Z.", "Recheck G.", "Keep on hold G."):
            self.assertIn(part, text)

    def test_exact_total_and_abstention(self):
        for units, cents in ((3, 70), (999_999_999, 999_999_999)):
            ref = [["C", units, cents, "confirmed"], ["P", 1, None, "confirmed"]]
            self.assertEqual(self.compare("orders", ref, []),
                             dict(missing=["C", "P"], extra=[], recheck=[], on_hold=["P"]))
            for error in (-1, 0, 1):
                attempt = [["C", "include", units*cents+error], ["P", "hold", None]]
                self.assertEqual(self.compare("orders", ref, attempt)["recheck"], ["C"] if error else [])
        self.compare("orders", [], [], False, "Use 1 to 500 rows")

    def test_exact_input_limits(self):
        field = '[[0,0],[1,1],[2,2]]'
        valid = '{"reference":' + field + ',"attempt":' + field + '}'
        self.compare("shape", None, valid.ljust(65536))
        self.compare("shape", None, valid.ljust(65537), False, "64 KiB")
        self.compare("shape", None, valid[:-1] + ',"attempt":' + field + '}', False, "Repeated field")
        ticks = list(range(501))
        self.assertEqual(self.compare("timing", ticks, ticks)["by_position_ms"], [0]*500)
        self.compare("timing", ticks, ticks+[501], False, "500 increasing attack")

    def test_even_taps_can_miss_the_rhythm(self):
        for beat in (240, 320, 500):
            goal = [0, beat, 2*beat, 5*beat//2, 3*beat]
            taps = [27+i*beat for i in range(5)]
            played = [4, 4+beat, 4+2*beat, 4+5*beat//2+31, 4+3*beat]
            self.assertEqual(self.compare("timing", goal, taps)["by_position_ms"], [0, 0, beat//2, beat])
            self.assertEqual(self.compare("timing", goal, [t+27 for t in goal])["by_position_ms"], [0]*4)
            self.assertEqual(self.compare("timing", goal, played)["by_position_ms"], [0, 0, 31, 0])
