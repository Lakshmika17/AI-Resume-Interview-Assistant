"""
pages/5_Technical_Interview.py
---------------------------------
Generates technical interview questions across Java, Python, DSA, SQL,
OOP, and DBMS at beginner to advanced difficulty, and evaluates the
user's answers.
"""

import streamlit as st

from config import APP_NAME
from utils.session_utils import init_session_state, log_interaction
from utils.ui_utils import load_css, render_page_header, sidebar_branding, render_api_key_warning
from utils.groq_utils import generate_technical_questions, evaluate_technical_answer

st.set_page_config(page_title=f"Technical Interview • {APP_NAME}", page_icon="💻", layout="wide")

init_session_state()
load_css()
sidebar_branding()

render_page_header("Technical Interview Assistant", "Practice coding & CS-fundamentals interview questions with instant feedback.", "💻")

configured = render_api_key_warning()

TOPICS = ["Python", "Java", "DSA (Data Structures & Algorithms)", "SQL", "OOP", "DBMS"]
DIFFICULTIES = ["Beginner", "Intermediate", "Advanced"]

col1, col2, col3 = st.columns([2, 2, 1])
with col1:
    topic = st.selectbox("Topic", TOPICS, index=TOPICS.index(st.session_state.get("tech_topic", "Python")) if st.session_state.get("tech_topic") in TOPICS else 0)
with col2:
    difficulty = st.selectbox("Difficulty", DIFFICULTIES, index=DIFFICULTIES.index(st.session_state.get("tech_difficulty", "Beginner")))
with col3:
    num_q = st.number_input("Questions", min_value=3, max_value=10, value=5)

if st.button("🎲 Generate Questions", type="primary", disabled=not configured):
    with st.spinner(f"Generating {difficulty.lower()} {topic} questions..."):
        try:
            raw = generate_technical_questions(topic, difficulty, num_questions=int(num_q))
            questions = [
                line.strip().lstrip("0123456789. -")
                for line in raw.split("\n")
                if line.strip() and any(ch.isalpha() for ch in line)
            ]
            st.session_state["tech_questions"] = questions
            st.session_state["tech_qna_log"] = []
            st.session_state["tech_topic"] = topic
            st.session_state["tech_difficulty"] = difficulty
        except RuntimeError as exc:
            st.error(f"❌ {exc}")

st.divider()

if st.session_state.get("tech_questions"):
    st.subheader(f"📝 {st.session_state['tech_difficulty']} {st.session_state['tech_topic']} Questions")

    for idx, question in enumerate(st.session_state["tech_questions"]):
        with st.container(border=True):
            st.markdown(f"**Q{idx + 1}. {question}**")
            answer_key = f"tech_answer_{idx}"
            answer = st.text_area(
                "Your answer / code",
                key=answer_key,
                height=140,
                label_visibility="collapsed",
                placeholder="Type your answer or code here...",
            )

            if st.button("✅ Get Feedback", key=f"tech_eval_{idx}", disabled=not configured):
                if not answer.strip():
                    st.warning("Please type an answer before requesting feedback.")
                else:
                    with st.spinner("Evaluating your answer..."):
                        try:
                            feedback = evaluate_technical_answer(
                                question, answer, st.session_state["tech_topic"]
                            )
                            st.session_state["tech_qna_log"].append(
                                {"question": question, "answer": answer, "feedback": feedback}
                            )
                            log_interaction("Technical Interview", question, feedback)
                        except RuntimeError as exc:
                            st.error(f"❌ {exc}")

            matching = [q for q in st.session_state["tech_qna_log"] if q["question"] == question]
            if matching:
                st.markdown("---")
                st.markdown(matching[-1]["feedback"])
else:
    st.info("Select a topic & difficulty, then click **Generate Questions** to begin.")
