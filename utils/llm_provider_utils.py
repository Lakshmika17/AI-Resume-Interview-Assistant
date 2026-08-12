"""
utils/llm_provider_utils.py
---------------------------
Common interface for the text LLM providers used by the application.

The existing application pages continue calling the same functions in
utils.groq_utils.py. This module only adds provider implementations for:
- Groq
- Cohere
- OpenRouter
- Hugging Face
"""

from typing import Dict, List, Optional

import cohere
import streamlit as st
from groq import Groq
from openai import OpenAI
from huggingface_hub import InferenceClient

from config import (
    DEFAULT_TEMPERATURE,
    MAX_OUTPUT_TOKENS,
    get_model_name,
    get_provider_api_key,
    get_selected_provider,
)


class LLMProviderClient:
    """Unified generate/chat interface for all supported text providers."""

    def __init__(self, provider: Optional[str] = None, model_name: Optional[str] = None):
        self.provider = provider or get_selected_provider()
        self.api_key = get_provider_api_key(self.provider)

        if not self.api_key:
            raise ValueError(
                f"{self.provider} API key not found. Please add it on the Settings page."
            )

        self.model_name = model_name or get_model_name(self.provider)

        if self.provider == "Groq":
            self.client = Groq(api_key=self.api_key)
        elif self.provider == "Cohere":
            self.client = cohere.ClientV2(api_key=self.api_key)
        elif self.provider == "OpenRouter":
            self.client = OpenAI(
                api_key=self.api_key,
                base_url="https://openrouter.ai/api/v1",
            )
        elif self.provider == "Hugging Face":
            self.client = InferenceClient(api_key=self.api_key)
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")

    @staticmethod
    def _messages(
        history: List[Dict[str, str]],
        message: str,
        system_instruction: Optional[str] = None,
    ) -> List[Dict[str, str]]:
        messages: List[Dict[str, str]] = []

        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})

        for item in history:
            role = item["role"].lower()
            if role == "model":
                role = "assistant"
            if role not in ["user", "assistant", "system"]:
                raise ValueError(f"Invalid role found in history: {role}")
            messages.append({"role": role, "content": item["content"]})

        messages.append({"role": "user", "content": message})
        return messages

    def generate(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = DEFAULT_TEMPERATURE,
        max_tokens: int = MAX_OUTPUT_TOKENS,
    ) -> str:
        messages = self._messages([], prompt, system_instruction)
        try:
            if self.provider == "Cohere":
                response = self.client.chat(
                    model=self.model_name,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                # Cohere may return thinking/content items with different
                # attributes. Extract only available text safely.
                text_parts = []
                for item in (response.message.content or []):
                    if hasattr(item, "text") and item.text:
                        text_parts.append(item.text)
                text = "\n".join(text_parts)

            elif self.provider == "Hugging Face":
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                text = response.choices[0].message.content

            else:
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                text = response.choices[0].message.content

            text = (text or "").strip()
            if not text:
                raise RuntimeError(f"{self.provider} returned an empty response.")
            return text

        except Exception as exc:
            raise RuntimeError(f"{self.provider} API error: {exc}") from exc

    def chat(
        self,
        history: List[Dict[str, str]],
        message: str,
        system_instruction: Optional[str] = None,
        temperature: float = DEFAULT_TEMPERATURE,
    ) -> str:
        messages = self._messages(history, message, system_instruction)

        try:
            if self.provider == "Cohere":
                response = self.client.chat(
                    model=self.model_name,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=MAX_OUTPUT_TOKENS,
                )
                # Cohere may return thinking/content items with different
                # attributes. Extract only available text safely.
                text_parts = []
                for item in (response.message.content or []):
                    if hasattr(item, "text") and item.text:
                        text_parts.append(item.text)
                text = "\n".join(text_parts)

            elif self.provider == "Hugging Face":
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=MAX_OUTPUT_TOKENS,
                )
                text = response.choices[0].message.content

            else:
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=MAX_OUTPUT_TOKENS,
                )
                text = response.choices[0].message.content

            text = (text or "").strip()
            if not text:
                raise RuntimeError(f"{self.provider} returned an empty response.")
            return text

        except Exception as exc:
            raise RuntimeError(f"{self.provider} API error: {exc}") from exc


@st.cache_resource(show_spinner=False)
def _cached_provider_client(
    provider: str,
    model_name: str,
    api_key_fingerprint: str,
) -> LLMProviderClient:
    return LLMProviderClient(provider=provider, model_name=model_name)


def get_provider_client() -> LLMProviderClient:
    provider = get_selected_provider()
    api_key = get_provider_api_key(provider)
    model_name = get_model_name(provider)

    fingerprint = f"{api_key[:6]}...{len(api_key)}" if api_key else "none"

    return _cached_provider_client(provider, model_name, fingerprint)
