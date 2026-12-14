from unittest.mock import patch
from django.test import TestCase
from core.models import Conversation, ChatMessage
from core.ai.types import AIResponse
from core.ai.views import _maybe_update_summary


class ConversationSummaryTests(TestCase):
    @patch("core.ai.views.generate_text")
    def test_summary_is_updated_incrementally_and_keeps_recent_messages_out(self, generate):
        conversation = Conversation.objects.create(title="Long-running work")
        for index in range(50):
            ChatMessage.objects.create(
                conversation=conversation,
                role="user" if index % 2 == 0 else "assistant",
                content=f"Important project detail {index}",
            )
        generate.return_value = AIResponse(
            text="Goal: deliver the platform. Decisions: use Django and React. Open: finish deployment.",
            provider="gemini",
            model="gemini-3.8-flash",
        )
        _maybe_update_summary(conversation, "gemini-3.8-flash")
        conversation.refresh_from_db()
        self.assertEqual(conversation.summary_message_count, 30)
        self.assertIn("Django and React", conversation.context_summary)
        self.assertEqual(generate.call_count, 1)
        self.assertIn("Important project detail 0", generate.call_args.args[0])
        self.assertNotIn("Important project detail 49", generate.call_args.args[0])

    @patch("core.ai.views.generate_text")
    def test_summary_is_not_regenerated_until_another_batch_accumulates(self, generate):
        conversation = Conversation.objects.create(title="Long-running work", summary_message_count=30, context_summary="Existing summary")
        for index in range(49):
            ChatMessage.objects.create(conversation=conversation, role="user", content=f"Message {index}")
        _maybe_update_summary(conversation, "gemini-3.8-flash")
        generate.assert_not_called()
