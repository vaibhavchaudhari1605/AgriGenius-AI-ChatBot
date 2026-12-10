"""Local, versionable RAG corpus loader.

For a production deployment, replace this small JSON corpus with chunked documents
from approved agricultural departments and index their embeddings in a vector store.
"""

from __future__ import annotations

import json
from pathlib import Path

from .models import KnowledgeDocument, document_from_dict


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CORPUS = PROJECT_ROOT / "data" / "knowledge_base.json"


def load_knowledge_base(path: Path | None = None) -> list[KnowledgeDocument]:
    """Load the approved demo corpus and fail clearly if it is absent or malformed."""

    corpus_path = path or DEFAULT_CORPUS
    with corpus_path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    if not isinstance(data, list):
        raise ValueError("Knowledge corpus must be a JSON array of documents.")
    return [document_from_dict(item) for item in data]
