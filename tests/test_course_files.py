"""Synthetic files only. No accounts, live course data or external programs."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZIP_LZMA, ZipFile

from scripts import course_files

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
            z.writestr("login.txt", "<!DOCTYPE html>Sign in")
            z.writestr("wrong.pdf", "plain text")
            z.writestr("empty.csv", "")
            z.writestr("../outside.txt", "never unpack")
        report = self.report("course.zip", "missing.pdf", code=1)
        self.assertEqual((report["distinct"], report["gaps"]), (1, 7))
        self.assertTrue(all("gap" in row for row in report["items"][1:]))
        self.assertEqual(sorted(p.name for p in self.root.iterdir()), ["course.zip"])

    def test_bom_sign_in_pages_leave_gaps(self):
        (self.root / "login.txt").write_text("  <HTML>Sign in", encoding="utf-8-sig")
        with ZipFile(self.root / "unit.zip", "w") as z:
            z.writestr("login.csv", "\ufeff\n<!DOCTYPE html>Sign in")
            z.writestr("notes.txt", "\ufeffTwo readings")
        report = self.report("login.txt", "unit.zip", code=1)
        self.assertEqual((report["distinct"], report["gaps"]), (1, 2))
        self.assertTrue(all("gap" in row for row in report["items"][:2]))

    def test_oversized_member_list_rejected_before_loading(self):
        path = self.root / "unit.zip"
        with ZipFile(path, "w") as z:
            for i in range(course_files.MAX_FILES + 1):
                z.writestr(f"{i}.txt", "reading")
        with patch.object(course_files.zipfile, "ZipFile", side_effect=AssertionError("loaded entries")):
            report = course_files.inventory([path])
            self.assertEqual((report["distinct"], report["gaps"]), (0, 1))
            with patch.object(course_files, "MAX_FILES", 2000), patch.object(course_files, "MAX_DIRECTORY_BYTES", 1024):
                report = course_files.inventory([path])
                self.assertEqual((report["distinct"], report["gaps"]), (0, 1))

    def test_empty_and_damaged_archives_leave_gaps(self):
        with ZipFile(self.root / "empty.zip", "w"):
            pass
        (self.root / "bad.zip").write_bytes(b"no data")
        report = self.report("empty.zip", "bad.zip", code=1)
        self.assertEqual((report["distinct"], report["gaps"]), (0, 2))

    def test_count_limit_preserves_every_unread_input(self):
        (self.root / "guide.txt").write_text("reading")
        for count in (1000, 1001, 1002):
            report = self.report(*(["guide.txt"] * count), code=int(count > 1000))
            self.assertEqual((len(report["items"]), report["gaps"]), (count, count - 1000))

    def test_damaged_member_preserves_the_rest(self):
        path = self.root / "materials.zip"
        with ZipFile(path, "w") as z:
            z.writestr("good.txt", "handout")
            z.writestr("bad.txt", "content" * 200, compress_type=ZIP_LZMA)
            z.writestr("later.txt", "another handout")
            offset = z.getinfo("bad.txt").header_offset + 30 + len("bad.txt")
        data = bytearray(path.read_bytes())
        data[offset + 9] ^= 255
        path.write_bytes(data)
        report = self.report(path, code=1)
        self.assertEqual((report["distinct"], report["gaps"]), (2, 1))
        self.assertIn("gap", report["items"][1])
