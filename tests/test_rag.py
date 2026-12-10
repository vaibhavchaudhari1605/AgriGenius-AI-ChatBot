"""Regression checks for the offline RAG path."""

from __future__ import annotations

import unittest

from agri_genius.advisor import AgricultureAdvisor
from agri_genius.knowledge import load_knowledge_base
from agri_genius.models import FarmContext
from agri_genius.rag import LocalRetriever, tokenize
from agri_genius.watsonx import GraniteGenerator


class LocalRetrieverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.retriever = LocalRetriever(load_knowledge_base())

    def test_tomato_pest_query_retrieves_tomato_guidance(self) -> None:
        results = self.retriever.search("What should I do about tomato fruit borer pests?", limit=2)

        self.assertTrue(results)
        self.assertEqual(results[0].document.id, "tomato-ipm-india")

    def test_plural_pest_query_retrieves_ipm_guidance(self) -> None:
        results = self.retriever.search("How should I manage tomato pests?", limit=2)

        self.assertTrue(results)
        self.assertEqual(results[0].document.id, "tomato-ipm-india")

    def test_hindi_query_retrieves_hindi_tomato_guidance(self) -> None:
        results = self.retriever.search("टमाटर में कीट और बारिश के बाद क्या करूँ", limit=3)

        self.assertTrue(results)
        self.assertIn("टमाटर", results[0].document.title)

    def test_tokenizer_keeps_devanagari_words(self) -> None:
        self.assertIn("टमाटर", tokenize("टमाटर की फसल"))


class AdvisorTests(unittest.TestCase):
    def test_offline_answer_shows_evidence_and_market_warning(self) -> None:
        advisor = AgricultureAdvisor()
        response = advisor.answer(
            "What is the tomato mandi price today?",
            FarmContext(crop="Tomato", location="Nashik"),
        )

        self.assertGreater(len(response.sources), 0)
        self.assertIn("bundled market material", response.answer)
        self.assertIn("[S1]", response.answer)

    def test_blank_question_is_handled_without_generation(self) -> None:
        response = AgricultureAdvisor().answer("  ", FarmContext())

        self.assertEqual(response.sources, [])
        self.assertIn("Please enter", response.answer)

    def test_unrelated_question_does_not_use_default_farm_context(self) -> None:
        response = AgricultureAdvisor().answer(
            "What is the capital of India?", FarmContext(crop="Tomato", location="Pune")
        )

        self.assertEqual(response.sources, [])
        self.assertIn("farming questions only", response.answer)


class WatsonxResponseTests(unittest.TestCase):
    def test_chat_response_content_is_extracted_from_choices_shape(self) -> None:
        response = {"choices": [{"message": {"content": " Grounded answer "}}]}

        self.assertEqual(GraniteGenerator._extract_chat_text(response), "Grounded answer")

    def test_chat_response_content_is_extracted_from_direct_message_shape(self) -> None:
        response = {"message": {"content": "Direct answer"}}

        self.assertEqual(GraniteGenerator._extract_chat_text(response), "Direct answer")


if __name__ == "__main__":
    unittest.main()
