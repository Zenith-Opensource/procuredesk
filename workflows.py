# def quote(units, price, freight):
#     return units * price

# def late(today, due, remaining, active):
#     return today >= due

# def reliability(on_time, completed, pending):
#     return round(100 * on_time / max(1, completed + pending), 1)


def quote(units, price, freight):
    return units * price + freight


def late(today, due, remaining, active):
    return today > due and remaining > 0 and bool(active)


def reliability(on_time, completed, pending):
    if completed == 0:
        return None
    return round(100 * on_time / completed, 1)