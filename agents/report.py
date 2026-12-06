from .evaluator import CRITERIA
from .llm import chat_json

BANDS = [
    (85, "Ready", "You are ready for the defense. Keep polishing the weak spots."),
    (70, "Almost ready", "Good foundation. Fix the weak areas below and practise again."),
    (50, "Needs practice", "Practise the weak topics and run another session."),
    (0, "Needs major preparation", "Study your proposal in depth and practise answering out loud."),
]


def band_for(score):
    for threshold, label, advice in BANDS:
        if score >= threshold:
            return label, advice


def _avg(values):
    values = list(values)
    return round(sum(values) / len(values), 1) if values else 0.0


# ---------- Part 1: statistics (pure Python, exact) ----------
def compute_stats(history):
    overall10 = _avg(h["scores"]["overall"] for h in history)
    readiness = round(overall10 * 10)
    label, advice = band_for(readiness)

    by_criterion = {c: _avg(h["scores"][c] for h in history) for c in CRITERIA}

    topic_scores = {}
    examiner_scores = {}
    for h in history:
        topic_scores.setdefault(h["topic"], []).append(h["scores"]["overall"])
        examiner_scores.setdefault(h["examiner"], []).append(h["scores"]["overall"])

    ranked = sorted(history, key=lambda h: h["scores"]["overall"])
    return {
        "readiness": readiness,
        "band": label,
        "advice": advice,
        "overall10": overall10,
        "by_criterion": by_criterion,
        "by_topic": {t: _avg(v) for t, v in topic_scores.items()},
        "by_examiner": {e: _avg(v) for e, v in examiner_scores.items()},
        "weakest": ranked[:3],
        "followups": sum(1 for h in history if h.get("is_followup")),
    }


# ---------- Part 2: narrative written by the LLM ----------
NARRATIVE_SYSTEM = (
    "You write the final feedback report for a student after a mock FYP "
    "proposal defense. You receive the proposal, the transcript with scores, "
    "and the three weakest questions. Be specific, honest and encouraging, "
    "and refer to real answers from the transcript. Return ONLY a JSON "
    "object with these keys: "
    "examiner_feedback (an object with keys strict, friendly and technical; "
    "each value is 2 sentences written in that examiner voice), "
    "strengths (a list of exactly 3 short strings), "
    "weak_areas (a list of exactly 3 short strings), "
    "tips (a list with one string per weak question, in the same order, "
    "each a short outline of a better answer)."
)


def _transcript(history):
    lines = []
    for i, h in enumerate(history, 1):
        s = h["scores"]
        header = ("Q" + str(i) + " [" + h["examiner"] + ", " + h["topic"]
                  + ", overall " + str(s["overall"]) + "]")
        lines.append(header + ": " + h["question"] + "\nAnswer: " + h["answer"] + "\n")
    return "\n".join(lines)


# ---------- Part 3: cleaning with fallbacks ----------
def _clean_narrative(raw, weakest):
    fb = raw.get("examiner_feedback", {})
    if not isinstance(fb, dict):
        fb = {}
    feedback = {k: str(fb.get(k, "No feedback available."))
                for k in ["strict", "friendly", "technical"]}

    strengths = [str(x) for x in raw.get("strengths", [])][:3]
    weak_areas = [str(x) for x in raw.get("weak_areas", [])][:3]
    tips = [str(x) for x in raw.get("tips", [])]

    if not weak_areas:  # fallback built from real evaluator data
        weak_areas = [h["scores"]["weakness"] for h in weakest if h["scores"]["weakness"]]

    prepare = []
    for i, h in enumerate(weakest):
        tip = tips[i] if i < len(tips) else "Revise this topic and practise answering it out loud."
        prepare.append({"question": h["question"], "tip": tip})

    return {
        "examiner_feedback": feedback,
        "strengths": strengths,
        "weak_areas": weak_areas,
        "prepare": prepare,
    }


def build_narrative(proposal, history, stats):
    weakest = stats["weakest"]
    weak_text = "\n".join("- " + h["question"] for h in weakest)
    user_message = (
        "Proposal:\n" + proposal + "\n\nTranscript:\n" + _transcript(history)
        + "\nThe weakest questions, in order:\n" + weak_text
        + "\n\nWrite the report JSON now."
    )
    try:
        raw = chat_json(NARRATIVE_SYSTEM, user_message, temperature=0.4)
    except Exception:
        raw = {}
    return _clean_narrative(raw, weakest)


# ---------- Part 4: Markdown export ----------
def to_markdown(title, stats, narrative):
    lines = ["# FYP Defense Report: " + title, ""]
    lines.append("**Readiness score:** " + str(stats["readiness"])
                 + " / 100 (" + stats["band"] + ")")
    lines += ["", stats["advice"], "", "## Scores by criterion", ""]
    for name, value in stats["by_criterion"].items():
        lines.append("- " + name.replace("_", " ").title() + ": " + str(value) + " / 10")
    lines += ["", "## Feedback from the panel", ""]
    for kind, text in narrative["examiner_feedback"].items():
        lines += ["**" + kind.title() + ":** " + text, ""]
    lines += ["## Strengths", ""]
    lines += ["- " + s for s in narrative["strengths"]]
    lines += ["", "## Weak areas", ""]
    lines += ["- " + w for w in narrative["weak_areas"]]
    lines += ["", "## Questions to prepare", ""]
    for item in narrative["prepare"]:
        lines += ["**Q:** " + item["question"], "",
                  "*How to improve:* " + item["tip"], ""]
    return "\n".join(lines)