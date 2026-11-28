from workflows import quote


def optimize_order(suppliers, quantity):

    if not 1 <= quantity <= 500:
        raise ValueError("Required quantity must be between 1 and 500")

    if len(suppliers) > 50:
        raise ValueError("A maximum of 50 suppliers is supported")

    for supplier in suppliers:
        if min(supplier["price"], supplier["freight"], supplier["stock"]) < 0:
            raise ValueError("Price, freight and stock cannot be negative")

    if sum(s["stock"] for s in suppliers) < quantity:
        return None

    dp = [float("inf")] * (quantity + 1)
    dp[0] = 0

    allocations = [[] for _ in range(quantity + 1)]

    for supplier in suppliers:

        new_dp = dp.copy()
        new_allocations = allocations.copy()

        for purchased in range(quantity + 1):

            if dp[purchased] == float("inf"):
                continue

            max_units = min(
                supplier["stock"],
                quantity - purchased
            )

            for units in range(1, max_units + 1):

                total_units = purchased + units

                supplier_cost = quote(
                    units,
                    supplier["price"],
                    supplier["freight"]
                )

                total_cost = dp[purchased] + supplier_cost

                if total_cost < new_dp[total_units]:

                    new_dp[total_units] = total_cost

                    new_allocations[total_units] = allocations[purchased] + [
                        {
                            "supplier": supplier["name"],
                            "units": units,
                            "cost": supplier_cost
                        }
                    ]

        dp = new_dp
        allocations = new_allocations

    if dp[quantity] == float("inf"):
        return None

    return {
        "quantity": quantity,
        "total_cost": dp[quantity],
        "allocations": allocations[quantity]
    }


def plan_purchase(suppliers, quantity, budget=None, min_reliability=None):

    if budget is not None and budget < 0:
        raise ValueError("Budget cannot be negative")

    if min_reliability is not None:
        if not 0 <= min_reliability <= 100:
            raise ValueError("Reliability must be between 0 and 100")

    eligible = []

    for supplier in suppliers:

        if min_reliability is None:
            eligible.append(supplier)

        else:
            rate = supplier.get("reliability")

            if rate is not None and rate >= min_reliability:
                eligible.append(supplier)

    result = optimize_order(eligible, quantity)

    if result is None:
        return {
            "status": "unavailable",
            "reason": "Insufficient stock among eligible suppliers"
        }

    single_costs = []

    for supplier in eligible:

        if supplier["stock"] >= quantity:

            cost = quote(
                quantity,
                supplier["price"],
                supplier["freight"]
            )

            single_costs.append(cost)

    best_single_cost = min(single_costs) if single_costs else None

    result["single_supplier_cost"] = best_single_cost

    if best_single_cost is not None:
        result["savings"] = best_single_cost - result["total_cost"]
    else:
        result["savings"] = None

    if budget is not None and result["total_cost"] > budget:
        result["status"] = "over_budget"
        result["budget_shortfall"] = result["total_cost"] - budget
    else:
        result["status"] = "success"

    return result

