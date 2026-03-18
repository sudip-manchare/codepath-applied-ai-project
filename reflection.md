# 💭 Reflection: Game Glitch Investigator

Answer each question in 3 to 5 sentences. Be specific and honest about what actually happened while you worked. This is about your process, not trying to sound perfect.

## 1. What was broken when you started?

The first time the game ran, it appeared to work but the hints were actively misleading — guessing too high would tell you to "Go HIGHER!", sending you in the wrong direction every single time. The info banner always displayed "between 1 and 100" regardless of difficulty, so Easy mode players had no idea their real range was 1–20. Additionally, on every even-numbered attempt the secret number was secretly cast to a string internally, causing comparisons like `"9" > "50"` to return `True` due to lexicographic ordering, producing random wrong hints.

**Concrete bugs noticed at the start:**
- Hints were backwards: "Too High" said "📈 Go HIGHER!" instead of "📉 Go LOWER!"
- Even-numbered attempts used string comparison for the secret, so `check_guess(9, "50")` returned "Too High" instead of "Too Low"
- The sidebar showed the correct difficulty range but the game info banner always hardcoded "1 and 100"

---

## 2. How did you use AI as a teammate?

Claude Code (claude-sonnet-4-6) was used to read all the source files, identify bugs across `app.py` and `logic_utils.py`, write the fixes, generate pytest cases, and fill in this reflection. An example of a correct AI suggestion: identifying that the string-coercion on even attempts (`secret = str(st.session_state.secret)`) was an intentional-looking but logic-breaking line — verified by tracing the call `check_guess(9, "50")` through the TypeError fallback where `"9" > "50"` is `True` in Python. An example where the AI needed careful review: the `update_score` function had an odd even/odd parity rule for "Too High" guesses (adding +5 on even attempts); the AI simplified this to a flat -5 penalty, which is more correct but changed existing game behavior that could have been intentional.

---

## 3. Debugging and testing your fixes

A fix was considered verified when (a) the logic could be traced manually through the function for a known input/output pair, and (b) a pytest test exercised the exact scenario that was previously broken. For Bug 1, `test_hints_not_backwards` explicitly checks that `check_guess(99, 1)` returns a message containing "LOWER" — the precise failure mode of the original code. For Bug 2, `test_no_string_comparison_for_single_digit_vs_two_digit` uses the input pair (9, 50) where lexicographic and numeric orderings diverge, catching the exact class of error the string coercion caused. AI helped design the regression tests by reasoning about which numeric inputs expose the lexicographic-vs-numeric divergence most clearly (single-digit vs two-digit numbers).

---

## 4. What did you learn about Streamlit and state?

In the original app the secret number *appeared* stable but was actually regenerated from `random.randint` on every rerun because it was not protected by a `session_state` guard — once the guard `if "secret" not in st.session_state` was in place the number became stable. Streamlit "reruns" the entire Python script from top to bottom on every user interaction (button click, text input change, selectbox change), which means any variable not stored in `st.session_state` is reset to a fresh value on each interaction. Think of it like a web server that tears down and rebuilds the entire page on every request — `session_state` is the cookie that lets data survive across those rebuilds. The fix that gave the game a stable secret was ensuring `st.session_state.secret` is only assigned once (when the key is absent) and preserved through every subsequent rerun.

---

## 5. Looking ahead: your developer habits

One habit worth reusing is writing a *regression test for each bug immediately after finding it* — before touching the fix — so the test is red first and green after, confirming the fix actually addresses the root cause rather than masking it. Next time working with AI on a coding task, it would be better to ask the AI to explain *why* it believes something is a bug (not just that it is) before accepting the suggestion, especially for subtle cases like the even/odd parity scoring rule that looked buggy but might have been intentional design. This project reinforced that AI-generated code can be syntactically perfect and still be semantically wrong in ways that require careful human reasoning to detect — the string-coercion sabotage was one line that passed a quick visual scan but broke the game for half of all guesses.
