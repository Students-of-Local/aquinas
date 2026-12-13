"""Unit tests for Aquinas hooks, model-tiers skill, and build_study_pack.py."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "hooks" / "aquinas_hook.py"
HOOKS_JSON = ROOT / "hooks" / "hooks.json"
BUILDER = ROOT / "scripts" / "build_study_pack.py"


class AquinasHooksAndTiersTests(unittest.TestCase):
    def test_hooks_manifest_valid(self) -> None:
        cfg = json.loads(HOOKS_JSON.read_text(encoding="utf-8"))
        self.assertIn("PostToolUse", cfg["hooks"])
        dumped = json.dumps(cfg)
        self.assertIn("aquinas_hook.py", dumped)
        self.assertIn("${CLAUDE_PLUGIN_ROOT:-.}/hooks/aquinas_hook.py", dumped)

    def test_build_study_pack_generates_clean_html_for_all_modes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            for mode in ("flashcards", "quiz", "guide"):
                spec = t / f"{mode}.json"
                out = t / f"{mode}.html"
                spec.write_text(
                    json.dumps(
                        {
                            "mode": mode,
                            "title": "Thermodynamics Core",
                            "topic": "Physics 201",
                            "theme": "parchment",
                            "items": [
                                {
                                    "prompt": "State the first law of thermodynamics.",
                                    "answer": "Delta U = Q - W (energy is conserved).",
                                    "hint": "Relate internal energy, heat, and work.",
                                    "source": "OpenStax University Physics Vol. 2, Ch. 3",
                                }
                            ],
                        }
                    ),
                    encoding="utf-8",
                )
                r = subprocess.run(
                    [sys.executable, "-B", str(BUILDER), str(spec), str(out)],
                    capture_output=True,
                    text=True,
                    check=True,
                )
                meta = json.loads(r.stdout)
                self.assertTrue(meta["ok"])
                self.assertEqual(meta["mode"], mode)
                html_text = out.read_text(encoding="utf-8")
                self.assertIn("Aquinas Study Pack", html_text)
                self.assertIn("[hidden] { display: none !important; }", html_text)
                self.assertNotIn("<script src=", html_text)
                # Hook must pass clean generated HTML even in small tier.
                hk = subprocess.run(
                    [sys.executable, "-B", str(HOOK), "--check", str(out), "--tier", "small"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(hk.returncode, 0, hk.stdout + hk.stderr)

    def test_hook_catches_placeholder_citations_dashes_answer_leaks_and_small_html(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            md = t / "paper.md"
            md.write_text("Claim with [citation needed] \u2014 bad dash.\n", encoding="utf-8")
            r_md = subprocess.run(
                [sys.executable, "-B", str(HOOK)],
                input=json.dumps(
                    {
                        "hook_event_name": "PostToolUse",
                        "tool_name": "Write",
                        "tool_input": {"file_path": str(md)},
                    }
                ),
                capture_output=True,
                text=True,
                check=True,
            )
            ctx_md = json.loads(r_md.stdout)["hookSpecificOutput"]["additionalContext"]
            self.assertIn("citation-guard", ctx_md)
            self.assertIn("style-hook", ctx_md)

            bad_html = t / "quiz.html"
            filler = "\n".join(f"<p>Question {i}</p>" for i in range(130))
            bad_html.write_text(
                f'<!doctype html><html><body><img alt="The answer is mitochondria" src="x.png">{filler}</body></html>',
                encoding="utf-8",
            )
            r_html = subprocess.run(
                [sys.executable, "-B", str(HOOK), "--tier", "small"],
                input=json.dumps(
                    {
                        "hook_event_name": "PostToolUse",
                        "tool_name": "Write",
                        "tool_input": {"file_path": str(bad_html)},
                    }
                ),
                capture_output=True,
                text=True,
                check=True,
            )
            ctx_h = json.loads(r_html.stdout)["hookSpecificOutput"]["additionalContext"]
            self.assertIn("socratic-hook", ctx_h)
            self.assertIn("[Aquinas Tier: small]", ctx_h)
            self.assertIn("build_study_pack.py", ctx_h)

    def test_hook_checks_valid_and_broken_bib_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            valid_bib = t / "valid.bib"
            valid_bib.write_text(
                "@article{knuth1984,\n"
                "  author = {Donald E. Knuth},\n"
                "  title = {Literate Programming},\n"
                "  journal = {The Computer Journal},\n"
                "  year = {1984},\n"
                "  volume = {27},\n"
                "  number = {2},\n"
                "  pages = {97--111},\n"
                "  doi = {10.1093/comjnl/27.2.97}\n"
                "}\n",
                encoding="utf-8",
            )
            ok = subprocess.run(
                [sys.executable, "-B", str(HOOK), "--check", str(valid_bib)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)

            bad_bib = t / "bad.bib"
            bad_bib.write_text(
                "@article{stub2025,\n"
                "  author = {Jane Doe},\n"
                "  title = {Placeholder Entry},\n"
                "  year = {2025},\n"
                "  doi = {10.xxxx/placeholder}\n"
                "}\n",
                encoding="utf-8",
            )
            bad = subprocess.run(
                [sys.executable, "-B", str(HOOK), "--check", str(bad_bib)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(bad.returncode, 1, bad.stdout + bad.stderr)
            self.assertIn("cite-hook", bad.stdout)
            self.assertNotIn("unrecognized arguments", bad.stdout)

    def test_hook_handles_non_utf8_stdin_nul_path_and_fenced_dashes(self) -> None:
        raw_res = subprocess.run(
            [sys.executable, "-B", str(HOOK)],
            input=b"\xff\xfe\x00not-utf8",
            capture_output=True,
            check=False,
        )
        self.assertEqual(raw_res.returncode, 0, raw_res.stderr)

        nul_res = subprocess.run(
            [sys.executable, "-B", str(HOOK)],
            input=json.dumps(
                {
                    "hook_event_name": "PostToolUse",
                    "tool_name": "Write",
                    "tool_input": {"file_path": "bad\x00path.md"},
                }
            ),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(nul_res.returncode, 0, nul_res.stderr)

        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "fenced.md"
            md.write_text("Clean prose.\n\n```text\ninside code \u2014 allowed\n```\n", encoding="utf-8")
            res = subprocess.run(
                [sys.executable, "-B", str(HOOK), "--check", str(md)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_build_study_pack_accepts_numeric_zero_answer(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            spec = t / "zero.json"
            out = t / "zero.html"
            spec.write_text(
                json.dumps(
                    {
                        "mode": "quiz",
                        "title": "Limits Warmup",
                        "items": [{"prompt": "What is sin(0)?", "answer": 0}],
                    }
                ),
                encoding="utf-8",
            )
            res = subprocess.run(
                [sys.executable, "-B", str(BUILDER), str(spec), str(out)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn('"answer": "0"', out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
