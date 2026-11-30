import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from api import convert_opentdb_payload
from storage import is_answer_correct, load_deck


def test_answer_checking_odd_spacing_and_case():
    assert is_answer_correct("  pArIs  ", "Paris") is True
    assert is_answer_correct("  structured   query   language ", "Structured Query Language") is True
    assert is_answer_correct("wrong answer", "Paris") is False


def test_multiple_choice_checking():
    deck = load_deck("python_basics")
    mcq_q = deck[0]
    assert "def" in mcq_q["options"]
    assert is_answer_correct("  DEF ", mcq_q["answer"]) is True
    assert is_answer_correct("func", mcq_q["answer"]) is False


def test_loading_deck():
    questions = load_deck("cyber_basics")
    assert isinstance(questions, list)
    assert len(questions) >= 2
    assert "question" in questions[0]
    assert "answer" in questions[0]


def test_convert_api_result_from_sample_json():
    sample_payload = {
        "response_code": 0,
        "results": [
            {
                "type": "multiple",
                "difficulty": "easy",
                "category": "Science: Computers",
                "question": "What does &quot;CPU&quot; stand for?",
                "correct_answer": "Central Processing Unit",
                "incorrect_answers": [
                    "Central Process Unit",
                    "Computer Personal Unit",
                    "Central Processor Utility"
                ]
            }
        ]
    }

    converted = convert_opentdb_payload(sample_payload)
    assert len(converted) == 1
    assert converted[0]["question"] == 'What does "CPU" stand for?'
    assert converted[0]["answer"] == "Central Processing Unit"
    assert set(converted[0]["options"]) == {
        "Central Processing Unit",
        "Central Process Unit",
        "Computer Personal Unit",
        "Central Processor Utility"
    }
  
