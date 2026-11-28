import html
import random
import requests
from models import Question

API_URL = "https://opentdb.com/api.php"
VALID_DIFFICULTIES = {"easy", "medium", "hard"}


def fetch_questions(amount, difficulty=None, timeout=10):
    params = {
        "amount": amount,
        "type": "multiple",
    }
    if difficulty and difficulty.lower() in VALID_DIFFICULTIES:
        params["difficulty"] = difficulty.lower()

    try:
        response = requests.get(API_URL, params=params, timeout=timeout)
        response.raise_for_status()
        data = response.json()
    except requests.Timeout:
        print("Error: Request timed out. Falling back to local decks.")
        return None
    except requests.ConnectionError:
        print("Error: No internet connection. Falling back to local decks.")
        return None
    except requests.RequestException as exc:
        print(f"Error: Network/API request failed ({exc}). Falling back to local decks.")
        return None
    except ValueError:
        print("Error: Invalid JSON from API. Falling back to local decks.")
        return None

    if data.get("response_code", -1) != 0:
        print(f"API returned response_code={data.get('response_code')}. Falling back to local decks.")
        return None

    results = data.get("results", [])
    if not results:
        print("No questions returned. Falling back to local decks.")
        return None

    questions = []
    for item in results:
        q_text = html.unescape(item.get("question", ""))
        correct = html.unescape(item.get("correct_answer", ""))
        incorrect = [html.unescape(ans) for ans in item.get("incorrect_answers", [])]

        choices = incorrect + [correct]
        random.shuffle(choices)

        questions.append(Question(text=q_text, answer=correct, choices=choices))

    return questions
