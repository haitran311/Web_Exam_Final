import json
from datetime import datetime
from pathlib import Path
from typing import Any

PROGRESS_PATH = Path(__file__).parent / "progress.json"

DEFAULT_PROGRESS: dict[str, Any] = {
    "answers": {},      # qid -> {"selected": "A", "is_correct": bool, "attempts": int, "wrong_count": int, "updated_at": iso}
    "bookmarks": [],    # list[str] of qids
    "exam_history": [], # list[{"exam_id", "title", "score_10", "correct", "total", "duration_sec", "finished_at", "chapter_stats"}]
    "essay_done": [],   # list[str] of essay ids marked mastered
    "theme": "light",   # "light" | "dark"
}


def load_progress() -> dict[str, Any]:
    if not PROGRESS_PATH.exists():
        return {
            "answers": {},
            "bookmarks": [],
            "exam_history": [],
            "essay_done": [],
            "theme": "light",
        }
    try:
        with open(PROGRESS_PATH, encoding="utf-8") as f:
            data = json.load(f)
        theme = data.get("theme", "light")
        if theme not in ("light", "dark"):
            theme = "light"
        return {
            "answers": data.get("answers", {}),
            "bookmarks": data.get("bookmarks", []),
            "exam_history": data.get("exam_history", []),
            "essay_done": data.get("essay_done", []),
            "theme": theme,
        }
    except (json.JSONDecodeError, OSError):
        return {
            "answers": {},
            "bookmarks": [],
            "exam_history": [],
            "essay_done": [],
            "theme": "light",
        }


def save_progress(progress: dict[str, Any]) -> None:
    tmp_path = PROGRESS_PATH.with_suffix(".tmp")
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(progress, f, ensure_ascii=False, indent=2)
    tmp_path.replace(PROGRESS_PATH)


def record_answer(
    progress: dict[str, Any], qid: str, selected: str, is_correct: bool
) -> None:
    prev = progress["answers"].get(qid, {})
    attempts = int(prev.get("attempts", 0)) + 1
    wrong_count = int(prev.get("wrong_count", 0)) + (0 if is_correct else 1)
    progress["answers"][qid] = {
        "selected": selected,
        "is_correct": is_correct,
        "attempts": attempts,
        "wrong_count": wrong_count,
        "updated_at": datetime.now().isoformat(timespec="seconds"),
    }
    save_progress(progress)


def toggle_bookmark(progress: dict[str, Any], qid: str) -> bool:
    bms: list[str] = progress["bookmarks"]
    if qid in bms:
        bms.remove(qid)
        added = False
    else:
        bms.append(qid)
        added = True
    save_progress(progress)
    return added


def record_exam_attempt(
    progress: dict[str, Any],
    exam_id: str,
    title: str,
    correct: int,
    total: int,
    duration_sec: int,
    chapter_stats: dict[str, dict[str, int]],
) -> dict[str, Any]:
    score_10 = round((correct / total) * 10, 2) if total > 0 else 0.0
    entry = {
        "exam_id": exam_id,
        "title": title,
        "score_10": score_10,
        "correct": correct,
        "total": total,
        "duration_sec": max(1, int(duration_sec)),
        "finished_at": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "chapter_stats": chapter_stats,
    }
    progress["exam_history"].insert(0, entry)
    save_progress(progress)
    return entry


def set_theme(progress: dict[str, Any], theme: str) -> None:
    if theme not in ("light", "dark"):
        return
    progress["theme"] = theme
    save_progress(progress)


def toggle_essay_done(progress: dict[str, Any], essay_id: str) -> bool:
    done_list: list[str] = progress.setdefault("essay_done", [])
    if essay_id in done_list:
        done_list.remove(essay_id)
        marked = False
    else:
        done_list.append(essay_id)
        marked = True
    save_progress(progress)
    return marked


def export_progress_bytes(progress: dict[str, Any]) -> bytes:
    return json.dumps(progress, ensure_ascii=False, indent=2).encode("utf-8")


def import_progress_bytes(raw_bytes: bytes) -> dict[str, Any]:
    data = json.loads(raw_bytes.decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError("File JSON không hợp lệ.")
    theme = data.get("theme", "light")
    if theme not in ("light", "dark"):
        theme = "light"
    normalized = {
        "answers": data.get("answers", {}) if isinstance(data.get("answers"), dict) else {},
        "bookmarks": data.get("bookmarks", []) if isinstance(data.get("bookmarks"), list) else [],
        "exam_history": data.get("exam_history", []) if isinstance(data.get("exam_history"), list) else [],
        "essay_done": data.get("essay_done", []) if isinstance(data.get("essay_done"), list) else [],
        "theme": theme,
    }
    save_progress(normalized)
    return normalized


def clear_progress(keep_theme: str = "light") -> dict[str, Any]:
    fresh = {
        "answers": {},
        "bookmarks": [],
        "exam_history": [],
        "essay_done": [],
        "theme": keep_theme if keep_theme in ("light", "dark") else "light",
    }
    save_progress(fresh)
    return fresh
