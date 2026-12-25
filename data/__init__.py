import json
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).parent
QUESTION_FILES = [
    "questions_part1.json",
    "questions_part2.json",
    "questions_part3.json",
    "questions_part4.json",
    "questions_part5.json",
]


def load_chapters() -> list[dict[str, Any]]:
    with open(DATA_DIR / "chapters.json", encoding="utf-8") as f:
        return json.load(f)


def load_chapters_map() -> dict[str, dict[str, Any]]:
    return {ch["id"]: ch for ch in load_chapters()}


def load_questions() -> list[dict[str, Any]]:
    questions: list[dict[str, Any]] = []
    for fname in QUESTION_FILES:
        path = DATA_DIR / fname
        if path.exists():
            with open(path, encoding="utf-8") as f:
                questions.extend(json.load(f))
    return questions


def load_questions_map() -> dict[str, dict[str, Any]]:
    return {q["id"]: q for q in load_questions()}


def load_exams() -> list[dict[str, Any]]:
    with open(DATA_DIR / "exams.json", encoding="utf-8") as f:
        return json.load(f)


def load_essays() -> list[dict[str, Any]]:
    with open(DATA_DIR / "essays.json", encoding="utf-8") as f:
        return json.load(f)
