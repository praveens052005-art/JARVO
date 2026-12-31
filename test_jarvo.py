import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch, Mock
import numpy as np

from core.ai_client import JarvoAI, DEFAULT_MODEL
from core import voice_service as voice


class TestJarvo(unittest.TestCase):
    def setUp(self):
        with patch.dict(os.environ, OPENAI_API_KEY="", OPENAI_MODEL=""):
            self.ai = JarvoAI()

    def test_demo(self):
        self.assertFalse(self.ai.is_configured)
        self.assertEqual(self.ai.model, DEFAULT_MODEL)
        self.assertIn("demo mode", self.ai.reply([], "hello"))

    def test_online_request(self):
        self.ai.client = Mock()
        create = self.ai.client.responses.create
        create.return_value = SimpleNamespace(output_text=" Hello ")
        self.assertEqual(self.ai.reply([], "Hi"), "Hello")
        self.assertEqual(create.call_args.kwargs["input"], [{"role":"user", "content":"Hi"}])
        self.assertFalse(create.call_args.kwargs["store"])
        create.side_effect = ValueError("sensitive details")
        with self.assertRaises(RuntimeError) as error:
            self.ai.reply([], "Hi")
        self.assertNotIn("sensitive details", str(error.exception))

    def test_voice(self):
        clip = np.zeros((96000, 1), dtype="float32")
        with (
            patch.object(voice.sd, "rec", return_value=clip),
            patch.object(voice.sd, "wait"),
            patch.object(voice, "_get_whisper_model") as model,
        ):
            model.return_value.transcribe.return_value = ([SimpleNamespace(text=" Hello ")], SimpleNamespace(language="en"))
            stages = []
            self.assertEqual(voice.listen(stages.append), "Hello")
            self.assertTrue(stages[0].startswith("LISTENING"))
            self.assertTrue(stages[1].startswith("TRANSCRIBING"))
            self.assertEqual(model.return_value.transcribe.call_args.args[0].shape, (96000,))
            model.return_value.transcribe.return_value = ([], SimpleNamespace(language="en"))
            with self.assertRaisesRegex(RuntimeError, "clear speech"):
                voice.listen(stages.append)

    def test_voices(self):
        self.assertTrue(voice._choose_voice("Hello").startswith("en-"))
        self.assertTrue(voice._choose_voice("வணக்கம்").startswith("ta-"))


if __name__ == "__main__":
    unittest.main()

