import pandas as pd
import streamlit as st
from agents.examiners import EXAMINERS, ask_question
from agents.moderator import next_step
from agents.evaluator import evaluate
from agents.report import compute_stats, build_narrative, to_markdown

SAMPLE = {
    "title": "Smart Crop Disease Detector",
    "abstract": ("A mobile app that detects crop diseases from leaf photos using a "
                 "CNN and suggests treatments to farmers in their local language."),
    "stack": "Python, TensorFlow, Flutter, Firebase",
}


def load_sample():
    st.session_state.title_in = SAMPLE["title"]
    st.session_state.abstract_in = SAMPLE["abstract"]
    st.session_state.stack_in = SAMPLE["stack"]


st.set_page_config(page_title="FYP Defense Panel", page_icon="🎓", layout="wide")
st.title("🎓 FYP Defense Panel")
st.caption("Practice your proposal defense with three AI examiners")


# ---------- State helpers ----------
def init_state():
    defaults = {
        "messages": [],     # what is shown in the chat
        "history": [],      # structured records used by the agents
        "started": False,
        "finished": False,
        "proposal": "",
        "max_questions": 7,
        "q_index": 0,
        "current": None,    # the question waiting for an answer
        "practice": True,   # show live feedback after each answer
        "difficulty": "Normal",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_session():
    for key in ["messages", "history", "started", "finished", "proposal",
                "q_index", "current", "practice", "difficulty", "report", "title"]:
        if key in st.session_state:
            del st.session_state[key]
    init_state()


def next_question():
    step = next_step(
        st.session_state.history,
        st.session_state.difficulty,
        st.session_state.max_questions,
    )
    asked = [h["question"] for h in st.session_state.history]
    try:
        question = ask_question(
            step["kind"], st.session_state.proposal, asked,
            step["topic"], step["weakness"], step["last_answer"],
            difficulty=st.session_state.difficulty,
        )
    except Exception as e:
        st.error(
            "The panel could not respond. Check your internet connection, "
            "or wait a minute if you hit the rate limit, then answer again. "
            f"Details: {e}"
        )
        return False
    st.session_state.current = {
        "examiner": step["kind"],
        "topic": step["topic"],
        "question": question,
        "is_followup": step["is_followup"],
    }
    st.session_state.messages.append({
        "role": "examiner",
        "examiner": step["kind"],
        "content": question,
        "is_followup": step["is_followup"],
    })
    return True


init_state()

# ---------- Sidebar ----------
with st.sidebar:
    st.header("Your proposal")
    st.button("Load sample proposal", on_click=load_sample)
    title = st.text_input("Project title", key="title_in")
    abstract = st.text_area("Abstract", height=150, key="abstract_in")
    stack = st.text_input("Tech stack", key="stack_in")
    domain = st.selectbox("Domain", ["AI/ML", "Web", "Security", "IoT", "Mobile", "Other"])
    difficulty = st.select_slider("Difficulty", options=["Easy", "Normal", "Brutal"], value="Normal")
    num_questions = st.slider("Number of questions", 4, 10, 7)
    practice = st.checkbox("Practice mode (show feedback after each answer)", value=True)
    start = st.button("Start defense", type="primary")
    restart = st.button("New defense")
    st.caption("AI practice tool. It does not replace feedback from your supervisor.")

if restart:
    reset_session()
    st.rerun()

# ---------- Start ----------
if start:
    if not (title and abstract and stack):
        st.sidebar.error("Please fill in title, abstract and tech stack.")
    else:
        reset_session()
        st.session_state.proposal = (
            f"Title: {title}\nDomain: {domain}\n"
            f"Abstract: {abstract}\nTech stack: {stack}"
        )
        st.session_state.title = title
        st.session_state.difficulty = difficulty
        st.session_state.max_questions = num_questions
        st.session_state.practice = practice
        st.session_state.started = True
        with st.spinner("The panel is preparing the first question..."):
            next_question()

# ---------- Chat display ----------
if st.session_state.started:
    done = len(st.session_state.history)
    total = st.session_state.max_questions
    st.progress(done / total, text=f"Questions answered: {done} of {total}")

    for m in st.session_state.messages:
        if m["role"] == "examiner":
            info = EXAMINERS[m["examiner"]]
            with st.chat_message("assistant", avatar=info["icon"]):
                st.markdown("**" + info["name"] + "**")
                if m.get("is_followup"):
                    st.caption("Follow-up on your previous answer")
                st.write(m["content"])
        elif m["role"] == "feedback":
            s = m["scores"]
            with st.chat_message("assistant", avatar="📊"):
                st.caption(
                    "Clarity " + str(s["clarity"])
                    + " | Depth " + str(s["technical_depth"])
                    + " | Justification " + str(s["justification"])
                    + " | Confidence " + str(s["confidence"])
                    + " | Overall " + str(s["overall"]) + "/10"
                )
                if s["weakness"]:
                    st.caption("Weak point: " + s["weakness"])
        else:
            with st.chat_message("user"):
                st.write(m["content"])

# ---------- Answer handling ----------
if st.session_state.started and not st.session_state.finished:
    answer = st.chat_input("Type your answer...")
    if answer:
        answer = answer.strip()[:1500]
        if len(answer) < 3:
            st.warning("Please write a proper answer.")
        else:
            with st.chat_message("user"):
                st.write(answer)
            current = st.session_state.current
            with st.spinner("Evaluating your answer..."):
                scores = evaluate(st.session_state.proposal, current["question"], answer)
            st.session_state.messages.append({"role": "student", "content": answer})
            if st.session_state.practice:
                st.session_state.messages.append({"role": "feedback", "scores": scores})
            st.session_state.history.append(
                {**current, "answer": answer, "scores": scores}
            )
            st.session_state.q_index += 1
            if st.session_state.q_index >= st.session_state.max_questions:
                st.session_state.finished = True
            else:
                with st.spinner("The panel is thinking..."):
                    next_question()
            st.rerun()

# ---------- Finished screen: the report ----------
if st.session_state.finished:
    hist = st.session_state.history

    # Build the report only once (it calls the LLM)
    if "report" not in st.session_state:
        with st.spinner("The panel is writing your report..."):
            stats = compute_stats(hist)
            narrative = build_narrative(st.session_state.proposal, hist, stats)
            st.session_state.report = {"stats": stats, "narrative": narrative}

    stats = st.session_state.report["stats"]
    narrative = st.session_state.report["narrative"]

    st.header("Your defense report")
    c1, c2, c3 = st.columns(3)
    c1.metric("Readiness", str(stats["readiness"]) + " / 100")
    c2.metric("Level", stats["band"])
    c3.metric("Follow-ups asked", stats["followups"])
    st.info(stats["advice"])

    left, right = st.columns(2)
    with left:
        st.subheader("By criterion")
        st.bar_chart(pd.Series(stats["by_criterion"]))
    with right:
        st.subheader("By topic")
        st.bar_chart(pd.Series(stats["by_topic"]))

    st.subheader("Feedback from the panel")
    for kind, text in narrative["examiner_feedback"].items():
        st.markdown("**" + EXAMINERS[kind]["name"] + ":** " + text)

    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Strengths")
        for s in narrative["strengths"]:
            st.markdown("- " + s)
    with col_b:
        st.subheader("Weak areas")
        for w in narrative["weak_areas"]:
            st.markdown("- " + w)

    st.subheader("Questions to prepare")
    for item in narrative["prepare"]:
        with st.expander(item["question"]):
            st.write(item["tip"])

    with st.expander("Full score table"):
        rows = []
        for i, h in enumerate(hist, 1):
            s = h["scores"]
            rows.append({
                "Q": i,
                "Examiner": EXAMINERS[h["examiner"]]["name"],
                "Topic": h["topic"],
                "Follow-up": "yes" if h.get("is_followup") else "",
                "Clarity": s["clarity"],
                "Depth": s["technical_depth"],
                "Justification": s["justification"],
                "Confidence": s["confidence"],
                "Overall": s["overall"],
            })
        st.dataframe(rows, use_container_width=True)

    report_md = to_markdown(st.session_state.get("title", "Untitled"), stats, narrative)
    st.download_button(
        "Download report (Markdown)",
        data=report_md,
        file_name="fyp_defense_report.md",
        mime="text/markdown",
    )

if not st.session_state.started:
    st.info("Fill in your proposal in the sidebar and click Start defense.")