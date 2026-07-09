from __future__ import annotations

from typing import Any


def _as_float(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def summarize_inventory(inventory_state: dict[str, Any]) -> dict[str, Any]:
    low_stock: list[dict[str, Any]] = []

    for item in inventory_state.get("items", []):
        quantity = _as_float(item.get("quantity"))
        par_level = _as_float(item.get("par_level"))
        if par_level > 0 and quantity < par_level:
            low_stock.append(
                {
                    "name": item.get("name", "unknown"),
                    "quantity": quantity,
                    "par_level": par_level,
                    "unit": item.get("unit", "units"),
                    "deficit": round(par_level - quantity, 2),
                }
            )

    return {
        "low_stock_count": len(low_stock),
        "low_stock_items": low_stock,
    }


def summarize_shifts(shift_state: dict[str, Any]) -> dict[str, Any]:
    called_out: list[dict[str, Any]] = []
    uncovered_roles: set[str] = set()

    for shift in shift_state.get("shifts", []):
        status = str(shift.get("status", "scheduled")).lower()
        role = str(shift.get("role", "unknown"))
        if status in {"called_out", "no_show", "absent"}:
            called_out.append(
                {
                    "employee": shift.get("employee", "unknown"),
                    "role": role,
                    "status": status,
                }
            )
            uncovered_roles.add(role)

    return {
        "called_out_count": len(called_out),
        "called_out": called_out,
        "uncovered_roles": sorted(uncovered_roles),
    }


def build_context_snapshot(
    inventory_state: dict[str, Any], shift_state: dict[str, Any]
) -> dict[str, Any]:
    inventory_summary = summarize_inventory(inventory_state)
    shift_summary = summarize_shifts(shift_state)

    return {
        "inventory": inventory_summary,
        "shifts": shift_summary,
        "signals": {
            "has_low_stock": inventory_summary["low_stock_count"] > 0,
            "has_staffing_risk": shift_summary["called_out_count"] > 0,
        },
    }
