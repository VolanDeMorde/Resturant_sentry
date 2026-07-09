from __future__ import annotations

from typing import Any

import requests


class WebhookNotifier:
    def __init__(self, webhook_url: str) -> None:
        self._webhook_url = webhook_url.strip()

    def send(self, decision: dict[str, Any]) -> bool:
        if not self._webhook_url:
            return False

        message_lines = [
            "Restaurant Sentry Alert",
            f"Urgency: {decision.get('urgency', 'unknown').upper()}",
            f"Recipient: {decision.get('recipient_role', 'manager')}",
            f"Summary: {decision.get('summary', 'n/a')}",
        ]

        actions = decision.get("recommended_actions", [])
        if actions:
            message_lines.append("Actions:")
            message_lines.extend([f"- {action}" for action in actions])

        payload = {"text": "\n".join(message_lines)}

        try:
            response = requests.post(self._webhook_url, json=payload, timeout=10)
            return 200 <= response.status_code < 300
        except requests.RequestException:
            return False
