from __future__ import annotations

import pandas as pd
from langchain_text_splitters import RecursiveCharacterTextSplitter

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200


def load_documents_df(
    path: str = "data/processed/documents.parquet",
) -> pd.DataFrame:
    return pd.read_parquet(path)


def build_chunks(
    dataframe: pd.DataFrame,
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP,
) -> list[dict]:
    """Turn each page into chunk dictionaries ready for embedding."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")
    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be non-negative and smaller than chunk_size")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = []
    for _, row in dataframe.iterrows():
        for index, text in enumerate(splitter.split_text(row["text"])):
            if len(text.strip()) < 50:
                continue
            chunks.append(
                {
                    "id": f"{row['doc_id']}_c{index}",
                    "text": text,
                    "source_file": row["source_file"],
                    "page_number": int(row["page_number"]),
                    "doc_id": row["doc_id"],
                }
            )
    return chunks


if __name__ == "__main__":
    dataframe = load_documents_df()
    chunks = build_chunks(dataframe)
    print(f"{len(dataframe)} pages -> {len(chunks)} chunks")
    if not chunks:
        raise ValueError("No chunks were produced; check the processed PDF text.")
    print("Example:", chunks[0]["id"], "|", chunks[0]["text"][:120], "...")
