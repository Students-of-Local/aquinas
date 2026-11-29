#!/usr/bin/env python3
"""Unit tests for scripts/check.py and scripts/cite_check.py."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import check as repo_check  # noqa: E402
import cite_check  # noqa: E402


VALID_BIB = """\
@article{roediger2006test,
  author  = {Roediger, Henry L. and Karpicke, Jeffrey D.},
  title   = {Test-Enhanced Learning},
  journal = {Psychological Science},
  year    = {2006},
  doi     = {10.1111/j.1467-9280.2006.01693.x}
}

@book{mayer2021multimedia,
  author    = {Mayer, Richard E.},
  title     = {Multimedia Learning},
  publisher = {Cambridge University Press},
  year      = {2021},
  doi       = {https://doi.org/10.1017/9781316941355}
}
"""


class TestRepoCheck(unittest.TestCase):
    def test_real_repo_passes(self) -> None:
        errors = repo_check.validate_repo(REPO_ROOT)
        self.assertEqual(errors, [], f"Expected zero errors, got: {errors}")

    def _make_minimal_repo(self, base: Path) -> Path:
        for d in [
            "skills/aquinas",
            "skills/research",
            "references",
            "templates",
            "scripts",
            ".claude-plugin",
            ".codex-plugin",
            ".cursor-plugin",
            ".agents/plugins",
        ]:
            (base / d).mkdir(parents=True, exist_ok=True)

        router = (
            "---\n"
            "name: aquinas\n"
            "description: Use when testing Aquinas routing.\n"
            "---\n\n"
            "Route: `skills/research/SKILL.md` and `references/sample.md`.\n"
        )
        (base / "SKILL.md").write_text(router, encoding="utf-8")
        (base / "skills/aquinas/SKILL.md").write_text(router, encoding="utf-8")
        (base / "skills/research/SKILL.md").write_text(
            "---\nname: research\ndescription: Use when researching.\n---\n# Research\n",
            encoding="utf-8",
        )
        (base / "references/sample.md").write_text("# Sample\nPlain text.\n", encoding="utf-8")

        for mrel in repo_check.MANIFEST_PATHS:
            payload: dict[str, object] = {"name": "aquinas"}
            if "marketplace" in mrel:
                payload["plugins"] = [{"name": "aquinas"}]
            (base / mrel).write_text(json.dumps(payload), encoding="utf-8")
        return base

    def test_minimal_repo_passes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = self._make_minimal_repo(Path(td))
            self.assertEqual(repo_check.validate_repo(root), [])

    def test_detects_missing_routed_file(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = self._make_minimal_repo(Path(td))
            (root / "references/sample.md").unlink()
            errors = repo_check.validate_repo(root)
            self.assertTrue(any("references/sample.md" in e for e in errors), errors)

    def test_detects_em_dash_outside_code_fence(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = self._make_minimal_repo(Path(td))
            (root / "references/sample.md").write_text(
                "# Sample\nLine with em dash \u2014 forbidden.\n",
                encoding="utf-8",
            )
            errors = repo_check.validate_repo(root)
            self.assertTrue(any("em/en dash" in e for e in errors), errors)

    def test_allows_dash_inside_code_fence(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = self._make_minimal_repo(Path(td))
            (root / "references/sample.md").write_text(
                "# Sample\n```\ninside fence \u2014 allowed\n```\n",
                encoding="utf-8",
            )
            self.assertEqual(repo_check.validate_repo(root), [])

    def test_detects_private_string(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = self._make_minimal_repo(Path(td))
            leaked = "/Us" + "ers/example/notes.md"
            (root / "references/sample.md").write_text(f"# Sample\nSee {leaked}\n", encoding="utf-8")
            errors = repo_check.validate_repo(root)
            self.assertTrue(any("Private-info violation" in e for e in errors), errors)

    def test_detects_root_skill_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = self._make_minimal_repo(Path(td))
            (root / "SKILL.md").write_text(
                (root / "SKILL.md").read_text(encoding="utf-8") + "\nDrift.\n",
                encoding="utf-8",
            )
            errors = repo_check.validate_repo(root)
            self.assertTrue(any("byte-identical" in e for e in errors), errors)

    def test_detects_overlong_description(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = self._make_minimal_repo(Path(td))
            long_desc = "Use when " + ("x" * 1030)
            (root / "skills/research/SKILL.md").write_text(
                f"---\nname: research\ndescription: {long_desc}\n---\n# Research\n",
                encoding="utf-8",
            )
            errors = repo_check.validate_repo(root)
            self.assertTrue(any("exceeds 1024 chars" in e for e in errors), errors)


class TestCiteCheck(unittest.TestCase):
    def test_valid_bibtex_and_markdown_passes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            bib = p / "refs.bib"
            ms = p / "paper.md"
            bib.write_text(VALID_BIB, encoding="utf-8")
            ms.write_text(
                "Retrieval improves retention [@roediger2006test; @mayer2021multimedia].\n",
                encoding="utf-8",
            )
            res = cite_check.audit(bib, ms)
            self.assertEqual(res.errors, [])
            self.assertEqual(res.warnings, [])
            self.assertEqual(set(res.cited_keys), {"roediger2006test", "mayer2021multimedia"})

    def test_valid_bibtex_and_latex_passes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            bib = p / "refs.bib"
            tex = p / "paper.tex"
            bib.write_text(VALID_BIB, encoding="utf-8")
            tex.write_text(
                "\\textcite{roediger2006test} and \\citep{mayer2021multimedia}.\n",
                encoding="utf-8",
            )
            res = cite_check.audit(bib, tex)
            self.assertEqual(res.errors, [])
            self.assertEqual(res.warnings, [])

    def test_missing_citation_key_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            bib = p / "refs.bib"
            ms = p / "paper.md"
            bib.write_text(VALID_BIB, encoding="utf-8")
            ms.write_text("Claim [@roediger2006test; @ghost2099].\n", encoding="utf-8")
            res = cite_check.audit(bib, ms)
            self.assertIn("ghost2099", res.missing_keys)
            self.assertTrue(any("ghost2099" in e for e in res.errors))

    def test_uncited_entry_warns_only(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            bib = p / "refs.bib"
            ms = p / "paper.md"
            bib.write_text(VALID_BIB, encoding="utf-8")
            ms.write_text("Only one cited [@roediger2006test].\n", encoding="utf-8")
            res = cite_check.audit(bib, ms)
            self.assertEqual(res.errors, [])
            self.assertEqual(res.uncited_keys, ["mayer2021multimedia"])
            self.assertEqual(len(res.warnings), 1)

    def test_malformed_doi_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            bib = p / "refs.bib"
            bib.write_text(
                "@article{bad2024,\n"
                "  author = {Smith, A.},\n"
                "  title = {Bad DOI},\n"
                "  journal = {Journal},\n"
                "  year = {2024},\n"
                "  doi = {not-a-doi}\n"
                "}\n",
                encoding="utf-8",
            )
            res = cite_check.audit(bib, None)
            self.assertTrue(any("Malformed DOI" in e for e in res.errors), res.errors)

    def test_placeholder_markers_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            ms = p / "draft.md"
            ms.write_text(
                "Some claim (CITATION NEEDED) and another (Smith et al., YYYY).\n",
                encoding="utf-8",
            )
            res = cite_check.audit(None, ms)
            self.assertGreaterEqual(len(res.errors), 2)

    def test_duplicate_key_and_missing_required_field_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            bib = p / "refs.bib"
            bib.write_text(
                "@article{dup2024,\n"
                "  author = {A},\n"
                "  title = {One},\n"
                "  journal = {J},\n"
                "  year = {2024}\n"
                "}\n"
                "@article{dup2024,\n"
                "  author = {B},\n"
                "  title = {Two},\n"
                "  year = {2024}\n"
                "}\n",
                encoding="utf-8",
            )
            res = cite_check.audit(bib, None)
            self.assertTrue(any("Duplicate BibTeX key" in e for e in res.errors), res.errors)
            self.assertTrue(any("Missing required field" in e for e in res.errors), res.errors)

    def test_unbalanced_braces_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            bib = p / "broken.bib"
            bib.write_text("@article{k1, author={A}, title={Unclosed }\n", encoding="utf-8")
            res = cite_check.audit(bib, None)
            self.assertTrue(any("unclosed" in e.lower() for e in res.errors), res.errors)

    def test_cli_json_output_and_exit_codes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            bib = p / "refs.bib"
            ms = p / "paper.md"
            bib.write_text(VALID_BIB, encoding="utf-8")
            ms.write_text("[@roediger2006test; @mayer2021multimedia]\n", encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(REPO_ROOT / "scripts/cite_check.py"), "--bib", str(bib), "--manuscript", str(ms), "--json"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            data = json.loads(proc.stdout)
            self.assertTrue(data["ok"])
            self.assertEqual(data["error_count"], 0)


if __name__ == "__main__":
    unittest.main()
