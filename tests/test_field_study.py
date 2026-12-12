"""Check the published example and faults in disposable copies."""
import importlib.util
from pathlib import Path
import shutil
import tempfile
import unittest

EXAMPLE = Path(__file__).resolve().parents[1] / "examples/field-study"


class FieldStudy(unittest.TestCase):
    def test_packet(self):
        module = importlib.util.spec_from_file_location("packet", EXAMPLE / "verify.py")
        packet = importlib.util.module_from_spec(module)
        module.loader.exec_module(packet)
        self.assertEqual(packet.verify(EXAMPLE)["request"], "960.00")
        for name, old, new in [
            ("report.md", "7 of 12", "9 of 12"),
            ("records.csv", "03,0,1", "03,1,1"),
            ("proposal.md", "Requested total: 960.00", "Requested total: 960.01"),
            ("proposal.md", "## Evaluation", "## Elsewhere"),
            ("proposal.md", "## Plan", "## Plan\n" + "word " * 500),
            ("proposal.md", "six weeks", "seven weeks"),
            ("brief.txt", "30.00 per hour", "30.01 per hour"),
            ("brief.txt", "500 words", "90 words"),
            ("packet.json", '"amount": "720.00"', '"amount": "720.01"'),
        ]:
            with self.subTest(name=name, old=old), tempfile.TemporaryDirectory() as directory:
                folder = Path(directory) / "packet"
                shutil.copytree(EXAMPLE, folder)
                path = folder / name
                text = path.read_text(encoding="utf-8")
                self.assertIn(old, text)
                path.write_text(text.replace(old, new, 1), encoding="utf-8")
                with self.assertRaises(ValueError):
                    packet.verify(folder)
