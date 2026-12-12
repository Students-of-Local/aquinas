"""Exercise each turn as a new process from outside the checkout."""
import json
from pathlib import Path
from shutil import copytree
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Practice(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.lesson = copytree(ROOT / "examples/practice", self.root / "unit")
        self.pack = self.lesson / "rates.json"
        self.source = self.lesson / "handout.txt"
        self.state = self.root / "progress.json"

    def turn(self, action="show", answer="", fail=False):
        result = subprocess.run([sys.executable, ROOT / "scripts/practice.py", self.pack,
                                 self.state, action], input=answer, text=True, capture_output=True,
                                cwd=self.root, timeout=30)
        self.assertEqual(result.returncode, 2 if fail else 0, result.stderr)
        if fail:
            self.assertEqual(result.stdout, "")
            return
        view = json.loads(result.stdout)
        self.assertTrue({"answers", "errors", "items", "quote"}.isdisjoint(view))
        return view

    def reach_transfer(self):
        view = self.turn("start")
        prompts = set()
        for value in (41 - 17, 45 - 13, 6 + 7 * 2, 9 + 4 * 6):
            self.assertNotIn(str(value), view["prompt"])
            prompts.add(view["prompt"])
            view = self.turn("answer", str(value))
        self.assertEqual(len(prompts), 4)
        self.assertEqual(view["kind"], "transfer")
        self.assertEqual(self.turn()["evidence"], dict(prerequisite="independent",
                                                       near="independent", transfer="unchecked"))

    def test_prior_success_does_not_hide_later_support(self):
        self.reach_transfer()
        first = self.turn("answer", str(19 - 2 * ((34 - 19) // (5 - 2))))
        self.assertEqual(first["evidence"], dict(prerequisite="independent",
                                               near="independent", transfer="independent"))
        self.turn("hint")
        self.assertEqual(self.turn()["evidence"]["transfer"], "supported")
        self.turn("answer", str(7 + (62 - 20) // ((86 - 62) // (7 - 3))))
        done = self.turn()
        self.assertEqual(done["results"][-2:], ["independent", "supported"])
        self.assertEqual(done["request_fresh"], ["transfer"])
        self.assertNotIn("prompt", done)
        self.turn("answer", "14", fail=True)
        self.turn("start", fail=True)
        self.assertEqual(done, self.turn())

    def test_near_success_never_supplies_transfer(self):
        self.reach_transfer()
        for key in ("9", "14"):
            self.assertIn("example", self.turn("hint"))
            self.assertTrue(self.turn()["helped"])
            self.assertEqual(self.turn("answer", key)["verdict"], "supported")
        self.assertEqual(self.turn()["request_fresh"], ["transfer"])

    def test_hint_then_independent_check(self):
        self.turn("start")
        self.turn("hint")
        self.assertTrue(self.turn()["helped"])
        self.assertEqual(self.turn("answer", "24")["results"], ["supported"])
        result = self.turn("answer", "  32\n")
        self.assertEqual(result["results"], ["supported", "independent"])
        self.assertEqual(result["evidence"]["prerequisite"], "independent")

    def test_repairs_restart_and_privacy(self):
        start = self.turn("start")
        self.assertNotIn("example", start)
        self.assertIn("earlier rides", self.turn("answer", "41")["repair"])
        self.assertIn("twice", self.turn("answer", "58")["repair"])
        secret = "learner-sentinel-68bc"
        self.turn("answer", secret)
        self.assertTrue(self.turn()["helped"])
        self.assertEqual(self.turn("answer", "24")["verdict"], "supported")
        state = json.loads(self.state.read_text())
        self.assertEqual(set(state), {"binding", "results", "helped"})
        self.assertNotIn(secret, str(state))
        self.assertEqual(set(self.root.iterdir()), {self.state, self.lesson})

    def test_input_binding_missing_files_and_corruption(self):
        self.turn("start")
        self.turn("hint")
        for path in (self.pack, self.source):
            before = path.read_bytes()
            path.write_bytes(before + b"\n")
            self.turn("answer", "24", fail=True)
            path.unlink()
            self.turn(fail=True)
            path.write_bytes(before)
        self.assertTrue(self.turn()["helped"])
        self.state.write_bytes(b'{"binding":')
        self.turn(fail=True)
        self.turn("answer", "24", fail=True)
        self.turn("start", fail=True)
        self.assertEqual(self.state.read_bytes(), b'{"binding":')

    def test_ambiguous_keys_wrong_locator_and_repeated_items(self):
        original = json.loads(self.pack.read_bytes())
        first = original["items"][0]
        for mutation in ({"answers": ["24", " 24 "]}, {"errors": {"24 ": "retry"}},
                         {"prompt": original["items"][1]["prompt"].upper()}):
            original["items"][0] = {**first, **mutation}
            self.pack.write_text(json.dumps(original))
            self.turn("start", fail=True)
        original["items"][0] = first
        for patch in ({"line": 3}, {"quote": "Unrelated words."}, {"items": [first]}):
            self.pack.write_text(json.dumps({**original, **patch}))
            self.turn("start", fail=True)
        self.assertFalse(self.state.exists())
