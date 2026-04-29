# Game Glitch Investigator: AI Debugging Coach

## Original Project From Modules 1-3

The original project was **Game Glitch Investigator: The Impossible Guesser**, a Streamlit number-guessing game built to help students investigate bugs in AI-generated code. Its original goal was to let a player guess a secret number across Easy, Normal, and Hard modes while practicing debugging skills around state, conditionals, scoring, and tests. The project included a playable game, a separated logic module, and pytest coverage for fixed bugs such as backwards hints, incorrect type handling, and misleading difficulty ranges.

## Title and Summary

**Game Glitch Investigator: AI Debugging Coach** extends the original guessing game with an AI-powered debugging assistant. A student can paste confusing game behavior, a traceback, or a failed test message, and the app returns a structured debugging report with the likely bug type, where to inspect, a step-by-step plan, and a suggested test.

This matters because debugging is not just about getting the answer. The project uses AI as a coach that helps students slow down, classify the problem, inspect the right part of the code, and verify their fix with tests.

## Architecture Overview

![System diagram](assets/system_diagram.svg)

The system starts with a human student or player entering a bug report into the Streamlit app. The app sends that report to a small retriever-style helper that adds project context, such as the important files, known logic functions, and test location. The AI debugging agent then produces a glitch report, and the result is checked by both a human reviewer and pytest-based testing before the student trusts the fix.

Main data flow:

1. Human input: bug description, traceback, or failed test.
2. Streamlit UI: collects the input through the AI Glitch Report panel.
3. Retriever/context builder: adds facts about `app.py`, `logic_utils.py`, and `tests/test_game_logic.py`.
4. AI debugging agent: classifies the issue and creates a debugging plan.
5. Output: a readable report with likely cause, inspection target, steps, and a suggested test.
6. Human and testing checks: the student reviews the AI advice and uses pytest to confirm the code behavior.

## Required Files and Assets

This repository includes the required project materials:

- Functional code: `app.py`, `ai_debugger.py`, and `logic_utils.py`
- Comprehensive documentation: `README.md`
- Model and reflection documentation: `model_card.md`
- System architecture diagram: `assets/system_diagram.svg`
- Diagram source notes: `assets/system_diagram.md`
- Demo screenshot: `assets/demo_screenshot.png`

All images and diagrams are stored in the dedicated `assets` folder.

## Setup Instructions

1. Clone or open this project folder.

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Optional: configure a live OpenRouter or OpenAI API key.

```bash
cp .env.example .env
```

Then edit `.env` and add your OpenRouter key:

```text
OPENROUTER_API_KEY=your_openrouter_key_here
OPENROUTER_MODEL=openai/gpt-oss-20b:free
```

If no API key is configured, the app still works with a local fallback debugging coach. The OpenRouter path uses the OpenAI-compatible client with `https://openrouter.ai/api/v1` as the base URL.

4. Run the Streamlit app:

```bash
python3 -m streamlit run app.py
```

5. Open the local URL shown in the terminal, usually:

```text
http://localhost:8501
```

6. Run the tests:

```bash
pytest
```

## Sample Interactions

### Example 1: Backwards Hint Bug

Input:

```text
The hint says go higher after my guess is already above the secret number.
```

AI output:

```text
Likely bug type: Logic Bug

Confidence score: 0.86

This score is based on keyword evidence in the report. It becomes more reliable when the student provides the exact input, expected behavior, actual behavior, and any failing pytest output.

Why it might happen:
The report points to behavior that should be controlled by one small part of the game logic. The fastest path is to isolate that behavior from the Streamlit UI and test it directly.

Where to inspect:
Start in check_guess inside logic_utils.py.

Step-by-step debugging plan:
1. Reproduce the issue with one specific input.
2. Identify the function responsible for that behavior.
3. Add or run a pytest case that captures the expected result.
4. Fix the smallest piece of logic needed.
5. Run the full test suite again.

Suggested test:
Write a focused test in tests/test_game_logic.py that names the bug clearly and checks the expected outcome.
```

### Example 2: Streamlit State Bug

Input:

```text
The secret number changes every time I press Submit Guess in Streamlit.
```

AI output:

```text
Likely bug type: State Bug

Confidence score: 0.84

This score is based on keyword evidence in the report. It becomes more reliable when the student provides the exact input, expected behavior, actual behavior, and any failing pytest output.

Why it might happen:
The report points to behavior that should be controlled by one small part of the game logic. The fastest path is to isolate that behavior from the Streamlit UI and test it directly.

Where to inspect:
Start in app.py where st.session_state is initialized and updated.

Step-by-step debugging plan:
1. Reproduce the issue with one specific input.
2. Identify the function responsible for that behavior.
3. Add or run a pytest case that captures the expected result.
4. Fix the smallest piece of logic needed.
5. Run the full test suite again.

Suggested test:
Write a focused test in tests/test_game_logic.py that names the bug clearly and checks the expected outcome.
```

### Example 3: Failed Scoring Test

Input:

```text
pytest failed for update_score when a wrong guess should subtract points.
```

AI output:

```text
Likely bug type: Test Failure

Confidence score: 0.80

This score is based on keyword evidence in the report. It becomes more reliable when the student provides the exact input, expected behavior, actual behavior, and any failing pytest output.

Why it might happen:
The report points to behavior that should be controlled by one small part of the game logic. The fastest path is to isolate that behavior from the Streamlit UI and test it directly.

Where to inspect:
Start with the failing pytest name, then inspect the function it covers.

Step-by-step debugging plan:
1. Reproduce the issue with one specific input.
2. Identify the function responsible for that behavior.
3. Add or run a pytest case that captures the expected result.
4. Fix the smallest piece of logic needed.
5. Run the full test suite again.

Suggested test:
Write a focused test in tests/test_game_logic.py that names the bug clearly and checks the expected outcome.
```

## Design Decisions

The AI feature was built as a debugging coach instead of a general chatbot because the original project is about investigating broken game logic. Keeping the assistant focused makes the output easier to test, easier to explain, and more useful for a beginner who needs a path through the bug instead of a long conversation.

The project separates the AI helper into `ai_debugger.py` so the Streamlit app stays readable. The helper includes a lightweight retriever, bug classifier, confidence scoring, prompt builder, OpenRouter/OpenAI model path, logging, automated report checks, and local fallback. The main trade-off is that the offline fallback is simpler than a real model response, but it makes the project reliable in classrooms or demos where API keys and network access may not be available.

The game logic remains in `logic_utils.py` because pure functions are easier to test than Streamlit UI code. This keeps the main learning loop clear: find the bug, isolate the logic, write or run a test, fix the function, and verify the result.

## Reliability and Testing Summary

The pytest suite covers the original game logic and the new AI debugging helper. The game tests check winning guesses, too-high and too-low hints, difficulty ranges, input parsing, scoring behavior, and regression cases for the original bugs. The AI helper tests check classification, confidence scoring, report completeness, OpenRouter configuration, and the local fallback.

Reliability measures:

- Automated tests verify core game behavior and AI helper functions.
- Confidence scoring gives every local report a 0.0 to 1.0 confidence estimate.
- Automated report evaluation checks whether the AI output includes all required sections.
- Logging records whether the app used OpenRouter, OpenAI, local fallback, or hit an error. Logs are written to `ai_debugger.log` by default.
- Human evaluation remains part of the workflow because the student must review the AI advice and confirm it with pytest.

Live test results from OpenRouter:

| Test | Result |
|---|---|
| Unit test suite | `24 passed` |
| Provider config check | Detected `openrouter` with model `openai/gpt-oss-20b:free` |
| Live case 1: backwards hint bug | Reliability evaluator passed with score `1.0`; no missing sections |
| Live case 2: failed `update_score` test | Reliability evaluator passed with score `1.0`; no missing sections |
| Error handling check | When the `openai` package was missing and when sandbox networking blocked the request, the app logged the error and returned the local fallback report instead of crashing |

Sample live model result summary:

- For the backwards hint bug, the model classified the problem as a logic bug with confidence `0.92`, pointed to the hint comparison logic, and recommended inspecting `logic_utils.py`.
- For the failed scoring test, the model classified the problem as an `update_score` logic error with confidence `0.78`, recommended running a targeted pytest command, and suggested inspecting the scoring branch for wrong guesses.

What worked:

- Moving logic into `logic_utils.py` made the game behavior easy to test.
- Adding `pytest.ini` made imports stable when running tests from the project root.
- The local AI fallback kept the app functional even without a live API key.
- Adding confidence scoring and report checks made the AI output easier to judge.

What did not work immediately:

- Pytest initially failed to import `logic_utils.py` because the project root was not on the Python path during test collection. Adding `pytest.ini` fixed this.
- A live AI call depends on `OPENROUTER_API_KEY` or `OPENAI_API_KEY`, so the app needs a fallback for environments without credentials.
- A confidence score is helpful, but it is not proof by itself. It has to be paired with tests and human review.

What I learned:

- AI output still needs human review and test verification.
- A useful AI feature should match the project purpose instead of being added only for novelty.
- Small, focused tests make debugging faster and make AI suggestions easier to evaluate.

## Reflection

This project taught me that AI is most helpful when it supports a clear problem-solving process. The assistant does not replace debugging; it helps organize the first few steps, point attention toward the right file, and remind the developer to verify the result with tests.

It also showed that building with AI requires boundaries. A broad chatbot could answer many things, but a focused debugging coach is easier to trust because it knows the project context and produces outputs that can be checked. The best version of this project uses AI, human judgment, and automated tests together instead of treating any one of them as enough on its own.

## Responsible AI Reflection

This system has limitations and possible biases. The local fallback uses keyword rules, so it can over-focus on obvious words like "hint," "state," or "pytest" and miss a deeper cause. The live model can also sound confident even when it has not actually run the code. Because the assistant is designed around this one Streamlit game, it may give weaker advice for bugs outside the project structure.

The AI could be misused if someone treated its debugging report as automatically correct, copied fixes without understanding them, or used it to generate code for a different assignment without doing the learning work. To reduce that risk, the app frames the AI as a coach, includes confidence scoring, logs failures, recommends pytest checks, and keeps human review as part of the workflow. The goal is to support reasoning, not replace it.

What surprised me while testing reliability was that "working" output was not enough. A report could look helpful but still be incomplete, so adding an automated section check made the AI easier to evaluate. I also learned that confidence scores are useful only when they are treated as signals, not guarantees.

My collaboration with AI during this project was useful because it helped identify a direction that fit the original game: an AI debugging coach instead of an unrelated summarizer. One helpful suggestion was to keep the AI feature focused on classifying bugs, explaining likely causes, and suggesting tests. One flawed suggestion was assuming the test suite would import project files correctly in every environment; pytest initially failed because `logic_utils.py` was not on the Python path, so I had to add `pytest.ini` and verify the fix by rerunning the tests.
