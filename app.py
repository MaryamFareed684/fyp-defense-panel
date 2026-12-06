import streamlit as st
from agents.examiners import EXAMINERS, ask_question

st.set_page_config(page_title="FYP Defense Panel", page_icon="🎓", layout="wide")

st.title("🎓 FYP Defense Panel")
st.caption("Practice your proposal defense with three AI examiners")

# Session state: values that must survive Streamlit re-runs
if "messages" not in st.session_state:
    st.session_state.messages = []
if "started" not in st.session_state:
    st.session_state.started = False

# Sidebar: proposal form
with st.sidebar:
    st.header("Your proposal")
    title = st.text_input("Project title")
    abstract = st.text_area("Abstract", height=150)
    stack = st.text_input("Tech stack")
    domain = st.selectbox("Domain", ["AI/ML", "Web", "Security", "IoT", "Mobile", "Other"])
    difficulty = st.select_slider("Difficulty", options=["Easy", "Normal", "Brutal"], value="Normal")
    start = st.button("Start defense", type="primary")

# Start button: validate, build the proposal text, ask the first question
if start:
    if not (title and abstract and stack):
        st.sidebar.error("Please fill in title, abstract and tech stack.")
    else:
        st.session_state.proposal = (
            f"Title: {title}\nDomain: {domain}\n"
            f"Abstract: {abstract}\nTech stack: {stack}"
        )
        st.session_state.difficulty = difficulty
        st.session_state.messages = []
        st.session_state.started = True
        with st.spinner("The panel is preparing the first question..."):
            first = ask_question("friendly", st.session_state.proposal, [])
        st.session_state.messages.append(
            {"role": "examiner", "examiner": "friendly", "content": first}
        )

# Draw the whole chat history
for m in st.session_state.messages:
    if m["role"] == "examiner":
        info = EXAMINERS[m["examiner"]]
        with st.chat_message("assistant", avatar=info["icon"]):
            st.markdown("**" + info["name"] + "**")
            st.write(m["content"])
    else:
        with st.chat_message("user"):
            st.write(m["content"])

# Student answer box
if st.session_state.started:
    answer = st.chat_input("Type your answer...")
    if answer:
        st.session_state.messages.append({"role": "student", "content": answer})
        st.rerun()
else:
    st.info("Fill in your proposal in the sidebar and click Start defense.")