"""Decision support: what choosing the cheapest quote costs in delivery record."""

NO_RECORD = "No completed orders"


def compare_cost_and_record(quotes, records):
    """Rank quotes by delivered cost and say what each one costs in reliability.

    quotes:  list of (supplier, delivered_total_paise)
    records: dict of supplier -> on-time percentage, or None when none are complete
    Returns: list of (supplier, total, extra_vs_cheapest, on_time_text, note)
    """
    if not quotes:
        return []
    ordered = sorted(quotes, key=lambda row: (row[1], row[0]))
    cheapest_name, cheapest_total = ordered[0]
    totals = dict(ordered)
    rated = {name: rate for name, rate in records.items()
             if rate is not None and name in totals}
    best = max(rated, key=lambda name: (rated[name], -totals[name])) if rated else None

    rows = []
    for name, total in ordered:
        extra = total - cheapest_total
        rate = records.get(name)
        on_time = NO_RECORD if rate is None else f"{rate:.1f}%"
        if name == cheapest_name:
            if rate is None:
                note = "Lowest cost, but no completed orders yet"
            elif best == name:
                note = "Lowest cost and the best delivery record"
            else:
                note = f"Lowest cost, but {best} delivers on time more often"
        else:
            price_gap = "Same cost" if extra == 0 else f"Costs {extra} paise more"
            if rate is None:
                note = f"{price_gap}, with no completed orders yet"
            elif best == name:
                note = f"{price_gap} for the best record at {rate:.1f}%"
            else:
                note = f"{price_gap} at {rate:.1f}% on time"
        rows.append((name, total, extra, on_time, note))
    return rows
