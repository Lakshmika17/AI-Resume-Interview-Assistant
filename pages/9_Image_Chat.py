import streamlit as st
from PIL import Image

from config import APP_NAME
from utils.session_utils import init_session_state
from utils.ui_utils import (
    load_css,
    sidebar_branding,
    render_page_header,
)

from utils.gemini_vision_utils import ask_image


st.set_page_config(
    page_title=f"Image Chat • {APP_NAME}",
    page_icon="🖼️",
    layout="wide",
)

init_session_state()
load_css()
sidebar_branding()

render_page_header(
    "Image Chat",
    "Upload an image and ask questions about it.",
    "🖼️",
)

if not st.session_state.get("gemini_api_key"):
    st.warning(
        "Please configure your Gemini Vision API key in Settings."
    )
    st.stop()

uploaded_image = st.file_uploader(
    "Upload an Image",
    type=["png", "jpg", "jpeg", "webp"],
)

col1, col2 = st.columns([1, 5])

with col1:
    if st.button("🗑 Clear Chat", use_container_width=True):
        st.session_state["image_chat_history"] = []
        st.rerun()

if uploaded_image:
    image = Image.open(uploaded_image)
    for message in st.session_state["image_chat_history"]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    st.image(
        image,
        caption="Uploaded Image",
        use_container_width=True,
    )

    prompt = st.chat_input(
        "Ask something about this image..."
    )
    
    if prompt:
        with st.spinner("Analyzing image..."):
            answer = ask_image(
                image,
                prompt,
            )
        st.session_state["image_chat_history"].append(
            {
                "role": "user",
                "content": prompt,
            }
        )
        st.session_state["image_chat_history"].append(
            {
                "role": "assistant",
                "content": answer,
            }
        )
        st.rerun()


