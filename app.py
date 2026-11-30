import os
from flask import Flask, redirect, render_template, request, session, url_for

try:
    from .api import fetch_online_questions
    from .storage import (
        SAMPLE_DECKS,
        is_answer_correct,
        load_deck,
        save_attempt,
        summarize_stats,
    )
except (ImportError, ValueError):
    from api import fetch_online_questions
    from storage import (
        SAMPLE_DECKS,
        is_answer_correct,
        load_deck,
        save_attempt,
        summarize_stats,
    )

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "quizcraft-week4-dev-secret-key")


@app.route("/", methods=["GET"])
def index():
    decks = list(SAMPLE_DECKS.keys())
    return render_template("index.html", decks=decks)


@app.route("/play/<deck>", methods=["GET", "POST"])
def play(deck):
    player_name = request.args.get("player") or session.get("player_name") or "Player"

    if request.args.get("start") == "1" or session.get("active_deck") != deck or "questions" not in session:
        if deck == "online_api":
            try:
                questions = fetch_online_questions(amount=5)
                if not questions:
                    questions = load_deck("python_basics")
            except Exception:
                questions = load_deck("python_basics")
        else:
            if deck not in SAMPLE_DECKS:
                return redirect(url_for("index"))
            questions = load_deck(deck, shuffle=False)

        session["player_name"] = player_name
        session["active_deck"] = deck
        session["questions"] = questions
        session["q_index"] = 0
        session["score"] = 0
        session["mistakes"] = []
        session["saved_result"] = False
        return redirect(url_for("play", deck=deck))

    questions = session.get("questions", [])
    q_index = session.get("q_index", 0)

    if q_index >= len(questions):
        return redirect(url_for("results"))

    current_q = questions[q_index]

    if request.method == "POST":
        user_answer = request.form.get("answer", "")
        if is_answer_correct(user_answer, current_q["answer"]):
            session["score"] = session.get("score", 0) + 1
        else:
            mistakes = session.get("mistakes", [])
            mistakes.append({
                "question": current_q["question"],
                "your_answer": user_answer.strip() or "(No answer)",
                "correct_answer": current_q["answer"],
            })
            session["mistakes"] = mistakes

        session["q_index"] = q_index + 1
        return redirect(url_for("play", deck=deck))

    return render_template(
        "play.html",
        deck=deck,
        question=current_q,
        q_number=q_index + 1,
        total_questions=len(questions),
        score=session.get("score", 0),
        player_name=session.get("player_name", "Player"),
    )


@app.route("/results", methods=["GET"])
def results():
    if "questions" not in session:
        return redirect(url_for("index"))

    questions = session.get("questions", [])
    score = session.get("score", 0)
    total = len(questions)
    mistakes = session.get("mistakes", [])
    deck = session.get("active_deck", "quiz")
    player_name = session.get("player_name", "Player")

    if not session.get("saved_result", False):
        save_attempt(player=player_name, deck=deck, score=score, total=total)
        session["saved_result"] = True

    return render_template(
        "results.html",
        player_name=player_name,
        deck=deck,
        score=score,
        total=total,
        mistakes=mistakes,
    )


@app.route("/stats", methods=["GET"])
def stats():
    player_stats = summarize_stats()
    return render_template("stats.html", stats=player_stats)


if __name__ == "__main__":
    app.run(debug=True)
