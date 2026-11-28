import random
from api import fetch_questions
from models import Deck, QuizSession
from storage import (
    load_decks,
    load_progress,
    record_player_result,
    save_deck_to_file,
    save_progress,
)

OPTION_LABELS = ["A", "B", "C", "D", "E", "F"]


def choose_deck(decks):
    deck_names = list(decks.keys())
    print("\n--- Available Decks ---")
    for idx, name in enumerate(deck_names, start=1):
        print(f"{idx}. {name} ({len(decks[name].questions)} questions)")

    while True:
        choice = input("Select a deck number: ").strip()
        if choice.isdigit():
            num = int(choice)
            if 1 <= num <= len(deck_names):
                selected = decks[deck_names[num - 1]]
                print(f"Selected deck: {selected.name}")
                return selected
        print("Invalid selection. Please enter a valid deck number.")


def play_round(deck, custom_questions=None, shuffle=True):
    questions = list(custom_questions) if custom_questions is not None else list(deck.questions)
    if not questions:
        print("No questions available to play in this mode.")
        return None

    if shuffle:
        random.shuffle(questions)

    temp_deck = Deck(deck.name, [])
    temp_deck.questions = questions
    session = QuizSession(temp_deck)

    print(f"\n=== Playing Deck: {deck.name} ===")
    for i, q in enumerate(questions, start=1):
        print(f"\nQ{i}. {q.text}")
        if q.is_mcq():
            for idx, opt in enumerate(q.choices):
                label = OPTION_LABELS[idx] if idx < len(OPTION_LABELS) else str(idx + 1)
                print(f"  {label}) {opt}")
            user_ans = input("Your answer (A/B/C/D): ").strip()
            upper_ans = user_ans.upper()
            if upper_ans in OPTION_LABELS[: len(q.choices)]:
                chosen_opt = q.choices[OPTION_LABELS.index(upper_ans)]
                is_correct = q.check(user_ans) or q.check(chosen_opt)
            else:
                is_correct = q.check(user_ans)

            if is_correct:
                session.score += 1
                print("Correct!")
            else:
                session.mistakes.append(q.text)
                print(f"Wrong! Expected answer: {q.answer}")
        else:
            user_ans = input("Your answer: ").strip()
            if session.record_answer(q, user_ans):
                print("Correct!")
            else:
                print(f"Wrong! Expected answer: {q.answer}")

    result = session.get_result()
    pct = (result["score"] / result["total"]) * 100 if result["total"] else 0
    print(f"\nRound Complete! Score: {result['score']}/{result['total']} ({pct:.1f}%)")
    return result


def play_online_quiz(decks, progress_data, player_name):
    while True:
        raw_amt = input("How many questions (5-10 recommended)? ").strip()
        if raw_amt.isdigit() and 1 <= int(raw_amt) <= 50:
            amount = int(raw_amt)
            break
        print("Please enter a valid number between 1 and 50.")

    diff_input = input("Difficulty (easy / medium / hard / any): ").strip().lower()
    difficulty = diff_input if diff_input in {"easy", "medium", "hard"} else None

    questions = fetch_questions(amount=amount, difficulty=difficulty, timeout=10)
    if not questions:
        fallback_name = next(iter(decks), "local decks")
        print(f"Could not load online questions. You can play offline using '{fallback_name}'.")
        return None

    deck_label = f"Online ({difficulty or 'any'})"
    online_deck = Deck(deck_label, [])
    online_deck.questions = questions

    result = play_round(online_deck, custom_questions=questions, shuffle=False)
    if result:
        record_player_result(progress_data, player_name, result)
        save_progress(progress_data)

        save_ans = input("\nSave this online round as a deck in decks.json for offline play? (y/n): ").strip().lower()
        if save_ans == "y":
            default_name = f"Trivia_{difficulty or 'mixed'}_{len(questions)}q"
            custom_name = input(f"Enter deck name [{default_name}]: ").strip() or default_name
            saved_deck = save_deck_to_file(custom_name, questions, filepath="decks.json")
            decks[saved_deck.name] = saved_deck
            print(f"Saved '{saved_deck.name}' to decks.json!")
            return saved_deck

    return None


def view_stats(progress_data, player_name):
    player_key = player_name.strip()
    player_record = progress_data.get(player_key, {})
    history = player_record.get("history", [])

    print(f"\n=== Stats for {player_key} ===")
    if not history:
        print("No attempts recorded yet.")
        return

    by_deck = {}
    for entry in history:
        d_name = entry["deck"]
        pct = (entry["score"] / entry["total"]) * 100 if entry["total"] else 0
        if d_name not in by_deck:
            by_deck[d_name] = {"attempts": 0, "best_pct": 0.0, "best_raw": ""}
        by_deck[d_name]["attempts"] += 1
        if pct >= by_deck[d_name]["best_pct"]:
            by_deck[d_name]["best_pct"] = pct
            by_deck[d_name]["best_raw"] = f"{entry['score']}/{entry['total']}"

    for d_name, stats in by_deck.items():
        print(
            f"- {d_name}: Attempts = {stats['attempts']} | "
            f"Best Score = {stats['best_raw']} ({stats['best_pct']:.1f}%)"
        )


def practise_mistakes(decks, progress_data, player_name, active_deck):
    player_key = player_name.strip()
    mistakes_map = progress_data.get(player_key, {}).get("mistakes", {})
    mistake_texts = mistakes_map.get(active_deck.name, [])

    if not mistake_texts:
        print(f"No saved mistakes for deck '{active_deck.name}'.")
        return

    matched = [q for q in active_deck.questions if q.text in mistake_texts]
    if not matched:
        print("Could not match saved mistakes with current deck questions.")
        return

    result = play_round(active_deck, custom_questions=matched, shuffle=True)
    if result:
        record_player_result(progress_data, player_key, result)
        save_progress(progress_data)


def main():
    decks = load_decks("decks.json")
    progress_data = load_progress("progress.json")

    player_name = ""
    while not player_name:
        player_name = input("Enter your player name: ").strip()

    save_progress(progress_data)
    active_deck = decks[next(iter(decks))]

    while True:
        print(f"\n--- Main Menu (Player: {player_name} | Current Deck: {active_deck.name}) ---")
        print("1. Choose deck")
        print("2. Play")
        print("3. Online quiz")
        print("4. View my stats")
        print("5. Practise mistakes (Stretch)")
        print("6. Quit")

        choice = input("Choose an option (1-6): ").strip()
        if choice == "1":
            active_deck = choose_deck(decks)
        elif choice == "2":
            result = play_round(active_deck)
            if result:
                record_player_result(progress_data, player_name, result)
                save_progress(progress_data)
        elif choice == "3":
            saved = play_online_quiz(decks, progress_data, player_name)
            if saved is not None:
                active_deck = saved
        elif choice == "4":
            view_stats(progress_data, player_name)
        elif choice == "5":
            practise_mistakes(decks, progress_data, player_name, active_deck)
        elif choice == "6":
            save_progress(progress_data)
            print("Progress saved. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1 to 6.")


if __name__ == "__main__":
    main()
