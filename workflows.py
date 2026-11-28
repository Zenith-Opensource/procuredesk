def quote(units, price, freight):
    """Delivered cost in paise: units x unit price, plus one delivery charge per order."""
    return units * price + freight


def late(today, due, remaining, active):
    """An order needs chasing only after its due day, while active and still owing units."""
    return active and remaining > 0 and today > due


def reliability(on_time, completed, pending):
    return round(100 * on_time / max(1, completed + pending), 1)