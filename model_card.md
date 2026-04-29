# Model Card: Game Glitch Investigator AI Debugging Coach

## Model and System Overview

This project uses an AI debugging coach inside **Game Glitch Investigator: AI Debugging Coach**, which extends the original Modules 1-3 project, **Game Glitch Investigator: The Impossible Guesser**. The original project was a Streamlit number-guessing game designed to teach debugging by finding and fixing broken game logic.

The AI system helps a student analyze bug reports, tracebacks, or failed pytest messages. It classifies the likely bug type, gives a confidence score, points to the most relevant file or function, suggests a step-by-step debugging plan, and recommends a test to verify the fix.

The live model path is configured for OpenRouter using:

```text
openai/gpt-oss-20b:free
```

If no API key is available, or if the live request fails, the app uses a local fallback coach so the project remains functional.

## Intended Use

The system is intended for beginner-friendly debugging support in this specific Streamlit game project. It should be used to help students reason through bugs, not to replace their own testing, code reading, or reflection.

Good uses include:

- Classifying whether a bug looks like a logic, state, runtime, scoring, or test failure.
- Suggesting where to inspect in `app.py`, `logic_utils.py`, or `tests/test_game_logic.py`.
- Creating a short debugging plan.
- Recommending a pytest case to verify expected behavior.

## Limitations and Biases

The system has several limitations. The local fallback uses keyword rules, so it may over-focus on obvious words such as "hint," "state," "pytest," or "score" and miss a deeper root cause. The live model can also produce advice that sounds confident even when it has not actually run the code.

The system is biased toward the structure of this project. It assumes a Streamlit UI, a `logic_utils.py` file, and pytest-based tests. If a user pastes a bug from a different project, the assistant may still try to force the answer into this project layout.

The confidence score is a helpful signal, but it is not proof. A high score means the report matched recognizable patterns and required sections, not that the suggested fix is guaranteed to be correct.

## Misuse Risks and Mitigations

The AI could be misused if someone treats its output as automatically correct, copies suggested fixes without understanding them, or uses it to complete debugging work without learning the reasoning process. It could also be misused as a general coding assistant outside the intended project context, where its assumptions may be wrong.

Mitigations built into the project:

- The assistant is framed as a debugging coach, not an automatic fixer.
- Reports include confidence scores instead of pretending certainty.
- Reports recommend tests so advice can be verified.
- Automated report evaluation checks whether required sections are present.
- Logging records provider failures and fallback behavior.
- Human review is included in the project workflow.

## Reliability and Testing Results

The project includes automated tests for both the original game logic and the AI helper functions.

Current test result:

```text
24 passed
```

Tested areas:

- Correct win, too-high, and too-low behavior.
- Regression coverage for backwards hints.
- Input parsing for valid, empty, missing, non-numeric, and float-like inputs.
- Difficulty ranges for Easy, Normal, and Hard.
- Scoring behavior for wins and wrong guesses.
- AI bug classification.
- AI confidence scoring.
- AI report completeness evaluation.
- OpenRouter configuration detection.

Live OpenRouter test results:

| Test | Result |
|---|---|
| Provider config | Detected `openrouter` |
| Model | `openai/gpt-oss-20b:free` |
| Backwards hint bug prompt | Passed report completeness check with score `1.0` |
| Failed `update_score` prompt | Passed report completeness check with score `1.0` |
| Missing dependency / blocked network cases | Logged errors and returned fallback output instead of crashing |

What surprised me while testing reliability was that an output can look useful but still need measurable checks. The automated section evaluator helped reveal whether the AI actually produced all required parts of the debugging report. I also learned that provider integration needs its own testing because the key can be configured correctly while the environment still fails because of missing packages or network restrictions.

## Human Evaluation

Human review is still required. The student should compare the AI output against the actual code, decide whether the suggested file and function make sense, and confirm the result by running pytest. The AI is useful for narrowing attention, but the final judgment should come from code behavior and tests.

## AI Collaboration Reflection

AI was helpful during this project because it suggested a direction that matched the original work: turning the broken guessing game into an AI debugging coach. That was stronger than adding an unrelated summarizer because it supported the original learning goal of investigating bugs.

One helpful AI suggestion was to make the assistant classify bugs, explain likely causes, and suggest tests. That shaped the project into something measurable and useful.

One flawed or incorrect AI suggestion was assuming the test suite would import project files correctly in every environment. Pytest initially failed because `logic_utils.py` was not on the Python path during collection. The fix was to add `pytest.ini`, rerun the tests, and verify that all imports worked.

## Responsible Use Statement

This project uses AI as a support tool for debugging and learning. Its output should be treated as a starting point for investigation, not as final truth. Responsible use means checking AI advice against the code, running tests, and reflecting on whether the explanation actually matches the observed behavior.
