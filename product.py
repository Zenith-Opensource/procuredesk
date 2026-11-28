from workflows import quote, late, reliability
from inputs import parse, whole, yesno

TITLE = 'ProcureDesk'
PROMPT = 'Choose a supplier for the campus shop, then check which deliveries need a follow-up.'

FIELDS = [
    ('quotes', 'Supplier quotes', 'Supplier, units requested, price per unit (paise), delivery per order (paise)', 'A,10,100,200\nB,10,110,0'),
    ('orders', 'Purchase orders', 'Order, today (day number), due day, units still due, active (yes/no)', 'PO-17,12,12,4,yes\nPO-18,12,11,4,yes'),
    ('history', 'Delivery history', 'Supplier, on-time deliveries, completed deliveries, pending orders', 'A,3,4,2\nB,0,0,3'),
    ('minimum', 'Minimum on-time percentage', 'A whole number from 0 to 100', '70')
]

def evaluate(data):
    quotes = parse(data['quotes'], [str, whole, whole, whole], 'Supplier quotes')
    orders = parse(data['orders'], [str, whole, whole, whole, yesno], 'Purchase orders')
    history = parse(data['history'], [str, whole, whole, whole], 'Delivery history')

    ranking = sorted([(name, qty, price, delivery, quote(qty, price, delivery))
                      for name, qty, price, delivery in quotes], key=lambda r: r[-1])

    minimum_rows = parse(data.get('minimum', [['70']]), [whole], 'Minimum on-time percentage')
    if len(minimum_rows) != 1 or not 0 <= minimum_rows[0][0] <= 100:
        raise ValueError('Minimum on-time percentage: enter one number from 0 to 100')
    minimum = minimum_rows[0][0]

    rates = []
    scores = {}
    for name, on_time, completed, pending in history:
        if on_time > completed:
            raise ValueError('Delivery history: on-time count exceeds completed count')
        rate = reliability(on_time, completed, pending)
        scores[name] = rate
        rates.append((name, 'No completed orders' if rate is None else f'{rate:.1f}%'))

    # Preferred supplier: lowest delivered cost (show every supplier if tied)
    preferred = [(name, f'{qty} × {price} + {delivery} = {total}')
                 for name, qty, price, delivery, total in ranking
                 if total == ranking[0][-1]]

    # Overdue orders, most days late first, then most units due
    priority = sorted([(name, today - due, left)
                       for name, today, due, left, active in orders
                       if late(today, due, left, active)],
                      key=lambda r: (-r[1], -r[2]))

    # Feature: cheapest supplier that meets the minimum on-time percentage.
    # Suppliers with no completed orders cannot qualify.
    eligible = [row for row in ranking
                if scores.get(row[0]) is not None and scores[row[0]] >= minimum]
    reliable = [(name, f'{scores[name]:.1f}%', total, total - ranking[0][-1])
                for name, _, _, _, total in eligible
                if total == eligible[0][-1]]
    if not reliable:
        reliable = [('No supplier meets this', '-', '-', '-')]

    return [
        ('Quote ranking (lowest total first)', ['Supplier', 'Units', 'Unit price (paise)', 'Delivery (paise)', 'Total quote (paise)'], ranking),
        ('Order follow-up', ['Order', 'Units still due', 'Overdue?'],
         [(name, left, 'Yes' if late(today, due, left, active) else 'No')
          for name, today, due, left, active in orders]),
        ('Supplier reliability', ['Supplier', 'On-time share'], rates),
        ('Preferred supplier (lowest delivered cost)', ['Supplier', 'Arithmetic (paise)'], preferred),
        ('Follow-up priority (call from the top)', ['Order', 'Days late', 'Units still due'], priority),
        (f'Reliable supplier pick (at least {minimum}% on time)',
         ['Supplier', 'On-time share', 'Total quote (paise)', 'Extra over cheapest (paise)'], reliable)
    ]