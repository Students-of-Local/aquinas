"""Synthetic files only. No accounts, live course data or external programs."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/course_files.py"


class CourseFiles(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def report(self, *paths, code=0):
        result = subprocess.run([sys.executable, str(SCRIPT), "--", *paths], cwd=self.root,
                                capture_output=True, check=False, text=True)
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertNotIn(str(self.root), result.stdout)
        return json.loads(result.stdout)

    def test_count_content_once_and_preserve_revisions(self):
        with ZipFile(self.root / "course.zip", "w") as z:
            z.writestr("unit1/guide.txt", "first")
            z.writestr("unit2/guide.txt", "revised")
            z.writestr("__MACOSX/._guide.txt", "ignore")
        (self.root / "copy.txt").write_text("first")
        report = self.report("course.zip", "copy.txt")
        self.assertEqual((report["distinct"], report["duplicates"], report["gaps"]), (2, 1, 0))
        self.assertEqual(report["items"][2]["duplicate_of"], report["items"][0]["item"])
        self.assertNotIn("revised", json.dumps(report))

    def test_gaps_do_not_erase_good_input(self):
        with ZipFile(self.root / "course.zip", "w") as z:
            z.writestr("notes.txt", "available")
            z.writestr("guide.pdf", "<html>Sign in</html>")
            z.writestr("slides.pptx", "redirect")
            z.writestr("empty.csv", "")
            z.writestr("../outside.txt", "never unpack")
        report = self.report("course.zip", "missing.pdf", code=1)
        self.assertEqual((report["distinct"], report["gaps"]), (1, 5))
        self.assertEqual(sorted(p.name for p in self.root.iterdir()), ["course.zip"])

    def test_empty_and_damaged_archives_leave_gaps(self):
        with ZipFile(self.root / "empty.zip", "w"):
            pass
        (self.root / "bad.zip").write_bytes(b"no data")
        report = self.report("empty.zip", "bad.zip", code=1)
        self.assertEqual((report["distinct"], report["gaps"]), (0, 2))
