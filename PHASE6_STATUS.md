# StudyOS Phase 6 Status

## Implemented

- `src/model/build_dataset.py`: local-first French Q&A generator supporting multi-pair per page (`--per-page`), incremental JSONL append (`--append`), even coverage across PDFs, deduplication, and exact `(source_file, p. page_number)` citation enforcement.
- `src/model/scratch_classifier.py` and `notebooks/06_pytorch_scratch.ipynb`: pure PyTorch `nn.EmbeddingBag` classifier with an explicit manual training loop (`zero_grad` → `backward` → `step`).
- `src/model/finetune_lora.py`: Qwen2.5-0.5B-Instruct LoRA training with PEFT + TRL SFT (`r=8`, `lora_alpha=16`, `q_proj`/`k_proj`/`v_proj`/`o_proj`). Fixed commented-out constants/CLI arguments, replaced removed `warmup_ratio` with `warmup_steps=0.05`, added Tesla T4 (`compute capability < 8`) `fp32` master weights + `fp16` autocast guard, standalone cloud `SYSTEM_PROMPT` fallback, JSON metrics/log saving, and Matplotlib loss curve export.
- `src/model/infer.py`: shared UTF-8 French `SYSTEM_PROMPT`, LoRA adapter loader (`load_model`), base-model loader (`load_base_model`), and `transformers 5.x` `apply_chat_template` / T4 dtype handling.
- `notebooks/06_kaggle_finetune.ipynb` (primary, free T4 x2) and `notebooks/06_colab_finetune.ipynb` + `PHASE6_COLAB_GUIDE.md`.
- `notebooks/06b_finetune_eval.ipynb`: compares base model, fine-tuned LoRA, and Phase 2 RAG answers (`experiments/finetune_vs_rag.csv`).

## Verification completed

- **Scratch classifier (CPU, all 7 PDFs / 173 pages):** 12 epochs, train loss `1.9522` → `1.5519`, validation accuracy **48.6%** vs. **14.3%** random baseline (1/7). Artifact stored locally: `experiments/text_classifier.pt`.
- **Dataset (`data/processed/study_qa.jsonl`, gitignored under `data/processed/`):** generated 100% locally with Ollama `qwen3:4b-instruct-2507-q4_K_M` to **220 pairs** across **142 unique pages** covering all 7 PDFs. Audit: `0` duplicates, `0` missing pages, `0` missing citations, `0` duplicate citations, `0` short Q/A. Spot-checked 12 pairs against source PDFs (all grounded) and fixed 8 minor French typos.
- **LoRA fine-tuning (Kaggle Tesla T4, 198 train / 22 eval, 3 epochs, `lr=2e-4`, `r=8`):**
  - Runtime: **96.8s** (`6.13 samples/s`)
  - Train loss: **`3.69` → `1.02`** (mean `1.623`)
  - Eval loss: **`1.472`** (ep 1) → **`1.145`** (ep 2) → **`1.101`** (ep 3) — smooth convergence, no overfitting
  - Eval mean token accuracy: **`70.7%`** → **`75.6%`** → **`76.0%`**
  - Artifacts extracted locally to `experiments/lora-studyos/` (weights gitignored; `adapter_config.json`, `training_metrics.json`, `training_log.json`, and `experiments/lora_loss_curve.png` tracked).
- **Before / after / RAG evaluation (20 questions, `experiments/finetune_vs_rag.csv`):**
  - Inference verified on Kaggle T4 via `infer.py` (`AutoPeftModelForCausalLM`) for all 20 base and 20 fine-tuned answers (`experiments/finetune_vs_base.csv`).
  - Avg answer length: Base **`964` chars** → Fine-tuned **`159` chars** (~6× more concise).
  - Citation format emitted: Base **`0/20`** → Fine-tuned **`20/20`** (exact real PDF filename match: **`2/20`** — filenames/pages were frequently hallucinated).
  - Manual strict factual correctness (0/1): Base **`2/20` (10.0%)**, Fine-tuned **`2/20` (10.0%)**.
  - Phase 2 RAG (`keyword_hit` reference in `experiments/rag_eval.csv`): **`8/20` (40.0%)**.

## Honest conclusions

- With **198 training pairs** on a **0.5B** model, LoRA successfully teaches **response style** (concise French, 6× shorter, consistent citation format, zero overfitting in loss curves) but does **not** reliably store exact course facts or filenames/pages.
- RAG remains clearly superior for factual grounding and verifiable citations; combining retrieval (Phase 2–5) with larger/broader datasets or a stronger base model is the right path when accuracy matters.

## Optional follow-ups (not required for Phase 6)

- Upload `experiments/lora-studyos/` to Hugging Face Hub if desired for portfolio visibility.
- Local CLI inference (`python -m src.model.infer "..."`) requires downloading the `Qwen/Qwen2.5-0.5B-Instruct` base weights (~1 GB) once; inference was already executed end-to-end on Kaggle T4.
