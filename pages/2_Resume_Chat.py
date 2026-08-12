"""
pages/2_Resume_Chat.py
-------------------------
Chat interface that answers questions strictly based on the content of
the uploaded resume.
"""

import streamlit as st

from config import APP_NAME, MAX_RESUME_CHARS
from utils.session_utils import init_session_state, log_interaction
from utils.ui_utils import load_css, render_page_header, sidebar_branding, render_api_key_warning, render_chat_bubble
from utils.pdf_utils import truncate_text
from utils.groq_utils import answer_resume_question

st.set_page_config(page_title=f"Resume Chat • {APP_NAME}", page_icon="💬", layout="wide")

init_session_state()
load_css()
sidebar_branding()

render_page_header("Resume Chat", "Ask anything about your uploaded resume — answers are grounded in its content only.", "💬")

if not st.session_state.get("resume_text"):
    st.warning("⚠️ Please upload a resume first on the **📄 Resume Upload** page.", icon="⚠️")
    st.stop()

configured = render_api_key_warning()

st.caption(f"📎 Chatting with: **{st.session_state.get('resume_filename', 'your resume')}**")

# Render existing conversation
for msg in st.session_state["resume_chat_history"]:
    render_chat_bubble(msg["role"], msg["content"])

user_question = st.chat_input("Ask a question about the resume...", disabled=not configured)

if user_question:
    render_chat_bubble("user", user_question)
    st.session_state["resume_chat_history"].append({"role": "user", "content": user_question})

    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("Thinking..."):
            try:
                resume_context = truncate_text(st.session_state["resume_text"], MAX_RESUME_CHARS)
                answer = answer_resume_question(
                    resume_text=resume_context,
                    question=user_question,
                    history=st.session_state["resume_chat_history"][:-1],
                )
                st.markdown(answer)
                st.session_state["resume_chat_history"].append({"role": "assistant", "content": answer})
                log_interaction("Resume Chat", user_question, answer)
            except RuntimeError as exc:
                st.error(f"❌ {exc}")

if st.session_state["resume_chat_history"]:
    if st.button("🗑️ Clear conversation"):
        st.session_state["resume_chat_history"] = []
        st.rerun()
