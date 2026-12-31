import os
from dotenv import load_dotenv

load_dotenv()

SYSTEM_INSTRUCTIONS = """
You are JARVO, a personal desktop AI assistant.
Speak in clear, friendly English. The user may also use Tamil or Tanglish;
understand it and respond naturally in the language used, or mix English and
Tamil when helpful. Explain technical topics step by step in simple English.
You are currently running Phase 1: text conversation only. You cannot access
the user's computer, files, microphone, apps, or perform actions yet.
Never claim that you opened an app, changed a file, or completed a computer
action. Explain what is possible now and what will be added in later phases.
Ask before assuming important personal details.
"""

class JarvoAI:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.model = os.getenv("OPENAI_MODEL", "gpt-6.3-astra").strip()
        self.is_configured = bool(self.api_key)
        self.client = None
        if self.is_configured:
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=self.api_key, timeout=45.0)
            except Exception:
                self.client = None
                self.is_configured = False

    def reply(self, history, message):
        if self.client:
            conversation = []
            for item in history[-12:]:
                conversation.append({
                    "role": item["role"],
                    "content": item["content"]
                })
            conversation.append({"role": "user", "content": message})
            response = self.client.responses.create(
                model=self.model,
                instructions=SYSTEM_INSTRUCTIONS,
                input=conversation,
                store=False
            )
            return response.output_text.strip() or "I didn't receive a text response. Please try again."

        return self._demo_reply(message)

    def _demo_reply(self, message):
        text = message.lower()
        if any(word in text for word in ["hello", "hi", "hey", "vanakkam"]):
            return "Vanakkam! I'm running in demo mode. Add your OpenAI API key to enable my online AI brain."
        if "who are you" in text or "jarvo" in text:
            return "I'm JARVO, your personal AI assistant. Phase 1 gives me a desktop chat interface. Voice, memory and controlled computer automation come in later phases."
        return ("I'm currently in demo mode, so I can't generate a full AI answer yet. "
                "Add your OpenAI API key in the .env file, then restart JARVO. "
                "Your Phase 1 interface is working.")
