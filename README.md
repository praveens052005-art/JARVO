# JARVO for Windows

JARVO is a desktop chat assistant with six-second voice input, English and Tamil speech output, a system tray icon and a global shortcut.

## Get started

1. Install 64-bit Python 3.13 for Windows. Extract the whole project into a permanent folder before opening it.
2. Double-click INSTALL.bat in the project root. This creates a local environment, installs dependencies, and sets up the desktop and Start menu shortcuts. Keep the app folder in place.
3. Open JARVO. Try typing "hello" to check demo mode. For generated answers, open Settings and enter an OpenAI API key and a model available to your API account. API usage may incur charges.
4. Click Record and wait for the listening indicator before speaking. The first use needs an internet connection to download Whisper base if it is missing. Later runs prefer the local model.

Press Ctrl+Alt+J to show the window. Closing it sends JARVO to the system tray when available. Right-click its icon and choose Quit to exit. Start with Windows is optional.

## Voice and privacy

The app records only after you click Record. It transcribes microphone samples locally in memory. With an API key configured, the current message and up to 12 recent chat entries go to OpenAI for a response. For spoken replies, Edge TTS sends the reply text to Microsoft. If that fails, JARVO tries an installed Windows voice. Available languages depend on your Windows setup. Transcripts and answers remain visible in the chat when audio playback fails.

Settings stores the API key in a local plaintext .env file. Keep it private. Never upload your .env, logs, recordings, virtual environment or personal profile. The .env.example file contains no key.

## Troubleshooting and tests

- If startup fails, check jarvo.log in the app folder and rerun INSTALL.bat after quitting JARVO.
- For microphone errors, check the Windows default input device and microphone permission for desktop apps.
- If an API request fails, check the key, selected model, network connection and API quota.
- To run the offline tests after installation, open Command Prompt in this folder and run `.venv\Scripts\python.exe -m unittest -v`.

## Earlier versions

The legacy folder contains the Phase 1 text chat and Phase 2 voice prototypes for reference. The original personal profile is replaced with a blank example. Use the root installer for the repaired desktop app.
