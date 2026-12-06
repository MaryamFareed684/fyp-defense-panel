from agents.report import compute_stats, band_for


def make(topic, examiner, overall, is_followup=False):
    return {
        "examiner": examiner, "topic": topic, "question": "Question about " + topic,
        "answer": "An answer", "is_followup": is_followup,
        "scores": {"clarity": 6, "technical_depth": 5, "justification": 4,
                   "confidence": 7, "overall": overall, "weakness": "Weak spot",
                   "followup_needed": False, "error": False},
    }


history = [
    make("problem", "friendly", 8.0),
    make("methodology", "technical", 6.0),
    make("novelty", "strict", 4.0),
    make("novelty", "strict", 5.0, is_followup=True),
]

stats = compute_stats(history)
print(stats["readiness"], stats["band"], stats["by_topic"], stats["followups"])

assert stats["readiness"] == 58  # average 5.75 -> rounds to 58
assert stats["band"] == "Needs practice"
assert stats["followups"] == 1
assert stats["weakest"][0]["topic"] == "novelty"
assert band_for(85)[0] == "Ready"
assert band_for(49)[0] == "Needs major preparation"
print("Report statistics tests passed")