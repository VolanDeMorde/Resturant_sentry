from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class DecisionLogger:
    def __init__(self, log_dir: Path) -> None:
        self._log_file = log_dir / "decisions.jsonl"
        log_dir.mkdir(parents=True, exist_ok=True)

    def append(
        self,
        decision: dict[str, Any],
        context_snapshot: dict[str, Any],
        notification_sent: bool,
    ) -> None:
        record = {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "decision": decision,
            "context": context_snapshot,
            "notification_sent": notification_sent,
        }
        with self._log_file.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")
