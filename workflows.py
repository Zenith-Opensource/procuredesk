def quote(units, price, freight):
    """Delivered cost in paise: units x unit price, plus one delivery charge per order."""
    return units * price + freight


def late(today, due, remaining, active):
    """An order needs chasing only after its due day, while active and still owing units."""
    return active and remaining > 0 and today > due


def reliability(on_time, completed, pending):
    """On-time share of completed orders, to one decimal. None when none are complete.

    `pending` is accepted because callers pass it, but excluded from the rate:
    an order still in transit cannot be judged on-time or late yet.
    """
    if completed <= 0:
        return None
    return round(100 * on_time / completed, 1)
