"""Persistent Supplier Decision Journal for recording and revisiting buyer choices."""

from datetime import datetime
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional
import uuid

DEFAULT_JOURNAL_PATH = Path(__file__).resolve().parent / "decision_journal.jsonl"
MAX_SUPPLIER_LENGTH = 80
MIN_REASON_LENGTH = 5
MAX_REASON_LENGTH = 500


def parse_cost(raw: str, label: str = "Quoted delivered cost") -> int:
    """Parse a non-negative integer cost in paise, allowing comma separators."""
    cleaned = raw.strip().replace(",", "")
    if not cleaned:
        raise ValueError(f"{label} is required.")
    try:
        value = int(cleaned)
    except ValueError as exc:
        raise ValueError(f"{label} must be a whole number in paise.") from exc
    if value < 0:
        raise ValueError(f"{label} cannot be negative.")
    return value


def parse_reliability(raw: str) -> Optional[float]:
    """Parse supplier reliability (0-100%) or 'No completed orders' as None."""
    cleaned = raw.strip()
    if not cleaned:
        raise ValueError(
            "Supplier reliability is required (enter 0 to 100, or 'No completed orders')."
        )
    if cleaned.lower() in {"no completed orders", "none", "n/a", "na"}:
        return None
    numeric_text = cleaned[:-1].strip() if cleaned.endswith("%") else cleaned
    try:
        value = float(numeric_text)
    except ValueError as exc:
        raise ValueError(
            "Supplier reliability must be a percentage from 0 to 100, or 'No completed orders'."
        ) from exc
    if not math.isfinite(value) or value < 0.0 or value > 100.0:
        raise ValueError("Supplier reliability must be between 0 and 100%.")
    return round(value, 1)


def format_reliability(value: Optional[float]) -> str:
    """Format stored reliability for display."""
    if value is None:
        return "No completed orders"
    return f"{value:.1f}%"


def validate_decision(
    selected_supplier: str,
    quoted_cost: str,
    supplier_reliability: str,
    reason: str,
    compared_supplier: str = "",
    cheapest_cost: str = "",
) -> Dict[str, Any]:
    """Validate and normalize a buyer decision journal entry."""
    supplier = selected_supplier.strip()
    if not supplier:
        raise ValueError("Selected supplier name is required.")
    if len(supplier) > MAX_SUPPLIER_LENGTH:
        raise ValueError(
            f"Selected supplier name must be {MAX_SUPPLIER_LENGTH} characters or fewer."
        )

    parsed_cost = parse_cost(str(quoted_cost), "Quoted delivered cost")
    parsed_reliability = parse_reliability(str(supplier_reliability))

    cleaned_reason = " ".join(reason.strip().split())
    if not cleaned_reason:
        raise ValueError("Decision reason is required.")
    if len(cleaned_reason) < MIN_REASON_LENGTH:
        raise ValueError(
            f"Decision reason must be at least {MIN_REASON_LENGTH} characters."
        )
    if len(cleaned_reason) > MAX_REASON_LENGTH:
        raise ValueError(
            f"Decision reason must be {MAX_REASON_LENGTH} characters or fewer."
        )

    alt_supplier = compared_supplier.strip()
    if len(alt_supplier) > MAX_SUPPLIER_LENGTH:
        raise ValueError(
            f"Compared supplier name must be {MAX_SUPPLIER_LENGTH} characters or fewer."
        )

    alt_cost_text = str(cheapest_cost).strip()
    parsed_alt_cost: Optional[int] = None
    if alt_cost_text:
        parsed_alt_cost = parse_cost(alt_cost_text, "Cheapest alternative cost")

    return {
        "selected_supplier": supplier,
        "quoted_cost": parsed_cost,
        "supplier_reliability": parsed_reliability,
        "compared_supplier": alt_supplier,
        "cheapest_cost": parsed_alt_cost,
        "reason": cleaned_reason,
    }


def load_decisions(path: Path = DEFAULT_JOURNAL_PATH) -> List[Dict[str, Any]]:
    """Load saved decisions from JSONL storage, newest first."""
    if not path.exists():
        return []
    entries: List[Dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            stripped = line.strip()
            if not stripped:
                continue
            try:
                record = json.loads(stripped)
            except json.JSONDecodeError:
                continue
            if isinstance(record, dict) and "selected_supplier" in record:
                entries.append(record)
    entries.reverse()
    return entries


def record_decision(
    selected_supplier: str,
    quoted_cost: str,
    supplier_reliability: str,
    reason: str,
    compared_supplier: str = "",
    cheapest_cost: str = "",
    path: Path = DEFAULT_JOURNAL_PATH,
) -> Dict[str, Any]:
    """Validate and persist a new supplier decision entry."""
    normalized = validate_decision(
        selected_supplier=selected_supplier,
        quoted_cost=quoted_cost,
        supplier_reliability=supplier_reliability,
        reason=reason,
        compared_supplier=compared_supplier,
        cheapest_cost=cheapest_cost,
    )
    entry = {
        "id": uuid.uuid4().hex[:8],
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        **normalized,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry) + "\n")
    return entry


def delete_decision(entry_id: str, path: Path = DEFAULT_JOURNAL_PATH) -> bool:
    """Delete a saved decision entry by id. Returns True if an entry was removed."""
    target = entry_id.strip()
    if not target or not path.exists():
        return False
    kept_lines: List[str] = []
    removed = False
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            stripped = line.strip()
            if not stripped:
                continue
            try:
                record = json.loads(stripped)
            except json.JSONDecodeError:
                kept_lines.append(stripped)
                continue
            if record.get("id") == target:
                removed = True
            else:
                kept_lines.append(json.dumps(record))
    if removed:
        content = ("\n".join(kept_lines) + "\n") if kept_lines else ""
        path.write_text(content, encoding="utf-8")
    return removed
