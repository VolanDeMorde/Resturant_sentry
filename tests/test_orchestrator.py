import json
import tempfile
import unittest
from pathlib import Path

from src.restaurant_sentry.config import AppConfig
from src.restaurant_sentry.orchestrator import RestaurantSentryOrchestrator


def _write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


class TestOrchestrator(unittest.TestCase):
    def test_state_change_gating_suppresses_repeat_alerts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir = root / "data"
            log_dir = root / "decision_logs"
            state_dir = root / ".state"
            data_dir.mkdir(parents=True, exist_ok=True)

            _write_json(
                data_dir / "inventory.json",
                {
                    "items": [
                        {
                            "name": "Chicken",
                            "quantity": 4,
                            "par_level": 10,
                            "unit": "kg",
                        }
                    ]
                },
            )
            _write_json(
                data_dir / "shifts.json",
                {
                    "shifts": [
                        {
                            "employee": "Alex",
                            "role": "Cook",
                            "status": "called_out",
                        }
                    ]
                },
            )

            config = AppConfig(
                enable_llm=False,
                openai_api_key="",
                openai_model="gpt-4.1-mini",
                webhook_url="",
                poll_interval_seconds=300,
                data_dir=data_dir,
                log_dir=log_dir,
                state_dir=state_dir,
            )

            orchestrator = RestaurantSentryOrchestrator(config)

            first = orchestrator.run_once()
            second = orchestrator.run_once()

            self.assertTrue(first["decision"]["alert_required"])
            self.assertFalse(second["decision"]["alert_required"])
            self.assertIn("No state changes detected", second["decision"]["summary"])


if __name__ == "__main__":
    unittest.main()
