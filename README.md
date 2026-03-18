# 🎮 Game Glitch Investigator: The Impossible Guesser

## 🚨 The Situation

You asked an AI to build a simple "Number Guessing Game" using Streamlit.
It wrote the code, ran away, and now the game is unplayable. 

- You can't win.
- The hints lie to you.
- The secret number seems to have commitment issues.

## 🛠️ Setup

1. Install dependencies: `pip install -r requirements.txt`
2. Run the broken app: `python -m streamlit run app.py`

## 🕵️‍♂️ Your Mission

1. **Play the game.** Open the "Developer Debug Info" tab in the app to see the secret number. Try to win.
2. **Find the State Bug.** Why does the secret number change every time you click "Submit"? Ask ChatGPT: *"How do I keep a variable from resetting in Streamlit when I click a button?"*
3. **Fix the Logic.** The hints ("Higher/Lower") are wrong. Fix them.
4. **Refactor & Test.** - Move the logic into `logic_utils.py`.
   - Run `pytest` in your terminal.
   - Keep fixing until all tests pass!

## 📝 Document Your Experience

### Purpose
A number-guessing game where players try to identify a secret number within a limited number of attempts. The difficulty setting controls both the number range (Easy: 1–20, Normal: 1–100, Hard: 1–50) and the attempt limit (Easy: 6, Normal: 8, Hard: 5). Each correct guess earns points; wrong guesses deduct points.

### Bugs Found

| # | Bug | Effect |
|---|-----|--------|
| 1 | **Backwards hints** — `check_guess` returned "📈 Go HIGHER!" when the guess was too high and "📉 Go LOWER!" when it was too low | Players were directed away from the secret number on every wrong guess, making the game unwinnable by following hints |
| 2 | **String coercion on even attempts** — `app.py` cast `secret` to `str` before calling `check_guess` on every even-numbered attempt, causing lexicographic comparison (`"9" > "50"` is `True`; `9 < 50` numerically) | Hints were randomly wrong on half of all guesses depending on the specific numbers involved |
| 3 | **Hardcoded range in UI** — the info banner always displayed "between 1 and 100" regardless of difficulty | Easy and Hard mode players were misled about the actual guess range |

### Fixes Applied

1. **Reversed the hint messages** in `check_guess` inside `logic_utils.py`: `guess > secret` now correctly returns `"Too High"` + `"📉 Go LOWER!"` and `guess < secret` returns `"Too Low"` + `"📈 Go HIGHER!"`.
2. **Removed the string coercion block** in `app.py` (the `if attempts % 2 == 0: secret = str(...)` lines). `check_guess` now always receives the raw integer secret from `st.session_state.secret`.
3. **Replaced the hardcoded range string** in `app.py` with `f"between {low} and {high}"`, where `low` and `high` come from `get_range_for_difficulty(difficulty)`.
4. **Refactored** all game logic (`get_range_for_difficulty`, `parse_guess`, `check_guess`, `update_score`) out of `app.py` and into `logic_utils.py`. `app.py` now imports from there.
5. **Added 18 pytest tests** in `tests/test_game_logic.py` with dedicated regression tests for each bug.

## 📸 Demo

![Fixed winning game](Screenshot%202026-03-18%20at%2012.38.04%20AM.png)

## 🚀 Stretch Features

- [ ] [If you choose to complete Challenge 4, insert a screenshot of your Enhanced Game UI here]
