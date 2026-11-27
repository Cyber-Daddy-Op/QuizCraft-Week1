# QuizCraft — Week 1: Terminal Quiz from a Text File

A Python terminal quiz game built for Week 1 of the QuizCraft virtual internship. It loads questions from a text file, shuffles them, lets the user pick how many questions to answer, tracks score and percentage, lists missed questions, and supports replaying.

## Features
- Loads `question|answer` entries from `questions.txt` via `load_questions()`
- Skips blank or malformed lines (with a warning when `|` is missing)
- Case-insensitive and whitespace-trimmed answer matching via `ask_question()`
- Supports multiple comma-separated accepted answers
- Shuffles questions and lets the user choose the question count
- Displays final score, percentage, missed questions, and a `Play again? (y/n)` loop

## Files
- `quiz.py` — Main quiz application
- `questions.txt` — Sample question bank (`question|answer` per line)

## How to Run
python quiz.py
