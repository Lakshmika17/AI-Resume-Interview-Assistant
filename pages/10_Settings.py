"""
pages/8_Settings.py
----------------------
Lets the user enter their Groq API key and choose a Llama model.
The key is kept only in Streamlit session state (never written to disk).
"""

import streamlit as st

from config import APP_NAME, AVAILABLE_MODELS, DEFAULT_MODEL, is_configured
from utils.session_utils import init_session_state
from utils.ui_utils import load_css, render_page_header, sidebar_branding


st.set_page_config(
    page_title=f"Settings • {APP_NAME}",
    page_icon="⚙️",
    layout="wide"
)

init_session_state()
load_css()
sidebar_branding()


render_page_header(
    "Settings",
    "Configure your Groq API key and Llama model preferences.",
    "⚙️"
)


st.markdown(
    """
    ### 🔑 Groq API Key

    Your key is stored **only in this browser session** — it is never saved to disk.

    Get your free API key from:

    https://console.groq.com/keys
    """
)


with st.form("settings_form"):

    api_key_input = st.text_input(
        "Groq API Key",
        value=st.session_state.get("groq_api_key", ""),
        type="password",
        placeholder="gsk_...",
    )

    gemini_api_key = st.text_input(
        "Gemini Vision API Key",
        value=st.session_state.get("gemini_api_key", ""),
        type="password",
        placeholder="AIza...",
    )


    model_choice = st.selectbox(
        "Groq Model",
        options=AVAILABLE_MODELS,
        index=(
            AVAILABLE_MODELS.index(
                st.session_state.get(
                    "groq_model",
                    DEFAULT_MODEL
                )
            )
            if st.session_state.get(
                "groq_model",
                DEFAULT_MODEL
            ) in AVAILABLE_MODELS
            else 0
        ),
        help="Llama models provide fast responses for resume analysis and interviews.",
    )


    submitted = st.form_submit_button(
        "💾 Save Settings",
        type="primary"
    )


    if submitted:

        st.session_state["groq_api_key"] = api_key_input.strip()
        st.session_state["gemini_api_key"] = gemini_api_key.strip()

        st.session_state["groq_model"] = model_choice

        st.cache_resource.clear()


        if api_key_input.strip() or gemini_api_key.strip():
            st.success("✅ Settings saved successfully!")

        else:
            st.warning(
                "⚠️ API key cleared. AI features will be disabled."
            )


st.divider()


st.subheader("Current Status")

col1, col2, col3 = st.columns(3)


with col1:
    st.metric(
        "API Key Status",
        "Configured ✅" if is_configured() else "Missing ❌"
    )


with col2:
    st.metric(
        "Active Model",
        st.session_state.get(
            "groq_model",
            DEFAULT_MODEL
        )
    )

with col3:
    st.metric(
        "Gemini Vision",
        "Configured ✅"
        if st.session_state.get("gemini_api_key")
        else "Missing ❌"
    )


st.divider()


st.subheader("About")

st.markdown(
    f"""
    **{APP_NAME}** is an AI-powered career toolkit built with Streamlit and Groq.

    It helps you:

    - Extract and chat with your resume content
    - Get ATS score and improvement suggestions
    - Practice HR interview questions
    - Practice technical interviews
    - Chat with PDF documents

    Powered by Groq + Llama models.

    All data (resume text, chat history) lives only in your current browser
    session and is cleared when you close or refresh the app.
    """
)