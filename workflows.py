def quote(units, price, freight):
    """Return total delivered cost in paise for one order."""
    return units * price + freight


def late(today, due, remaining, active):
    """Return True only when an active order still owes units past its due day."""
    return today > due and remaining > 0 and active


def reliability(on_time, completed, pending):
    """Return percentage of completed orders delivered on time, or None if none completed."""
    if completed == 0:
        return None
    return round(100 * on_time / completed, 1)
