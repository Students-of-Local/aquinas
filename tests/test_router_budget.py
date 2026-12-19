"""Keep each guide one lookup away without loading the whole catalog."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RouterTests(unittest.TestCase):
    def test_direct_routes(self):
        entry = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(entry, (ROOT / "skills/aquinas/SKILL.md").read_text(encoding="utf-8"))
        table = entry.split("## 1. Route")[1].split("## 2.")[0]
        routes = {lane: task.lower() for task, lane in re.findall(
            r"^\| ([^|]+) \| `skills/([\w-]+)/SKILL.md`", table, re.MULTILINE)}
        expected = set("research research-report citations presentations writing grants-scholarships open-sources tutor assignment teach code course-project project notes assess lab print flashcards game memory-hooks study-plan find-media video make-video debrief progress teacher verify model-tiers".split())
        for lane, task in {
            "research": "database searches",
            "research-report": "policy and technical briefs",
            "citations": "bibliography",
            "presentations": "defenses",
            "writing": "rebuttals",
            "grants-scholarships": "eligibility",
            "open-sources": "atlases",
            "tutor": "enrolled",
            "assignment": "graded",
            "flashcards": "anki",
            "make-video": "narrated",
            "video": "playlist",
        }.items():
            self.assertIn(task, routes[lane], lane)
        self.assertIn("check every bibliography with `scripts/cite_check.py`", table)
        self.assertEqual(set(routes), expected)
        for lane in expected:
            self.assertTrue((ROOT / "skills" / lane / "SKILL.md").is_file(), lane)
        self.assertIn("graded", routes["assignment"])
        self.assertIn("fellowship", routes["grants-scholarships"])
        self.assertIn("open the citations guide when citing literature", table)
        self.assertIn("scripts/grant_check.py", table)

    def test_entry_budget(self):
        self.assertLessEqual((ROOT / "SKILL.md").stat().st_size, 13000)
