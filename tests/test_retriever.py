"""Integration test for the local ChromaDB vector store retriever."""

from __future__ import annotations

from pathlib import Path

import pytest

CHROMA_DB = Path(__file__).resolve().parents[1] / "data/chroma/chroma.sqlite3"

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(not CHROMA_DB.is_file(), reason="needs built local ChromaDB store"),
]


def test_retriever_returns_docs() -> None:
    from src.rag.vectorstore import load_vectorstore

    vectorstore = load_vectorstore()
    docs = vectorstore.similarity_search("pattern Factory Method", k=4)
    assert len(docs) == 4
    assert all(doc.page_content for doc in docs)
