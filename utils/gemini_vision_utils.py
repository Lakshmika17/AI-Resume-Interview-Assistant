import google.generativeai as genai
import streamlit as st
from PIL import Image

def get_vision_model():
    api_key = st.session_state.get("gemini_api_key")
    if not api_key:
        raise RuntimeError("Gemini Vision API key not found.")
    genai.configure(api_key=api_key)
    return genai.GenerativeModel("gemini-3.6-flash")

def ask_image(image, prompt):
    model = get_vision_model()
    response = model.generate_content(
        [prompt, image]
    )
    return response.text

