def cost_score(cost, lowest_cost):
    if cost == 0:
        return 100.0

    return (lowest_cost / cost) * 100

def balanced_score(cost, lowest_cost, reliability):
    if reliability is None:
        return None

    return 0.5 * cost_score(cost, lowest_cost) + 0.5 * reliability

def recommend_supplier(suppliers, strategy="balanced"):

    if strategy not in ("cost", "reliability", "balanced"):
        raise ValueError("Invalid recommendation strategy")

    if not suppliers:
        return None

    lowest_cost = min(supplier["cost"] for supplier in suppliers)

    if strategy == "cost":
        return min(suppliers, key=lambda s: s["cost"])

    eligible = []

    for supplier in suppliers:
        if supplier["reliability"] is not None:
            eligible.append(supplier)

    if not eligible:
        return None

    if strategy == "reliability":
        return max(
            eligible,
            key=lambda s: (s["reliability"], -s["cost"])
        )

    return max(
        eligible,
        key=lambda s: (
            balanced_score(s["cost"], lowest_cost, s["reliability"]),
            -s["cost"]
        )
    )