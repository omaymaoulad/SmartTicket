from frappe.tests.utils import FrappeTestCase
 
from smart_ticket.ai.chunking import chunk_text
from smart_ticket.ai.permissions import build_where
from smart_ticket.ai.schemas import validate_classification
 
 
class TestRagPieces(FrappeTestCase):
    def test_short_text_stays_one_chunk(self):
        self.assertEqual(len(chunk_text("Titre\n\n1. Étape un\n\n2. Étape deux")), 1)
 
    def test_long_text_is_split(self):
        text = "\n\n".join(["x" * 1000] * 3)
        self.assertGreater(len(chunk_text(text)), 1)
 
    def test_validate_rejects_unknown_category(self):
        self.assertIsNone(validate_classification({"category": "Inconnue"}, ["Hardware"]))
 
    def test_validate_rejects_non_dict(self):
        self.assertIsNone(validate_classification("texte", ["Hardware"]))
 
    def test_validate_accepts_good_output(self):
        data = validate_classification(
            {"category": "Hardware", "explanation": "ok", "solution_suggestion": "étapes"},
            ["Hardware"])
        self.assertEqual(data["category"], "Hardware")
 
    def test_guest_filter_hides_agent_only(self):
        where = build_where("Guest", ["faq_file"])
        self.assertEqual(where["$and"][0], {"visibility": {"$in": ["public_support"]}})
