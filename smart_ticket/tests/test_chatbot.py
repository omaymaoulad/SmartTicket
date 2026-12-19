from unittest.mock import patch
 
import frappe
from frappe.tests.utils import FrappeTestCase
 
from smart_ticket.ai import chatbot
from smart_ticket.ai.ollama_client import OllamaError
 
SETTINGS = frappe._dict(chatbot_enabled=1, llm_enabled=1, rag_top_k=4,
                        min_similarity=0.45, chat_history_size=6)
HIT = {"text": "1. Cliquez sur Mot de passe oublié.",
       "metadata": {"title": "Faq Password", "source_type": "faq_file",
                    "source_id": "faq_password.md"},
       "similarity": 0.8}
 
 
class TestChatbot(FrappeTestCase):
    def _ask(self, message="Comment réinitialiser mon mot de passe ?"):
        return chatbot.answer_question("Administrator", message, "test-conv")
 
    @patch("smart_ticket.ai.chatbot.frappe.get_cached_doc", return_value=SETTINGS)
    @patch("smart_ticket.ai.chatbot.retrieve", return_value=[])
    def test_abstains_without_sources(self, _retrieve, _settings):
        result = self._ask("recette de couscous")
        self.assertTrue(result["suggest_ticket"])
        self.assertEqual(result["sources"], [])
 
    @patch("smart_ticket.ai.chatbot.frappe.get_cached_doc", return_value=SETTINGS)
    @patch("smart_ticket.ai.chatbot.retrieve", return_value=[HIT])
    @patch("smart_ticket.ai.chatbot.chat_text", side_effect=OllamaError("down"))
    def test_ollama_down_is_controlled(self, _chat, _retrieve, _settings):
        result = self._ask()
        self.assertIn("indisponible", result["answer"])
        self.assertTrue(result["suggest_ticket"])
 
    @patch("smart_ticket.ai.chatbot.frappe.get_cached_doc", return_value=SETTINGS)
    @patch("smart_ticket.ai.chatbot.retrieve", return_value=[HIT])
    @patch("smart_ticket.ai.chatbot.chat_text", return_value="1. Cliquez sur Mot de passe oublié.")
    def test_answer_cites_sources(self, _chat, _retrieve, _settings):
        result = self._ask()
        self.assertEqual(result["sources"][0]["title"], "Faq Password")
        self.assertFalse(result["suggest_ticket"])
 
    @patch("smart_ticket.ai.chatbot.frappe.get_cached_doc",
           return_value=frappe._dict(chatbot_enabled=0, llm_enabled=1))
    def test_disabled_chatbot(self, _settings):
        self.assertTrue(self._ask()["suggest_ticket"])
