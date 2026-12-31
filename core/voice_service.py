import asyncio
import os
import subprocess
import tempfile
import time
from pathlib import Path

import sounddevice as sd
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
        options = dict(device="cpu", compute_type="int8")
        try:
            _whisper_model = WhisperModel(MODEL_SIZE, local_files_only=True, **options)
        except (OSError, RuntimeError):
            _whisper_model = WhisperModel(MODEL_SIZE, **options)
    return _whisper_model

def _record_audio():
    try:
        audio = sd.rec(
            int(RECORD_SECONDS * SAMPLE_RATE),
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="float32"
        )
        sd.wait()
        return audio[:, 0].copy()
    except Exception as exc:
        raise RuntimeError(
            "Microphone recording failed. Check Windows microphone permission "
            "and select the laptop microphone as the default input. Details: " + str(exc)
        ) from exc

def _transcribe(samples):
    model = _get_whisper_model()
    segments, info = model.transcribe(
        samples,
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
    import edge_tts
    communicate = edge_tts.Communicate(
        text=text,
        voice=_choose_voice(text),
        rate="+0%",
        volume="+0%"
    )
    await communicate.save(output_path)

def _windows_voice(text, path):
    # Supply text as data over stdin, never as PowerShell source.
    script = """
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
    [Console]::InputEncoding = [Text.Encoding]::UTF8
    $s.SetOutputToWaveFile($env:JARVO_WAV)
    $s.Speak([Console]::In.ReadToEnd())
} finally { $s.Dispose() }
"""
    shell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    env = dict(os.environ, JARVO_WAV=str(path))
    env.pop("OPENAI_API_KEY", None)
    subprocess.run([str(shell), "-NoProfile", "-NonInteractive", "-Command", script],
                   input=text.encode("utf-8"), env=env, check=True, timeout=45,
                   creationflags=subprocess.CREATE_NO_WINDOW, capture_output=True)


def _play(path):
    import pygame
    if not pygame.mixer.get_init():
        pygame.mixer.init()
    pygame.mixer.music.load(str(path))
    try:
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            time.sleep(0.1)
    finally:
        pygame.mixer.music.unload()


def speak(text):
    with tempfile.TemporaryDirectory(prefix="jarvo_reply_") as folder:
        path = Path(folder) / "reply.mp3"
        try:
            asyncio.run(asyncio.wait_for(_speak_async(text, str(path)), timeout=12))
            _play(path)
        except Exception:
            # Some Windows voices support English only. Keep the text in chat.
            wav = path.with_suffix(".wav")
            _windows_voice(text, wav)
            import winsound
            winsound.PlaySound(str(wav), winsound.SND_FILENAME | winsound.SND_NODEFAULT)


def listen(progress):
    _get_whisper_model()
    progress("LISTENING · SPEAK FOR 6 SECONDS")
    samples = _record_audio()
    progress("TRANSCRIBING...")
    return _transcribe(samples)[0]
