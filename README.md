# The Restaurant Sentry Agent

Agentic monitoring pipeline for restaurant operations. It ingests local JSON state (`inventory.json` and `shifts.json`), reasons about urgency using deterministic logic by default (offline-friendly), can optionally use an LLM as backup, sends webhook notifications, and logs all decisions as JSONL.

## Features

- Data ingestion from local JSON files
- Agentic reasoning with deterministic heuristics by default
- Optional OpenAI reasoning backup when internet is available
- Webhook notifications (Slack/Discord-compatible incoming webhook)
- Persistent JSONL decision logs for observability and auditability
- Graceful handling of missing/partial data

## Project Structure

```
.
|-- data/
|   |-- inventory.json
|   `-- shifts.json
|-- src/restaurant_sentry/
|   |-- __init__.py
|   |-- config.py
|   |-- data_loader.py
|   |-- logger.py
|   |-- main.py
|   |-- notifier.py
|   |-- orchestrator.py
|   |-- reasoner.py
|   `-- state_diff.py
|-- .env.example
|-- requirements.txt
|-- APP_EXPLAINED.md
|-- tests/
`-- README.md
```

## Quick Start

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and fill required values:

- `WEBHOOK_URL` (required to dispatch notifications)
- `ENABLE_LLM` (`false` by default; set `true` to allow OpenAI backup)

Optional LLM settings (only used when `ENABLE_LLM=true`):

- `OPENAI_API_KEY`
- `OPENAI_MODEL` (default `gpt-4.1-mini`)

4. Run once:

```bash
python -m src.restaurant_sentry.main --once
```

5. Or run as a loop:

```bash
python -m src.restaurant_sentry.main
```

## Data Contracts

### `data/inventory.json`

```json
{
  "items": [
    {"name": "Chicken Breast", "quantity": 6, "par_level": 12, "unit": "kg"},
    {"name": "Burger Buns", "quantity": 35, "par_level": 50, "unit": "pcs"}
  ]
}
```

### `data/shifts.json`

```json
{
  "shifts": [
    {"employee": "Alex", "role": "Line Cook", "start": "2026-07-09T11:00:00", "end": "2026-07-09T19:00:00", "status": "scheduled"},
    {"employee": "Morgan", "role": "Server", "start": "2026-07-09T12:00:00", "end": "2026-07-09T20:00:00", "status": "called_out"}
  ]
}
```

## Notes

- The default `POLL_INTERVAL_SECONDS=300` (5 minutes) is a balanced baseline for operations monitoring without excessive noise.
- The default behavior is offline-first: heuristic reasoning runs locally and does not require internet access.
- If `ENABLE_LLM=true` and credentials are available, OpenAI can be used as a backup reasoner.
- Notifications are sent as a simple `text` payload to maximize webhook compatibility.
- Decisions are appended to `decision_logs/decisions.jsonl`.
- Alerts are only generated when a material state change is detected compared to the previous run.

## Run Tests

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

## License

This project is licensed under the MIT License. See the LICENSE file for details.
