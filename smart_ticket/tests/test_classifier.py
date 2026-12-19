from frappe.tests.utils import FrappeTestCase
from smart_ticket.tickets.priority import compute_priority
from unittest.mock import patch
import frappe
class TestPriority(FrappeTestCase):
    def test_matrix(self):
        self.assertEqual(compute_priority("souris", "Individuel", "Faible")[0], "Basse")
        self.assertEqual(compute_priority("serveur", "Organisation", "Élevée")[0], "Critique")
 
    def test_critical_keyword_raises_to_high(self):
        priority, reason = compute_priority("ransomware détecté", "Individuel", "Faible")
        self.assertEqual(priority, "Haute")
        self.assertIn("mot-clé critique", reason)

class TestFallback(FrappeTestCase):
    @patch("smart_ticket.tickets.classifier.rule_based", return_value=("Réseau", 0.6))
    @patch("smart_ticket.ai.rag.classify_with_rag", side_effect=Exception("ollama arrêté"))
    @patch("smart_ticket.tickets.classifier.frappe.get_cached_doc",
           return_value=frappe._dict(llm_enabled=1, rag_enabled=1))
    def test_rules_take_over_when_rag_fails(self, _settings, _rag, _rules):
        from smart_ticket.tickets.classifier import classify
        result = classify("VPN impossible")
        self.assertEqual(result["source"], "rules")
        self.assertEqual(result["category"], "Réseau")

