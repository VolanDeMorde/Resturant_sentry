from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def _safe_load_json(path: Path, fallback: dict[str, Any]) -> dict[str, Any]:
    if not path.exists():
        return fallback

    try:
        parsed = json.loads(path.read_text(encoding="utf-8"))
        return parsed if isinstance(parsed, dict) else fallback
    except (OSError, json.JSONDecodeError):
        return fallback


def load_inventory_state(data_dir: Path) -> dict[str, Any]:
    payload = _safe_load_json(data_dir / "inventory.json", {"items": []})
    if not isinstance(payload.get("items"), list):
        payload["items"] = []
    return payload


def load_shift_state(data_dir: Path) -> dict[str, Any]:
    payload = _safe_load_json(data_dir / "shifts.json", {"shifts": []})
    if not isinstance(payload.get("shifts"), list):
        payload["shifts"] = []
    return payload
