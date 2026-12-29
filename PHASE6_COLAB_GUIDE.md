# Phase 6: Run LoRA Training on a Free GPU (Kaggle or Colab)

This guide runs the StudyOS LoRA fine-tuning, loss-curve plotting, and base-vs-fine-tuned evaluation on a free cloud GPU (~3 minutes total).

> **Which platform to pick?**
> - **Kaggle Notebooks (recommended if Colab T4 is unavailable):** free **GPU T4 x2** or **P100** (30 hrs/week, one-time phone verification).
> - **Google Colab:** free **T4 GPU** when available.

## Option A — Kaggle Notebooks (free T4 x2 / P100)

1. Open [Kaggle Notebooks](https://www.kaggle.com/code) → **New Notebook** → **File → Import Notebook** → upload `studyos/notebooks/06_kaggle_finetune.ipynb`.
2. In the right sidebar → **Settings**:
   - **Accelerator:** `GPU T4 x2` (or `GPU P100`)
   - **Internet:** `On`
3. In the right sidebar → **Add Input → Upload → New Dataset** (keep it **Private**), and upload these 4 files from `studyos/`:
   - `data/processed/study_qa.jsonl`
   - `experiments/test_questions.csv`
   - `src/model/finetune_lora.py`
   - `src/model/infer.py`
4. Click **Run All**.
5. When finished, open the right sidebar → **Output** → download `studyos_phase6_artifacts.zip`.
6. Extract the zip directly into `studyos/experiments/` so you get:
   - `studyos/experiments/lora-studyos/`
   - `studyos/experiments/lora_loss_curve.png`
   - `studyos/experiments/finetune_vs_base.csv`

## Option B — Google Colab (when T4 is available)

1. Open [Google Colab](https://colab.research.google.com/) and upload `studyos/notebooks/06_colab_finetune.ipynb`.
2. Select **Runtime > Change runtime type > T4 GPU > Save**.
3. Run the cells top to bottom. When prompted to upload files, choose:
   - `studyos/data/processed/study_qa.jsonl`
   - `studyos/experiments/test_questions.csv`
   - `studyos/src/model/finetune_lora.py`
   - `studyos/src/model/infer.py`
4. At the end, Colab downloads `studyos_phase6_artifacts.zip` containing:
   - `lora-studyos/` (adapter weights, tokenizer, `training_metrics.json`, `training_log.json`)
   - `lora_loss_curve.png`
   - `finetune_vs_base.csv`
5. Extract the zip directly into `studyos/experiments/` so you get:
   - `studyos/experiments/lora-studyos/`
   - `studyos/experiments/lora_loss_curve.png`
   - `studyos/experiments/finetune_vs_base.csv`

## Verify locally (optional after adapter download)

```powershell
.\.venv\Scripts\python.exe -m src.model.infer "Quel est le principe de responsabilité unique ?"
```

Or review `experiments/finetune_vs_base.csv` alongside `experiments/rag_eval.csv` and grade both manually.

## Note on standalone `finetune_lora.py`

`finetune_lora.py` saves the loss curve alongside the output adapter directory (`args.output.resolve().parent / "lora_loss_curve.png"`):
- Locally: `experiments/lora-studyos` → `experiments/lora_loss_curve.png`
- In Colab: `/content/lora-studyos` → `/content/lora_loss_curve.png`
