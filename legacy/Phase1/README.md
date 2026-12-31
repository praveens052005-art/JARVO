# JARVO — Phase 1

A Windows desktop text-chat prototype for your personal AI assistant.

## What works in Phase 1
- Dark PySide6 desktop interface
- Text conversation with JARVO
- Online AI replies through the OpenAI Responses API when an API key is configured
- Demo mode when no API key is configured
- English and Tamil/Tanglish-aware assistant instructions
- Starter user profile in `config/user_profile.example.json`

## What is intentionally NOT enabled yet
- Microphone or wake-word listening
- Computer or mouse/keyboard control
- Reading arbitrary folders
- Running terminal commands
- Persistent conversation memory

Those features belong to later phases and will use explicit permissions.

## Requirements
- Windows 10/11
- Python 3.10 or newer (Python 3.12 is a good choice)
- Internet connection for online AI mode
- An OpenAI API key for online AI replies

## Setup (Windows)

Open Command Prompt in the JARVO folder and run:

```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create your private `.env` file:

```bat
copy .env.example .env
notepad .env
```

Paste your API key after `OPENAI_API_KEY=` and save the file.
Do not share the key or upload `.env` to GitHub.

Run JARVO:

```bat
python main.py
```

Or double-click `run_jarvo.bat`.

## Troubleshooting

- If `python` is not recognized, install Python and enable "Add Python to PATH".
- If PySide6 installation fails, check that Python is 64-bit and supported.
- If the app opens in demo mode, check `.env`, the API key, internet access, and API billing/availability.
- You can change the model in `.env` using `OPENAI_MODEL=...`.

## Phase roadmap

1. Desktop interface + text chat (current)
2. Voice recognition and speech output
3. Wake-word detection
4. Permission-controlled app launching and desktop automation
5. Approved-folder search and document reading
6. Editable persistent memory
7. Browser automation and research
8. Multi-step agent workflows
9. Security review and testing
