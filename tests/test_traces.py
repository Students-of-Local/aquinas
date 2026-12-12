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
