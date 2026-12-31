#!/usr/bin/env bash
set -e
if [ ! -f "/app/data/chroma/.studyos_embedding_model" ]; then
  if [ -f "/app/data/processed/documents.parquet" ]; then
    echo "No vector store found — building from processed course documents..."
    python -m src.rag.vectorstore
  else
    echo "No vector store or processed course documents found; /ask requires course data." >&2
  fi
fi
exec uvicorn src.api.main:app --host 0.0.0.0 --port 8000