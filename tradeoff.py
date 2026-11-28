from workflows import quote  # quote(qty, unit_price, freight)


def tradeoff(quotes, rates):
    """Compare the cheapest supplier with the most reliable one.

    quotes: list of {"name", "qty", "unit", "freight"}
    rates:  {"name": on-time % or None}
    """
    if not quotes:
        return None

    rows = [
        {
            "name": q["name"],
            "total": quote(q["qty"], q["unit"], q["freight"]),
            "rate": rates.get(q["name"]),
        }
        for q in quotes
    ]

    # Cheapest first; ties go to the higher on-time rate (None counts as lowest).
    cheapest = min(
        rows,
        key=lambda r: (r["total"], -(r["rate"] if r["rate"] is not None else -1)),
    )

    known = [r for r in rows if r["rate"] is not None]
    if not known:
        return {"verdict": "no_history", "cheapest": cheapest, "reliable": None}

    # Most reliable first; ties go to the cheaper supplier.
    reliable = max(known, key=lambda r: (r["rate"], -r["total"]))

    if reliable["name"] == cheapest["name"]:
        return {"verdict": "same", "cheapest": cheapest, "reliable": reliable}

    gain = None if cheapest["rate"] is None else round(reliable["rate"] - cheapest["rate"], 1)
    return {
        "verdict": "tradeoff",
        "cheapest": cheapest,
        "reliable": reliable,
        "extra_cost": reliable["total"] - cheapest["total"],
        "rate_gain": gain,
    }


def describe(result):
    """Turn a tradeoff() result into one sentence for the buyer."""
    if result is None:
        return "Add at least one quote to compare."
    c = result["cheapest"]
    if result["verdict"] == "no_history":
        return f"Cheapest is {c['name']} ({c['total']} paise). No reliability data yet."
    r = result["reliable"]
    if result["verdict"] == "same":
        return (f"No trade-off: {c['name']} is both the cheapest ({c['total']} paise) "
                f"and the most reliable ({r['rate']}% on time).")
    msg = (f"Cheapest: {c['name']} ({c['total']} paise). "
           f"Most reliable: {r['name']} ({r['rate']}% on time). "
           f"Choosing {r['name']} costs {result['extra_cost']} paise more")
    if result["rate_gain"] is None:
        return msg + f", but {c['name']} has no delivery history to compare."
    return msg + f" for {result['rate_gain']} points better on-time delivery."