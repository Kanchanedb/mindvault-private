import re
import unittest
from zipfile import ZipFile
from zlib import crc32

from app import main
from app.evolution import RECORD, timeline


class ProductEvolutionTests(unittest.TestCase):
    def test_every_milestone_appears_once_in_the_same_order(self):
        markdown = RECORD.read_text(encoding="utf-8")
        record = main.product_evolution()
        entries = record["entries"]
        titles = re.findall(r"^### \d+ · (.+)$", markdown, re.M)
        self.assertGreaterEqual(len(titles), 24)
        self.assertEqual([row["title"] for row in entries], titles)
        self.assertEqual([row["id"] for row in entries], [f"{n:02d}" for n in range(1, len(entries) + 1)])
        self.assertTrue(record["updated"])
        self.assertIn("Apple Vision", entries[1]["decision"])
        self.assertIn("Safari", entries[3]["title"])
        self.assertIn("Qwen3-VL", entries[15]["decision"])
        self.assertEqual([row["track"] for row in entries[22:24]], ["Apply", "Track"])
        for row in entries:
            self.assertTrue(all(row.values()))
            self.assertNotIn("](", row["evidence"])
        self.assertNotIn("NN", [row["id"] for row in entries])
        self.assertEqual(main.product_evolution(download=True).path, RECORD)

    def test_illustrations_are_available_alongside_the_record(self):
        markdown = RECORD.read_text(encoding="utf-8")
        images = re.findall(r"^!\[.+?\]\(([^)]+\.png)\)", markdown, re.M)
        self.assertIn("product-evolution.png", images)
        self.assertIn("evolution/06-apply.png", images)
        self.assertIn("evolution/07-track.png", images)
        self.assertIn("product-evaluation-actions.png", images)
        for image in images:
            with self.subTest(image=image):
                self.assertTrue((RECORD.parent / image).is_file())

    def test_deck_includes_the_current_overview_and_illustrated_chapters(self):
        # The deck embeds the same PNGs as the guide. Compare ZIP checksums
        # so replacing a chapter without refreshing the slides is visible.
        guide = RECORD.read_text(encoding="utf-8").partition("## Decisions still open")[0]
        artwork = re.findall(r"^!\[.+?\]\(([^)]+\.png)\)", guide, re.M)
        with ZipFile(RECORD.parent / "evolution/MindVault-evolution.pptx") as deck:
            pictures = {item.CRC for item in deck.infolist() if item.filename.startswith("ppt/media/")}
            for image in ["evolution/cover.png", *artwork]:
                with self.subTest(image=image):
                    self.assertIn(crc32((RECORD.parent / image).read_bytes()), pictures)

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
