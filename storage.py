import json
from models import Deck

def load_decks(filepath="decks.json"):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        data = {}
    
    # If the file is empty or lacks a default deck, let's seed one
    if not data:
        data = {
            "Default General Trivia": [
                {"text": "What is the capital of France?", "answer": "Paris", "choices": ["London", "Berlin", "Paris", "Rome"]},
                {"text": "Which planet is known as the Red Planet?", "answer": "Mars", "choices": ["Earth", "Mars", "Venus", "Jupiter"]}
            ]
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    decks = {}
    for name, questions_list in data.items():
        decks[name] = Deck(name, questions_list)
    return decks

def load_progress(filepath="progress.json"):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_progress(progress_data, filepath="progress.json"):
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(progress_data, f, indent=2, ensure_ascii=False)

def record_player_result(progress_data, player_name, result):
    player_key = player_name.strip()
    if player_key not in progress_data:
        progress_data[player_key] = {"history": [], "mistakes": {}}
    
    # Update history
    progress_data[player_key]["history"].append(result)
    
    # Update mistakes tracking for mistakes practice if needed
    deck_name = result["deck"]
    if "mistakes" not in progress_data[player_key]:
        progress_data[player_key]["mistakes"] = {}
    
    # In a real scenario, you can populate individual missed question strings
    # This is a stub placeholder setup for the dictionary
    if deck_name not in progress_data[player_key]["mistakes"]:
        progress_data[player_key]["mistakes"][deck_name] = []

def save_deck_to_file(deck_name, questions, filepath="decks.json"):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        data = {}

    serialized = []
    for q in questions:
        entry = {"text": q.text, "answer": q.answer}
        if q.choices:
            entry["choices"] = q.choices
        serialized.append(entry)

    final_name = deck_name.strip() or "Online Deck"
    if final_name in data:
        idx = 2
        while f"{final_name} ({idx})" in data:
            idx += 1
        final_name = f"{final_name} ({idx})"

    data[final_name] = serialized
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    return Deck(final_name, serialized)

# Correcting the syntax typo in main.py
with open('main.py', 'r', encoding='utf-8') as f:
    content = f.read()

fixed_content = content.replace(
    "deck_label = f\"Online ({difficulty or 'any' defense})\"",
    "deck_label = f\"Online ({difficulty or 'any'})\""
)

with open('main.py', 'w', encoding='utf-8') as f:
    f.write(fixed_content)

