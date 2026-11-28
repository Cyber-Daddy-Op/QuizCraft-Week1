# QuizCraft

A Python terminal quiz application built for the SkillMe internship.

## Week 1: Terminal Quiz from a Text File
- Loads question-answer pairs from `questions.txt`
- Supports case-insensitive and whitespace-normalized answer matching
- Shuffles questions, lets players pick question count, and shows score percentage with wrong-answer review and replay

## Week 2: Decks, Classes and Saved Progress
- Organizes questions into decks (`DSA`, `Python`) in `decks.json` with typed and multiple-choice (`A/B/C/D`) questions
- Structured into modular files:
  - `models.py`: `Question`, `Deck`, and `QuizSession` classes
  - `storage.py`: JSON loading and saving for `decks.json` and `progress.json`
  - `main.py`: Main menu (`Choose deck`, `Play`, `View my stats`, `Practise mistakes`, `Quit`)
- Persists player attempts, best scores per deck, and mistake practice history across sessions in `progress.json`
- 
## Week 3 — Import Questions from a Free API
- Integrated the Open Trivia Database (`opentdb.com`) via `api.py` (`fetch_questions()`) using `requests` with query `params` and `timeout`
- Decoded HTML entities (`&quot;`, `&#039;`, etc.) with `html.unescape()` and shuffled MCQ options into `Question` objects
- Handled network errors, timeouts, and non-zero `response_code` with clear messages and fallback to local decks
- Added an **Online quiz** option in `main.py` (`QuizSession`) and saving online rounds to `decks.json` for offline play
- 
