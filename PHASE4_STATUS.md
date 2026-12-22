# StudyOS Phase 4 Status

## Implemented

- Added a lazy CrewAI `search_notes` tool over the local Chroma index. Results retain source labels, PDF filenames, and page numbers.
- Added the Course Researcher, Friendly Teacher, and Assessment Designer agents, with sequential research, study plan, and quiz tasks (`max_iter=2` on all three agents).
- Kept Ollama as the default provider and made hosted providers opt-in. Added configurable `OLLAMA_MODEL`, `OLLAMA_CONTEXT_WINDOW`, `OLLAMA_TIMEOUT` (`420s`), and `OLLAMA_MAX_TOKENS` (`3072`) for local Ollama; added `max_tokens=4096`, `timeout=120.0`, dynamic model env lookup, and `reasoning_effort="low"` for Groq `gpt-oss` models.
- Added `validate_quiz()` enforcing 10 numbered questions, 4 options per question, and a cited Answer Key entry per question (supporting `[S1]` and unbracketed `S1: ...`, including wrapped continuation lines).
- Added `_run_crew_kickoff()` in `src/agents/study_crew.py` so `generate_study_material()` works from CLI and inside Jupyter's active `asyncio` event loop.
- Updated `notebooks/04_crewai.ipynb` to stay local-default while honoring `STUDYOS_PROVIDERS`, reuse `CITATION`, resolve the repo root (`os.chdir(ROOT)`), space out Groq topics (25s cooldown for 8k TPM free tier), capture per-topic errors, and write `experiments/crewai_runs.csv` incrementally.

## Verification

- `.venv-crewai\Scripts\python.exe -m unittest discover -s tests -v`: 8 tests passed.
- **Groq end-to-end (`Factory Method`, `openai/gpt-oss-20b`):** `EXIT=0` in **37.6s**; saved `outputs/study_plan.md` and `outputs/quiz.md` with 10 validated MCQs citing `[S1]`–`[S4]` matching `Chapitre 3. Partie 1.pdf` pp. 8, 9, 15, 16.
- **Groq 3-topic comparison (`experiments/crewai_runs.csv`, executed via `notebooks/04_crewai.ipynb`):**
  - `Factory Method` (`openai/gpt-oss-20b`, 37.6s): `quiz_cites=10`, labels `['[S1]', '[S2]', '[S3]', '[S4]']`. Note: Q1 and Q2 overlap slightly on delegating instantiation; `study_plan.md` uses italic `*S1*` rather than `[S1]`.
  - `SOLID principles` (`openai/gpt-oss-120b`, 10.7s): `plan_cites=6, quiz_cites=10`, label `['[S1]']` matching `Chapitre 1 Introduction DP.pdf`, p. 13.
  - `Singleton` (`openai/gpt-oss-120b`, 9.8s): `plan_cites=10, quiz_cites=10`, labels `['[S1]', '[S2]', '[S3]']` matching `Chapitre 3. Partie 1.pdf` pp. 21, 22, 24.
- **Observed quirks recorded honestly:**
  - Groq free tier enforces 8,000 TPM on `openai/gpt-oss-20b`; adding `reasoning_effort="low"` and a 25s cooldown removed rate-limit errors.
  - One diagnostic `openai/gpt-oss-120b` run for `Factory Method` confused page 15 with `[S15]` (discarded and replaced with the verified `openai/gpt-oss-20b` run above).
  - Local `qwen3:4b` (forced thinking mode, 34% CPU / 66% GPU on RTX 3050 4 GB) completed all 3 agents in **9m35s** on one run (matching pp. 8, 9, 15, 16) and hit `EmptyLLMResponseError` after 37m27s on another. Pull `qwen3:4b-instruct-2507-q4_K_M` and set `OLLAMA_MODEL=qwen3:4b-instruct-2507-q4_K_M` in `.env` for fast local runs.

## Git & Next Steps

- All three verified quizzes pass `validate_quiz` and were manually checked against the source PDFs.
- Phase 4 deliverables are committed on `main` in `studyos/` and tagged `phase-4-done` (local only; not pushed).
- Ready for **Phase 5 — Conversational Agents with AutoGen**.
- Note: `.env` stays gitignored (`GROQ_API_KEY`, `OPENAI_API_KEY`, `MISTRAL_API_KEY`). Rotate the Groq API key in the Groq console if it was pasted into chat history.
