from .llm import chat_json

CRITERIA = ["clarity", "technical_depth", "justification", "confidence"]

SYSTEM = (
    "You are a fair but demanding evaluator of answers given in an FYP "
    "proposal defense. Judge ONLY the answer to the question asked, using "
    "the proposal as context. Score each criterion from 1 to 10: "
    "clarity (easy to follow and well structured), "
    "technical_depth (shows real technical understanding), "
    "justification (explains why, with reasons or comparison with alternatives), "
    "confidence (direct and specific, not vague or evasive). "
    "Scoring guide: 1-3 poor, 4-6 acceptable, 7-8 good, 9-10 excellent. "
    "Very short, vague or off-topic answers must score low. An answer like "
    "I do not know scores 1 or 2 on every criterion. "
    "Also give: weakness (one short sentence naming the biggest gap, or an "
    "empty string if none), followup_needed (true if the examiner should "
    "probe this answer further), topic (one or two words describing what "
    "the question was about). "
    "Return ONLY a JSON object and nothing else. Example: "
    '{"clarity": 7, "technical_depth": 5, "justification": 4, '
    '"confidence": 6, "weakness": "Did not justify the model choice", '
    '"followup_needed": true, "topic": "methodology"}'
)


def _clean(raw):
    """Validate the model output so the rest of the app can trust it."""
    scores = {}
    for c in CRITERIA:
        try:
            value = int(raw.get(c, 1))
        except (TypeError, ValueError):
            value = 1
        scores[c] = max(1, min(10, value))
    scores["weakness"] = str(raw.get("weakness", "")).strip()
    scores["followup_needed"] = bool(raw.get("followup_needed", False))
    scores["topic"] = str(raw.get("topic", "general")).strip().lower()
    scores["overall"] = round(sum(scores[c] for c in CRITERIA) / len(CRITERIA), 1)
    scores["error"] = False
    return scores


def evaluate(proposal, question, answer):
    user_message = (
        f"Student proposal:\n{proposal}\n\n"
        f"Question asked by the examiner:\n{question}\n\n"
        f"Student answer:\n{answer}\n\n"
        "Evaluate this answer and return the JSON object."
    )
    for _ in range(2):  # one retry if the call or the JSON fails
        try:
            return _clean(chat_json(SYSTEM, user_message))
        except Exception:
            continue

    # Safe fallback so the app never crashes
    fallback = {c: 5 for c in CRITERIA}
    fallback.update({
        "weakness": "Evaluation failed",
        "followup_needed": False,
        "topic": "general",
        "overall": 5.0,
        "error": True,
    })
    return fallback