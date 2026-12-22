# StudyOS Phase 3 Status

## Implemented

- Added the LangGraph stateful workflow in `src/agents/langgraph_workflow.py`.
- Added retrieval, answer generation, critique, regeneration, and conversation-memory nodes. A shared `thread_id` retains prior turns in the `MemorySaver` checkpointer.
- Kept Ollama as the default provider. The critique verdict parser requires an exact verdict, and the graph stops after at most two retries.
- Added an abstention consistency check so an answer cannot claim the notes lack information and then cite them for additional claims.
- Pinned LangGraph in `requirements.txt`.
- Added focused standard-library tests in `tests/test_langgraph_workflow.py`.
- Added `notebooks/03_langgraph.ipynb`, the five-question run log, and the Mermaid graph under `experiments/`.

## Verification

- `python -m unittest discover -s tests -v`: 4 tests passed, including retry-limit, same-thread memory, and abstention/regeneration behavior.
- `python -m py_compile src/agents/langgraph_workflow.py tests/test_langgraph_workflow.py`: passed.
- Local Ollama smoke test answered the Singleton question with a source citation. A same-thread follow-up completed with prior history available.
- The five-question local batch is saved in `experiments/langgraph_runs.csv`. The in-scope questions received cited answers; the out-of-scope questions received short abstentions. No live evaluation question needed a retry in this run.
- Mermaid output is saved in `experiments/langgraph_workflow.mmd`.

## Remaining

- Manually review the evaluation answers and cited pages; a model's `grounded` verdict is not proof of correctness.
- Observe at least one regeneration on a real model-generated question. Retry behavior and its cap are covered by tests, but all five live evaluation questions passed their first critique.
- `tests/test_langgraph_workflow.py` and `PHASE3_STATUS.md` are still untracked on `main` (the repo has `26e46e5` tagged `phase-3-done`, though Phase 2's `src/rag/*.py` files and Phase 3 tests were not included in that commit).
