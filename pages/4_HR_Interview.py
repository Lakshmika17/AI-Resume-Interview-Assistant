"""
pages/4_HR_Interview.py
--------------------------
Generates HR / behavioral interview questions (personalized to the
resume when available) and evaluates the user's typed answers.
"""

import streamlit as st

from config import APP_NAME, MAX_RESUME_CHARS
from utils.session_utils import init_session_state, log_interaction
from utils.ui_utils import load_css, render_page_header, sidebar_branding, render_api_key_warning
from utils.pdf_utils import truncate_text
from utils.groq_utils import generate_hr_questions, evaluate_hr_answer

st.set_page_config(page_title=f"HR Interview • {APP_NAME}", page_icon="🎤", layout="wide")

init_session_state()
load_css()
sidebar_branding()

render_page_header("HR Interview Assistant", "Practice common HR/behavioral questions and get instant feedback.", "🎤")

configured = render_api_key_warning()

has_resume = bool(st.session_state.get("resume_text"))
if has_resume:
    st.caption(f"📎 Personalizing questions using: **{st.session_state['resume_filename']}**")
else:
    st.caption("ℹ️ No resume uploaded — questions will be general. Upload one on the Resume Upload page to personalize.")

num_q = st.slider("Number of questions", min_value=3, max_value=10, value=5)

if st.button("🎲 Generate HR Questions", type="primary", disabled=not configured):
    with st.spinner("Generating interview questions..."):
        try:
            resume_context = truncate_text(st.session_state["resume_text"], MAX_RESUME_CHARS) if has_resume else ""
            raw = generate_hr_questions(resume_context, num_questions=num_q)
            questions = [
                line.strip().lstrip("0123456789. -")
                for line in raw.split("\n")
                if line.strip() and any(ch.isalpha() for ch in line)
            ]
            st.session_state["hr_questions"] = questions
            st.session_state["hr_qna_log"] = []
        except RuntimeError as exc:
            st.error(f"❌ {exc}")

st.divider()

if st.session_state.get("hr_questions"):
    st.subheader("📝 Practice Questions")

    for idx, question in enumerate(st.session_state["hr_questions"]):
        with st.container(border=True):
            st.markdown(f"**Q{idx + 1}. {question}**")
            answer_key = f"hr_answer_{idx}"
            answer = st.text_area("Your answer", key=answer_key, height=100, label_visibility="collapsed",
                                   placeholder="Type your answer here...")

            if st.button("✅ Get Feedback", key=f"hr_eval_{idx}", disabled=not configured):
                if not answer.strip():
                    st.warning("Please type an answer before requesting feedback.")
                else:
                    with st.spinner("Evaluating your answer..."):
                        try:
                            feedback = evaluate_hr_answer(question, answer)
                            st.session_state["hr_qna_log"].append(
                                {"question": question, "answer": answer, "feedback": feedback}
                            )
                            log_interaction("HR Interview", question, feedback)
                        except RuntimeError as exc:
                            st.error(f"❌ {exc}")

            # Show most recent feedback for this question, if any
            matching = [q for q in st.session_state["hr_qna_log"] if q["question"] == question]
            if matching:
                st.markdown("---")
                st.markdown(matching[-1]["feedback"])
else:
    st.info("Click **Generate HR Questions** above to start practicing.")
