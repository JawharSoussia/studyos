"""Unit tests for document chunking."""

from __future__ import annotations

import pandas as pd
import pytest

from src.rag.chunking import build_chunks


def _mini_df() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "doc_id": "t_p1",
                "source_file": "t.pdf",
                "page_number": 1,
                "text": "Design patterns help structure code. " * 60,
                "char_count": 2220,
            }
        ]
    )


def test_build_chunks_count() -> None:
    chunks = build_chunks(_mini_df())
    assert len(chunks) >= 2


def test_chunk_ids_unique() -> None:
    chunks = build_chunks(_mini_df())
    ids = [c["id"] for c in chunks]
    assert len(ids) == len(set(ids))


def test_chunk_metadata_preserved() -> None:
    chunks = build_chunks(_mini_df())
    assert chunks[0]["source_file"] == "t.pdf"
    assert chunks[0]["page_number"] == 1
    assert chunks[0]["doc_id"] == "t_p1"


def test_build_chunks_validates_parameters() -> None:
    with pytest.raises(ValueError):
        build_chunks(_mini_df(), chunk_size=0)
    with pytest.raises(ValueError):
        build_chunks(_mini_df(), chunk_size=100, chunk_overlap=100)
