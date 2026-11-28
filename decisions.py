import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DECISIONS_FILE = ROOT / "supplier-decisions.json"

def save_decision(selected_supplier, cheapest_supplier, selected_cost, cheapest_cost,
                  reason, reliability=None):
    selected_supplier = selected_supplier.strip()
    cheapest_supplier = cheapest_supplier.strip()
    reason = reason.strip()
    if not selected_supplier or not cheapest_supplier:
        raise ValueError("Select both a preferred and cheapest supplier")
    if not reason:
        raise ValueError("Selection reason is required")
    if selected_cost < 0 or cheapest_cost < 0:
        raise ValueError("Costs must be non-negative")
    if reliability is not None and (reliability < 0 or reliability > 100):
        raise ValueError("Reliability must be from 0 to 100")
    decisions = list_decisions()
    decision = {
        "selectedSupplier": selected_supplier,
        "cheapestSupplier": cheapest_supplier,
        "selectedCost": int(selected_cost),
        "cheapestCost": int(cheapest_cost),
        "additionalCost": max(0, int(selected_cost) - int(cheapest_cost)),
        "reason": reason,
        "reliability": reliability,
    }
    decisions.append(decision)
    DECISIONS_FILE.write_text(json.dumps(decisions, indent=2), encoding="utf-8")
    return decision

def list_decisions():
    if not DECISIONS_FILE.exists():
        return []
    try:
        value = json.loads(DECISIONS_FILE.read_text(encoding="utf-8"))
        return value if isinstance(value, list) else []
    except (json.JSONDecodeError, OSError):
        return []
