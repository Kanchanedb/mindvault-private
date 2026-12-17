import json
from pathlib import Path
import unittest

if __package__:
    from . import builder_ledger, publish
else:
    import builder_ledger, publish


class ShareLinks(unittest.TestCase):
    def test_reviewed_case_links_to_its_public_revision(self):
        path = Path(__file__).with_name("submissions") / "2026-w51-ask-scoring.json"
        record = publish.validate(json.loads(path.read_text()), path.stem)
        record['publishedAt'] = '2026-12-17'
        post = builder_ledger.compose(record["week"], [record])
        self.assertTrue(post.endswith(record["documentation"][0]["url"]))
        self.assertNotIn("mindvault-private", post)
        self.assertNotIn("submission=", post)

    def test_other_destinations_stay_out_of_the_draft_link(self):
        for url in ("https://github.com/Kanchanedb/mindvault-private/blob/main/docs/case-study.md#26",
                    "https://drive.google.com/document/x",
                    "https://github.com/Kanchanedb/mindvault/blob/main/docs/case-study.md#26?extra=1"):
            with self.subTest(url=url):
                self.assertEqual(builder_ledger.source({"documentation": [{"url": url}]}),
                                 builder_ledger.SITE + "#weekly")
