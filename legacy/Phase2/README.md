# JARVO Phase 2 — Text + Voice

## What's included
- Existing PySide6 text chat
- Click-to-record microphone capture (6 seconds)
- Faster-Whisper local speech recognition (automatic language detection)
- English and Tamil voice replies using Edge TTS
- The AI brain still uses the API key configured in `.env`

## Important notes
- The first speech-recognition run downloads the Whisper `base` model. Keep internet connected for the first run.
- Speech recognition runs on CPU in this starter build for reliability. Having an NVIDIA GPU does not automatically mean the CUDA/cuDNN runtime is installed. GPU acceleration can be configured later.
- Edge TTS needs internet access.
- Microphone audio is saved temporarily for transcription and removed after the request. The recognized text is sent to your configured AI API.
- Phase 2 does not control Windows, read files, or run commands.

## Install on Windows
Use Python 3.12 if possible. From this folder, open CMD:

```cmd
python --version
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
notepad .env
```

Put your API key after `OPENAI_API_KEY=` in `.env`, save, and close Notepad.
Never share the `.env` file or your API key.

Start JARVO:

```cmd
python main.py
```

## Test
1. Click **Record 6 seconds**.
2. Speak clearly: "Hello Jarvo, how are you?"
3. Wait for the transcription and spoken answer.
4. Try a short Tamil sentence.
5. If Windows asks for microphone permission, allow desktop apps to access the microphone.

## If microphone is not detected
- Windows Settings → Privacy & security → Microphone.
- Turn on Microphone access and Let desktop apps access your microphone.
- Windows Settings → System → Sound → Input; choose the laptop microphone.
