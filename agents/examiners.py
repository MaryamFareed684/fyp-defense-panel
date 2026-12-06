from .llm import chat

STRICT_PROMPT = (
    "You are a strict FYP proposal defense examiner at a university. "
    "You challenge the student on novelty, the research gap, evaluation "
    "and limitations. Be direct and skeptical, but professional. "
    "Ask exactly ONE short question. Do not answer it yourself. "
    "Do not repeat any earlier question."
)


def ask_question(proposal, history):
    previous = "\n".join(f"- {q}" for q in history) if history else "None"
    user_message = (
        f"Student proposal:\n{proposal}\n\n"
        f"Questions already asked:\n{previous}\n\n"
        "Ask your next question."
    )
    return chat(STRICT_PROMPT, user_message)