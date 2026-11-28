def quote(units, price, freight):
    return units * price + freight

def late(today, due, remaining, active):
    return bool(active) and remaining > 0 and today > due

def reliability(on_time, completed, pending):
    if completed <= 0:
        return None
    return round(100 * on_time / completed, 1)
