"""Synthetic histories. The labels come from a tutor, never from a student's identity."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from next_move import choose


def event(item, outcome="pass", help_used="none", changed=False, gap=False):
    return dict(item=item, outcome=outcome, aid=help_used, changed=changed, gap=gap)


def plan(*attempts, key="checked", void=()):
    return choose(dict(key=key, attempts=list(attempts), void=list(void)))


class NextMove(unittest.TestCase):
    def test_separate_evidence(self):
        self.assertEqual(plan()["next"], "probe")
        a = event(1, changed=True, gap=True)
        self.assertEqual(plan(a)["evidence"], [dict(item=1, delayed=False, transfer=False)])
        b = event(2, help_used="access", gap=True)
        self.assertEqual(plan(a, b)["next"], "change_context")
        c = event(3, changed=True)
        self.assertEqual(plan(a, c)["next"], "return_later")
        self.assertEqual(plan(a, b, c)["next"], "advance")
        self.assertEqual(plan(a, event(2, changed=True, gap=True))["next"], "advance")

    def test_help_and_exposure(self):
        for aid in ("hint", "shown"):
            a = event(1, help_used=aid)
            self.assertEqual(plan(a)["next"], "fade")
            self.assertEqual(plan(a, event(1, changed=True, gap=True))["evidence"], [])
        for outcome, action in [("barrier", "adapt"), ("slip", "retry"),
                                ("reason", "contrast"), ("missing", "probe_prerequisite")]:
            a = event(7, outcome)
            self.assertEqual(plan(a)["next"], action)
            self.assertEqual(plan(a, event(7))["next"], "fresh_item")
            self.assertEqual(plan(event(1), a, event(5, changed=True, gap=True))["next"],
                             "change_context" if outcome != "barrier" else "advance")

    def test_revoke_and_recompute(self):
        a, b, c = event(1), event(2, changed=True, gap=True), event(3)
        for status in ("conflict", "unchecked"):
            self.assertEqual(plan(a, b, key=status), dict(next="verify", evidence=[]))
        self.assertEqual(plan(a, b, c, void=[1])["evidence"],
                         [dict(item=i, delayed=False, transfer=False) for i in (2, 3)])
        self.assertEqual(plan(a, b, c, void=[2])["next"], "change_context")
        self.assertEqual(plan(a, b, void=[2])["next"], "fresh_item")
        self.assertEqual(plan(a, b, void=[1, 2])["evidence"], [])

    def test_bad_evidence_fails_closed(self):
        for edit in (dict(item=True), dict(item=-1), dict(item=1.0), dict(changed="no"),
                     dict(gap=1), dict(outcome="maybe"), dict(aid=[]), dict(person="x")):
            with self.assertRaises(ValueError):
                plan({**event(1), **edit})
        for ids in ([1, 1], [2], [True]):
            with self.assertRaises(ValueError):
                plan(event(1), void=ids)
        for raw in ('{"key":"conflict","key":"checked","attempts":[],"void":[]}',
                    '{}', '[]', 'null', '{"key":"unknown","attempts":[],"void":[]}',
                    '{"key":"checked","attempts":[{}],"void":[]}', '[' * 2000, ' ' * 65537):
            result = subprocess.run([sys.executable, "-IB", "scripts/next_move.py"],
                                    input=raw, cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(json.loads(result.stdout), {"error": "invalid history"})
            self.assertEqual(result.stderr, "")


if __name__ == "__main__":
    unittest.main()
