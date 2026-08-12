import os
import asyncio
import tempfile

import edge_tts
from groq import Groq

from config import get_api_key


# -------------------------------
# Speech → Text (Groq Whisper)
# -------------------------------

def speech_to_text(audio_path: str) -> str:
    """
    Convert recorded speech into text using Groq Whisper.
    """

    client = Groq(api_key=get_api_key())

    with open(audio_path, "rb") as audio_file:

        transcription = client.audio.transcriptions.create(
            file=audio_file,
            model="whisper-large-v3",
            response_format="text"
        )

    return transcription.strip()


# -------------------------------
# Text → Speech (Edge TTS)
# -------------------------------

async def _generate_voice(text: str, output_file: str):

    communicate = edge_tts.Communicate(
        text=text,
        voice="en-US-AriaNeural"
    )

    await communicate.save(output_file)


def text_to_speech(text: str) -> str:
    """
    Convert text into speech.

    Returns the generated mp3 path.
    """

    temp_file = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".mp3"
    )

    temp_file.close()

    asyncio.run(
        _generate_voice(
            text,
            temp_file.name
        )
    )

    return temp_file.name