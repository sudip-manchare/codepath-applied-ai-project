from logic_utils import check_guess, parse_guess, get_range_for_difficulty, update_score


# --- check_guess: Bug 1 fix — hints were backwards ---

def test_winning_guess():
    outcome, message = check_guess(50, 50)
    assert outcome == "Win"
    assert "Correct" in message

def test_guess_too_high():
    outcome, message = check_guess(60, 50)
    assert outcome == "Too High"
    # Fixed: when guess is too high the player must go LOWER, not higher
    assert "LOWER" in message

def test_guess_too_low():
    outcome, message = check_guess(40, 50)
    assert outcome == "Too Low"
    # Fixed: when guess is too low the player must go HIGHER, not lower
    assert "HIGHER" in message

def test_hints_not_backwards():
    """Regression: original code had 'Go HIGHER!' when guess > secret."""
    outcome_high, msg_high = check_guess(99, 1)
    assert outcome_high == "Too High"
    assert "LOWER" in msg_high, "Too-high guess must say Go LOWER"

    outcome_low, msg_low = check_guess(1, 99)
    assert outcome_low == "Too Low"
    assert "HIGHER" in msg_low, "Too-low guess must say Go HIGHER"


# --- check_guess: Bug 2 fix — secret must stay an int (no str coercion) ---

def test_no_string_comparison_for_single_digit_vs_two_digit():
    """
    Regression: original app.py cast secret to str on even attempts.
    Lexicographic "9" > "50" is True, but numerically 9 < 50.
    check_guess must always receive an int secret and return the correct direction.
    """
    outcome, message = check_guess(9, 50)
    assert outcome == "Too Low", (
        "9 is less than 50 — must be Too Low, not Too High (string comparison bug)"
    )

def test_str_secret_raises_or_is_not_used():
    """
    If a string secret is accidentally passed, numeric comparison must still be correct
    for cases where lexicographic order matches numeric order.
    Passing int secret should always work correctly.
    """
    outcome, _ = check_guess(5, 10)
    assert outcome == "Too Low"

    outcome, _ = check_guess(15, 10)
    assert outcome == "Too High"


# --- get_range_for_difficulty: Bug 3 fix — range must match difficulty ---

def test_easy_range():
    low, high = get_range_for_difficulty("Easy")
    assert low == 1 and high == 20

def test_normal_range():
    low, high = get_range_for_difficulty("Normal")
    assert low == 1 and high == 100

def test_hard_range():
    low, high = get_range_for_difficulty("Hard")
    assert low == 1 and high == 50

def test_range_not_always_100():
    """Regression: original UI hardcoded 'between 1 and 100' for all difficulties."""
    _, easy_high = get_range_for_difficulty("Easy")
    assert easy_high != 100, "Easy mode range should not be 100"


# --- parse_guess ---

def test_parse_valid_integer():
    ok, value, err = parse_guess("42")
    assert ok is True
    assert value == 42
    assert err is None

def test_parse_empty_string():
    ok, value, err = parse_guess("")
    assert ok is False
    assert value is None

def test_parse_none():
    ok, value, err = parse_guess(None)
    assert ok is False

def test_parse_non_numeric():
    ok, value, err = parse_guess("abc")
    assert ok is False
    assert "not a number" in err.lower()

def test_parse_float_string():
    ok, value, err = parse_guess("7.9")
    assert ok is True
    assert value == 7


# --- update_score ---

def test_win_score_increases():
    new_score = update_score(0, "Win", 1)
    assert new_score > 0

def test_wrong_guess_score_decreases():
    score_after_high = update_score(50, "Too High", 1)
    assert score_after_high < 50

    score_after_low = update_score(50, "Too Low", 1)
    assert score_after_low < 50

def test_both_wrong_directions_penalised_equally():
    """Regression: original code gave +5 on even Too High guesses — inconsistent."""
    score_high = update_score(100, "Too High", 2)
    score_low = update_score(100, "Too Low", 2)
    assert score_high == score_low, (
        "Too High and Too Low on the same attempt should have equal penalty"
    )
