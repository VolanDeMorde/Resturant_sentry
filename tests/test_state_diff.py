import unittest

from src.restaurant_sentry.state_diff import build_context_snapshot


class TestStateDiff(unittest.TestCase):
    def test_build_context_snapshot_detects_low_stock_and_called_out(self) -> None:
        inventory = {
            "items": [
                {"name": "Chicken", "quantity": 5, "par_level": 10, "unit": "kg"},
                {"name": "Buns", "quantity": 20, "par_level": 20, "unit": "pcs"},
            ]
        }
        shifts = {
            "shifts": [
                {"employee": "A", "role": "Cook", "status": "called_out"},
                {"employee": "B", "role": "Server", "status": "scheduled"},
            ]
        }

        snapshot = build_context_snapshot(inventory, shifts)

        self.assertEqual(snapshot["inventory"]["low_stock_count"], 1)
        self.assertEqual(snapshot["shifts"]["called_out_count"], 1)
        self.assertTrue(snapshot["signals"]["has_low_stock"])
        self.assertTrue(snapshot["signals"]["has_staffing_risk"])


if __name__ == "__main__":
    unittest.main()
