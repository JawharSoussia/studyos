# Course Data and Citations

## PDF ingestion

Put authorized course PDFs directly in `data/raw/`. Run:

```powershell
python -m src.ingestion.load
```

The loader extracts readable text one page at a time, normalizes whitespace,
skips pages with fewer than 30 extracted characters, and writes
`data/processed/documents.parquet`. Scanned PDFs may need OCR because the
current loader relies on text extraction.

The processed records include a document ID, source filename, one-based page
number, text, and character count.

## Chunking and vector indexing

Build the persistent Chroma index with:

```powershell
python -m src.rag.vectorstore
```

Each page is split into chunks using LangChain's recursive character splitter.
The default chunk size is 1,000 characters with 200 characters of overlap.
Chunks retain the original filename and page number as metadata.

Embeddings use the multilingual Hugging Face model
`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`. The model is
downloaded locally on first use. Chroma data lives under `data/chroma/`.

The vector-store builder uses stable chunk IDs so repeated builds update
existing records and remove stale records. It records the embedding model name
in the index; a model mismatch requires rebuilding the store.

## Answer citations

At request time, StudyOS retrieves the configured number of chunks (default
four). It assigns source labels such as `[S1]` and formats each passage with
its source filename and page number. The answer prompt asks the LLM to use only
those passages and not invent page references. A deterministic source list is
appended to the answer.

Example:

```text
The Factory Method delegates object creation to a method [S1].

Sources:
[S1] Chapter.pdf, p.8
```

Source labels are specific to one response; `[S1]` is not a permanent document
identifier.

## Study-material citations

The CrewAI researcher uses the course search tool and passes its findings to
the teacher and quiz maker. Tasks are instructed to preserve source labels,
filenames, and pages. The quiz validator requires citations in each answer-key
entry. Always inspect generated materials against the cited pages before
relying on them.

## Corpus rights and privacy

Course PDFs, extracted text, and the Chroma index may contain private or
copyrighted material. Do not publish them unless you have permission and have
checked privacy implications. The repository intentionally excludes the local
corpus and index from version control.
