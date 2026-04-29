import os
import logging

try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:
    pass


SYSTEM_INSTRUCTIONS = """
You are the AI debugging coach inside Game Glitch Investigator.
Help a beginning developer understand a bug without doing all of the thinking
for them. Be concise, concrete, and test-minded.
Always include a confidence score from 0.0 to 1.0 and explain what would make
the answer more reliable.
"""

REQUIRED_REPORT_SECTIONS = [
    "Likely bug type",
    "Confidence score",
    "Why it might happen",
    "Where to inspect",
    "Step-by-step debugging plan",
    "Suggested test",
]


def get_logger():
    """Create a small file logger for AI reliability and failure events."""
    logger = logging.getLogger("ai_debugger")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        log_path = os.getenv("AI_DEBUGGER_LOG", "ai_debugger.log")
        handler = logging.FileHandler(log_path)
        handler.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)s %(message)s")
        )
        logger.addHandler(handler)

    return logger


def log_debug_event(event: str, **details):
    """Record what path the AI used and what failed, without storing secrets."""
    safe_details = {
        key: value
        for key, value in details.items()
        if "key" not in key.lower() and "token" not in key.lower()
    }
    get_logger().info("%s %s", event, safe_details)


def retrieve_project_context():
    """Return compact project facts the AI coach can use as grounding context."""
    return {
        "app": "Streamlit number guessing game",
        "logic_module": "logic_utils.py",
        "tests": "tests/test_game_logic.py",
        "known_components": [
            "parse_guess validates user input",
            "check_guess compares a guess to the secret number",
            "update_score applies win and wrong-guess scoring",
            "get_range_for_difficulty maps difficulty to number range",
        ],
    }


def classify_bug(report_text: str):
    """Classify the likely bug category from a user report."""
    text = report_text.lower()

    if any(word in text for word in ["higher", "lower", "hint", "too high", "too low"]):
        return "logic bug"
    if any(word in text for word in ["reset", "rerun", "session", "state", "changes every"]):
        return "state bug"
    if any(word in text for word in ["test", "assert", "pytest", "failed", "failure"]):
        return "test failure"
    if any(word in text for word in ["valueerror", "typeerror", "traceback", "exception"]):
        return "runtime error"
    if any(word in text for word in ["score", "points", "penalty"]):
        return "scoring bug"

    return "unknown bug"


def confidence_for_category(category: str):
    """Return a simple confidence score for the rule-based classifier."""
    confidence_map = {
        "logic bug": 0.86,
        "state bug": 0.84,
        "test failure": 0.80,
        "runtime error": 0.78,
        "scoring bug": 0.82,
        "unknown bug": 0.45,
    }
    return confidence_map.get(category, 0.45)


def evaluate_report_reliability(report_text: str):
    """
    Check whether the AI output contains the required report sections.

    This is a lightweight automated evaluator: it cannot prove the advice is
    correct, but it catches incomplete or poorly formatted AI output.
    """
    missing = [
        section
        for section in REQUIRED_REPORT_SECTIONS
        if section.lower() not in report_text.lower()
    ]
    return {
        "passed": not missing,
        "missing_sections": missing,
        "score": round((len(REQUIRED_REPORT_SECTIONS) - len(missing)) / len(REQUIRED_REPORT_SECTIONS), 2),
    }


def build_debug_prompt(user_report: str):
    """Build the prompt sent to the AI model."""
    context = retrieve_project_context()
    category = classify_bug(user_report)
    components = "\n".join(f"- {item}" for item in context["known_components"])

    return f"""
Project: {context["app"]}
Important files:
- {context["logic_module"]}
- {context["tests"]}

Known components:
{components}

Likely category: {category}

Student report:
{user_report}

Return a short debugging report with these headings:
1. Likely bug type
2. Confidence score
3. Why it might happen
4. Where to inspect
5. Step-by-step debugging plan
6. Suggested test

The confidence score should be a number from 0.0 to 1.0. Mention that the
student should verify the advice with pytest or a human review.
"""


def generate_local_debug_report(user_report: str):
    """Fallback report used when no live AI provider is configured."""
    category = classify_bug(user_report)
    confidence = confidence_for_category(category)

    inspect_map = {
        "logic bug": "Start in check_guess inside logic_utils.py.",
        "state bug": "Start in app.py where st.session_state is initialized and updated.",
        "test failure": "Start with the failing pytest name, then inspect the function it covers.",
        "runtime error": "Start with the final line of the traceback, then work upward.",
        "scoring bug": "Start in update_score inside logic_utils.py.",
        "unknown bug": "Start by reproducing the issue, then narrow it to app.py or logic_utils.py.",
    }

    return f"""### 1. Likely bug type
{category.title()}

### 2. Confidence score
{confidence:.2f}

This score is based on keyword evidence in the report. It becomes more reliable when the student provides the exact input, expected behavior, actual behavior, and any failing pytest output.

### 3. Why it might happen
The report points to behavior that should be controlled by one small part of the game logic. The fastest path is to isolate that behavior from the Streamlit UI and test it directly.

### 4. Where to inspect
{inspect_map[category]}

### 5. Step-by-step debugging plan
1. Reproduce the issue with one specific input.
2. Identify the function responsible for that behavior.
3. Add or run a pytest case that captures the expected result.
4. Fix the smallest piece of logic needed.
5. Run the full test suite again.

### 6. Suggested test
Write a focused test in `tests/test_game_logic.py` that names the bug clearly and checks the expected outcome."""


def get_ai_provider_config():
    """Choose OpenRouter when available, otherwise fall back to OpenAI."""
    openrouter_key = os.getenv("OPENROUTER_API_KEY")
    if openrouter_key:
        return {
            "provider": "openrouter",
            "api_key": openrouter_key,
            "base_url": os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
            "model": os.getenv("OPENROUTER_MODEL", "openai/gpt-oss-20b:free"),
        }

    openai_key = os.getenv("OPENAI_API_KEY")
    if openai_key:
        return {
            "provider": "openai",
            "api_key": openai_key,
            "base_url": None,
            "model": os.getenv("OPENAI_MODEL", "gpt-5-mini"),
        }

    return None


def generate_ai_debug_report(user_report: str):
    """
    Generate a debugging report with OpenAI when configured.

    Falls back to a local structured report so the app remains useful without
    network access or API credentials.
    """
    if not user_report.strip():
        return "Describe the bug, failed test, or confusing behavior first."

    config = get_ai_provider_config()
    if not config:
        report = generate_local_debug_report(user_report)
        reliability = evaluate_report_reliability(report)
        log_debug_event("local_fallback_used", reliability=reliability)
        return report

    try:
        from openai import OpenAI

        client_kwargs = {"api_key": config["api_key"]}
        if config["base_url"]:
            client_kwargs["base_url"] = config["base_url"]
        client = OpenAI(**client_kwargs)

        if config["provider"] == "openrouter":
            response = client.chat.completions.create(
                model=config["model"],
                messages=[
                    {"role": "system", "content": SYSTEM_INSTRUCTIONS},
                    {"role": "user", "content": build_debug_prompt(user_report)},
                ],
            )
            report = response.choices[0].message.content
        else:
            response = client.responses.create(
                model=config["model"],
                instructions=SYSTEM_INSTRUCTIONS,
                input=build_debug_prompt(user_report),
            )
            report = response.output_text

        reliability = evaluate_report_reliability(report)
        log_debug_event(
            "live_ai_report_generated",
            provider=config["provider"],
            model=config["model"],
            reliability=reliability,
        )

        if not reliability["passed"]:
            return (
                f"{report}\n\n"
                f"### Reliability check\n"
                f"Automated check score: {reliability['score']:.2f}. "
                f"Missing sections: {', '.join(reliability['missing_sections'])}."
            )

        return report
    except Exception as exc:
        fallback = generate_local_debug_report(user_report)
        reliability = evaluate_report_reliability(fallback)
        log_debug_event(
            "live_ai_error",
            provider=config["provider"],
            model=config["model"],
            error=str(exc),
            reliability=reliability,
        )
        return (
            f"{fallback}\n\n"
            f"_Live AI call was unavailable, so this report used the local fallback. "
            f"Reason: {exc}_"
        )
