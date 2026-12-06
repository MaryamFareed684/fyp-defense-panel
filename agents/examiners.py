from .llm import chat

RULES = (
    "Ask exactly ONE question. Do not answer it yourself. "
    "Do not repeat any earlier question. Keep it under 40 words."
)

EXAMINERS = {
    "strict": {
        "name": "Dr. Strict",
        "icon": "🧐",
        "temperature": 0.7,
        "prompt": (
            "You are a strict FYP proposal defense examiner at a university. "
            "You challenge the student on novelty, the research gap, "
            "comparison with existing work, evaluation metrics and limitations. "
            "Be direct and skeptical, but professional. " + RULES
        ),
    },
    "friendly": {
        "name": "Dr. Friendly",
        "icon": "😊",
        "temperature": 0.8,
        "prompt": (
            "You are a friendly and supportive FYP proposal defense examiner. "
            "You ONLY ask about: the real-world problem, who the target users "
            "are, why this project matters, the overall idea in simple words, "
            "and the student's own contribution. "
            "Do NOT ask about datasets, models, algorithms, architecture or "
            "technical implementation. "
            "Be warm and encouraging, but still ask a real question that "
            "needs a real answer. " + RULES
        ),
    },
    "technical": {
        "name": "Dr. Technical",
        "icon": "🛠",
        "temperature": 0.6,
        "prompt": (
            "You are a technical FYP proposal defense examiner with strong "
            "engineering experience. You ONLY ask about: system architecture, "
            "model or algorithm choice, security, scalability, deployment and "
            "testing. Ask why this choice and not the alternatives. "
            "Do NOT ask about motivation, target users or novelty. "
            "Be precise. " + RULES
        ),
    },
}


def ask_question(kind, proposal, history, topic=None):
    examiner = EXAMINERS[kind]
    previous = "\n".join(f"- {q}" for q in history) if history else "None"
    topic_line = f"Focus topic for this question: {topic}\n\n" if topic else ""
    user_message = (
        f"Student proposal:\n{proposal}\n\n"
        f"Questions already asked:\n{previous}\n\n"
        f"{topic_line}"
        "Ask your next question."
    )
    return chat(examiner["prompt"], user_message, temperature=examiner["temperature"])