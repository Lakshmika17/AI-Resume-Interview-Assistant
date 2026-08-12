"""
utils/groq_utils.py
------------------------
Wrapper around Groq API (Llama models).

Provides:
- Single-turn generation
- Multi-turn chat
- Resume, ATS, HR and technical interview helpers
"""

from typing import List, Dict, Optional

import streamlit as st
from groq import Groq

from config import (
    get_api_key,
    get_model_name,
    DEFAULT_TEMPERATURE,
    MAX_OUTPUT_TOKENS,
)


class GroqClient:
    """
    Groq client wrapper.
    Class name kept as GroqClient so existing imports don't break.
    """

    def __init__(self, model_name: Optional[str] = None):

        api_key = get_api_key()

        if not api_key:
            raise ValueError(
                "Groq API key not found. Please add it on the Settings page."
            )

        self.client = Groq(api_key=api_key)
        self.model_name = model_name or get_model_name()


    def generate(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = DEFAULT_TEMPERATURE,
        max_tokens: int = MAX_OUTPUT_TOKENS,
    ) -> str:

        try:

            messages = []

            if system_instruction:
                messages.append(
                    {
                        "role": "system",
                        "content": system_instruction
                    }
                )

            messages.append(
                {
                    "role": "user",
                    "content": prompt
                }
            )


            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )


            text = response.choices[0].message.content.strip()

            if not text:
                raise RuntimeError(
                    "Groq returned an empty response."
                )

            return text


        except Exception as exc:
            raise RuntimeError(
                f"Groq API error: {exc}"
            ) from exc



    def chat(
        self,
        history: List[Dict[str, str]],
        message: str,
        system_instruction: Optional[str] = None,
        temperature: float = DEFAULT_TEMPERATURE,
    ) -> str:

        try:

            messages = []

            if system_instruction:
                messages.append(
                    {
                        "role": "system",
                        "content": system_instruction
                    }
                )


            for h in history:
                role = h["role"].lower()

                if role == "model":
                    role = "assistant"

                if role not in ["user", "assistant", "system"]:
                    raise ValueError(f"Invalid role found in history: {role}")

                messages.append(
                    {
                        "role": role,
                        "content": h["content"]
                    }
                )


            messages.append(
                {
                    "role": "user",
                    "content": message
                }
            )


            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=MAX_OUTPUT_TOKENS,
            )


            return response.choices[0].message.content.strip()


        except Exception as exc:
            raise RuntimeError(
                f"Groq API error: {exc}"
            ) from exc



@st.cache_resource(show_spinner=False)
def _cached_client(
    model_name: str,
    api_key_fingerprint: str
):

    return GroqClient(model_name=model_name)



def get_client():

    api_key = get_api_key()
    model_name = get_model_name()

    fingerprint = (
        f"{api_key[:6]}...{len(api_key)}"
        if api_key
        else "none"
    )

    return _cached_client(
        model_name,
        fingerprint
    )



# ---------------------------------------------------------------------
# Resume Chat
# ---------------------------------------------------------------------

RESUME_CHAT_SYSTEM_PROMPT = """
You are a helpful assistant that answers questions
strictly based on the resume content provided.

Do not invent information.

RESUME CONTENT:
{resume_text}
"""


def answer_resume_question(
    resume_text: str,
    question: str,
    history: List[Dict[str, str]]
):

    client = get_client()

    system_prompt = RESUME_CHAT_SYSTEM_PROMPT.format(
        resume_text=resume_text
    )

    return client.chat(
        history=history,
        message=question,
        system_instruction=system_prompt
    )



# ---------------------------------------------------------------------
# PDF Chat
# ---------------------------------------------------------------------

PDF_CHAT_SYSTEM_PROMPT = """
Answer questions strictly based on this document.

DOCUMENT:
{doc_text}
"""


def answer_pdf_question(
    doc_text: str,
    question: str,
    history: List[Dict[str, str]]
):

    client = get_client()

    system_prompt = PDF_CHAT_SYSTEM_PROMPT.format(
        doc_text=doc_text
    )

    return client.chat(
        history=history,
        message=question,
        system_instruction=system_prompt
    )



# ---------------------------------------------------------------------
# ATS Resume Analysis
# ---------------------------------------------------------------------

def analyze_resume_ats(
    resume_text: str,
    target_role: str = ""
):

    client = get_client()

    prompt = f"""
You are an ATS resume expert.

Analyze this resume:

{resume_text}

Target role:
{target_role}

Provide:

## ATS Score
Score out of 100 with explanation.

## Strengths
Bullet points.

## Weaknesses
Bullet points.

## Missing Skills
Relevant keywords and technologies.

## Improvements
Actionable suggestions.

## Better Summary
Write an improved professional summary.
"""


    return client.generate(
        prompt,
        temperature=0.4
    )



# ---------------------------------------------------------------------
# HR Interview
# ---------------------------------------------------------------------

HR_SYSTEM_PROMPT = """
You are an experienced HR interviewer.
"""


def generate_hr_questions(
    resume_text: str,
    num_questions: int = 5
):

    client = get_client()

    prompt = f"""
Generate {num_questions} HR interview questions.

Candidate resume:

{resume_text}

Return only numbered questions.
"""


    return client.generate(
        prompt,
        system_instruction=HR_SYSTEM_PROMPT
    )



def evaluate_hr_answer(
    question: str,
    answer: str
):

    client = get_client()

    prompt = f"""
Question:
{question}

Candidate Answer:
{answer}

Give:

Rating out of 10

What was good

What can improve

Better answer example
"""


    return client.generate(prompt)



# ---------------------------------------------------------------------
# Technical Interview
# ---------------------------------------------------------------------

TECH_SYSTEM_PROMPT = """
You are a senior technical interviewer skilled in Java,
Python, DSA, SQL, OOP and DBMS.
"""


def generate_technical_questions(
    topic: str,
    difficulty: str,
    num_questions: int = 5
):

    client = get_client()

    prompt = f"""
Generate {num_questions} {difficulty} level
technical interview questions.

Topic:
{topic}

Only provide questions.
"""


    return client.generate(
        prompt,
        system_instruction=TECH_SYSTEM_PROMPT
    )



def evaluate_technical_answer(
    question: str,
    answer: str,
    topic: str
):

    client = get_client()

    prompt = f"""
Topic:
{topic}

Question:
{question}

Candidate Answer:
{answer}

Evaluate:
- Correctness
- Rating out of 10
- Explanation
- Improvement tips
"""


    return client.generate(
        prompt,
        system_instruction=TECH_SYSTEM_PROMPT
    )