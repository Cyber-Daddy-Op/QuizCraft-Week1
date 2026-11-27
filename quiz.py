import random


def load_questions(path):
    questions = []
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line_no, raw in enumerate(f, start=1):
                line = raw.strip()
                if not line:
                    continue
                if "|" not in line:
                    print(f"Warning: Line {line_no} skipped (missing '|').")
                    continue
                q_text, ans_text = line.split("|", 1)
                q_text = q_text.strip()
                ans_text = ans_text.strip()
                if not q_text or not ans_text:
                    print(f"Warning: Line {line_no} skipped (empty question/answer).")
                    continue
                accepted = [a.strip().lower() for a in ans_text.split(",") if a.strip()]
                questions.append({"question": q_text, "answers": accepted})
    except FileNotFoundError:
        print(f"Error: '{path}' not found.")
    return questions


def ask_question(q_item):
    print(f"\n{q_item['question']}")
    user_ans = input("Your answer: ").strip().lower()
    return user_ans in q_item["answers"]


def run_quiz(all_questions):
    while True:
        pool = all_questions[:]
        random.shuffle(pool)

        while True:
            try:
                limit = int(input(f"How many questions (1 to {len(pool)})? ").strip())
                if 1 <= limit <= len(pool):
                    break
                print(f"Enter a number between 1 and {len(pool)}.")
            except ValueError:
                print("Please enter a valid number.")

        selected = pool[:limit]
        score = 0
        wrong = []

        for item in selected:
            if ask_question(item):
                print("Correct!")
                score += 1
            else:
                print("Wrong! Accepted:", ", ".join(item["answers"]))
                wrong.append((item["question"], ", ".join(item["answers"])))

        pct = (score / limit) * 100
        print(f"\nFinal Score: {score}/{limit} ({pct:.1f}%)")

        if wrong:
            print("\nQuestions you got wrong:")
            for q_str, corr_str in wrong:
                print(f"- {q_str} -> {corr_str}")

        again = input("\nPlay again? (y/n): ").strip().lower()
        if again != "y":
            break


if __name__ == "__main__":
    bank = load_questions("questions.txt")
    if bank:
        run_quiz(bank)
