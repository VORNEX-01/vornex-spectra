from unittest.mock import patch
from django.test import TestCase, override_settings
from core.models import ChatMessage
from core.ai.views import ai_chat_stream


class _StreamingProvider:
    name = "gemini"
    model = "gemini-3.8-flash"
    def is_configured(self):
        return True
    def list_models(self):
        return [{"id": self.model, "name": self.model}]
    def generate_stream(self, request):
        yield "Hello"
        yield " from"
        yield " SPECTRA"


class _StreamingRouter:
    def provider_for_model(self, model):
        return _StreamingProvider() if model == "gemini-3.8-flash" else None


@override_settings(DEBUG=True)
class StreamingChatTests(TestCase):
    @patch("core.ai.views.AIRouter", return_value=_StreamingRouter())
    def test_stream_sends_deltas_and_persists_final_assistant_message(self, _router):
        response = self.client.post("/api/ai/chat/stream/", {
            "prompt": "Say hello",
            "model": "gemini-3.8-flash",
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response["Content-Type"].startswith("text/event-stream"))
        body = b"".join(response.streaming_content).decode("utf-8")
        self.assertIn('"type": "delta"', body)
        self.assertIn("Hello", body)
        self.assertIn('"type": "done"', body)
        assistant = ChatMessage.objects.get(role=ChatMessage.Role.ASSISTANT)
        self.assertEqual(assistant.content, "Hello from SPECTRA")
