"""
utils/session_utils.py
-------------------------
Helpers for initializing and managing Streamlit session state, including
per-feature chat/interview histories and a unified activity log used by
the Chat History page.
"""

from datetime import datetime

import streamlit as st


def init_session_state() -> None:
    """Initialize all required keys in st.session_state exactly once per session."""
    defaults = {
        "groq_api_key": "",
        "groq_model": "llama-3.3-70b-versatile",
        "resume_text": "",
        "resume_filename": "",
        "pdf_text": "",
        "pdf_filename": "",
        "resume_chat_history": [],   # list of {"role": "user"/"model", "content": str}
        "pdf_chat_history": [],
        "ats_report": "",
        "hr_questions": [],          # list of question strings
        "hr_qna_log": [],            # list of {"question", "answer", "feedback"}
        "tech_topic": "Python",
        "tech_difficulty": "Beginner",
        "tech_questions": [],
        "tech_qna_log": [],
        "global_chat_history": [],   # unified log for the Chat History page
        "voice_interview_started": False,
        "voice_current_question": "",
        "voice_current_audio": "",
        "voice_question_number": 1,
        "voice_questions": [],
        "voice_answers": [],
        "voice_answer": "",
        "voice_feedback": "",
        "voice_feedback_audio": "",
        "voice_answer_ready": False,
        "voice_total_questions": 5,
        "voice_interview_completed": False,
        "voice_history": [],
        "image_chat_history": [],
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def log_interaction(module: str, question: str, answer: str) -> None:
    """Append an interaction to the unified chat history log."""
    st.session_state["global_chat_history"].append(
        {
            "module": module,
            "question": question,
            "answer": answer,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
    )


def clear_all_history() -> None:
    """Clear every chat / interview / history-related session state key."""
    st.session_state["resume_chat_history"] = []
    st.session_state["pdf_chat_history"] = []
    st.session_state["hr_questions"] = []
    st.session_state["hr_qna_log"] = []
    st.session_state["tech_questions"] = []
    st.session_state["tech_qna_log"] = []
    st.session_state["global_chat_history"] = []
