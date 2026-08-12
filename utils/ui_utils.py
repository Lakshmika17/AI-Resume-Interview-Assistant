"""
utils/ui_utils.py
--------------------
Shared UI helpers: global CSS loading, page headers, API-key status
banners, and reusable chat-bubble rendering.
"""

import os

import streamlit as st

from config import APP_NAME, APP_ICON, is_configured


def load_css() -> None:
    """Inject the shared stylesheet from assets/style.css, if present."""
    css_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "style.css")
    try:
        with open(css_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        pass  # App still works without custom styling


def render_page_header(title: str, subtitle: str = "", icon: str = "") -> None:
    """Render a consistent gradient-style header for each page."""
    icon_html = f"{icon} " if icon else ""
    st.markdown(
        f"""
        <div class="app-header">
            <h1>{icon_html}{title}</h1>
            {f'<p class="app-subtitle">{subtitle}</p>' if subtitle else ''}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_api_key_warning() -> bool:
    """
    Show a warning banner if the Groq API key is missing.
    Returns True if configured (safe to proceed), False otherwise.
    """
    if not is_configured():
        st.warning(
            "⚠️ **Groq API key not set.** Please go to **Settings** in the "
            "sidebar and enter your Groq API key to use this feature.",
            icon="⚠️",
        )
        return False
    return True


def render_chat_bubble(role: str, content: str) -> None:
    """Render a single chat message as a styled bubble using st.chat_message."""
    avatar = "🧑" if role == "user" else "🤖"
    display_role = "user" if role == "user" else "assistant"
    with st.chat_message(display_role, avatar=avatar):
        st.markdown(content)


def sidebar_branding() -> None:
    """Render consistent branding + API status at the top of the sidebar."""
    st.sidebar.markdown(
        f"""
        <div class="sidebar-brand">
            <h2>{APP_ICON} {APP_NAME}</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if is_configured():
        st.sidebar.success("Groq API: Connected ✅", icon="🔌")
    else:
        st.sidebar.error("Groq API: Not configured ❌", icon="🔌")
    st.sidebar.divider()
