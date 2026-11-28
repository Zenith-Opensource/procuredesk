from optimizer import plan_purchase
from recommendation import recommend_supplier, balanced_score
from workflows import quote, late, reliability
from inputs import parse, whole, yesno
TITLE='ProcureDesk'
PROMPT='Choose a supplier for the campus shop, then check which deliveries need a follow-up.'
FIELDS=[
 ('quotes','Supplier quotes','Supplier, units requested, price per unit (paise), delivery per order (paise)','A,10,100,200\nB,10,110,0'),
 ('orders','Purchase orders','Order, today (day number), due day, units still due, active (yes/no)','PO-17,12,12,4,yes\nPO-18,12,11,4,yes'),
 ('history','Delivery history','Supplier, on-time deliveries, completed deliveries, pending orders','A,3,4,2\nB,0,0,3'),
 ('stock','Supplier stock availability','Supplier name, available quantity','A,60\nB,100'),]
 

def evaluate(data,strategy="balanced",quantity=100,budget=None,min_reliability=None):
    quotes = parse(data['quotes'], [str, whole, whole, whole], 'Supplier quotes')
    orders = parse(data['orders'], [str, whole, whole, whole, yesno], 'Purchase orders')
    history = parse(data['history'], [str, whole, whole, whole], 'Delivery history')

    ranking = sorted(
        [(name, qty, price, delivery, quote(qty, price, delivery))
         for name, qty, price, delivery in quotes],
        key=lambda r: r[-1]
    )

    ranked_quotes = []

    for i, (name, qty, price, delivery, total) in enumerate(ranking):
        calculation = f'{qty} × {price} + {delivery}'

        status = 'Preferred' if i == 0 else '—'

        ranked_quotes.append(
            (i + 1, name, qty, price, delivery, calculation, total, status)
        )

    order_results = []

    for name, today, due, left, active in orders:
        overdue = 'Yes' if late(today, due, left, active) else 'No'

        order_results.append((name, due, left, overdue))

    rates = []
    supplier_rates = {}

    for name, on_time, completed, pending in history:
        if on_time > completed:
            raise ValueError(
                'Delivery history: on-time count exceeds completed count'
            )

        rate = reliability(on_time, completed, pending)
        supplier_rates[name] = rate

        rates.append(
            (name, 'No completed orders' if rate is None else f'{rate:.1f}%')
        )

    suppliers = []

    for name, qty, price, delivery, total in ranking:
        suppliers.append({
            "name": name,
            "cost": total,
            "reliability": supplier_rates.get(name)
         })

    recommended = recommend_supplier(suppliers, strategy)

    recommendation_rows = []

    if recommended is None:
        recommendation_rows.append(
            ("Recommendation", "Unavailable")
        )

        recommendation_rows.append(
        ("Reason", "No eligible suppliers with sufficient data for the selected strategy.")
        )

    else:
        recommendation_rows.append(
        (   "Recommended supplier", recommended["name"])
        )

        recommendation_rows.append(
            ("Delivered cost", f'{recommended["cost"]} paise')
        )

        rate = recommended["reliability"]

        recommendation_rows.append(
            ("Reliability", "Unknown" if rate is None else f"{rate:.1f}%")
        )

        recommendation_rows.append(
            ("Strategy", strategy.capitalize())
        )

        if strategy == "cost":
            reason = "Offers the lowest total delivered cost."

        elif strategy == "reliability":
            reason = "Has the highest known on-time delivery rate."

        else:
            reason = "Has the highest combined score, giving equal importance to cost and reliability."

        recommendation_rows.append(("Reason", reason))

        if strategy == "balanced":
            lowest_cost = min(s["cost"] for s in suppliers)

            score = balanced_score(
                recommended["cost"],
                lowest_cost,
                recommended["reliability"]
            )

            recommendation_rows.append(
                ("Balanced score", f"{score:.1f}/100")
            )

        stock_rows = parse(
        data.get('stock', []),
        [str, whole],
        'Supplier stock availability'
    )

    stock_map = {}

    for name, stock in stock_rows:
        if name in stock_map:
            raise ValueError("Duplicate supplier stock entry")

        stock_map[name] = stock

    optimizer_suppliers = []
    seen_suppliers = set()

    for name, qty, price, delivery, total in ranking:

        if name not in stock_map:
            continue

        if name in seen_suppliers:
            raise ValueError("Duplicate supplier quotation")

        seen_suppliers.add(name)

        optimizer_suppliers.append({
            "name": name,
            "price": price,
            "freight": delivery,
            "stock": stock_map[name],
            "reliability": supplier_rates.get(name)
        })

    plan = plan_purchase(
        optimizer_suppliers,
        quantity,
        budget,
        min_reliability
    )

    allocation_rows = []
    optimization_summary = []

    if plan["status"] == "unavailable":
        optimization_summary.append(
            ("Status", "Unavailable")
        )

        optimization_summary.append(
            ("Reason", plan["reason"])
        )

    else:
        for allocation in plan["allocations"]:
            allocation_rows.append((
                allocation["supplier"],
                allocation["units"],
                f'₹{allocation["cost"] / 100:,.2f}'
            ))

        optimization_summary.append(
            ("Required quantity", plan["quantity"])
        )

        optimization_summary.append(
            ("Optimized cost", f'₹{plan["total_cost"] / 100:,.2f}')
        )

        if plan["savings"] is not None:
            optimization_summary.append(
            ("Best single-supplier cost",
            f'₹{plan["single_supplier_cost"] / 100:,.2f}')
            )
            optimization_summary.append(
                ("Savings", f'₹{plan["savings"] / 100:,.2f}')
            )
        else:
            optimization_summary.append(
                ("Savings", "No feasible single-supplier comparison")
            )

        if plan["status"] == "over_budget":
            optimization_summary.append(
                ("Status", "Over budget")
            )

            optimization_summary.append(
                ("Additional budget needed",
                 f'₹{plan["budget_shortfall"] / 100:,.2f}')
            )
        else:
            optimization_summary.append(
                ("Status", "Purchase plan available")
            )

    return [
        (
            'Quote ranking (lowest total first)',
            ['Rank', 'Supplier', 'Units', 'Unit price (paise)',
             'Delivery (paise)', 'Calculation', 'Delivered total (paise)',
             'Status'],
            ranked_quotes
        ),
        (
            'Order follow-up',
            ['Order', 'Due day', 'Outstanding units', 'Overdue?'],
            order_results
        ),
        (
            'Supplier reliability',
            ['Supplier', 'On-time share'],
            rates
        ),
        (
        'Smart Supplier Recommendation',
        ['Metric', 'Result'],
        recommendation_rows
        ),
        (
        'Multi-Supplier Purchase Optimizer',
        ['Metric', 'Result'],
        optimization_summary
        ),
        (
        'Optimized Supplier Allocation',
        ['Supplier', 'Allocated units', 'Delivered cost'],
        allocation_rows
        )
        ]