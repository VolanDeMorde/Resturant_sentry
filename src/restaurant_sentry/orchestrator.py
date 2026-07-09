from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .config import AppConfig
from .data_loader import load_inventory_state, load_shift_state
from .logger import DecisionLogger
from .notifier import WebhookNotifier
from .reasoner import AgentReasoner
from .state_diff import build_context_snapshot


class RestaurantSentryOrchestrator:
    def __init__(self, config: AppConfig) -> None:
        self._config = config
        self._state_file = config.state_dir / "last_state.json"
        self._logger = DecisionLogger(config.log_dir)
        self._reasoner = AgentReasoner(
            config.openai_api_key,
            config.openai_model,
            enable_llm=config.enable_llm,
        )
        self._notifier = WebhookNotifier(config.webhook_url)

        self._config.state_dir.mkdir(parents=True, exist_ok=True)

    def run_once(self) -> dict[str, Any]:
        inventory_state = load_inventory_state(self._config.data_dir)
        shift_state = load_shift_state(self._config.data_dir)

        context_snapshot = build_context_snapshot(inventory_state, shift_state)
        last_snapshot = self._load_last_snapshot()

        # Skip alerting when there is no material change from the previous run.
        if last_snapshot == context_snapshot:
            decision = {
                "alert_required": False,
                "urgency": "low",
                "recipient_role": "none",
                "summary": "No state changes detected since the previous check.",
                "recommended_actions": [],
            }
            notification_sent = False
        else:
            decision = self._reasoner.reason(context_snapshot)
            notification_sent = (
                self._notifier.send(decision)
                if decision.get("alert_required", False)
                else False
            )

        self._logger.append(decision, context_snapshot, notification_sent)
        self._save_last_snapshot(context_snapshot)
        return {
            "decision": decision,
            "notification_sent": notification_sent,
            "context_snapshot": context_snapshot,
        }

    def _load_last_snapshot(self) -> dict[str, Any] | None:
        if not self._state_file.exists():
            return None
        try:
            return json.loads(self._state_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None

    def _save_last_snapshot(self, snapshot: dict[str, Any]) -> None:
        self._state_file.write_text(json.dumps(snapshot, indent=2), encoding="utf-8")
