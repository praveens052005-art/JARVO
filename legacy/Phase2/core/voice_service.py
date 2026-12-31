import asyncio
import os
import tempfile
import time
from pathlib import Path

import sounddevice as sd
import soundfile as sf
import numpy as np
import edge_tts
import pygame
from faster_whisper import WhisperModel

SAMPLE_RATE = 16000
RECORD_SECONDS = 6
MODEL_SIZE = "base"
_whisper_model = None

def _get_whisper_model():
    global _whisper_model
    if _whisper_model is None:
        # Reliable starter configuration. GPU acceleration can be enabled
        # after confirming the matching CUDA/cuDNN libraries are installed.
        _whisper_model = WhisperModel(
            MODEL_SIZE,
            device="cpu",
            compute_type="int8"
        )
    return _whisper_model

def _record_audio(output_path):
    try:
        audio = sd.rec(
            int(RECORD_SECONDS * SAMPLE_RATE),
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="float32"
        )
        sd.wait()
        sf.write(output_path, audio, SAMPLE_RATE)
    except Exception as exc:
        raise RuntimeError(
            "Microphone recording failed. Check Windows microphone permission "
            "and select the laptop microphone as the default input. Details: " + str(exc)
        ) from exc

def _transcribe(audio_path):
    model = _get_whisper_model()
    segments, info = model.transcribe(
        audio_path,
        beam_size=3,
        vad_filter=True,
        task="transcribe"
    )
    text = " ".join(segment.text.strip() for segment in segments).strip()
    if not text:
        raise RuntimeError("I couldn't hear clear speech. Please try again closer to the microphone.")
    return text, info.language

def _choose_voice(text):
    # Tamil Unicode block detection; otherwise use an Indian English voice.
    if any("\u0B80" <= char <= "\u0BFF" for char in text):
        return "ta-IN-PallaviNeural"
    return "en-IN-NeerjaNeural"

async def _speak_async(text, output_path):
    communicate = edge_tts.Communicate(
        text=text,
        voice=_choose_voice(text),
        rate="+0%",
        volume="+0%"
    )
    await communicate.save(output_path)

def _speak(text, output_path):
    try:
        asyncio.run(_speak_async(text, output_path))
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        pygame.mixer.music.load(output_path)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            time.sleep(0.1)
        pygame.mixer.music.unload()
    except Exception as exc:
        raise RuntimeError(
            "I generated the reply but couldn't play the voice. Check your speakers "
            "and internet connection. Details: " + str(exc)
        ) from exc

def voice_round_trip(ai, history):
    with tempfile.TemporaryDirectory(prefix="jarvo_voice_") as temp_dir:
        audio_path = str(Path(temp_dir) / "microphone.wav")
        speech_path = str(Path(temp_dir) / "jarvo_reply.mp3")

        _record_audio(audio_path)
        transcript, detected_language = _transcribe(audio_path)
        reply = ai.reply(history, transcript)
        _speak(reply, speech_path)
        return transcript, reply
