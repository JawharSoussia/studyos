# Troubleshooting

## Streamlit says the API is unreachable

Confirm the FastAPI process is running and healthy:

```powershell
Invoke-RestMethod http://localhost:8000/health
```

By default, Streamlit connects to `http://localhost:8000`. If the API runs at a
different address, set `STUDYOS_API_URL` before starting Streamlit.

## Ollama is unreachable

- Start the Ollama application or service.
- Check that the configured base URL is reachable.
- Pull the model named by `OLLAMA_MODEL`, for example
  `ollama pull qwen3:4b`.
- For Docker, the Compose configuration uses `host.docker.internal` to reach
  Ollama on the host. Ensure Ollama accepts connections from the container.

The API terminal shows provider connection errors. The default local URL is
`http://localhost:11434/v1`.

## No course index or processed documents

Put PDF files in `data/raw/`, then run:

```powershell
python -m src.ingestion.load
python -m src.rag.vectorstore
```

Confirm `data/processed/documents.parquet` and
`data/chroma/.studyos_embedding_model` exist. The Chroma index is local and is
not stored in Git.

## Retrieval returns no useful answer

- Ask a focused question using terms from the notes.
- Confirm the topic is represented in the indexed PDFs.
- Check whether the relevant PDF pages contain extractable text; scanned pages
  may need OCR.
- Rebuild the vector store after changing source PDFs.
- Verify cited filenames and pages in the original course material.

The LLM is instructed to answer from retrieved context, but always review
citations and factual claims.

## Study plan or quiz generation is slow

CrewAI uses multiple sequential model calls. The first call can also load model
weights. Allow several minutes for local Ollama, and check the API terminal for
progress or errors. Streamlit allows up to ten minutes for this endpoint.

If a request times out, use a faster model if available, or choose a hosted
provider after checking its costs and quotas.

## Quiz validation fails

The generated quiz must have ten numbered questions, exactly four options
(A-D) per question, ten answer-key entries, and a citation in each answer
entry. If validation fails, inspect the API output and try generating again
with a narrower topic.

## Vector-store embedding model mismatch

StudyOS stores the embedding model name alongside the Chroma index. If the
configured model differs from the one used for that index, rebuild it using
`python -m src.rag.vectorstore` after confirming the processed dataset exists.

## Docker API starts without course data

Prepare `data/processed/documents.parquet` before starting the Compose stack.
The container builds the index at startup when this file exists. Without
processed data or an existing Chroma index, `/ask` cannot retrieve course
passages.
