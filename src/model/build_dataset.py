"""Create cited French Q&A examples from local StudyOS course pages."""
from __future__ import annotations

import argparse
import json
import random
import re
import time
from collections import Counter
from pathlib import Path
from typing import Any

import pandas as pd
from langchain_core.messages import HumanMessage, SystemMessage

from src.rag.llm_factory import DEFAULT_PROVIDER, PROVIDERS, Provider, get_llm

ROOT = Path(__file__).resolve().parents[2]
DOCUMENTS_PATH = ROOT / "data/processed/documents.parquet"
DEFAULT_OUTPUT = ROOT / "data/processed/study_qa.jsonl"


def _normalize_question(text: str) -> str:
    return re.sub(r"\W+", " ", text.casefold()).strip()


def load_contexts(path: Path = DOCUMENTS_PATH, seed: int = 42) -> list[dict[str, Any]]:
    """Load nontrivial course pages with stable source and page metadata."""
    if not path.is_file():
        raise FileNotFoundError(f"Course chunks not found: {path}")
    frame = pd.read_parquet(path)
    required = {"source_file", "page_number", "text"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"Course parquet missing columns: {sorted(missing)}")
    frame = frame.dropna(subset=["source_file", "text"])
    frame["text"] = frame["text"].astype(str).str.strip()
    frame = frame[frame["text"].str.len() >= 120]
    rows = frame[["source_file", "page_number", "text"]].to_dict("records")
    random.Random(seed).shuffle(rows)
    return rows


def _parse_json_pairs(raw: str) -> list[dict[str, str]]:
    """Accept either a single JSON object or a JSON object/list containing pairs."""
    value = raw.strip()
    value = re.sub(r"^```(?:json)?\s*|\s*```$", "", value, flags=re.IGNORECASE).strip()
    # Try JSON array first, then object
    items: list[Any]
    if "[" in value and value.find("[") < value.find("{"):
        start, end = value.find("["), value.rfind("]")
        if start < 0 or end < start:
            raise ValueError("Model response did not contain a valid JSON array")
        items = json.loads(value[start : end + 1])
    else:
        start, end = value.find("{"), value.rfind("}")
        if start < 0 or end < start:
            raise ValueError("Model response did not contain a JSON object")
        obj = json.loads(value[start : end + 1])
        if isinstance(obj.get("pairs"), list):
            items = obj["pairs"]
        else:
            items = [obj]

    valid: list[dict[str, str]] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        question, answer = item.get("question"), item.get("answer")
        if not isinstance(question, str) or not isinstance(answer, str):
            continue
        question, answer = question.strip(), answer.strip()
        if len(question) < 15 or len(answer) < 30:
            continue
        valid.append({"question": question, "answer": answer})
    if not valid:
        raise ValueError("No valid question/answer pairs found in JSON")
    return valid


def _load_existing(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def _append_jsonl(path: Path, row: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def generate_pairs(
    count: int = 20,
    provider: Provider = DEFAULT_PROVIDER,
    seed: int = 42,
    output_path: Path = DEFAULT_OUTPUT,
    per_page: int = 1,
    append: bool = False,
    cooldown: float = 0.0,
) -> list[dict[str, Any]]:
    """Generate grounded, cited French Q&A pairs across course pages."""
    if count < 1:
        raise ValueError("count must be at least 1")
    if per_page < 1 or per_page > 4:
        raise ValueError("per_page must be between 1 and 4")
    contexts = load_contexts(seed=seed)
    if not contexts:
        raise ValueError("No usable course chunks found")

    if append:
        pairs = _load_existing(output_path)
    else:
        pairs = []
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text("", encoding="utf-8")

    seen_questions = {_normalize_question(p["question"]) for p in pairs}
    page_counts: Counter[tuple[str, int]] = Counter(
        (str(p["source_file"]), int(p["page_number"])) for p in pairs
    )

    llm = get_llm(provider, temperature=0.2)
    system_msg = SystemMessage(
        content=(
            "Tu crées des questions/réponses de révision en français, strictement fidèles "
            "à l'extrait fourni. N'invente aucun fait absent de l'extrait. Sois précis, "
            "concis et orthographiquement correct."
        )
    )

    # Sort pages with fewer existing pairs first so coverage spans all PDFs evenly.
    ordered = sorted(
        contexts,
        key=lambda r: (page_counts[(str(r["source_file"]), int(r["page_number"]))], -len(r["text"])),
    )

    added_this_run = 0
    for index, row in enumerate(ordered, start=1):
        if len(pairs) >= count:
            break
        src_file = str(row["source_file"])
        page_num = int(row["page_number"])
        existing_on_page = page_counts[(src_file, page_num)]
        if existing_on_page >= per_page:
            continue
        needed = min(per_page - existing_on_page, count - len(pairs))
        # Short pages only justify 1 pair
        if len(row["text"]) < 350 and existing_on_page >= 1:
            continue
        if len(row["text"]) < 350:
            needed = 1

        source = f"{src_file}, p. {page_num}"
        if needed == 1:
            prompt = (
                "Crée exactement 1 question de révision d'examen (en français) et sa réponse "
                "concise, en utilisant uniquement l'extrait ci-dessous. Termine la réponse par "
                f"la citation exacte ({source}). Ne pose pas une question vague comme "
                "« selon l'extrait » si un concept précis est identifiable. Retourne "
                'uniquement un objet JSON : {"question": "...", "answer": "..."}.\n\n'
                f"EXTRAIT [{source}]:\n{row['text'][:2400]}"
            )
        else:
            prompt = (
                f"Crée exactement {needed} questions de révision distinctes (en français) et "
                "leurs réponses concises, portant sur des concepts DIFFÉRENTS présents dans "
                "l'extrait ci-dessous. Termine chaque réponse par la citation exacte "
                f"({source}). Retourne uniquement un tableau JSON : "
                '[{"question": "...", "answer": "..."}, ...].\n\n'
                f"EXTRAIT [{source}]:\n{row['text'][:2400]}"
            )

        try:
            response = llm.invoke([system_msg, HumanMessage(content=prompt)])
            content = response.content
            raw = content if isinstance(content, str) else "".join(str(part) for part in content)
            candidates = _parse_json_pairs(raw)
            cite_tag = f"({source})"
            for cand in candidates:
                if len(pairs) >= count:
                    break
                key = _normalize_question(cand["question"])
                if key in seen_questions:
                    continue
                answer = cand["answer"].strip()
                if cite_tag not in answer:
                    bare_tail = re.compile(rf"\s*{re.escape(source)}\.?\s*$")
                    if bare_tail.search(answer):
                        answer = bare_tail.sub(f" {cite_tag}", answer).strip()
                    else:
                        answer = f"{answer.rstrip()} {cite_tag}"
                record = {
                    "question": cand["question"],
                    "answer": answer,
                    "source_file": src_file,
                    "page_number": page_num,
                }
                seen_questions.add(key)
                page_counts[(src_file, page_num)] += 1
                pairs.append(record)
                _append_jsonl(output_path, record)
                added_this_run += 1
        except Exception as exc:  # noqa: BLE001
            print(f"Skipped [{source}] (iter {index}): {exc}")

        if index % 10 == 0 or len(pairs) >= count:
            print(
                f"Progress: scanned {index}/{len(ordered)} pages | "
                f"total={len(pairs)} (+{added_this_run} this run)"
            )
        if cooldown > 0 and len(pairs) < count:
            time.sleep(cooldown)

    print(
        f"Done: {len(pairs)} total pairs in {output_path} "
        f"(+{added_this_run} added); review pairs before training."
    )
    return pairs


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=20, help="target total pair count")
    parser.add_argument("--provider", choices=PROVIDERS, default=DEFAULT_PROVIDER)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--per-page", type=int, default=1, help="max Q&A pairs per course page")
    parser.add_argument("--append", action="store_true", help="keep existing JSONL rows")
    parser.add_argument("--cooldown", type=float, default=0.0, help="seconds between LLM calls")
    args = parser.parse_args()
    generate_pairs(
        count=args.count,
        provider=args.provider,
        seed=args.seed,
        output_path=args.output,
        per_page=args.per_page,
        append=args.append,
        cooldown=args.cooldown,
    )


if __name__ == "__main__":
    main()
