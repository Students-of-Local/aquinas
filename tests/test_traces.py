"""Verify the lab as packaged, including its tutor key and each resume step."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Traces(unittest.TestCase):
    def test_lab(self):
        with tempfile.TemporaryDirectory() as folder:
            run = subprocess.run([sys.executable, "-I", ROOT / "examples/practice/traces/verify.py",
                                  ROOT / "scripts/practice.py"], cwd=folder, capture_output=True,
                                 text=True, timeout=60, check=True)
            result = json.loads(run.stdout)
            self.assertEqual(result["keys_recomputed"], 8)
            self.assertEqual(result["delayed_examples_checked"], 2)
            self.assertEqual(result["transfer_without_help"], 3)
            self.assertTrue(result["restart_kept_repair"])
            self.assertEqual(list(Path(folder).iterdir()), [])

    def test_changed_materials(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            lab = Path(tmp) / "lab"
            shutil.copytree(ROOT / "examples/practice/traces", lab)
            for name, old, new in [("traces.json", "total = 3", "total = 4"),
                                   ("TUTOR.md", "14, 20, 21", "14, 20, 22"),
                                   ("TUTOR.md", "Event 2", "Event 3")]:
                with self.subTest(change=old):
                    path = lab / name
                    original = path.read_text(encoding="utf-8")
                    self.assertIn(old, original)
                    path.write_text(original.replace(old, new), encoding="utf-8")
                    run = subprocess.run([sys.executable, "-I", lab / "verify.py",
                                          ROOT / "scripts/practice.py"], capture_output=True,
                                         text=True, timeout=60)
                    self.assertNotEqual(run.returncode, 0)
                    self.assertIn("exercise changed", run.stderr)
                    path.write_text(original, encoding="utf-8")
