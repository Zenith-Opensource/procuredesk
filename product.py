
from workflows import quote, late, reliability
from inputs import parse, whole, yesno

TITLE = 'ProcureDesk'

PROMPT = (
    'Choose your supplier preference, compare prices, '
    'delivery speed and reliability, and manage purchase orders.'
)

FIELDS = [
    (
        'quotes',
        'Supplier quotes',
        'Supplier, units requested, price per unit (paise), delivery per order (paise)',
        'A,10,100,200\nB,10,110,0'
    ),
    (
        'orders',
        'Purchase orders',
        'Order, today (day number), due day, units still due, active (yes/no)',
        'PO-17,12,12,4,yes\nPO-18,12,11,4,yes'
    ),
    (
        'history',
        'Delivery history',
        'Supplier, on-time deliveries, completed deliveries, pending orders',
        'A,3,4,2\nB,0,0,3'
    )
]

PREFERENCES = {
    'cheapest': 'Cheapest Price',
    'fastest': 'Fastest Delivery',
    'reliable': 'Most Reliable',
    'balanced': 'Balanced Choice'
}


def evaluate(data, preference='cheapest'):
    """
    Evaluate supplier quotes, purchase orders and delivery history.

    Preference options:
    cheapest  - Lowest delivered total cost first.
    fastest   - Lowest delivery cost/time value first.
    reliable  - Highest on-time delivery percentage first.
    balanced  - Equal-weight comparison of price, delivery and reliability.
    """

    if preference not in PREFERENCES:
        preference = 'cheapest'

    # Parse and validate input datasets.
    quotes = parse(
        data['quotes'],
        [str, whole, whole, whole],
        'Supplier quotes'
    )

    orders = parse(
        data['orders'],
        [str, whole, whole, whole, yesno],
        'Purchase orders'
    )

    history = parse(
        data['history'],
        [str, whole, whole, whole],
        'Delivery history'
    )

    # Calculate supplier reliability.
    reliability_by_supplier = {}

    for name, on_time, completed, pending in history:

        if on_time > completed:
            raise ValueError(
                'Delivery history: on-time count exceeds completed count'
            )

        if pending < 0:
            raise ValueError(
                'Delivery history: pending orders cannot be negative'
            )

        rate = reliability(on_time, completed, pending)

        reliability_by_supplier[name] = rate

    def supplier_reliability(name):
        rate = reliability_by_supplier.get(name)

        # No completed orders means reliability is unknown.
        return 0 if rate is None else rate

    # Calculate delivered cost for each supplier.
    ranking = []

    for name, qty, price, delivery in quotes:

        if qty <= 0:
            raise ValueError(
                'Supplier quotes: units requested must be greater than zero'
            )

        if price < 0 or delivery < 0:
            raise ValueError(
                'Supplier quotes: price and delivery cannot be negative'
            )

        total = quote(qty, price, delivery)

        ranking.append((
            name,
            qty,
            price,
            delivery,
            total
        ))

    # Normalize scores between 0 and 1.
    def normalize(value, values, reverse=False):

        lowest = min(values)
        highest = max(values)

        if highest == lowest:
            return 1.0

        score = (value - lowest) / (highest - lowest)

        if reverse:
            return 1.0 - score

        return score

    # Cheapest Price: lowest total cost first.
    if preference == 'cheapest':

        ranking.sort(
            key=lambda row: (
                row[4],
                row[3],
                row[0].lower()
            )
        )

    # Fastest Delivery: lowest delivery value first.
    elif preference == 'fastest':

        ranking.sort(
            key=lambda row: (
                row[3],
                row[4],
                row[0].lower()
            )
        )

    # Most Reliable: highest reliability first.
    elif preference == 'reliable':

        ranking.sort(
            key=lambda row: (
                -supplier_reliability(row[0]),
                row[4],
                row[0].lower()
            )
        )

    # Balanced Choice: equal importance to price,
    # delivery and reliability.
    elif preference == 'balanced':

        prices = [row[4] for row in ranking]
        deliveries = [row[3] for row in ranking]

        rates = [
            supplier_reliability(row[0])
            for row in ranking
        ]

        def balanced_score(row):

            price_score = normalize(
                row[4],
                prices,
                reverse=True
            )

            delivery_score = normalize(
                row[3],
                deliveries,
                reverse=True
            )

            reliability_score_value = normalize(
                supplier_reliability(row[0]),
                rates
            )

            return (
                price_score
                + delivery_score
                + reliability_score_value
            ) / 3

        ranking.sort(
            key=lambda row: (
                -balanced_score(row),
                row[4],
                row[0].lower()
            )
        )

    # Add ranking position and reliability to the results.
    ranked_rows = []

    for position, row in enumerate(ranking, start=1):

        name, qty, price, delivery, total = row

        rate = reliability_by_supplier.get(name)

        reliability_text = (
            'No completed orders'
            if rate is None
            else f'{rate:.1f}%'
        )

        ranked_rows.append((
            position,
            name,
            qty,
            price,
            delivery,
            total,
            reliability_text
        ))

    # Calculate purchase order follow-ups.
    follow_up_rows = []

    for name, today, due, remaining, active in orders:

        is_late = late(
            today,
            due,
            remaining,
            active
        )

        follow_up_rows.append((
            name,
            'Yes' if is_late else 'No'
        ))

    # Prepare supplier reliability table.
    reliability_rows = []

    for name, on_time, completed, pending in history:

        rate = reliability(
            on_time,
            completed,
            pending
        )

        rate_text = (
            'No completed orders'
            if rate is None
            else f'{rate:.1f}%'
        )

        reliability_rows.append((
            name,
            on_time,
            completed,
            pending,
            rate_text
        ))

    # Return all dashboard tables.
    return [
        (
            f'Supplier Ranking - {PREFERENCES[preference]}',
            [
                'Rank',
                'Supplier',
                'Units',
                'Unit Price (paise)',
                'Delivery (paise)',
                'Delivered Total (paise)',
                'Reliability'
            ],
            ranked_rows
        ),
        (
            'Purchase Order Follow-up',
            [
                'Order',
                'Overdue?'
            ],
            follow_up_rows
        ),
        (
            'Supplier Reliability',
            [
                'Supplier',
                'On-time Deliveries',
                'Completed Deliveries',
                'Pending Orders',
                'On-time Share'
            ],
            reliability_rows
        )
    ]
