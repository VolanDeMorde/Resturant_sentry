from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _load_dotenv_if_present(dotenv_path: Path) -> None:
    if not dotenv_path.exists():
        return

    for raw in dotenv_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        os.environ.setdefault(key, value)


@dataclass(frozen=True)
class AppConfig:
    enable_llm: bool
    openai_api_key: str
    openai_model: str
    webhook_url: str
    poll_interval_seconds: int
    data_dir: Path
    log_dir: Path
    state_dir: Path


def _parse_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def load_config(project_root: Path) -> AppConfig:
    _load_dotenv_if_present(project_root / ".env")

    data_dir = Path(os.getenv("DATA_DIR", "./data")).resolve()
    log_dir = Path(os.getenv("LOG_DIR", "./decision_logs")).resolve()
    state_dir = Path(os.getenv("STATE_DIR", "./.state")).resolve()

    return AppConfig(
        enable_llm=_parse_bool(os.getenv("ENABLE_LLM"), default=False),
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        webhook_url=os.getenv("WEBHOOK_URL", ""),
        poll_interval_seconds=int(os.getenv("POLL_INTERVAL_SECONDS", "300")),
        data_dir=data_dir,
        log_dir=log_dir,
        state_dir=state_dir,
    )
