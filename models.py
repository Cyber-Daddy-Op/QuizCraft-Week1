from datetime import datetime


class Question:
    def __init__(self, text, answer, choices=None):
        self.text = text
        self.answer = answer
        self.choices = choices if choices else []

    def is_mcq(self):
        return len(self.choices) > 0

    def check(self, user_answer):
        cleaned_user = " ".join(str(user_answer).strip().lower().split())
        cleaned_ans = " ".join(str(self.answer).strip().lower().split())
        return cleaned_user == cleaned_ans


class Deck:
    def __init__(self, name, raw_questions):
        self.name = name
        self.questions = [
            Question(
                text=q["text"],
                answer=q["answer"],
                choices=q.get("choices")
            )
            for q in raw_questions
        ]


class QuizSession:
    def __init__(self, deck):
        self.deck = deck
        self.score = 0
        self.total = len(deck.questions)
        self.mistakes = []

    def record_answer(self, question, user_answer):
        is_correct = question.check(user_answer)
        if is_correct:
            self.score += 1
        else:
            self.mistakes.append(question.text)
        return is_correct

    def get_result(self):
        return {
            "deck": self.deck.name,
            "score": self.score,
            "total": self.total,
            "date": datetime.now().isoformat(),
            "mistakes": self.mistakes
        }
