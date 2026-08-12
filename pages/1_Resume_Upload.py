"""
pages/1_Resume_Upload.py
---------------------------
Upload a resume PDF, extract its text, and store it in session state
for use by the Resume Chat and ATS Analysis pages.
"""

import streamlit as st

from config import APP_NAME, APP_ICON, MAX_PDF_SIZE_MB
from utils.session_utils import init_session_state
from utils.ui_utils import load_css, render_page_header, sidebar_branding
from utils.pdf_utils import extract_text_from_pdf, get_pdf_page_count
from utils.image_utils import extract_text_from_image

st.set_page_config(page_title=f"Resume Upload • {APP_NAME}", page_icon="📄", layout="wide")

init_session_state()
load_css()
sidebar_branding()

render_page_header("Resume Upload", "Upload your resume PDF to unlock chat, ATS scoring, and mock interviews.", "📄")

uploaded_file = st.file_uploader(
    "Upload your resume (PDF, JPG, JPEG, PNG)",
    type=["pdf", "png", "jpg", "jpeg"],
    help=f"Maximum file size: {MAX_PDF_SIZE_MB} MB",
)

if uploaded_file is not None:
    size_mb = uploaded_file.size / (1024 * 1024)
    if size_mb > MAX_PDF_SIZE_MB:
        st.error(f"❌ File is too large ({size_mb:.1f} MB). Please upload a file under {MAX_PDF_SIZE_MB} MB.")
    else:
        with st.spinner("🔍 Extracting text from your resume..."):
            try:
                file_extension = uploaded_file.name.split(".")[-1].lower()

                if file_extension == "pdf":
                    extracted_text = extract_text_from_pdf(uploaded_file)
                    status_message = f"✅ Resume uploaded successfully! ({get_pdf_page_count(uploaded_file)} page(s) processed)"

                else:
                     extracted_text = extract_text_from_image(uploaded_file)
                     status_message = "✅ Resume image uploaded successfully!"

                if not extracted_text:
                    st.error(
                         "❌ No readable text found. Please upload a clear resume."
                    )
                else:
                    st.session_state["resume_text"] = extracted_text
                    st.session_state["resume_filename"] = uploaded_file.name
                    st.success(status_message)

            except RuntimeError as exc:
                st.error(f"❌ {exc}")

st.divider()

if st.session_state.get("resume_text"):
    st.subheader(f"📃 Extracted Content — {st.session_state['resume_filename']}")

    col1, col2, col3 = st.columns(3)
    col1.metric("Characters", f"{len(st.session_state['resume_text']):,}")
    col2.metric("Words (approx.)", f"{len(st.session_state['resume_text'].split()):,}")
    col3.metric("Status", "Ready ✅")

    with st.expander("View extracted resume text", expanded=True):
        st.text_area(
            "Resume content",
            value=st.session_state["resume_text"],
            height=350,
            label_visibility="collapsed",
        )

    st.info(
        "✅ Your resume is ready! Head over to **💬 Resume Chat**, **📊 ATS Analysis**, "
        "or **🎤 HR Interview** in the sidebar.",
        icon="➡️",
    )

    if st.button("🗑️ Remove uploaded resume", type="secondary"):
        st.session_state["resume_text"] = ""
        st.session_state["resume_filename"] = ""
        st.rerun()
else:
    st.info("📥 No resume uploaded yet. Upload a PDF above to get started.")
