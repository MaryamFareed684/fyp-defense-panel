from agents.report import compute_stats, band_for


def make(topic, examiner, overall, is_followup=False):
    return {
        "examiner": examiner, "topic": topic, "question": "Question about " + topic,
        "answer": "An answer", "is_followup": is_followup,
        "scores": {"clarity": 6, "technical_depth": 5, "justification": 4,
                   "confidence": 7, "overall": overall, "weakness": "Weak spot",
                   "followup_needed": False, "error": False},
    }


def test_readiness_is_average_times_ten():
    stats = compute_stats([make("a", "strict", 8.0), make("b", "technical", 6.0)])
    assert stats["readiness"] == 70
    assert stats["band"] == "Almost ready"


def test_band_boundaries():
    assert band_for(85)[0] == "Ready"
    assert band_for(84)[0] == "Almost ready"
    assert band_for(50)[0] == "Needs practice"
    assert band_for(49)[0] == "Needs major preparation"


def test_followups_are_counted_and_weakest_is_first():
    h = [make("a", "strict", 8.0), make("b", "strict", 3.0, is_followup=True)]
    stats = compute_stats(h)
    assert stats["followups"] == 1
    assert stats["weakest"][0]["topic"] == "b"