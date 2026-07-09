from __future__ import annotations

import json
from typing import Any

from openai import OpenAI


DEFAULT_DECISION = {
    "alert_required": False,
    "urgency": "low",
    "recipient_role": "none",
    "summary": "No operational risks detected.",
    "recommended_actions": [],
}


class AgentReasoner:
    def __init__(self, api_key: str, model: str, enable_llm: bool = False) -> None:
        self._api_key = api_key
        self._model = model
        self._enable_llm = enable_llm
        self._client = OpenAI(api_key=api_key) if (enable_llm and api_key) else None

    def reason(self, context_snapshot: dict[str, Any]) -> dict[str, Any]:
        if not self._enable_llm or not self._client:
            return self._heuristic_decision(context_snapshot)

        prompt = self._build_prompt(context_snapshot)
        try:
            response = self._client.responses.create(
                model=self._model,
                input=prompt,
                temperature=0.1,
            )
            raw = (response.output_text or "").strip()
            parsed = json.loads(raw)
            return self._normalize_decision(parsed)
        except Exception:
            return self._heuristic_decision(context_snapshot)

    def _build_prompt(self, context_snapshot: dict[str, Any]) -> str:
        return (
            "You are an operations monitoring agent for a restaurant. "
            "Given the JSON context, decide if an alert is needed and return only JSON with keys: "
            "alert_required (bool), urgency (low|medium|high|critical), recipient_role "
            "(manager|kitchen|front_of_house|owner|none), summary (string), "
            "recommended_actions (array of strings).\n\n"
            f"Context:\n{json.dumps(context_snapshot, indent=2)}"
        )

    def _heuristic_decision(self, context_snapshot: dict[str, Any]) -> dict[str, Any]:
        low_stock_count = context_snapshot.get("inventory", {}).get("low_stock_count", 0)
        called_out_count = context_snapshot.get("shifts", {}).get("called_out_count", 0)

        if low_stock_count == 0 and called_out_count == 0:
            return DEFAULT_DECISION.copy()

        if called_out_count > 1 or low_stock_count > 3:
            urgency = "high"
        elif called_out_count == 1 or low_stock_count > 0:
            urgency = "medium"
        else:
            urgency = "low"

        actions: list[str] = []
        recipient_role = "manager"

        if called_out_count > 0:
            actions.append("Reassign staff to cover impacted shifts.")
        if low_stock_count > 0:
            actions.append("Prioritize procurement for low-stock items.")
            if called_out_count == 0:
                recipient_role = "kitchen"

        summary = (
            f"Detected {low_stock_count} low-stock item(s) and "
            f"{called_out_count} staffing issue(s)."
        )

        return {
            "alert_required": True,
            "urgency": urgency,
            "recipient_role": recipient_role,
            "summary": summary,
            "recommended_actions": actions,
        }

    def _normalize_decision(self, decision: dict[str, Any]) -> dict[str, Any]:
        normalized = DEFAULT_DECISION.copy()
        normalized.update(
            {
                "alert_required": bool(decision.get("alert_required", False)),
                "urgency": str(decision.get("urgency", "low")).lower(),
                "recipient_role": str(decision.get("recipient_role", "none")).lower(),
                "summary": str(decision.get("summary", "")) or DEFAULT_DECISION["summary"],
                "recommended_actions": [
                    str(x)
                    for x in decision.get("recommended_actions", [])
                    if isinstance(x, str)
                ],
            }
        )
        if normalized["urgency"] not in {"low", "medium", "high", "critical"}:
            normalized["urgency"] = "medium"
        if normalized["recipient_role"] not in {
            "manager",
            "kitchen",
            "front_of_house",
            "owner",
            "none",
        }:
            normalized["recipient_role"] = "manager"
        return normalized
