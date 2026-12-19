from frappe.tests.utils import FrappeTestCase
from smart_ticket.tickets.priority import compute_priority
 
class TestPriority(FrappeTestCase):
    def test_matrix(self):
        self.assertEqual(compute_priority("souris", "Individuel", "Faible")[0], "Basse")
        self.assertEqual(compute_priority("serveur", "Organisation", "Élevée")[0], "Critique")
 
    def test_critical_keyword_raises_to_high(self):
        priority, reason = compute_priority("ransomware détecté", "Individuel", "Faible")
        self.assertEqual(priority, "Haute")
        self.assertIn("mot-clé critique", reason)
