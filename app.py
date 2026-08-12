"""
app.py
-------
Entry point for the AI Resume & Interview Assistant.

This file renders the landing/home page and initializes shared session
state. All other functionality lives in the `pages/` directory as a
native Streamlit multi-page app.

Run with:
    streamlit run app.py
"""

import streamlit as st

from config import APP_NAME, APP_ICON, APP_LAYOUT, APP_TAGLINE, is_configured
from utils.session_utils import init_session_state
from utils.ui_utils import load_css, render_page_header, sidebar_branding

# ----------------------------------------------------------------------
# Page configuration (must be the first Streamlit call)
# ----------------------------------------------------------------------
st.set_page_config(
    page_title=APP_NAME,
    page_icon=APP_ICON,
    layout=APP_LAYOUT,
    initial_sidebar_state="expanded",
)

# ----------------------------------------------------------------------
# Initialize state + styling
# ----------------------------------------------------------------------
init_session_state()
load_css()
sidebar_branding()

# ----------------------------------------------------------------------
# Header
# ----------------------------------------------------------------------
render_page_header(APP_NAME, APP_TAGLINE, APP_ICON)

if not is_configured():
    st.info(
        "👋 **Welcome!** To get started, add your free Groq API key on the "
        "**⚙️ Settings** page. Get one at "
        "Get one at https://console.groq.com/keys.",
        icon="👋",
    )
else:
    st.success("You're all set! Your Groq API key is configured. Explore the tools below. ✅")

st.write("")

# ----------------------------------------------------------------------
# Feature cards
# ----------------------------------------------------------------------
features = [
    ("📄", "Resume Upload", "Upload your resume PDF and instantly extract its text content."),
    ("💬", "Resume Chat", "Ask questions about your resume — answered only from its content."),
    ("📊", "ATS Resume Analysis", "Get an ATS score, missing skills, and improvement tips."),
    ("🎤", "HR Interview Assistant", "Practice HR questions personalized to your resume."),
    ("💻", "Technical Interview", "Java, Python, DSA, SQL, OOP & DBMS — beginner to advanced."),
    ("📚", "PDF Chat", "Upload any PDF document and chat with its contents."),
]

cols = st.columns(3)
for i, (icon, title, desc) in enumerate(features):
    with cols[i % 3]:
        st.markdown(
            f"""
            <div class="feature-card">
                <h3>{icon} {title}</h3>
                <p>{desc}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    if i % 3 == 2:
        st.write("")

st.write("")
st.divider()
st.markdown(
    """
    ### 🚀 How to use
    1. Go to **⚙️ Settings** and paste your Groq API key.
    2. Upload your resume on the **📄 Resume Upload** page.
    3. Explore **Resume Chat**, **ATS Analysis**, **HR Interview**, and
       **Technical Interview** from the sidebar.
    4. Review everything you asked in **🕘 Chat History**.
    """
)

st.caption("Built with Streamlit + Groq")
