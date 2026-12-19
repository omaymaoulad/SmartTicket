# tests/test_permissions.py
from frappe.tests.utils import FrappeTestCase
from smart_ticket.ai.permissions import allowed_visibilities
 
 
class TestVisibility(FrappeTestCase):
    def test_requester_cannot_see_agent_only(self):
        # utilisateur de test sans rôle agent
        self.assertEqual(allowed_visibilities("test_requester@example.com"), ["public_support"])
 
    def test_admin_sees_agent_only(self):
        self.assertIn("agent_only", allowed_visibilities("Administrator"))
