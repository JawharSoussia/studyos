"""Generate a course-grounded study plan and quiz with a sequential CrewAI crew."""

from __future__ import annotations

import argparse
import asyncio
from concurrent.futures import ThreadPoolExecutor
import os
import re
from pathlib import Path

os.environ.setdefault("CREWAI_DISABLE_TELEMETRY", "true")

from crewai import Crew, Process, Task

from src.agents.crew_agents import build_agents
from src.agents.tools import build_search_notes_tool
from src.rag.llm_factory import DEFAULT_PROVIDER, PROVIDERS, Provider

OUTPUT_DIR = Path(__file__).resolve().parents[2] / "outputs"
QUESTION_HEADING = re.compile(
    r"^\s*(?:#{1,6}\s*)?(?:question\s*)?(\d{1,2})[.):]\s+",
    flags=re.IGNORECASE,
)
OPTION_LINE = re.compile(r"^\s*(?:[-*]\s*)?([A-D])[.)]\s+")
ANSWER_KEY_HEADING = re.compile(
    r"(?im)^\s*(?:#{1,6}\s*)?answer\s+key\b"
)
ANSWER_ENTRY = re.compile(
    r"^\s*(?:question\s*)?(\d{1,2})[.):]\s*(?:\*\*)?([A-D])"
    r"(?:\*\*)?(?=\s|[).:–—-])",
    flags=re.IGNORECASE,
)
CITATION = re.compile(r"(?:\[S\d+\]|\bS\d+\b(?=\s*[:.,;)]|\s|$))")


def _task_text(result: object, index: int, name: str) -> str:
    task_outputs = getattr(result, "tasks_output", None)
    if task_outputs is None or len(task_outputs) <= index:
        raise RuntimeError(f"CrewAI did not return the {name} task output.")
    text = getattr(task_outputs[index], "raw", None)
    if not isinstance(text, str) or not text.strip():
        raise RuntimeError(f"CrewAI returned an empty {name} task output.")
    return text.strip()


def validate_quiz(quiz: str) -> None:
    """Reject malformed quizzes instead of saving incomplete deliverables."""
    answer_key_match = ANSWER_KEY_HEADING.search(quiz)
    if answer_key_match is None:
        raise ValueError("Generated quiz is missing an Answer Key section.")

    question_text = quiz[: answer_key_match.start()]
    questions: dict[int, int] = {}
    current_question: int | None = None
    for line in question_text.splitlines():
        heading = QUESTION_HEADING.match(line)
        if heading:
            current_question = int(heading.group(1))
            if current_question in questions:
                raise ValueError(
                    f"Generated quiz repeats question {current_question}."
                )
            questions[current_question] = 0
        elif current_question is not None and OPTION_LINE.match(line):
            questions[current_question] += 1

    expected_numbers = set(range(1, 11))
    if set(questions) != expected_numbers:
        raise ValueError(
            "Generated quiz must contain exactly 10 numbered questions "
            "(1 through 10)."
        )
    if any(option_count != 4 for option_count in questions.values()):
        raise ValueError("Each quiz question must have exactly four options (A-D).")

    answer_key = quiz[answer_key_match.end() :]
    answer_lines = answer_key.splitlines()
    entry_positions = [
        (idx, match)
        for idx, line in enumerate(answer_lines)
        if (match := ANSWER_ENTRY.match(line))
    ]
    answer_numbers = [int(match.group(1)) for _, match in entry_positions]
    if set(answer_numbers) != expected_numbers or len(answer_numbers) != 10:
        raise ValueError("The answer key must include answers for questions 1-10.")
    for pos, (line_idx, match) in enumerate(entry_positions):
        end_idx = (
            entry_positions[pos + 1][0]
            if pos + 1 < len(entry_positions)
            else len(answer_lines)
        )
        entry_block = "\n".join(answer_lines[line_idx:end_idx])
        if not CITATION.search(entry_block):
            raise ValueError(
                f"The answer key for question {match.group(1)} needs a source citation."
            )


def _run_crew_kickoff(crew: Crew, inputs: dict[str, str]) -> object:
    """Run crew.kickoff synchronously, including inside a Jupyter event loop."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return crew.kickoff(inputs=inputs)
    with ThreadPoolExecutor(max_workers=1) as executor:
        return executor.submit(crew.kickoff, inputs=inputs).result()


def generate_study_material(
    topic: str,
    provider: Provider = DEFAULT_PROVIDER,
    output_dir: Path = OUTPUT_DIR,
    verbose: bool = False,
) -> dict[str, str]:
    """Run the sequential researcher-teacher-quiz crew and save both outputs."""
    topic = topic.strip()
    if not topic:
        raise ValueError("Topic must not be empty.")

    search_tool = build_search_notes_tool()
    researcher, teacher, quiz_maker = build_agents(
        provider, search_tool, verbose=verbose
    )
    research_task = Task(
        description=(
            "Research the course notes for the topic below. You must call "
            "search_notes before writing. Summarize only relevant retrieved "
            "definitions, principles, examples, and relationships. Include "
            "source labels exactly as returned (for example, `[S1]`), "
            "including filenames and pages. "
            "If the notes do not cover the topic, state that and do not use "
            "outside knowledge.\n\nTopic: {topic}"
        ),
        expected_output=(
            "A concise, cited set of course facts, or a clear statement that "
            "the notes do not cover the topic."
        ),
        agent=researcher,
    )
    study_plan_task = Task(
        description=(
            "Using only the Researcher's findings, write a useful Markdown "
            "study plan for {topic}. Include a short overview and 4-6 ordered "
            "subtopics, each with a simple explanation and the exact source "
            "label, filename, and page from the research. Add examples or "
            "common mistakes only when supported by the research. If the notes "
            "do not cover the topic, explain that the course material is "
            "insufficient rather than inventing a plan."
        ),
        expected_output=(
            "A structured Markdown study plan with source citations for "
            "factual claims."
        ),
        agent=teacher,
        context=[research_task],
    )
    quiz_task = Task(
        description=(
            "Create a quiz for {topic} using only the Researcher's findings "
            "and study plan. Every question and correct answer must be directly "
            "supported by an explicit statement in that research. Do not use "
            "general knowledge, extrapolate beyond a cited statement, or turn "
            "a related concept into a new factual claim. "
            "Distractors must be clearly incorrect and must not introduce "
            "facts absent from the research. Keep all 10 questions distinct, "
            "each with exactly one correct option. Format "
            "exactly 10 questions, numbered `1.` to `10.`. Give each question "
            "exactly four options on separate lines, labeled `A.` through "
            "`D.`. Include one `## Answer Key` section "
            "with entries `1. B — explanation [S1]` through `10. ...`; explain "
            "why each answer is correct and cite the bracketed source labels "
            "(for example, `[S1]`) from the research. Do not invent unsupported facts. If the notes do not "
            "cover the topic, say that a grounded quiz cannot be generated."
        ),
        expected_output=(
            "A Markdown quiz with exactly 10 four-option questions and a "
            "cited answer key covering all 10."
        ),
        agent=quiz_maker,
        context=[research_task, study_plan_task],
    )
    crew = Crew(
        agents=[researcher, teacher, quiz_maker],
        tasks=[research_task, study_plan_task, quiz_task],
        process=Process.sequential,
        verbose=verbose,
    )

    result = _run_crew_kickoff(crew, {"topic": topic})
    research = _task_text(result, 0, "research")
    study_plan = _task_text(result, 1, "study plan")
    quiz = _task_text(result, 2, "quiz")
    validate_quiz(quiz)

    output_dir.mkdir(parents=True, exist_ok=True)
    plan_path = output_dir / "study_plan.md"
    quiz_path = output_dir / "quiz.md"
    plan_path.write_text(study_plan + "\n", encoding="utf-8")
    quiz_path.write_text(quiz + "\n", encoding="utf-8")
    print(f"Saved -> {plan_path} and {quiz_path}")
    return {
        "research": research,
        "study_plan": study_plan,
        "quiz": quiz,
        "study_plan_path": str(plan_path),
        "quiz_path": str(quiz_path),
        "provider": provider,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topic", nargs="+", help="A topic covered by the course notes")
    parser.add_argument(
        "--provider",
        choices=PROVIDERS,
        default=DEFAULT_PROVIDER,
        help="LLM backend (default: local Ollama; hosted providers may incur cost)",
    )
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()
    generate_study_material(
        " ".join(args.topic),
        provider=args.provider,
        verbose=args.verbose,
    )


if __name__ == "__main__":
    main()
