"""Run the course-grounded answer baseline and write a CSV report.

This makes one LLM request per question. Ollama is the local default; select
Groq for its account-limited hosted quota, or explicitly select a paid API:
    python experiments/evaluate.py --provider groq
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
import unicodedata
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.rag.chain import build_rag_chain  # noqa: E402
from src.rag.llm_factory import DEFAULT_PROVIDER, PROVIDERS  # noqa: E402

QUESTIONS_PATH = ROOT / "experiments" / "test_questions.csv"
RESULTS_PATH = ROOT / "experiments" / "rag_eval.csv"


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.casefold())
    text = "".join(char for char in text if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--provider",
        choices=PROVIDERS,
        default=DEFAULT_PROVIDER,
        help="LLM backend (default: local Ollama; remote providers may have quotas or charges)",
    )
    parser.add_argument("--k", type=int, default=4)
    args = parser.parse_args()
    if args.k <= 0:
        parser.error("--k must be greater than zero")

    questions = pd.read_csv(QUESTIONS_PATH).fillna("")
    chain, retriever = build_rag_chain(provider=args.provider, k=args.k)
    rows = []
    for item in questions.itertuples(index=False):
        answer = chain.invoke(item.question)
        answer_text = answer.split("\n\nSources:", maxsplit=1)[0]
        expected = [
            normalize(term)
            for term in item.expected_keywords.split(";")
            if term.strip()
        ]
        normalized_answer = normalize(answer_text)
        hits = [term for term in expected if term in normalized_answer]
        documents = retriever.invoke(item.question)
        sources = "; ".join(
            dict.fromkeys(
                f"{doc.metadata.get('source_file', '?')} p.{doc.metadata.get('page_number', '?')}"
                for doc in documents
            )
        )
        rows.append(
            {
                "question": item.question,
                "answer": answer_text,
                "expected_keywords": ";".join(expected),
                "matched_keywords": ";".join(hits),
                "keyword_hit": len(hits) == len(expected),
                "sources": sources,
            }
        )
        print(f"[{len(rows)}/{len(questions)}] {item.question}")

    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(RESULTS_PATH, index=False, encoding="utf-8")
    hit_rate = sum(row["keyword_hit"] for row in rows) / len(rows) if rows else 0.0
    print(f"Keyword hit rate: {hit_rate:.0%} ({len(rows)} questions)")
    print(f"Saved results to {RESULTS_PATH}")


if __name__ == "__main__":
    main()
