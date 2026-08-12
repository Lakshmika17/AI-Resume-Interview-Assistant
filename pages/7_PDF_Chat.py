"""
pages/6_PDF_Chat.py
----------------------
Upload any PDF document (not just a resume) and chat with its content.
"""

import streamlit as st

from config import APP_NAME, MAX_PDF_SIZE_MB, MAX_DOC_CHARS
from utils.session_utils import init_session_state, log_interaction
from utils.ui_utils import load_css, render_page_header, sidebar_branding, render_api_key_warning, render_chat_bubble
from utils.pdf_utils import extract_text_from_pdf, get_pdf_page_count, truncate_text
from utils.groq_utils import answer_pdf_question

st.set_page_config(page_title=f"PDF Chat • {APP_NAME}", page_icon="📚", layout="wide")

init_session_state()
load_css()
sidebar_branding()

render_page_header("PDF Chat", "Upload any PDF document and ask questions about its content.", "📚")

configured = render_api_key_warning()

uploaded_file = st.file_uploader(
    "Upload a PDF document",
    type=["pdf"],
    help=f"Maximum file size: {MAX_PDF_SIZE_MB} MB",
    key="pdf_chat_uploader",
)

if uploaded_file is not None:
    size_mb = uploaded_file.size / (1024 * 1024)
    if size_mb > MAX_PDF_SIZE_MB:
        st.error(f"❌ File is too large ({size_mb:.1f} MB). Please upload a file under {MAX_PDF_SIZE_MB} MB.")
    elif uploaded_file.name != st.session_state.get("pdf_filename"):
        with st.spinner("🔍 Extracting text from PDF..."):
            try:
                extracted_text = extract_text_from_pdf(uploaded_file)
                page_count = get_pdf_page_count(uploaded_file)
                if not extracted_text:
                    st.error("❌ No readable text found in this PDF (it may be a scanned image).")
                else:
                    st.session_state["pdf_text"] = extracted_text
                    st.session_state["pdf_filename"] = uploaded_file.name
                    st.session_state["pdf_chat_history"] = []
                    st.success(f"✅ Document uploaded! ({page_count} page(s) processed)")
            except RuntimeError as exc:
                st.error(f"❌ {exc}")

st.divider()

if not st.session_state.get("pdf_text"):
    st.info("📥 Upload a PDF above to start chatting with it.")
    st.stop()

st.caption(f"📎 Chatting with: **{st.session_state['pdf_filename']}**")

for msg in st.session_state["pdf_chat_history"]:
    render_chat_bubble(msg["role"], msg["content"])

user_question = st.chat_input("Ask a question about this document...", disabled=not configured)

if user_question:
    render_chat_bubble("user", user_question)
    st.session_state["pdf_chat_history"].append({"role": "user", "content": user_question})

    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("Thinking..."):
            try:
                doc_context = truncate_text(st.session_state["pdf_text"], MAX_DOC_CHARS)
                answer = answer_pdf_question(
                    doc_text=doc_context,
                    question=user_question,
                    history=st.session_state["pdf_chat_history"][:-1],
                )
                st.markdown(answer)
                st.session_state["pdf_chat_history"].append({"role": "assistant", "content": answer})
                log_interaction("PDF Chat", user_question, answer)
            except RuntimeError as exc:
                st.error(f"❌ {exc}")

if st.session_state["pdf_chat_history"]:
    if st.button("🗑️ Clear conversation"):
        st.session_state["pdf_chat_history"] = []
        st.rerun()
