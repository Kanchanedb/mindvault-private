import re
import unittest

from app import main
from app.evolution import RECORD, timeline


class ProductEvolutionTests(unittest.TestCase):
    def test_every_milestone_appears_once_in_the_same_order(self):
        markdown = RECORD.read_text(encoding="utf-8")
        record = main.product_evolution()
        entries = record["entries"]
        titles = re.findall(r"^### \d+ · (.+)$", markdown, re.M)
        self.assertGreaterEqual(len(titles), 21)
        self.assertEqual([row["title"] for row in entries], titles)
        self.assertEqual([row["id"] for row in entries], [f"{n:02d}" for n in range(1, len(entries) + 1)])
        self.assertTrue(record["updated"])
        self.assertIn("Apple Vision", entries[1]["decision"])
        self.assertIn("Safari", entries[3]["title"])
        self.assertIn("Qwen3-VL", entries[15]["decision"])
        for row in entries:
            self.assertTrue(all(row.values()))
            self.assertNotIn("](", row["evidence"])
        self.assertNotIn("NN", [row["id"] for row in entries])
        self.assertEqual(main.product_evolution(download=True).path, RECORD)

    def test_illustrations_are_available_alongside_the_record(self):
        markdown = RECORD.read_text(encoding="utf-8")
        images = re.findall(r"^!\[.+?\]\(([^)]+\.png)\)", markdown, re.M)
        self.assertIn("product-evolution.png", images)
        self.assertGreaterEqual(sum(image.startswith("evolution/") for image in images), 5)
        for image in images:
            with self.subTest(image=image):
                self.assertTrue((RECORD.parent / image).is_file())

    def test_drafts_and_template_are_not_reported_as_achievements(self):
        data = timeline("""## Milestones
### 01 · Draft
## Decisions still open
- **Try this.** Pilot only.
## Product evaluation
- Historical observation
## Adding the next milestone
- Example
""")
        self.assertEqual(data["entries"], [])
        self.assertEqual(data["pending"], ["Try this. Pilot only."])
