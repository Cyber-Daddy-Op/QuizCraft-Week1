import json
from models import Deck


def load_decks(filepath="decks.json"):
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)
    return {deck_name: Deck(deck_name, questions) for deck_name, questions in data.items()}


def load_progress(filepath="progress.json"):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def save_progress(progress_data, filepath="progress.json"):
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(progress_data, f, indent=2)


def record_player_result(progress_data, player_name, result):
    player_key = player_name.strip()
    if player_key not in progress_data:
        progress_data[player_key] = {"history": [], "mistakes": {}}

    progress_data[player_key]["history"].append(result)

    deck_name = result["deck"]
    player_mistakes = progress_data[player_key]["mistakes"]
    player_mistakes[deck_name] = result.get("mistakes", [])
    return progress_data
