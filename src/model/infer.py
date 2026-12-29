"""Generate an answer with a locally saved StudyOS LoRA adapter or base model."""
from __future__ import annotations

import argparse
from pathlib import Path

import torch
from peft import AutoPeftModelForCausalLM
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_ADAPTER_DIR = ROOT / "experiments/lora-studyos"
DEFAULT_BASE_MODEL = "Qwen/Qwen2.5-0.5B-Instruct"
SYSTEM_PROMPT = (
    "Tu es StudyOS, un assistant d'étude. Réponds uniquement à partir des notes "
    "de cours apprises et conserve les citations de source."
)


def _select_dtype() -> torch.dtype:
    if torch.cuda.is_available():
        major_cc = torch.cuda.get_device_capability(0)[0]
        return (
            torch.bfloat16
            if major_cc >= 8 and torch.cuda.is_bf16_supported()
            else torch.float16
        )
    return torch.float32


def load_model(adapter_dir: str | Path = DEFAULT_ADAPTER_DIR):
    """Load the fine-tuned LoRA adapter and tokenizer."""
    path = Path(adapter_dir)
    if not path.is_dir() or not (path / "adapter_config.json").is_file():
        raise FileNotFoundError(
            f"LoRA adapter not found at {path}; run python -m src.model.finetune_lora first"
        )
    tokenizer = AutoTokenizer.from_pretrained(path)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoPeftModelForCausalLM.from_pretrained(
        path,
        dtype=_select_dtype(),
        device_map="auto" if torch.cuda.is_available() else None,
    )
    model.eval()
    return model, tokenizer


def load_base_model(model_name: str = DEFAULT_BASE_MODEL):
    """Load the untuned base model for before/after comparison."""
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        dtype=_select_dtype(),
        device_map="auto" if torch.cuda.is_available() else None,
    )
    model.eval()
    return model, tokenizer


def ask_finetuned(model, tokenizer, question: str, max_new_tokens: int = 256) -> str:
    """Generate a deterministic answer using the shared StudyOS chat format."""
    if not question.strip():
        raise ValueError("Question must not be empty")
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]
    encoded = tokenizer.apply_chat_template(
        messages,
        tokenize=True,
        add_generation_prompt=True,
        return_tensors="pt",
    )
    if hasattr(encoded, "input_ids"):
        input_ids = encoded["input_ids"].to(model.device)
        attention_mask = encoded.get("attention_mask")
        if attention_mask is not None:
            attention_mask = attention_mask.to(model.device)
    else:
        input_ids = encoded.to(model.device)
        attention_mask = None
    gen_kwargs = {
        "input_ids": input_ids,
        "max_new_tokens": max_new_tokens,
        "do_sample": False,
        "pad_token_id": tokenizer.eos_token_id,
    }
    if attention_mask is not None:
        gen_kwargs["attention_mask"] = attention_mask
    with torch.inference_mode():
        output = model.generate(**gen_kwargs)
    return tokenizer.decode(output[0, input_ids.shape[1] :], skip_special_tokens=True).strip()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", nargs="+", help="question for the fine-tuned model")
    parser.add_argument("--adapter", type=Path, default=DEFAULT_ADAPTER_DIR)
    parser.add_argument("--base", action="store_true", help="query the untuned base model")
    parser.add_argument("--model", default=DEFAULT_BASE_MODEL)
    args = parser.parse_args()
    if args.base:
        model, tokenizer = load_base_model(args.model)
    else:
        model, tokenizer = load_model(args.adapter)
    print(ask_finetuned(model, tokenizer, " ".join(args.question)))


if __name__ == "__main__":
    main()
