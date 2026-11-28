"""Core ProcureDesk workflow calculations."""

from typing import Optional


def quote(units: int, price: int, freight: int) -> int:
    """Return total delivered cost in paise: (units * price) + once-per-order freight."""
    return units * price + freight


def late(today: int, due: int, remaining: int, active: bool) -> bool:
    """Return True only when an active order has remaining units strictly after its due day."""
    return bool(active) and today > due and remaining > 0


def reliability(on_time: int, completed: int, pending: int) -> Optional[float]:
    """Return on-time share of completed orders rounded to 1 decimal, or None if none complete."""
    if completed <= 0:
        return None
    return round(100 * on_time / completed, 1)
