from agents.moderator import next_step


def record(topic, overall, followup=False, is_followup=False):
    return {
        "examiner": "technical", "topic": topic, "question": "q", "answer": "a",
        "is_followup": is_followup,
        "scores": {
            "clarity": 5, "technical_depth": 3, "justification": 4, "confidence": 5,
            "overall": overall, "weakness": "No justification",
            "followup_needed": followup, "error": False,
        },
    }


def test_starts_with_first_topic():
    step = next_step([], "Normal", 6)
    assert step["topic"] == "problem and motivation"
    assert not step["is_followup"]


def test_weak_answer_triggers_followup_on_same_topic():
    h = [record("problem and motivation", 3.0, followup=True)]
    step = next_step(h, "Normal", 6)
    assert step["is_followup"]
    assert step["topic"] == "problem and motivation"
    assert step["kind"] == "technical"


def test_no_followup_chains():
    h = [record("a", 3.0, True), record("a", 3.0, True, is_followup=True)]
    assert not next_step(h, "Normal", 8)["is_followup"]


def test_difficulty_changes_behaviour():
    h = [record("problem and motivation", 5.5)]
    assert not next_step(h, "Easy", 6)["is_followup"]
    assert next_step(h, "Brutal", 6)["is_followup"]


def test_last_slot_is_never_a_followup():
    h = [record("t" + str(i), 8.0) for i in range(4)] + [record("x", 2.0, True)]
    assert not next_step(h, "Normal", 6)["is_followup"]