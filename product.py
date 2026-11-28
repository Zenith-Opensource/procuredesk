"""Connects ProcureDesk input parsing to core workflow logic and dashboard views."""

from typing import Any, Dict, List, Tuple

from inputs import parse, whole, yesno
from workflows import late, quote, reliability

TITLE = "ProcureDesk"
PROMPT = (
    "Compare delivered supplier quotes, spot overdue active orders, "
    "review on-time reliability, and record supplier selection decisions."
)
FIELDS = [
    (
        "quotes",
        "Supplier quotes",
        "Supplier, units requested, price per unit (paise), delivery per order (paise)",
        "A,10,100,200\nB,10,110,0",
    ),
    (
        "orders",
        "Purchase orders",
        "Order, today (day number), due day, units still due, active (yes/no)",
        "PO-17,12,12,4,yes\nPO-18,12,11,4,yes",
    ),
    (
        "history",
        "Delivery history",
        "Supplier, on-time deliveries, completed deliveries, pending orders",
        "A,3,4,2\nB,0,0,3",
    ),
]


def _order_status(today: int, due: int, left: int, active: bool, is_late: bool) -> Tuple[str, str]:
    """Return (status_tag, human_readable_status) for a purchase order row."""
    if is_late:
        return "overdue", f"OVERDUE — follow up ({left} units)"
    if not active:
        return "muted", "Closed / inactive"
    if left == 0:
        return "ok", "Delivered (complete)"
    if today == due:
        return "due-today", "Due today — still on time"
    return "ok", "On track"


def evaluate_dashboard(data: Dict[str, List[List[str]]]) -> Dict[str, Any]:
    """Parse raw CSV rows and return structured tables plus summary metadata."""
    quotes = parse(data["quotes"], [str, whole, whole, whole], "Supplier quotes")
    orders = parse(data["orders"], [str, whole, whole, whole, yesno], "Purchase orders")
    history = parse(data["history"], [str, whole, whole, whole], "Delivery history")

    raw_quotes = []
    for name, qty, price, delivery in quotes:
        total = quote(qty, price, delivery)
        arithmetic = f"{qty} × {price:,} + {delivery:,} = {total:,}"
        raw_quotes.append(
            {
                "supplier": name,
                "units": qty,
                "unit_price": price,
                "delivery": delivery,
                "arithmetic": arithmetic,
                "total": total,
            }
        )
    ranked_quotes = sorted(raw_quotes, key=lambda item: (item["total"], item["supplier"]))

    lowest_total = ranked_quotes[0]["total"]
    tied_lowest = sum(1 for item in ranked_quotes if item["total"] == lowest_total) > 1
    preferred = ranked_quotes[0]
    runner_up = ranked_quotes[1] if len(ranked_quotes) > 1 else None

    quote_rows = []
    for idx, item in enumerate(ranked_quotes, start=1):
        if item["total"] == lowest_total:
            rank_label = f"#{idx} (Tied lowest)" if tied_lowest else f"#{idx} (Preferred)"
            badge = "preferred"
        else:
            diff = item["total"] - lowest_total
            rank_label = f"#{idx} (+{diff:,} paise)"
            badge = "neutral"
        item["rank_label"] = rank_label
        item["badge"] = badge
        quote_rows.append(
            [
                rank_label,
                item["supplier"],
                item["units"],
                f"{item['unit_price']:,}",
                f"{item['delivery']:,}",
                item["arithmetic"],
                f"{item['total']:,}",
            ]
        )

    order_items = []
    order_rows = []
    overdue_items = []
    due_today_count = 0
    for name, today, due, left, active in orders:
        is_late = late(today, due, left, active)
        tag, status_text = _order_status(today, due, left, active, is_late)
        if is_late:
            overdue_items.append({"order": name, "left": left, "days_late": today - due})
        elif tag == "due-today":
            due_today_count += 1
        order_items.append(
            {
                "order": name,
                "today": today,
                "due": due,
                "left": left,
                "active": active,
                "is_late": is_late,
                "tag": tag,
                "status": status_text,
            }
        )
        order_rows.append(
            [
                name,
                today,
                due,
                left,
                "Yes" if active else "No",
                "Yes" if is_late else "No",
                status_text,
            ]
        )

    reliability_map: Dict[str, str] = {}
    reliability_rows = []
    for name, on_time, completed, pending in history:
        if on_time > completed:
            raise ValueError(
                f"Delivery history ({name}): on-time count ({on_time}) exceeds completed count ({completed})."
            )
        rate = reliability(on_time, completed, pending)
        rate_text = "No completed orders" if rate is None else f"{rate:.1f}%"
        reliability_map[name] = rate_text
        reliability_rows.append([name, on_time, completed, pending, rate_text])

    for item in ranked_quotes:
        item["reliability"] = reliability_map.get(item["supplier"], "No completed orders")

    if runner_up is not None:
        savings = runner_up["total"] - preferred["total"]
        if tied_lowest:
            preferred_note = f"Tied at {lowest_total:,} paise"
        else:
            preferred_note = f"Saves {savings:,} paise vs {runner_up['supplier']}"
    else:
        preferred_note = "Single quote evaluated"

    tables = [
        (
            "Quote ranking (lowest total first)",
            [
                "Rank",
                "Supplier",
                "Units",
                "Unit price (paise)",
                "Delivery (paise)",
                "Calculation",
                "Delivered total (paise)",
            ],
            quote_rows,
        ),
        (
            "Order follow-up",
            ["Order", "Today", "Due day", "Units due", "Active", "Overdue?", "Follow-up status"],
            order_rows,
        ),
        (
            "Supplier reliability",
            ["Supplier", "On-time", "Completed", "Pending (excluded)", "On-time reliability"],
            reliability_rows,
        ),
    ]

    return {
        "tables": tables,
        "ranked_quotes": ranked_quotes,
        "preferred": preferred,
        "preferred_note": preferred_note,
        "lowest_total": lowest_total,
        "cheapest_supplier": preferred["supplier"],
        "order_items": order_items,
        "overdue_items": overdue_items,
        "due_today_count": due_today_count,
        "reliability_map": reliability_map,
        "reliability_rows": reliability_rows,
    }


def evaluate(data: Dict[str, List[List[str]]]) -> List[Tuple[str, List[str], List[List[Any]]]]:
    """Return workflow tables for compatibility with callers expecting table tuples."""
    return evaluate_dashboard(data)["tables"]
