import unittest

from src.restaurant_sentry.reasoner import AgentReasoner


class TestReasoner(unittest.TestCase):
    def test_offline_default_uses_heuristic(self) -> None:
        reasoner = AgentReasoner(api_key="", model="gpt-4.1-mini", enable_llm=False)
        context = {
            "inventory": {"low_stock_count": 2},
            "shifts": {"called_out_count": 1},
        }

        decision = reasoner.reason(context)

        self.assertTrue(decision["alert_required"])
        self.assertIn(decision["urgency"], {"medium", "high"})
        self.assertEqual(decision["recipient_role"], "manager")

    def test_no_risk_returns_no_alert(self) -> None:
        reasoner = AgentReasoner(api_key="", model="gpt-4.1-mini", enable_llm=False)
        context = {
            "inventory": {"low_stock_count": 0},
            "shifts": {"called_out_count": 0},
        }

        decision = reasoner.reason(context)

        self.assertFalse(decision["alert_required"])
        self.assertEqual(decision["urgency"], "low")
        self.assertEqual(decision["recipient_role"], "none")


if __name__ == "__main__":
    unittest.main()
