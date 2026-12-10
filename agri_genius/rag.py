"""A dependency-light retrieval layer used by the demo and unit tests.

The retriever uses token overlap plus character trigrams. That gives the sample
corpus reasonable matching for English and Devanagari text without downloading a
model. Swap `LocalRetriever` for a multilingual embedding/vector-store retriever
in production.
"""

from __future__ import annotations

from collections import Counter
import math
import re
from typing import Iterable

from .models import KnowledgeDocument, RetrievedDocument


TOKEN_PATTERN = re.compile(r"[a-zA-Z0-9\u0900-\u097F]+")
STOP_WORDS = {
    "a", "an", "and", "are", "for", "from", "how", "i", "in", "is", "it",
    "me", "my", "of", "on", "or", "should", "the", "to", "what", "when", "with",
}


def tokenize(text: str) -> list[str]:
    """Return useful words from Latin and Devanagari text."""

    tokens: list[str] = []
    for match in TOKEN_PATTERN.finditer(text):
        token = match.group(0).lower()
        # A tiny English singularizer makes "pest" and "pests" meet without
        # altering Hindi or pretending this demo has full linguistic stemming.
        if token.isascii() and len(token) > 4 and token.endswith("s") and not token.endswith("ss"):
            token = token[:-1]
        if len(token) > 1 and token not in STOP_WORDS:
            tokens.append(token)
    return tokens


def character_trigrams(text: str) -> set[str]:
    normalized = " ".join(tokenize(text))
    if len(normalized) < 3:
        return {normalized} if normalized else set()
    return {normalized[index : index + 3] for index in range(len(normalized) - 2)}


class LocalRetriever:
    """Small deterministic retriever suitable for an offline hackathon demo."""

    def __init__(self, documents: Iterable[KnowledgeDocument]) -> None:
        self.documents = list(documents)
        if not self.documents:
            raise ValueError("The retriever needs at least one knowledge document.")
        self._doc_tokens = [Counter(tokenize(self._search_text(document))) for document in self.documents]
        self._doc_trigrams = [character_trigrams(self._search_text(document)) for document in self.documents]
        self._document_frequency = Counter(
            token for terms in self._doc_tokens for token in terms.keys()
        )

    @staticmethod
    def _search_text(document: KnowledgeDocument) -> str:
        return " ".join(
            [
                document.title,
                document.crop,
                document.region,
                " ".join(document.tags),
                document.text,
            ]
        )

    def search(self, query: str, limit: int = 4) -> list[RetrievedDocument]:
        """Rank corpus entries by TF-IDF-like lexical and fuzzy overlap."""

        query_terms = Counter(tokenize(query))
        query_trigrams = character_trigrams(query)
        if not query_terms and not query_trigrams:
            return []

        results: list[RetrievedDocument] = []
        document_count = len(self.documents)
        for document, terms, trigrams in zip(self.documents, self._doc_tokens, self._doc_trigrams):
            lexical_score = 0.0
            for token, query_frequency in query_terms.items():
                if token not in terms:
                    continue
                inverse_document_frequency = math.log((document_count + 1) / (self._document_frequency[token] + 1)) + 1
                lexical_score += (1 + math.log(terms[token])) * inverse_document_frequency * query_frequency

            fuzzy_score = 0.0
            if query_trigrams and trigrams:
                fuzzy_score = len(query_trigrams & trigrams) / len(query_trigrams | trigrams)

            headline_terms = set(tokenize(f"{document.title} {document.crop} {' '.join(document.tags)}"))
            headline_boost = 1.4 * len(set(query_terms) & headline_terms)
            score = lexical_score + fuzzy_score + headline_boost
            if score > 0:
                results.append(RetrievedDocument(document=document, score=score))

        return sorted(results, key=lambda result: result.score, reverse=True)[:limit]
