"""
pages/3_ATS_Analysis.py
--------------------------
Runs an ATS-style analysis of the uploaded resume: score, strengths,
weaknesses, missing skills, and concrete improvement suggestions.
"""

import streamlit as st

from config import APP_NAME, MAX_RESUME_CHARS
from utils.session_utils import init_session_state, log_interaction
from utils.ui_utils import load_css, render_page_header, sidebar_branding, render_api_key_warning
from utils.pdf_utils import truncate_text
from utils.groq_utils import analyze_resume_ats

st.set_page_config(page_title=f"ATS Analysis • {APP_NAME}", page_icon="📊", layout="wide")

init_session_state()
load_css()
sidebar_branding()

render_page_header("ATS Resume Analysis", "Get an ATS score, missing skills, and actionable improvement tips.", "📊")

if not st.session_state.get("resume_text"):
    st.warning("⚠️ Please upload a resume first on the **📄 Resume Upload** page.", icon="⚠️")
    st.stop()

configured = render_api_key_warning()

st.caption(f"📎 Analyzing: **{st.session_state.get('resume_filename', 'your resume')}**")

target_role = st.text_input(
    "🎯 Target job role (optional)",
    placeholder="e.g. Data Scientist, Backend Developer, Product Manager",
    help="Providing a target role helps identify more relevant missing skills.",
)

if st.button("🚀 Run ATS Analysis", type="primary", disabled=not configured):
    with st.spinner("📊 Analyzing your resume against ATS best practices..."):
        try:
            resume_context = truncate_text(st.session_state["resume_text"], MAX_RESUME_CHARS)
            report = analyze_resume_ats(resume_context, target_role=target_role.strip())
            st.session_state["ats_report"] = report
            log_interaction("ATS Analysis", f"Analyze resume (role: {target_role or 'general'})", report)
        except RuntimeError as exc:
            st.error(f"❌ {exc}")

st.divider()

if st.session_state.get("ats_report"):
    st.markdown(st.session_state["ats_report"])

    st.download_button(
        "⬇️ Download report as Markdown",
        data=st.session_state["ats_report"],
        file_name="ats_resume_report.md",
        mime="text/markdown",
    )
else:
    st.info("Click **Run ATS Analysis** above to generate your report.")
