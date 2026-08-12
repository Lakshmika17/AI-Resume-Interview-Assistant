import streamlit as st
import tempfile

from config import APP_NAME, MAX_RESUME_CHARS
from utils.session_utils import init_session_state
from utils.ui_utils import (
    load_css,
    render_page_header,
    sidebar_branding,
    render_api_key_warning,
)
from utils.voice_utils import (
    text_to_speech,
    speech_to_text,
)

from utils.pdf_utils import truncate_text

from utils.groq_utils import (
    generate_hr_questions,
    evaluate_hr_answer,
)

from streamlit_mic_recorder import mic_recorder

st.set_page_config(
    page_title=f"AI Voice Interview • {APP_NAME}",
    page_icon="🎙️",
    layout="wide",
)

init_session_state()
load_css()
sidebar_branding()

render_page_header(
    "AI Voice Interview",
    "Practice HR interviews using voice.",
    "🎙️",
)

configured = render_api_key_warning()

has_resume = bool(st.session_state.get("resume_text"))

if has_resume:
    st.caption(
        f"📎 Personalizing questions using: "
        f"**{st.session_state['resume_filename']}**"
    )
else:
    st.caption(
        "ℹ️ No resume uploaded — "
        "questions will be general."
    )

if not configured:
    st.stop()

num_questions = st.slider(
    "Number of Interview Questions",
    min_value=1,
    max_value=10,
    value=5,
)

# Start interview
if not st.session_state["voice_interview_started"]:
    if st.button("🎤 Start Interview", type="primary"):
        st.session_state["voice_total_questions"] = num_questions
        with st.spinner("Preparing interview..."):
            resume_context = (
                truncate_text(
                    st.session_state["resume_text"],
                    MAX_RESUME_CHARS,
                )
                if has_resume
                else ""
            )
            question = generate_hr_questions(
                resume_context,
                num_questions=1,
            )
            question = (
                question.split("\n")[0]
                .lstrip("1234567890.- ")
                .strip()
            )
            audio_path = text_to_speech(question)
            st.session_state["voice_interview_started"] = True
            st.session_state["voice_current_question"] = question
            st.session_state["voice_current_audio"] = audio_path
            st.rerun()


# Interview already running
if st.session_state["voice_interview_started"]:
    if st.session_state["voice_history"]:
         st.subheader("📜 Interview History")

         for item in st.session_state["voice_history"]:
              with st.expander(
                   f"✅ Question {item['question_number']}",
                   expanded=True,
              ):
                   st.info(item["question"])
                   st.subheader("📝 Your Answer")
                   st.write(item["answer"])

                   st.subheader("📊 AI Feedback")
                   st.markdown(item["feedback"])

                   with open(item["feedback_audio"], "rb") as audio_file:
                        st.audio(audio_file.read(), format="audio/mp3")
    st.divider()

    st.subheader(
        f"Question {st.session_state['voice_question_number']} of "
        f"{st.session_state['voice_total_questions']}"
    )
    st.info(st.session_state["voice_current_question"])
    with open(st.session_state["voice_current_audio"], "rb") as audio:
        st.audio(audio.read(), format="audio/mp3")
    st.divider()
    st.subheader("🎤 Your Answer")
    audio = mic_recorder(
        start_prompt="🎙️ Start Recording",
        stop_prompt="⏹️ Stop Recording",
        just_once=True,
        use_container_width=True,
    )

    if audio:
        st.success("✅ Recording received!")
        # Save recorded audio
        with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as temp_audio:
            temp_audio.write(audio["bytes"])
            audio_path = temp_audio.name

        with st.spinner("📝 Converting speech to text..."):
            text = speech_to_text(audio_path)

        with st.spinner("🤖 Evaluating your answer..."):
            feedback = evaluate_hr_answer(
                st.session_state["voice_current_question"],
                text,
            )

        feedback_audio = text_to_speech(feedback)

        # Save everything in session state
        st.session_state["voice_history"].append(
            {
                "question_number": st.session_state["voice_question_number"],
                "question": st.session_state["voice_current_question"],
                "answer": text,
                "feedback": feedback,
                "feedback_audio": feedback_audio,
            }
        )

        st.rerun()

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        if st.button("➡️ Next Question", use_container_width=True):
            with st.spinner("Generating next question..."):
                if (
                    st.session_state["voice_question_number"]
                    >= st.session_state["voice_total_questions"]
                ):
                    st.session_state["voice_interview_completed"] = True
                    st.rerun()
                resume_context = (
                    truncate_text(
                        st.session_state["resume_text"],
                        MAX_RESUME_CHARS,
                    )
                    if has_resume
                    else ""
                )
                question = generate_hr_questions(
                    resume_context,
                     num_questions=1,
                )
                question = (
                    question.split("\n")[0]
                    .lstrip("1234567890.- ")
                    .strip()
                )
                audio_path = text_to_speech(question)
                # Update current question
                st.session_state["voice_current_question"] = question
                st.session_state["voice_current_audio"] = audio_path

                # Clear previous answer
                st.session_state["voice_answer"] = ""
                st.session_state["voice_feedback"] = ""
                st.session_state["voice_feedback_audio"] = ""
                st.session_state["voice_answer_ready"] = False

                # Increment question number
                st.session_state["voice_question_number"] += 1

                st.rerun()

        if st.button("🔄 Start New Interview", use_container_width=True):
                     st.session_state["voice_interview_started"] = False
                     st.session_state["voice_interview_completed"] = False
                     st.session_state["voice_question_number"] = 1
                     st.session_state["voice_current_question"] = ""
                     st.session_state["voice_current_audio"] = ""

                     st.session_state["voice_answer"] = ""
                     st.session_state["voice_feedback"] = ""
                     st.session_state["voice_feedback_audio"] = ""
                     st.session_state["voice_answer_ready"] = False

                     st.session_state["voice_history"] = []
                     st.rerun()


    if st.session_state["voice_interview_completed"]:
            st.success("🎉 Interview Completed!")
            st.write(
                f"You successfully completed "
                f"{st.session_state['voice_total_questions']} questions."
            )
            col1, col2 = st.columns(2)
