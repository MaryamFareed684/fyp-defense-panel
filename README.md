# 🎓 FYP Defense Panel

Practice your FYP defense with three AI examiners before facing the real panel.

**Live demo:** <your Streamlit link>

<!-- Add 3-4 screenshots or a short GIF here -->

## The problem

Students get very little realistic practice before a proposal defense. Friends and seniors are not always available, and generic chatbots ask generic questions that do not react to how well you answered.

## Features

- Three examiner personas: strict, friendly and technical
- An answer evaluator that scores every answer on clarity, technical depth, justification and confidence, returning structured JSON
- A moderator that triggers follow-up questions when an answer is weak
- Easy, Normal and Brutal difficulty modes
- A final readiness report with charts, examiner feedback, strengths, weak areas, questions to prepare, and a Markdown download

## Architecture

```
Student proposal -> Moderator -> Examiner (strict / friendly / technical)
                       ^                     |
                       |                question to student
                  scores, weak points         |
                       |                student answer
                       +---- Evaluator <------+
                                |
                         Report generator
```

## How the agents work

- **Examiners:** each has its own persona, focus topics and temperature, built from one shared function.
- **Evaluator:** scores each answer from 1 to 10 using a fixed rubric, in JSON mode at low temperature, with validation, one retry and a safe fallback.
- **Moderator:** plain Python rules. It checks the evaluator's scores and the difficulty, then decides whether to ask a follow-up or move to a new topic.
- **Report generator:** Python computes all numbers; the LLM writes only the feedback text.

## Design decisions

- A rule-based moderator is predictable, free, fast, explainable and unit-testable.
- Numbers are computed in Python because LLMs are unreliable at arithmetic.
- Structured JSON output is validated and has fallbacks, so the app does not crash on bad model output.

## Tech stack

Python, Groq API (GPT-OSS 120B), Streamlit, pandas, pytest

## Run locally

```powershell
git clone https://github.com/MaryamFareed684/fyp-defense-panel.git
cd fyp-defense-panel
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
# create a .env file with: GROQ_API_KEY=your_key
streamlit run app.py
```

## Tests

```powershell
pip install -r requirements-dev.txt
python -m pytest -q
```

## Limitations and future work

- Scores come from an LLM and are not an official grade.
- Free-tier API rate limits apply.
- Future work: LangGraph orchestration, voice input, Roman Urdu mode, proposal PDF upload with retrieval, an LLM-based moderator, progress tracking across sessions, and a "bring your own API key" field.