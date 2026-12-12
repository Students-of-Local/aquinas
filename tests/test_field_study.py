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
            ("report.md", "Icon first | Label second", "Label second | Icon first"),
            ("report.md", "difference of three saves", "difference of five saves"),
            ("report.md", "Four visitors succeeded", "Six visitors succeeded"),
            ("report.md", "Keep the current control", "Replace the current control"),
            ("report.json", '"quote": "05,1,0"', '"quote": "05,0,1"'),
            ("grant.json", "One saved only with the icon.", "Two saved only with the icon."),
            ("brief.txt", "succeeded with the icon and missed the labeled button",
             "missed the icon and succeeded with the labeled button"),
            ("brief.txt", "icon first, then a button", "button first, then an icon"),
            ("brief.txt", "20 seconds without a hint", "30 seconds with a hint"),
            ("records.csv", "03,0,1", "03,1,1"),
            ("proposal.md", "Four visitors saved only", "Five visitors saved only"),
            ("proposal.md", "One saved only", "Two saved only"),
            ("proposal.md", "In week six", "In week seven"),
            ("proposal.md", "24 icon slots and 24 label slots", "30 icon slots and 30 label slots"),
            ("proposal.md", "until 48 start", "until 60 start"),
            ("proposal.md", "four hours at five", "eight hours at ten"),
            ("proposal.md", "two hours each", "three hours each"),
            ("proposal.md", "any rate is undefined or ", ""),
            ("proposal.md", "counts as disagreement", "counts as agreement"),
            ("proposal.md", "240.00 |", "240.00 |\n|Overhead|1|75.00|75.00|"),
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
                with self.assertRaises(ValueError) as error:
                    packet.verify(folder)
                self.assertEqual("reviewed example changed" in str(error.exception),
                                 old == "Keep the current control")
