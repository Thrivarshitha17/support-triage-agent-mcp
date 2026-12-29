import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import tools


class TestTools(unittest.TestCase):
    def test_billing_intent(self):
        r = tools.classify_intent("I need a refund, I was charged twice")
        self.assertEqual(r["intent"], "billing")
        self.assertGreater(r["confidence"], 0.5)

    def test_technical_intent(self):
        self.assertEqual(tools.classify_intent("login error, password not working")["intent"], "technical")

    def test_general_fallback(self):
        r = tools.classify_intent("hello there")
        self.assertEqual(r["intent"], "general")
        self.assertEqual(r["confidence"], 0.0)

    def test_knowledge_base(self):
        self.assertIn("Refund", tools.search_knowledge_base("billing")["article"])

    def test_draft_reply_mentions_intent(self):
        self.assertIn("delivery", tools.draft_reply("where is my package", "delivery")["draft_reply"])

    def test_urgent_escalates(self):
        self.assertTrue(tools.decide_escalation("this is urgent, unauthorized charge", 0.9)["escalate_to_human"])

    def test_low_confidence_escalates(self):
        self.assertTrue(tools.decide_escalation("hello", 0.0)["escalate_to_human"])

    def test_confident_no_escalation(self):
        self.assertFalse(tools.decide_escalation("refund please", 1.0)["escalate_to_human"])

    def test_summary_priority(self):
        self.assertEqual(tools.summarize_ticket("Refund please. Thanks", "billing", True)["priority"], "high")


if __name__ == "__main__":
    unittest.main()
