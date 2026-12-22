"""Build and load the persistent ChromaDB collection."""

from __future__ import annotations

from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document

from src.rag.chunking import build_chunks, load_documents_df
from src.rag.embeddings import MODEL_NAME, get_embeddings

PERSIST_DIR = "data/chroma"


def build_vectorstore(persist_dir: str = PERSIST_DIR) -> Chroma:
    """Create the vector store from the processed PDF records."""
    chunks = build_chunks(load_documents_df())
    if not chunks:
        raise ValueError("No chunks were produced; refusing to alter the vector store.")

    documents = [
        Document(
            page_content=chunk["text"],
            metadata={
                "source_file": chunk["source_file"],
                "page_number": chunk["page_number"],
                "doc_id": chunk["doc_id"],
                "chunk_id": chunk["id"],
            },
        )
        for chunk in chunks
    ]
    Path(persist_dir).mkdir(parents=True, exist_ok=True)
    vectorstore = Chroma(
        collection_name="studyos",
        embedding_function=get_embeddings(),
        persist_directory=persist_dir,
    )
    chunk_ids = [chunk["id"] for chunk in chunks]

    # Upsert by stable chunk ID so reruns update existing records instead of
    # appending duplicates. Remove old IDs only after the current batch indexes.
    existing_ids = set(vectorstore.get()["ids"])
    current_ids = set(chunk_ids)
    vectorstore.add_documents(documents, ids=chunk_ids)
    stale_ids = sorted(existing_ids - current_ids)
    if stale_ids:
        vectorstore.delete(ids=stale_ids)
    (Path(persist_dir) / ".studyos_embedding_model").write_text(
        MODEL_NAME, encoding="utf-8"
    )
    print(f"Indexed {len(documents)} chunks -> {persist_dir}")
    return vectorstore


def load_vectorstore(persist_dir: str = PERSIST_DIR) -> Chroma:
    """Load an existing persistent vector store."""
    marker = Path(persist_dir) / ".studyos_embedding_model"
    if not marker.exists():
        raise FileNotFoundError(
            f"No embedding model marker found in {persist_dir}. "
            "Build the vector store first with `python -m src.rag.vectorstore`."
        )
    stored_model = marker.read_text(encoding="utf-8").strip()
    if stored_model != MODEL_NAME:
        raise RuntimeError(
            f"The vector store uses {stored_model!r}, but the configured model is "
            f"{MODEL_NAME!r}. Rebuild it with `python -m src.rag.vectorstore`."
        )
    return Chroma(
        collection_name="studyos",
        embedding_function=get_embeddings(),
        persist_directory=persist_dir,
    )


if __name__ == "__main__":
    vectorstore = build_vectorstore()
    results = vectorstore.similarity_search(
        "Que signifie le pattern Factory Method ?", k=2
    )
    for result in results:
        print("-", result.metadata["source_file"], "p" + str(result.metadata["page_number"]))
        print(" ", result.page_content[:150], "...\n")
