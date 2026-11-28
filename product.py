from workflows import quote, late, reliability
from inputs import parse, whole, yesno
TITLE='ProcureDesk'
PROMPT='Choose a supplier for the campus shop, then check which deliveries need a follow-up.'
FIELDS=[
 ('quotes','Supplier quotes','Supplier, units requested, price per unit (paise), delivery per order (paise)','A,10,100,200\nB,10,110,0'),
 ('orders','Purchase orders','Order, today (day number), due day, units still due, active (yes/no)','PO-17,12,12,4,yes\nPO-18,12,11,4,yes'),
 ('history','Delivery history','Supplier, on-time deliveries, completed deliveries, pending orders','A,3,4,2\nB,0,0,3')]

def evaluate(data):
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

    for name, on_time, completed, pending in history:
        if on_time > completed:
            raise ValueError(
                'Delivery history: on-time count exceeds completed count'
            )

        rate = reliability(on_time, completed, pending)

        rates.append(
            (name, 'No completed orders' if rate is None else f'{rate:.1f}%')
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
        )
    ]