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


# 1. Empty history: start with the first topic
step = next_step([], "Normal", 6)
assert step["topic"] == "problem and motivation" and not step["is_followup"]

# 2. Weak answer: follow-up on the same topic, by the technical examiner
h = [record("problem and motivation", 3.0, followup=True)]
step = next_step(h, "Normal", 6)
assert step["is_followup"] and step["topic"] == "problem and motivation"
assert step["kind"] == "technical"  # technical_depth is the weakest score

# 3. After a follow-up: move on, never chain
h.append(record("problem and motivation", 3.0, followup=True, is_followup=True))
step = next_step(h, "Normal", 6)
assert not step["is_followup"] and step["topic"] == "methodology and architecture"

# 4. Strong answer: next topic
h = [record("problem and motivation", 8.5)]
assert not next_step(h, "Normal", 6)["is_followup"]

# 5. Difficulty changes behaviour (overall 5.5)
h = [record("problem and motivation", 5.5)]
assert not next_step(h, "Easy", 6)["is_followup"]
assert next_step(h, "Brutal", 6)["is_followup"]

# 6. Last slot is never a follow-up
h = [record("t" + str(i), 8.0) for i in range(4)] + [record("x", 2.0, followup=True)]
assert not next_step(h, "Normal", 6)["is_followup"]

# 7. Quota: after 2 follow-ups, Normal stops following up
h = [
    record("a", 3.0, True), record("a", 3.0, True, is_followup=True),
    record("b", 3.0, True), record("b", 3.0, True, is_followup=True),
    record("c", 3.0, True),
]
assert not next_step(h, "Normal", 10)["is_followup"]

print("All moderator tests passed")