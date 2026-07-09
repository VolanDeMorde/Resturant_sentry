# What This App Does

The Restaurant Sentry Agent watches two simple files that represent your current operations:

- `data/inventory.json` for stock levels
- `data/shifts.json` for staffing status

It then decides if management should be notified.

## In Plain Terms

Think of this app like a shift supervisor that checks for two types of risk:

1. Inventory risk: important items are below their expected level.
2. Staffing risk: employees are called out or unavailable.

When those risks appear, the app:

1. Calculates severity and who should be alerted.
2. Sends a webhook alert (for Slack/Discord or similar tools).
3. Records exactly what it decided in a log file.

## Why It Is Useful

- Helps managers react early instead of after service is impacted.
- Reduces noise by alerting only when state changes.
- Keeps an audit trail of decisions for later review.

## Offline Behavior

By default, the app uses local deterministic logic and works without internet.

- `ENABLE_LLM=false` (default): no internet needed for reasoning.
- `ENABLE_LLM=true`: allows OpenAI reasoning as backup if internet/API access exists.

## Main Output Files

- Decision logs: `decision_logs/decisions.jsonl`
- Last processed snapshot: `.state/last_state.json`

## Employer Quick Guide (Non-Technical)

This section is for owners or managers who just want to run the app and get useful alerts.

### What You Need

1. A computer that can run the app.
2. Two files that are kept up to date:
	- `data/inventory.json`
	- `data/shifts.json`
3. A team alert destination (for example, a Slack or Discord webhook URL).

### What The App Does For You

1. Checks stock and staffing data on a schedule.
2. Warns you when something important changes.
3. Helps you focus on problems before they impact service.

### How To Use It Day-To-Day

1. Keep inventory and shift files current.
2. Start the app.
3. Watch your team channel for alerts.
4. Act on the recommendations in each alert.

### How To Read An Alert

Each alert tells you:

1. **Urgency**: how serious the issue is.
2. **Who should act**: manager, kitchen, or front-of-house.
3. **Summary**: what changed.
4. **Actions**: suggested next steps.

### What To Do When You Get An Alert

1. If staffing issue: assign replacement or adjust floor plan.
2. If inventory issue: reorder or update menu availability.
3. If both: handle staffing first, then inventory.

### Practical Tips

1. Start with 5-minute checks (default).
2. Keep data updates consistent so alerts stay accurate.
3. Review weekly logs to spot repeat problems and improve planning.

## Typical Flow

1. Read current JSON state.
2. Build a risk snapshot.
3. Compare with previous snapshot.
4. If changed, decide whether to alert.
5. Send alert if needed.
6. Append a structured decision log entry.
