"""
config.py
----------
Central configuration for the AI Resume & Interview Assistant.

Handles Groq API configuration, model selection,
and runtime settings.
"""

import os
import streamlit as st

# ----------------------------------------------------------------------
# General App Config
# ----------------------------------------------------------------------

APP_NAME = "AI Resume & Interview Assistant"
APP_ICON = "🧠"
APP_LAYOUT = "wide"
APP_TAGLINE = "Your AI-powered career coach — resume analysis, chat & mock interviews."


# ----------------------------------------------------------------------
# Groq Model Config
# ----------------------------------------------------------------------

AVAILABLE_MODELS = [
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant"
]

DEFAULT_MODEL = "llama-3.3-70b-versatile"

DEFAULT_TEMPERATURE = 0.7
MAX_OUTPUT_TOKENS = 2048


# ----------------------------------------------------------------------
# Limits
# ----------------------------------------------------------------------

MAX_PDF_PAGES = 50
MAX_PDF_SIZE_MB = 15
MAX_RESUME_CHARS = 20000
MAX_DOC_CHARS = 30000


# ----------------------------------------------------------------------
# Groq API Key
# ----------------------------------------------------------------------

def get_api_key() -> str:
    """
    Retrieve Groq API key in priority order:
        1. Streamlit session state
        2. Environment variable
        3. Streamlit secrets.toml
    """

    if st.session_state.get("groq_api_key"):
        return st.session_state["groq_api_key"]

    env_key = os.environ.get("GROQ_API_KEY", "")
    if env_key:
        return env_key

    try:
        return st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        return ""


def get_model_name() -> str:
    """
    Return selected Groq model.
    """

    return st.session_state.get(
        "groq_model",
        DEFAULT_MODEL
    )


def is_configured() -> bool:
    """
    Check whether Groq API key exists.
    """

    return bool(get_api_key())