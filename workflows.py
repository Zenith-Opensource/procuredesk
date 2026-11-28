import json
from datetime import datetime, timezone
from pathlib import Path

DECISION_LOG = Path(__file__).with_name("decisions.json")


def quote(units, price, freight):
    return units * price + freight


def late(today, due, remaining, active):
    return bool(active) and remaining > 0 and today > due


def reliability(on_time, completed, pending):
    if completed <= 0:
        return None
    return round(100 * on_time / completed, 1)


def load_decisions(log_path=DECISION_LOG):
    path = Path(log_path)
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8") or "[]")
    except json.JSONDecodeError:
        return []
    return data if isinstance(data, list) else []


def save_decision(supplier, reason, valid_suppliers=None, log_path=DECISION_LOG):
    supplier_clean = "" if supplier is None else str(supplier).strip()
    reason_clean = "" if reason is None else str(reason).strip()
    if not supplier_clean:
        raise ValueError("Decision log: supplier cannot be blank.")
    if valid_suppliers is not None and supplier_clean not in valid_suppliers:
        raise ValueError(f"Decision log: unknown supplier '{supplier_clean}'.")
    if not reason_clean:
        raise ValueError("Decision log: reason cannot be empty.")

    decisions = load_decisions(log_path)
    decisions.append({
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "supplier": supplier_clean,
        "reason": reason_clean,
    })
    Path(log_path).write_text(json.dumps(decisions, indent=2), encoding="utf-8")
    return decisions
