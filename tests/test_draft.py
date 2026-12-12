import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/draft_check.py"
sys.path.insert(0, str(SCRIPT.parent))


class Draft(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.job = {"kind": "report", "draft": "draft.md", "brief": "call.txt",
                    "sections": {"Findings": "Report results", "Limits": "Discuss bias"},
                    "evidence": [
                        dict(section="Findings", claim="Six passed.", source="log", line=1,
                             quote="6/9", role="support"),
                        dict(section="Limits", claim="One batch.", source="log", line=2,
                             quote="Single batch", role="limit")]}
        self.draft = "## Findings\nSix passed.\n## Limits\nOne batch.\nRequested total: 3.00\n"
        self.item = dict(name="card", quantity=3, amount="3.00", unit_cost="1.00")
        self.packet = dict(budget=dict(items=[self.item], claimed_total="3.00", max_budget="4.00"))
        self.write("log", "6/9\nSingle batch")
        self.write("call.txt", "Report results. Discuss bias.")
        self.write("draft.md", self.draft)

    def write(self, name, data):
        (self.home / name).write_text(data, encoding="utf-8")

    def check(self, error="", *args, raw=None, packet=None):
        self.write("job", raw or json.dumps(self.job))
        if self.job["kind"] == "grant":
            self.write("packet", packet or json.dumps(self.packet))
        p = subprocess.run([sys.executable, "-I", SCRIPT, self.home / "job", *args],
                           cwd=self.home.parent, capture_output=True, timeout=10)
        self.assertEqual(p.returncode, 2 if error else 0, (p.stdout, p.stderr))
        self.assertLessEqual(len(p.stdout), 768)
        result = json.loads(p.stdout)
        self.assertEqual(result["status"], "BLOCKED" if error else "REVIEW")
        self.assertIn(error, result["next"])
        return result.get("sha256")

    def test_restart(self):
        digest = self.check()
        hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in self.home.iterdir()}
        expected = hashlib.sha256(json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode())
        self.assertEqual(digest, expected.hexdigest())
        self.check("", "--expect", digest)
        self.write("draft.md", self.draft + "New uncited text.")
        self.assertNotEqual(digest, self.check())
        self.check("changed", "--expect", digest)
        self.write("log", "7/9\nSingle batch")
        self.check("quote")

    def test_one_read(self):
        import draft_check
        self.check()
        reads = []
        read = Path.read_bytes
        with patch.object(Path, "read_bytes", lambda p: reads.append(p.name) or read(p)):
            draft_check.check(self.home / "job")
        self.assertEqual(reads.count("log"), 1)

    def test_sections(self):
        for text, why in [("## Limits\nMissing.", "Findings"), (self.draft * 2, "Duplicate"),
                          (self.draft.replace("Six passed.", ""), "Findings"),
                          (self.draft.replace("Six passed.", "Other.") + "Six passed.", "claim"),
                          ("~~~\n" + self.draft, "plain")]:
            self.write("draft.md", text)
            self.check(why)
        self.check("Duplicate", raw=json.dumps(self.job).replace('"Findings":', '"Findings":"x","Findings":'))
        self.write("draft.md", self.draft)
        self.job["sections"]["Findings"] = "x" * 1000
        self.check("brief")

    def test_evidence(self):
        row = self.job["evidence"][1]
        for key, value in [("claim", ""), ("quote", " "), ("line", False), ("role", "unknown"),
                           ("source", "../log"), ("role", "support")]:
            with patch.dict(row, {key: value}):
                self.check("evidence")
        self.job["sections"]["Limits"] = " "
        self.check("brief")

    def test_bad_records(self):
        self.check("non-JSON", raw=json.dumps({**self.job, "extra": float("nan")}))
        with patch.dict(self.job["evidence"][0], {"source": "draft.md"}):
            self.check("external source")
        self.write("draft.md", self.draft + "[MISSING]")
        self.check("placeholders")
        self.job["sections"] = {"學" * 1100: "Report results"}
        self.write("draft.md", self.draft)
        self.check("Draft section")

    def test_grant(self):
        self.job.update(kind="grant", packet="packet", approvals={"office": True})
        self.check()
        self.check("Duplicate", packet=json.dumps(self.packet).replace('"amount":', '"amount":"1","amount":'))
        for obj, key, value, why in [
                (self.item, "amount", "3.01", "cost"), (self.item, "quantity", True, "quantity"),
                (self.packet["budget"], "claimed_total", "3.01", "total"),
                (self.packet["budget"], "max_budget", "2.99", "cap"),
                (self.packet, "required_fields", ["missing"], "packet"),
                (self.job, "approvals", {}, "approval"), (self.job, "approvals", {"x": 1}, "approval")]:
            with patch.dict(obj, {key: value}):
                self.check(why)
        for draft in [self.draft.replace("3.00", "3.01"), self.draft + "Requested total: 3.00",
                      self.draft + " requested total: 9.00"]:
            self.write("draft.md", draft)
            self.check("Requested total")

    def test_separate_records(self):
        with patch.dict(self.job, brief="job"):
            self.check("Separate")
        self.job.update(kind="grant", packet="packet", approvals={"office": True})
        before = self.check()
        with patch.dict(self.packet["budget"], max_budget="5.00"):
            self.check("changed", "--expect", before)
        self.packet["prompts"] = [{"file": "outside"}]
        self.check("inline")

    def test_section_boundaries(self):
        for line in ("  ## Other", " # Other", "##\tOther", "Other\n---"):
            with self.subTest(line=line):
                self.write("draft.md", self.draft.replace("Six passed.", line + "\nSix passed."))
                self.check("plain")
        self.write("draft.md", self.draft.replace("Six passed.", "~~~\nSix passed.\n~~~").replace("\n", "\r"))
        self.check("plain")
        self.write("draft.md", self.draft + "## Notes\nx\n## Notes\ny\n")
        self.check()

    def test_markdown_disguises(self):
        for heading in ("## Findings ", "## Findings\t", "## Findings ##"):
            with self.subTest(heading=heading):
                self.write("draft.md", self.draft + heading + "\nConflicting result.\n")
                self.check("plain")
        for block in ("> ```\n> Six passed.\n> ```", "- ~~~\n  Six passed.\n  ~~~", "    Six passed."):
            with self.subTest(block=block):
                self.write("draft.md", self.draft.replace("Six passed.", block))
                self.check("plain")
        self.job.update(kind="grant", packet="packet", approvals={"office": True})
        self.write("draft.md", self.draft.replace("\nRequested", "\u2028Requested"))
        self.check("plain")

    def test_uncited_source_change(self):
        previous = self.check()
        self.write("log", "6/9\nSingle batch\nCorrection pending")
        self.check("changed", "--expect", previous)
