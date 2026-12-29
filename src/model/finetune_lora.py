"""LoRA fine-tune a small instruction model on manually reviewed StudyOS pairs."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch
from datasets import load_dataset
from peft import LoraConfig, TaskType
from transformers import AutoModelForCausalLM, AutoTokenizer
from trl import SFTConfig, SFTTrainer

try:
    from src.model.infer import SYSTEM_PROMPT
except ModuleNotFoundError:
    SYSTEM_PROMPT = (
        "Tu es StudyOS, un assistant d'étude. Réponds uniquement à partir des notes "
        "de cours apprises et conserve les citations de source."
    )

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data/processed/study_qa.jsonl"
OUTPUT_DIR = ROOT / "experiments/lora-studyos"
LOSS_PLOT_PATH = ROOT / "experiments/lora_loss_curve.png"
BASE_MODEL = "Qwen/Qwen2.5-0.5B-Instruct"


def format_example(example: dict, tokenizer) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": example["question"]},
        {"role": "assistant", "content": example["answer"]},
    ]
    return tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=False)


def save_loss_plot(log_history: list[dict], out_path: Path = LOSS_PLOT_PATH) -> None:
    """Save train/eval loss curves from Trainer log_history."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    train_steps = [(r["step"], r["loss"]) for r in log_history if "loss" in r and "step" in r]
    eval_steps = [(r["step"], r["eval_loss"]) for r in log_history if "eval_loss" in r and "step" in r]
    if not train_steps and not eval_steps:
        return
    plt.figure(figsize=(8, 4.5))
    if train_steps:
        xs, ys = zip(*train_steps)
        plt.plot(xs, ys, label="train loss", marker="o", markersize=3)
    if eval_steps:
        xs, ys = zip(*eval_steps)
        plt.plot(xs, ys, label="eval loss", marker="s", markersize=5)
    plt.xlabel("Step")
    plt.ylabel("Loss")
    plt.title("StudyOS LoRA Fine-Tuning Loss")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=150)
    plt.close()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA_PATH)
    parser.add_argument("--model", default=BASE_MODEL)
    parser.add_argument("--output", type=Path, default=OUTPUT_DIR)
    parser.add_argument("--epochs", type=float, default=3.0)
    parser.add_argument("--lr", type=float, default=2e-4)
    parser.add_argument("--rank", type=int, default=8)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--grad-accum", type=int, default=8)
    parser.add_argument("--max-length", type=int, default=512)
    parser.add_argument("--report-to", default="none", help="none, tensorboard, or mlflow")
    parser.add_argument(
        "--allow-cpu",
        action="store_true",
        help="allow a very slow CPU run for a tiny model",
    )
    args = parser.parse_args()

    if not args.data.is_file():
        raise FileNotFoundError(f"Dataset not found: {args.data}. Generate and review it first.")
    if not torch.cuda.is_available() and not args.allow_cpu:
        raise RuntimeError(
            "LoRA training expects a CUDA GPU. Use a GPU runtime or pass --allow-cpu for a slow run."
        )

    dataset = load_dataset("json", data_files=str(args.data), split="train")
    required = {"question", "answer"}
    if not required.issubset(dataset.column_names):
        raise ValueError("Dataset rows must contain question and answer fields")
    if len(dataset) < 10:
        raise ValueError(f"Need at least 10 examples to split train/eval; got {len(dataset)}")

    split = dataset.train_test_split(test_size=0.1, seed=42)
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    formatted = split.map(lambda row: {"text": format_example(row, tokenizer)})

    if torch.cuda.is_available():
        major_cc = torch.cuda.get_device_capability(0)[0]
        if major_cc >= 8 and torch.cuda.is_bf16_supported():
            model_dtype = torch.bfloat16
            use_bf16, use_fp16 = True, False
        else:
            # T4 (compute capability 7.5): keep master weights in fp32 with fp16 autocast
            # to avoid both bf16 gemm errors and FP16 GradScaler unscale errors.
            model_dtype = torch.float32
            use_bf16, use_fp16 = False, True
    else:
        model_dtype = torch.float32
        use_bf16, use_fp16 = False, False

    model = AutoModelForCausalLM.from_pretrained(
        args.model,
        dtype=model_dtype,
        device_map="auto" if torch.cuda.is_available() else None,
    )
    model.config.use_cache = False

    lora_config = LoraConfig(
        task_type=TaskType.CAUSAL_LM,
        r=args.rank,
        lora_alpha=args.rank * 2,
        lora_dropout=0.05,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
    )
    training_args = SFTConfig(
        output_dir=str(args.output),
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size,
        gradient_accumulation_steps=args.grad_accum,
        learning_rate=args.lr,
        warmup_steps=0.05,
        logging_steps=5,
        save_strategy="epoch",
        save_total_limit=2,
        eval_strategy="epoch",
        report_to=args.report_to,
        dataset_text_field="text",
        max_length=args.max_length,
        fp16=use_fp16,
        bf16=use_bf16,
        gradient_checkpointing=torch.cuda.is_available(),
    )
    trainer = SFTTrainer(
        model=model,
        args=training_args,
        train_dataset=formatted["train"],
        eval_dataset=formatted["test"],
        peft_config=lora_config,
        processing_class=tokenizer,
    )
    result = trainer.train()
    eval_metrics = trainer.evaluate()

    args.output.mkdir(parents=True, exist_ok=True)
    trainer.save_model(str(args.output))
    tokenizer.save_pretrained(args.output)

    summary = {
        "base_model": args.model,
        "dataset_path": str(args.data),
        "train_examples": len(formatted["train"]),
        "eval_examples": len(formatted["test"]),
        "epochs": args.epochs,
        "learning_rate": args.lr,
        "lora_rank": args.rank,
        "dtype": str(model_dtype),
        "precision": "bf16" if use_bf16 else ("fp16" if use_fp16 else "fp32"),
        "device": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu",
        "train_metrics": result.metrics,
        "eval_metrics": eval_metrics,
    }
    (args.output / "training_metrics.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (args.output / "training_log.json").write_text(
        json.dumps(trainer.state.log_history, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    loss_plot_path = args.output.resolve().parent / "lora_loss_curve.png"
    save_loss_plot(trainer.state.log_history, loss_plot_path)

    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print(f"Saved adapter to {args.output}")
    print(f"Saved loss curve to {loss_plot_path}")


if __name__ == "__main__":
    main()
