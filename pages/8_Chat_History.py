"""
pages/7_Chat_History.py
--------------------------
Displays a unified, session-scoped log of every interaction across all
modules (Resume Chat, ATS Analysis, HR Interview, Technical Interview,
PDF Chat), with filtering and export options.
"""

import json

import streamlit as st

from config import APP_NAME
from utils.session_utils import init_session_state, clear_all_history
from utils.ui_utils import load_css, render_page_header, sidebar_branding

st.set_page_config(page_title=f"Chat History • {APP_NAME}", page_icon="🕘", layout="wide")

init_session_state()
load_css()
sidebar_branding()

render_page_header("Chat History", "Review everything you've asked and generated during this session.", "🕘")

history = st.session_state.get("global_chat_history", [])

if not history:
    st.info("No activity yet. Your interactions with Resume Chat, ATS Analysis, HR & Technical "
             "Interview, and PDF Chat will appear here.")
    st.stop()

modules = sorted({item["module"] for item in history})
selected_modules = st.multiselect("Filter by module", options=modules, default=modules)

col1, col2 = st.columns([3, 1])
with col1:
    st.caption(f"Showing {len([h for h in history if h['module'] in selected_modules])} of {len(history)} total interactions.")
with col2:
    if st.button("🗑️ Clear all history", type="secondary"):
        clear_all_history()
        st.rerun()

st.divider()

filtered = [item for item in history if item["module"] in selected_modules]

for item in reversed(filtered):
    with st.container(border=True):
        st.markdown(f"**🏷️ {item['module']}**  ·  🕒 {item['timestamp']}")
        st.markdown(f"**Q:** {item['question']}")
        with st.expander("View answer"):
            st.markdown(item["answer"])

st.divider()
st.download_button(
    "⬇️ Export full history as JSON",
    data=json.dumps(history, indent=2),
    file_name="chat_history.json",
    mime="application/json",
)
