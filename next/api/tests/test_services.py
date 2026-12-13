import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from app import services


class SearchTests(unittest.TestCase):
    def test_library_question_framing_is_removed_from_search_terms(self):
        self.assertEqual(services.normalize_search_query("What recipes did I save?"), "recipes")
        self.assertEqual(services.normalize_search_query("Show me the moringa dal recipe"), "moringa dal recipe")

    def test_hybrid_search_uses_normalized_subject_for_keyword_and_semantic_retrieval(self):
        with patch.object(services, "keyword_search", return_value=[]) as keyword, \
             patch.object(services, "vector_search", return_value=[]) as vector:
            services.hybrid_search("What recipes did I save?", limit=5)
        keyword.assert_called_once_with("recipes", 10)
        vector.assert_called_once_with("recipes", 10)

    def test_keyword_and_semantic_search_are_fused_with_semantics_slightly_favored(self):
        keyword = [
            {"id": "broad", "exact_match": False, "score": 0.2, "original_name": "broad.png"},
            {"id": "exact", "exact_match": True, "exact_score": 0.1, "score": 0.1, "original_name": "exact.png"},
        ]
        vector = [{"id": "semantic", "score": 0.92, "original_name": "semantic.png"}]
        result = services.merge_search_results(keyword, vector, limit=5)
        self.assertEqual([item["id"] for item in result], ["semantic", "broad", "exact"])
        self.assertEqual(result[0]["match_type"], "semantic")

    def test_semantic_rank_boosts_a_keyword_match_found_by_both_methods(self):
        keyword = [
            {"id": "lexical-only", "exact_match": True, "exact_score": 0.2},
            {"id": "both", "exact_match": True, "exact_score": 0.1},
        ]
        vector = [{"id": "both", "score": 0.9}]
        result = services.merge_search_results(keyword, vector, limit=5)
        self.assertEqual(result[0]["id"], "both")
        self.assertEqual(result[0]["match_type"], "exact")

    def test_relevant_semantic_candidates_remain_when_keyword_hits_exist(self):
        keyword = [{"id": "lexical", "exact_match": True, "exact_score": 0.2}]
        vector = [{"id": "semantic", "score": 0.53}]
        result = services.merge_search_results(keyword, vector, limit=5)
        self.assertEqual({item["id"] for item in result}, {"lexical", "semantic"})

    def test_exact_matches_keep_their_relevance_order_instead_of_recency_order(self):
        keyword = [
            {"id": "stronger-subject-hit", "exact_match": True, "exact_score": 0.09, "imported_at": "2026-12-01"},
            {"id": "newer-incidental-hit", "exact_match": True, "exact_score": 0.08, "imported_at": "2026-12-12"},
        ]
        result = services.merge_search_results(keyword, [], limit=5)
        self.assertEqual([item["id"] for item in result], ["stronger-subject-hit", "newer-incidental-hit"])

    def test_vector_results_below_threshold_are_dropped(self):
        result = services.merge_search_results([], [{"id": "weak", "score": 0.3}], limit=5)
        self.assertEqual(result, [])

    def test_vector_duplicate_of_keyword_hit_keeps_keyword_label(self):
        keyword = [{"id": "same", "exact_match": False, "score": 0.12}]
        vector = [{"id": "same", "score": 0.9}]
        result = services.merge_search_results(keyword, vector, limit=5)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["match_type"], "keyword")

    def test_search_document_includes_user_searchable_metadata(self):
        connection = MagicMock()
        connection.__enter__.return_value = connection
        connection.execute.return_value.fetchall.return_value = []
        with patch.object(services, "connect", return_value=connection):
            services.keyword_search("research", limit=4)
        statement = connection.execute.call_args.args[0]
        for field in ("extracted_text", "why_saved", "original_name", "title", "category", "tags_text"):
            self.assertIn(field, statement)

    def test_no_connection_pair_below_threshold_does_not_call_chat(self):
        connection = MagicMock()
        connection.__enter__.return_value = connection
        connection.execute.return_value.fetchone.return_value = None
        with patch.object(services, "connect", return_value=connection), patch.object(services.requests, "post") as chat:
            suggestion = services.proactive_connection()
        self.assertEqual(suggestion["sources"], [])
        chat.assert_not_called()

    def test_answer_fallback_when_library_has_no_evidence(self):
        self.assertIn("couldn't find supporting text", services.answer_from_library("question", []))

    def test_ocr_unavailable_is_distinguished_from_empty_text(self):
        with patch.object(services.shutil, "which", return_value=None):
            text, status = services.extract_text_with_status(Path("unused.png"))
        self.assertEqual((text, status), ("", "OCR unavailable"))

    def test_ocr_timeout_is_reported_for_retry(self):
        with patch.object(services.shutil, "which", return_value="tesseract"), \
             patch.object(services.subprocess, "run", side_effect=services.subprocess.TimeoutExpired("tesseract", 60)):
            text, status = services.extract_text_with_status(Path("unused.png"))
        self.assertEqual((text, status), ("", "OCR timed out"))

    def test_embedding_failure_is_recorded_as_unavailable(self):
        connection = MagicMock()
        connection.__enter__.return_value = connection
        with patch.object(services, "embed", return_value=None), patch.object(services, "connect", return_value=connection):
            status = services.save_embedding("asset-id", "a screenshot text")
        self.assertEqual(status, "unavailable")
        self.assertEqual(connection.execute.call_args.args[1][1], "unavailable")

    def test_answer_prompt_contains_numbered_source_for_citations(self):
        response = MagicMock()
        response.json.return_value = {"message": {"content": "The saved recipe uses moringa [1]."}}
        response.raise_for_status.return_value = None
        source = {"original_name": "recipe.png", "extracted_text": "Recipe with moringa leaves"}
        with patch.object(services.requests, "post", return_value=response) as chat:
            answer = services.answer_from_library("What ingredient?", [source])
        self.assertEqual(answer, "The saved recipe uses moringa [1].")
        self.assertIn("[1] Screenshot OCR from recipe.png", chat.call_args.kwargs["json"]["messages"][0]["content"])

    def test_uncited_model_answer_becomes_numbered_retrieval_fallback(self):
        response = MagicMock()
        response.json.return_value = {"message": {"content": "The screenshot contains a recipe."}}
        response.raise_for_status.return_value = None
        source = {"original_name": "recipe.png", "extracted_text": "Moringa dal uses moringa leaves."}
        with patch.object(services.requests, "post", return_value=response):
            answer = services.answer_from_library("What recipe?", [source])
        self.assertIn("couldn't verify a complete answer", answer)
        self.assertIn("[1]", answer)
        self.assertIn("Moringa dal", answer)

    def test_uncited_fallback_shows_only_the_best_match(self):
        sources = [
            {"original_name": "moringa-recipes.png", "extracted_text": "Moringa dal, coconut stir-fry, and moringa soup."},
            {"original_name": "unrelated.png", "extracted_text": "Unrelated saved notes and email templates."},
        ]
        answer = services.cited_retrieval_fallback(sources, "What recipes did I save?")
        self.assertIn("Moringa dal", answer)
        self.assertIn("[1]", answer)
        self.assertNotIn("unrelated.png", answer)
        self.assertNotIn("[2]", answer)

    def test_recipe_excerpt_matches_singular_ocr_word_and_keeps_recipe_list_context(self):
        text = "Moringa dal recipe with fresh leaves. Coconut stir-fry is next. " + ("filler " * 120) + "Dinner Recipes"
        excerpt = services.excerpt_for(text, "recipes", limit=60)
        self.assertTrue(excerpt.startswith("Moringa dal recipe"))


if __name__ == "__main__":
    unittest.main()
