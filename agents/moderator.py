# (topic, default examiner) in the order we want them covered
TOPICS = [
    ("problem and motivation", "friendly"),
    ("methodology and architecture", "technical"),
    ("novelty and research gap", "strict"),
    ("security and risks", "technical"),
    ("evaluation and metrics", "strict"),
    ("scalability and deployment", "technical"),
    ("future work and impact", "friendly"),
    ("limitations", "strict"),
]

DIFFICULTY_RULES = {
    "Easy": {"followup_below": 4.0, "max_followups": 1},
    "Normal": {"followup_below": 6.0, "max_followups": 2},
    "Brutal": {"followup_below": 7.5, "max_followups": 3},
}

CRITERIA = ["clarity", "technical_depth", "justification", "confidence"]

# Which examiner should probe which weakness
EXAMINER_FOR_WEAKNESS = {
    "technical_depth": "technical",
    "justification": "strict",
    "clarity": "friendly",
    "confidence": "strict",
}


def _weakest_criterion(scores):
    return min(CRITERIA, key=lambda c: scores[c])


def _wants_followup(record, followups_used, slots_left, rules):
    scores = record["scores"]
    if scores.get("error"):
        return False  # evaluation failed, do not react to fake scores
    if record.get("is_followup"):
        return False  # never chain follow-ups
    if followups_used >= rules["max_followups"]:
        return False  # quota used up
    if slots_left <= 1:
        return False  # keep the last slot for a new topic
    return scores["followup_needed"] or scores["overall"] < rules["followup_below"]


def next_step(history, difficulty, max_questions):
    rules = DIFFICULTY_RULES.get(difficulty, DIFFICULTY_RULES["Normal"])
    followups_used = sum(1 for h in history if h.get("is_followup"))
    slots_left = max_questions - len(history)

    # 1. Follow-up on a weak answer?
    if history and _wants_followup(history[-1], followups_used, slots_left, rules):
        last = history[-1]
        weakest = _weakest_criterion(last["scores"])
        return {
            "kind": EXAMINER_FOR_WEAKNESS[weakest],
            "topic": last["topic"],
            "weakness": last["scores"]["weakness"] or "the answer was too vague",
            "last_answer": last["answer"],
            "is_followup": True,
        }

    # 2. Otherwise: the first topic not covered yet
    done = {h["topic"] for h in history if not h.get("is_followup")}
    for topic, kind in TOPICS:
        if topic not in done:
            return {
                "kind": kind,
                "topic": topic,
                "weakness": None,
                "last_answer": None,
                "is_followup": False,
            }

    # 3. Safety net: every topic is covered
    return {
        "kind": "friendly",
        "topic": "overall project impact",
        "weakness": None,
        "last_answer": None,
        "is_followup": False,
    }