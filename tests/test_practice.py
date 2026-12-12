"""Exercise each turn as a new process from outside the checkout."""
import json
from pathlib import Path
from shutil import copytree
import shlex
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

    def test_documented_commands_use_private_state_outside_installation(self):
        guide = (ROOT / "skills/tutor/SKILL.md").read_text()
        lines = guide.split("### Optional local runner", 1)[1].split("## 2.", 1)[0].splitlines()
        assignment, = (line for line in lines if line.startswith("state="))
        state = Path(shlex.split(assignment)[0].removeprefix("state=").replace("$HOME", str(self.root)))
        self.assertTrue(state.is_absolute() and state.resolve().is_relative_to(self.root.resolve()))
        setup, = (line for line in lines if line.startswith("mkdir "))
        _, *flags, folder, guard, stop, code = shlex.split(setup)
        self.assertEqual([guard, stop, code], ["||", "exit", "1"])
        self.assertEqual(flags, ["-m", "700"])
        self.assertEqual(Path(folder.replace("$HOME", str(self.root))), state.parent)
        state.parent.mkdir(mode=0o700)
        self.assertNotIn("-p", flags)
        with self.assertRaises(FileExistsError):
            state.parent.mkdir(mode=0o700)
        commands = {line.split()[-1]: shlex.split(line) for line in lines if line.startswith("python3 ")}
        for action in ("start", "hint", "next", "answer", "show"):
            python, script, pack, target, verb = commands[action]
            self.assertEqual((python, script, pack, target), ("python3", "scripts/practice.py",
                             "examples/practice/rates.json", "$state"))
            result = subprocess.run([sys.executable, script, pack, state, verb], cwd=ROOT,
                                    input="24\n" if verb == "answer" else "", text=True,
                                    capture_output=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            view = json.loads(result.stdout)
            if verb == "next":
                self.assertEqual(view["action"], "retry")
        self.assertEqual(view["results"], ["supported"])
        self.assertTrue(state.is_file())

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
        saved = json.loads(self.state.read_text())
        self.assertEqual(set(saved), {"binding", "results", "helped"})
        self.assertNotIn(secret, str(saved))
        self.assertTrue(saved["helped"])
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

    def test_filename_is_literal(self):
        pack = json.loads(self.pack.read_text())
        pack['source'] = 'Unit  3.txt'
        self.pack.write_text(json.dumps(pack))
        self.source.rename(self.lesson / pack['source'])
        (self.lesson / 'Unit 3.txt').write_text('Different lesson.')
        self.assertEqual(self.turn('start')['source'], pack['source'])
        self.assertEqual(self.turn()['source'], pack['source'])

    def test_answer_bound_ignores_line_terminator(self):
        pack = json.loads(self.pack.read_text())
        for item in pack['items'][:2]:
            item['answers'] = ['x' * 500]
        self.pack.write_text(json.dumps(pack))
        self.turn('start')
        for suffix in ('', '\n'):
            self.turn('answer', 'x' * 501 + suffix, fail=True)
            self.assertEqual(self.turn('answer', 'x' * 500 + suffix)['verdict'], 'independent')

    def test_guidance_marks_conversational_help_before_answer(self):
        tutor = (ROOT / "skills/tutor/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("without a scaffold", tutor)
        self.assertIn("only after the learner explicitly agrees to save progress", tutor)
        self.assertIn("track hints and retries there, and write no files", tutor)
        self.assertIn("active session with consent to save, run `hint` before giving", tutor)
        self.reach_transfer()
        self.turn("hint")
        self.assertEqual(self.turn()["evidence"]["transfer"], "supported")
        self.assertEqual(self.turn("answer", "9")["verdict"], "supported")

    def test_independent_prompt_exception_in_both_guides(self):
        for name in ("tutor", "teach"):
            guide = (ROOT / f"skills/{name}/SKILL.md").read_text(encoding="utf-8")
            self.assertIn("For an independent check, give only the fresh question, without a scaffold.", guide)
            self.assertNotIn("never send a turn of questions only", guide)
            self.assertNotIn("Every lesson turn carries one question and one scaffold", guide)

    def test_recognized_miss_alone_survives_restart(self):
        self.turn("start")
        self.assertIn("earlier rides", self.turn("answer", "41")["repair"])
        self.assertTrue(self.turn()["helped"])
        self.assertEqual(self.turn("answer", "24")["verdict"], "supported")

    def test_reject_progress_alias(self):
        self.turn("start")
        original = self.state
        self.state = self.root / "alias.json"
        try:
            self.state.symlink_to(original)
        except OSError:
            self.skipTest("No local symlink permission")
        self.turn("hint", fail=True)
        self.assertTrue(self.state.is_symlink())

    def test_small_resume_card_cannot_claim_mastery_on_a_correction(self):
        self.reach_transfer()
        self.turn("answer", "5")
        self.assertEqual(self.turn("next")["action"], "retry")
        self.assertEqual(self.turn("answer", "9")["verdict"], "supported")
        before = self.state.read_bytes()
        view = self.turn("next")
        self.assertEqual(view, {"action": "ask", "question": self.turn()["prompt"],
                                "mastery_verified": False})
        self.assertEqual(before, self.state.read_bytes())
        self.turn("answer", "14")
        self.assertEqual(self.turn("next"), {"action": "check_reasoning", "mastery_verified": False})

    def test_resume_card_requests_fresh_item_after_last_hint(self):
        self.reach_transfer()
        self.turn("answer", "9")
        self.turn("hint")
        self.turn("answer", "14")
        self.assertEqual(self.turn("next"), {"action": "request_fresh", "kinds": ["transfer"],
                                            "mastery_verified": False})
        self.source.write_text("revised")
        self.turn("next", fail=True)
