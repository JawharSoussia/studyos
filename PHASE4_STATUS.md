# StudyOS Phase 4 Status

## Implemented

- Added a lazy CrewAI `search_notes` tool over the local Chroma index. Results retain source labels, PDF filenames, and page numbers.
- Added the Course Researcher, Friendly Teacher, and Assessment Designer agents, with sequential research, study plan, and quiz tasks (`max_iter=2` on all three agents).
- Kept Ollama as the default provider and made hosted providers opt-in. Added configurable `OLLAMA_MODEL`, `OLLAMA_CONTEXT_WINDOW`, `OLLAMA_TIMEOUT` (default `420s`), and `OLLAMA_MAX_TOKENS` (default `3072`) in `src/agents/crew_agents.py` and `.env.example`.
- Added validation that rejects quizzes unless they contain exactly 10 questions, four options per question, and a cited answer for every question. `CITATION` accepts both bracketed `[S1]` and unbracketed `S1: ...` source labels.
- Added `_run_crew_kickoff()` in `src/agents/study_crew.py` so `generate_study_material()` works both from CLI and inside Jupyter's active `asyncio` event loop.
- The generator writes the study plan and quiz to separate files only after validation succeeds.
- Updated `notebooks/04_crewai.ipynb` to reuse `CITATION`, resolve the repo root (`os.chdir(ROOT)`), capture per-topic errors, and write `experiments/crewai_runs.csv` incrementally.

## Verification

- `.venv-crewai\Scripts\python.exe -m unittest discover -s tests -v`: 8 tests passed (including `crew_llm` env/limit validation, unbracketed citation acceptance, and running inside an active `asyncio` loop).
- `py_compile` passed for the Phase 4 source and test modules.
- Live `search_notes` queries returned relevant French course passages for `Factory Method` (`Chapitre 3. Partie 1.pdf`, pp. 8, 9, 15, 16), `SOLID principles` (`Chapitre 1 Introduction DP.pdf`, p. 13), and `Singleton` (`Chapitre 3. Partie 1.pdf`, pp. 21, 24).
- An earlier `outputs/study_plan.md` and `outputs/quiz.md` (from `21/12/2026 20:56`) remain on disk and pass `validate_quiz`, though they predate the latest grounding prompt edits (for example, Q8 claims the pattern enables reusing *objects*).
- A full CLI run for `Factory Method` on `qwen3:4b` completed all three agents in **9m35s** with citations verified directly against `Chapitre 3. Partie 1.pdf` (pp. 8, 9, 15, 16), failing only at the old bracket-only `[S1]` regex (now fixed). Manual review also found Q4 had two correct options from p. 16 and Q3/Q9 overlapped.
- A subsequent CLI run with `OLLAMA_MAX_TOKENS=3072` exited with `EmptyLLMResponseError: The provider returned no content for model 'qwen3:4b'` after **37m27s**. No hosted provider was used.

## Quiz run diagnosis

- The local Ollama `/api/show` template for `qwen3:4b` forces `<think>` generation even when `think=False` or `reasoning_effort="none"` is passed (and `think=False` leaks thinking text into `content`).
- On the laptop RTX 3050 (4 GB VRAM, ~3.1 GB free), `qwen3:4b` at `num_ctx=4096` splits **34% CPU / 66% GPU** and runs at ~10–12 tok/s (`num_ctx=2048` splits 28%/72% at ~16.5 tok/s).
- When `qwen3:4b` spends the entire `max_tokens=3072` budget inside thinking tokens on the long 10-question quiz, Ollama returns empty `content`, which triggers CrewAI's internal `_call_llm_retrying_empty()` retries regardless of `max_iter=2`.
- Pulling the recommended non-thinking model `qwen3:4b-instruct-2507-q4_K_M` (~2.5 GB) ran at ~650 KB/s (>1 hour ETA) and was cancelled.
- Recommended next fix: pull `qwen3:4b-instruct-2507-q4_K_M` when bandwidth allows and set `OLLAMA_MODEL=qwen3:4b-instruct-2507-q4_K_M` in `.env` (or explicitly opt in to a hosted provider after checking quota/cost).

## Remaining

- Pull/switch to a non-thinking local model (or explicitly approve a hosted provider), then run `.\.venv-crewai\Scripts\python.exe -m src.agents.study_crew "Factory Method"` to generate fresh `outputs/study_plan.md` and `outputs/quiz.md` with exit code `0`.
- Manually review the fresh quiz for single-correct-option clarity and citation accuracy.
- Execute `notebooks/04_crewai.ipynb` across all three topics (`Factory Method`, `SOLID principles`, `Singleton`) to generate `experiments/crewai_runs.csv` and complete the review.
- `studyos/` **is** a Git repository on `main` (tracking `origin/main`, latest prior commit `26e46e5` tagged `phase-3-done`). Pending Phase 2, Phase 3 cleanup, and Phase 4 implementation changes are committed locally, while the `phase-4-done` tag is held until the remaining runs pass.
