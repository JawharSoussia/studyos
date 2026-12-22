# StudyOS Phase 2 Status

## Changes made

- PDF extraction now keeps line breaks for chunking and warns when pages have too little extractable text. This helps reveal scanned pages that may need OCR.
- Chunk creation validates its size and overlap settings and handles an empty corpus clearly.
- Replaced the English-only embedding model with a multilingual model suited to the French course notes.
- Vector indexing now uses stable chunk IDs, updates existing chunks, removes stale chunks, and records which embedding model was used. Loading an index built with a different model now gives a rebuild instruction.
- Added a RAG answer chain that uses retrieved notes, asks the model to cite source labels, and includes a source list with file names and page numbers.
- Added Ollama as the default local LLM provider (`qwen3:4b`) and Groq as an optional hosted provider. OpenAI and Mistral remain available only when explicitly selected.
- Added 20 questions based on the course PDFs and an evaluation script that records answers, keyword matches, and retrieved sources.
- Updated the EDA notebook to inspect the course PDF corpus instead of the unrelated SQuAD sample.
- Removed API key fragments and saved output from the hello notebook.
- Added a RAG experiments notebook and reduced `requirements.txt` to direct dependencies.

## What to do next

1. From the `studyos` directory, rebuild the vector index with the new embedding model:

   ```powershell
   python -m src.rag.vectorstore
   ```

   The model may download the first time. The command updates `data/chroma` and writes the model marker needed by the RAG chain.

2. Ask a question covered by the course notes:

   ```powershell
   python -c "from src.rag.chain import ask; print(ask('Que signifie le pattern Factory Method ?'))"
   ```

3. Review the answer, inline source labels, and source pages. The default uses Ollama at `http://localhost:11434/v1`; install Ollama and download the configured model first. To use Groq, put `GROQ_API_KEY` in `.env` and check your account's current quota:

   ```powershell
   python experiments/evaluate.py --provider groq
   ```

   The local default is `python experiments/evaluate.py` and makes no hosted LLM API requests. Groq uses one remote request per question and is subject to account/model limits. OpenAI and Mistral are also supported explicitly and may incur charges. Results are written to `experiments/rag_eval.csv`; review failed answers and sources manually.

4. Compare retrieval settings and providers in `notebooks/02_rag.ipynb`. Move to the next phase after reviewing the RAG answers and evaluation results.

## Remaining limitations

- OCR is not implemented. Pages with little extractable text are reported and skipped; scanned pages need OCR before they can be indexed.
- Tests were not run, the vector index was not rebuilt, and the LLM evaluation was not run.
- The Groq free quota is account-specific and can change; do not treat it as guaranteed free capacity.
