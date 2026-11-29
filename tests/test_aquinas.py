#!/usr/bin/env python3
"""Unit tests for scripts/check.py, scripts/cite_check.py, and scripts/grant_check.py."""

from __future__ import annotations

import datetime as dt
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
import grant_check  # noqa: E402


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


class TestGrantCheck(unittest.TestCase):
    def _sample_packet(self) -> dict[str, object]:
        return {
            "award": "Undergraduate Research Stipend",
            "funder": "State University Research Office",
            "deadline": "2026-12-15",
            "required_fields": ["applicant_name", "institution", "gpa"],
            "fields": {
                "applicant_name": "Alex Rivera",
                "institution": "State University",
                "gpa": "3.85 / 4.00",
            },
            "prompts": [
                {
                    "id": "abstract",
                    "required": True,
                    "max_words": 20,
                    "max_chars": 150,
                    "text": "This study measures water quality across twelve urban watershed sampling sites.",
                },
                {
                    "id": "broader_impacts",
                    "required": True,
                    "max_words": 30,
                    "text": "All monitoring protocols and open datasets will be shared with municipal water managers.",
                },
            ],
            "budget": {
                "max_budget": 5000,
                "indirect_rate": 0.1,
                "max_indirect_rate": 0.15,
                "claimed_total": 4400,
                "items": [
                    {"name": "Student stipend", "amount": 3000},
                    {"name": "Sampling kits", "quantity": 5, "unit_cost": 200, "amount": 1000},
                ],
            },
        }

    def test_valid_packet_passes(self) -> None:
        res = grant_check.audit_packet(self._sample_packet(), today=dt.date(2026, 11, 29))
        self.assertEqual(res.errors, [], res.errors)
        self.assertEqual(res.warnings, [], res.warnings)
        assert res.budget_summary is not None
        self.assertEqual(res.budget_summary["direct_total"], 4000.0)
        self.assertEqual(res.budget_summary["indirect_amount"], 400.0)
        self.assertEqual(res.budget_summary["computed_total"], 4400.0)

    def test_over_word_limit_fails(self) -> None:
        pkt = self._sample_packet()
        pkt["prompts"][0]["max_words"] = 5  # type: ignore[index]
        res = grant_check.audit_packet(pkt, today=dt.date(2026, 11, 29))
        self.assertTrue(any("exceeds max_words" in e for e in res.errors), res.errors)

    def test_over_char_limit_fails(self) -> None:
        pkt = self._sample_packet()
        pkt["prompts"][0]["max_chars"] = 30  # type: ignore[index]
        res = grant_check.audit_packet(pkt, today=dt.date(2026, 11, 29))
        self.assertTrue(any("exceeds max_chars" in e for e in res.errors), res.errors)

    def test_missing_required_field_and_prompt_fail(self) -> None:
        pkt = self._sample_packet()
        pkt["fields"]["gpa"] = "   "  # type: ignore[index]
        pkt["prompts"][1]["text"] = ""  # type: ignore[index]
        res = grant_check.audit_packet(pkt, today=dt.date(2026, 11, 29))
        self.assertTrue(any("Missing or empty required field: 'gpa'" in e for e in res.errors), res.errors)
        self.assertTrue(any("Required prompt 'broader_impacts'" in e for e in res.errors), res.errors)

    def test_placeholders_caught(self) -> None:
        pkt = self._sample_packet()
        pkt["fields"]["institution"] = "TBD University"  # type: ignore[index]
        pkt["prompts"][0]["text"] = "We will [INSERT method] and finish TODO checks with XXX and Lorem Ipsum."  # type: ignore[index]
        res = grant_check.audit_packet(pkt, today=dt.date(2026, 11, 29))
        joined = "\n".join(res.errors)
        for token in ("TBD", "[INSERT", "TODO", "XXX", "Lorem Ipsum"):
            self.assertIn(token, joined)

    def test_budget_mismatch_over_cap_and_negative_fail(self) -> None:
        pkt = self._sample_packet()
        pkt["budget"]["claimed_total"] = 4999  # type: ignore[index]
        pkt["budget"]["max_budget"] = 4000  # type: ignore[index]
        pkt["budget"]["indirect_rate"] = 0.25  # type: ignore[index]
        res = grant_check.audit_packet(pkt, today=dt.date(2026, 11, 29))
        self.assertTrue(any("Budget total mismatch" in e for e in res.errors), res.errors)
        self.assertTrue(any("exceeds max_budget" in e for e in res.errors), res.errors)
        self.assertTrue(any("exceeds max_indirect_rate" in e for e in res.errors), res.errors)

        pkt2 = self._sample_packet()
        pkt2["budget"]["items"].append({"name": "Refund", "amount": -50})  # type: ignore[index]
        res2 = grant_check.audit_packet(pkt2, today=dt.date(2026, 11, 29))
        self.assertTrue(any("negative amount" in e for e in res2.errors), res2.errors)

    def test_past_deadline_fails_and_imminent_warns(self) -> None:
        pkt = self._sample_packet()
        res_past = grant_check.audit_packet(pkt, today=dt.date(2026, 12, 20))
        self.assertTrue(any("has passed" in e for e in res_past.errors), res_past.errors)

        res_soon = grant_check.audit_packet(pkt, today=dt.date(2026, 12, 12))
        self.assertEqual(res_soon.errors, [], res_soon.errors)
        self.assertTrue(any("is approaching" in w for w in res_soon.warnings), res_soon.warnings)

    def test_em_en_dash_outside_fence_fails_and_inside_fence_allowed(self) -> None:
        pkt = self._sample_packet()
        pkt["prompts"][0]["text"] = "Clear results \u2014 verified across sites."  # type: ignore[index]
        res = grant_check.audit_packet(pkt, today=dt.date(2026, 11, 29))
        self.assertTrue(any("Em/en dash" in e for e in res.errors), res.errors)

        pkt2 = self._sample_packet()
        pkt2["prompts"][0]["text"] = "Code note:\n```\nrange 1\u20135\n```\nDone."  # type: ignore[index]
        res2 = grant_check.audit_packet(pkt2, today=dt.date(2026, 11, 29))
        self.assertEqual(res2.errors, [], res2.errors)

    def test_split_spec_and_cli_json_output(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            drafts = p / "drafts"
            drafts.mkdir()
            (drafts / "abstract.md").write_text(
                "Measured nitrate levels across twelve watershed sites.\n",
                encoding="utf-8",
            )
            (drafts / "broader_impacts.txt").write_text(
                "Published open scripts and data for local water managers.\n",
                encoding="utf-8",
            )
            spec = self._sample_packet()
            spec["prompts"] = [
                {"id": "abstract", "required": True, "max_words": 20},
                {"id": "broader_impacts", "required": True, "max_words": 20},
            ]
            spec_path = p / "spec.json"
            spec_path.write_text(json.dumps(spec), encoding="utf-8")

            proc = subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "scripts/grant_check.py"),
                    "--spec",
                    str(spec_path),
                    "--responses-dir",
                    str(drafts),
                    "--today",
                    "2026-11-29",
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            data = json.loads(proc.stdout)
            self.assertTrue(data["ok"])
            self.assertEqual(data["error_count"], 0)
            self.assertEqual(len(data["prompts"]), 2)
            self.assertEqual(data["budget"]["computed_total"], 4400.0)

            # Past deadline returns exit code 1
            proc_fail = subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "scripts/grant_check.py"),
                    "--spec",
                    str(spec_path),
                    "--responses-dir",
                    str(drafts),
                    "--today",
                    "2026-12-20",
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_fail.returncode, 1)
            fail_data = json.loads(proc_fail.stdout)
            self.assertFalse(fail_data["ok"])
            self.assertGreaterEqual(fail_data["error_count"], 1)


if __name__ == "__main__":
    unittest.main()
