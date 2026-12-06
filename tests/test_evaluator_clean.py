from agents.evaluator import _clean


def test_scores_are_clamped_to_1_10():
    raw = {"clarity": 15, "technical_depth": -3, "justification": "abc", "confidence": 7}
    s = _clean(raw)
    assert s["clarity"] == 10
    assert s["technical_depth"] == 1
    assert s["justification"] == 1
    assert s["confidence"] == 7


def test_missing_fields_get_safe_defaults():
    s = _clean({})
    assert s["overall"] == 1.0
    assert s["followup_needed"] is False
    assert s["weakness"] == ""
    assert s["error"] is False