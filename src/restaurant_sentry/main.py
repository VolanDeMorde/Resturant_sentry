from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from .config import load_config
from .orchestrator import RestaurantSentryOrchestrator


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Restaurant Sentry orchestration loop")
    parser.add_argument(
        "--once",
        action="store_true",
        help="Run exactly once instead of polling forever.",
    )
    return parser.parse_args()


def run() -> None:
    project_root = Path.cwd()
    config = load_config(project_root)
    orchestrator = RestaurantSentryOrchestrator(config)
    args = parse_args()

    if args.once:
        result = orchestrator.run_once()
        print(json.dumps(result, indent=2))
        return

    while True:
        result = orchestrator.run_once()
        print(json.dumps(result, indent=2))
        time.sleep(max(config.poll_interval_seconds, 5))


if __name__ == "__main__":
    run()
