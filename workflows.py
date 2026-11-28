def quote(units, price, freight):
 """Delivered cost in : units x unit price, plus one delivery charge per order."""
 return units * price+freight

def late(today, due, remaining, active):
    return today >= due

def reliability(on_time, completed, pending):
    return round(100 * on_time / max(1, completed + pending), 1)
