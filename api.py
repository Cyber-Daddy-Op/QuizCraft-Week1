import html
import random
import requests

OPENTDB_URL = "https://opentdb.com/api.php"


def convert_opentdb_payload(payload: dict):
    results = payload.get("results", []) if isinstance(payload, dict) else []
    converted = []
    for item in results:
        q_text = html.unescape(item.get("question", "")).strip()
        correct = html.unescape(item.get("correct_answer", "")).strip()
        incorrects = [html.unescape(x).strip() for x in item.get("incorrect_answers", [])]
        q_type = item.get("type", "multiple")

        if q_type == "boolean":
            options = ["True", "False"]
        else:
            options = incorrects + ([correct] if correct else [])
            random.shuffle(options)

        converted.append({
            "question": q_text,
            "options": options,
            "answer": correct,
            "type": "mcq",
        })
    return converted


def fetch_online_questions(amount: int = 5, timeout: int = 8):
    resp = requests.get(OPENTDB_URL, params={"amount": amount}, timeout=timeout)
    resp.raise_for_status()
    return convert_opentdb_payload(resp.json())
