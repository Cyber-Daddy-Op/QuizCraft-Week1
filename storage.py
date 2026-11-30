import json
import os
import random

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PROGRESS_FILE = os.path.join(BASE_DIR, "progress.json")

SAMPLE_DECKS = {
    "python_basics": [
        {
            "question": "Which keyword is used to define a function in Python?",
            "options": ["def", "func", "function", "define"],
            "answer": "def",
            "type": "mcq",
        },
        {
            "question": "What does len([1, 2, 3]) return?",
            "options": [],
            "answer": "3",
            "type": "text",
        },
        {
            "question": "Which data type is immutable in Python: list or tuple?",
            "options": ["tuple", "list"],
            "answer": "tuple",
            "type": "mcq",
        },
    ],
    "cyber_basics": [
        {
            "question": "Which port is default for HTTP?",
            "options": ["80", "443", "22", "21"],
            "answer": "80",
            "type": "mcq",
        },
        {
            "question": "What does SQL stand for?",
            "options": [],
            "answer": "Structured Query Language",
            "type": "text",
        },
    ],
}


def load_deck(deck_name: str, shuffle: bool = False):
    if deck_name not in SAMPLE_DECKS:
        raise KeyError(f"Unknown deck: {deck_name}")
    questions = [dict(q, options=list(q.get("options", []))) for q in SAMPLE_DECKS[deck_name]]
    if shuffle:
        random.shuffle(questions)
    return questions


def normalize_answer(text: str) -> str:
    return " ".join((text or "").strip().lower().split())


def is_answer_correct(user_answer: str, correct_answer: str) -> bool:
    return normalize_answer(user_answer) == normalize_answer(correct_answer)


def load_progress(filepath: str = DEFAULT_PROGRESS_FILE):
    if not os.path.exists(filepath):
        return []
    with open(filepath, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
            return data if isinstance(data, list) else []
        except json.JSONDecodeError:
            return []


def save_attempt(player: str, deck: str, score: int, total: int, filepath: str = DEFAULT_PROGRESS_FILE):
    records = load_progress(filepath)
    records.append({
        "player": (player or "Player").strip() or "Player",
        "deck": deck,
        "score": int(score),
        "total": int(total),
    })
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)
    return records


def summarize_stats(filepath: str = DEFAULT_PROGRESS_FILE):
    records = load_progress(filepath)
    summary = {}
    for rec in records:
        name = rec.get("player", "Player")
        score = int(rec.get("score", 0))
        total = int(rec.get("total", 0))
        if name not in summary:
            summary[name] = {
                "player": name,
                "attempts": 0,
                "best_score": 0,
                "best_total": total,
            }
        summary[name]["attempts"] += 1
        if score >= summary[name]["best_score"]:
            summary[name]["best_score"] = score
            summary[name]["best_total"] = total
    return list(summary.values())
