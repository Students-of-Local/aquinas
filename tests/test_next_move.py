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

    def test_learner_request_precedes_coaching(self):
        history = dict(key="checked", void=[], attempts=[event(1, "reason")])
        for mode in ("stop", "cold", "explain", "coach"):
            result = choose(dict(history, request=mode))
            self.assertEqual(result["next"], "contrast" if mode == "coach" else mode)
        for mode in ("cold", "coach", "explain", "stop"):
            result = choose(dict(history, key="conflict", request=mode))
            self.assertEqual(result["next"], "stop" if mode == "stop" else "verify")
        with self.assertRaises(ValueError):
            choose(dict(history, request="other"))
        cue = subprocess.check_output([sys.executable, "-IB", "scripts/next_move.py", "--cue"],
                                      cwd=ROOT, input=json.dumps(dict(history, request="stop")).encode())
        self.assertEqual(cue, b"End now. Do not add a question, recap or task.\n")

    def test_guided_exposure_does_not_establish_a_baseline(self):
        for aid in ("hint", "shown"):
            assisted = event(2, help_used=aid, changed=True, gap=True)
            first = event(3, help_used="access", changed=True, gap=True)
            self.assertEqual(plan(assisted, first)["evidence"],
                             [dict(item=3, delayed=False, transfer=False)])
            self.assertEqual(plan(event(1), assisted),
                             dict(next="fade", evidence=plan(event(1))["evidence"]))
            self.assertEqual(plan(event(1), assisted, event(3))["next"], "change_context")

    def test_status_table_requires_prior_evidence(self):
        table = (ROOT / "skills/tutor/SKILL.md").read_text(encoding="utf-8")
        row = next(line for line in table.splitlines() if line.startswith("| Retrieved after delay |"))
        for criterion in ("earlier independent baseline", "fresh", "real gap", "without answer help"):
            self.assertIn(criterion, row)

    def test_guess_is_exposure_only(self):
        a, b = event(1), event(2, "guess", changed=True, gap=True)
        self.assertEqual(plan(a, b), dict(next="check_reason", evidence=plan(a)["evidence"]))
        self.assertEqual(plan(a, b, event(2))["next"], "fresh_item")
        self.assertEqual(plan(a, b, event(2))["evidence"], plan(a)["evidence"])

    def test_revoke_and_recompute(self):
        a, b, c = event(1), event(2, changed=True, gap=True), event(3)
        for status in ("conflict", "unchecked"):
            self.assertEqual(plan(a, b, key=status), dict(next="verify", evidence=[]))
        self.assertEqual(plan(a, b, c, void=[1])["evidence"],
                         [dict(item=i, delayed=False, transfer=False) for i in (2, 3)])
        self.assertEqual(plan(a, b, c, void=[2])["next"], "change_context")
        self.assertEqual(plan(a, b, void=[2])["next"], "fresh_item")
        self.assertEqual(plan(a, b, void=[1, 2])["evidence"], [])

    def test_documented_cli_and_byte_limit(self):
        text = (ROOT / "references/learning-loop.md").read_text(encoding="utf-8")
        raw = text.split("<<'JSON'\n", 1)[1].split("\nJSON", 1)[0]
        expected = dict(next="return_later", evidence=[
            dict(item=1, delayed=False, transfer=False),
            dict(item=2, delayed=False, transfer=True)])
        for size in (len(raw), 65536, 65537):
            result = subprocess.run([sys.executable, "-IB", "scripts/next_move.py"],
                                    cwd=ROOT, input=raw.encode().ljust(size), capture_output=True)
            valid = size <= 65536
            self.assertEqual(result.returncode, 0 if valid else 2)
            self.assertEqual(json.loads(result.stdout), expected if valid else {"error": "invalid history"})
            self.assertEqual(result.stderr, b"")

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
                    '{"key":"checked","attempts":[{}],"void":[]}', '[' * 2000):
            result = subprocess.run([sys.executable, "-IB", "scripts/next_move.py"],
                                    input=raw, cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(json.loads(result.stdout), {"error": "invalid history"})
            self.assertEqual(result.stderr, "")


if __name__ == "__main__":
    unittest.main()
