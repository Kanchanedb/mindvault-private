"""Regression checks for goal ranking using authored labels and recorded scores."""

import unittest
from unittest.mock import patch

from eval import recommendation_quality as quality


class RecommendationQualityTests(unittest.TestCase):
    def test_after_feedback_still_relevant_in_both_linked_and_unlinked_conditions(self):
        self.assertEqual(quality.CASES.keys(), quality.SCORES.keys())
        for name, case in quality.CASES.items():
            scores = quality.SCORES[name]
            self.assertEqual(set(scores), set(case["candidates"]) | {"useful", "off_topic"})
            for linked in (True, False):
                with self.subTest(goal=name, linked=linked):
                    before, after = quality.compare(name, case, scores, linked=linked)
                    labels = case["candidates"]
                    self.assertTrue(set(before + after) <= set(labels))
                    self.assertEqual(len(after), len(set(after)))
                    self.assertLessEqual(len(after), 3)
                    relevant_before = sum(labels[key][0] for key in before)
                    relevant_after = sum(labels[key][0] for key in after)
                    self.assertGreaterEqual(relevant_after, max(2, relevant_before))

    def test_explicit_feedback_demotes_marketing_and_recovers_tool_testing(self):
        name = "AI agents"
        before, after = quality.compare(name, quality.CASES[name], quality.SCORES[name], linked=False)
        self.assertIn("branding", before)
        self.assertNotIn("branding", after)
        self.assertIn("testing", after)

    def test_evaluation_refuses_remote_models_before_embedding(self):
        with patch.object(quality, "OLLAMA_BASE_URL", "https://example.org"), patch.object(quality, "embed") as model:
            with self.assertRaises(ValueError):
                quality.model_scores("AI agents", quality.CASES["AI agents"])
        model.assert_not_called()
