# from workflows import quote, late, reliability
# from inputs import parse, whole, yesno
# TITLE='ProcureDesk'
# PROMPT='Choose a supplier for the campus shop, then check which deliveries need a follow-up.'
# FIELDS=[
#  ('quotes','Supplier quotes','Supplier, units requested, price per unit (paise), delivery per order (paise)','A,10,100,200\nB,10,110,0'),
#  ('orders','Purchase orders','Order, today (day number), due day, units still due, active (yes/no)','PO-17,12,12,4,yes\nPO-18,12,11,4,yes'),
#  ('history','Delivery history','Supplier, on-time deliveries, completed deliveries, pending orders','A,3,4,2\nB,0,0,3')]
# def evaluate(data):
#     quotes=parse(data['quotes'],[str,whole,whole,whole],'Supplier quotes')
#     orders=parse(data['orders'],[str,whole,whole,whole,yesno],'Purchase orders')
#     history=parse(data['history'],[str,whole,whole,whole],'Delivery history')
#     ranking=sorted([(name,qty,price,delivery,quote(qty,price,delivery)) for name,qty,price,delivery in quotes],key=lambda r:r[-1])
#     rates=[]
#     for name,on_time,completed,pending in history:
#         if on_time>completed:
#             raise ValueError('Delivery history: on-time count exceeds completed count')
#         rate=reliability(on_time,completed,pending)
#         rates.append((name,'No completed orders' if rate is None else f'{rate:.1f}%'))
#     return [('Quote ranking (lowest total first)',['Supplier','Units','Unit price (paise)','Delivery (paise)','Delivered total (paise)'],ranking),
#             ('Order follow-up',['Order','Overdue?'],[(name,'Yes' if late(today,due,left,active) else 'No') for name,today,due,left,active in orders]),
#             ('Supplier reliability',['Supplier','On-time share'],rates)]

import json
from pathlib import Path
from workflows import quote, late, reliability
from inputs import parse, whole, yesno

TITLE = 'ProcureDesk'
PROMPT = 'Choose a supplier for the campus shop, then check which deliveries need a follow-up.'
DECISIONS_FILE = Path(__file__).resolve().parent / 'decisions.json'

FIELDS = [
    ('quotes', 'Supplier quotes', 'Supplier, units requested, price per unit (paise), delivery per order (paise)', 'A,10,100,200\nB,10,110,0'),
    ('orders', 'Purchase orders', 'Order, today (day number), due day, units still due, active (yes/no)', 'PO-17,12,12,4,yes\nPO-18,12,11,4,yes'),
    ('history', 'Delivery history', 'Supplier, on-time deliveries, completed deliveries, pending orders', 'A,3,4,2\nB,0,0,3'),
]


def evaluate(data):
    quotes = parse(data['quotes'], [str, whole, whole, whole], 'Supplier quotes')
    orders = parse(data['orders'], [str, whole, whole, whole, yesno], 'Purchase orders')
    history = parse(data['history'], [str, whole, whole, whole], 'Delivery history')

    scored = [
        (name, qty, price, delivery, quote(qty, price, delivery))
        for name, qty, price, delivery in quotes
    ]
    scored.sort(key=lambda r: r[-1])
    best_total = scored[0][-1]
    ranking = [
        (
            name,
            f'{qty} x {price} + {delivery}',
            total,
            'Preferred' if total == best_total else '',
        )
        for name, qty, price, delivery, total in scored
    ]

    order_rows = [
        (name, left, 'Yes' if late(today, due, left, active) else 'No')
        for name, today, due, left, active in orders
    ]

    rates = []
    for name, on_time, completed, pending in history:
        if on_time > completed:
            raise ValueError('Delivery history: on-time count exceeds completed count')
        rate = reliability(on_time, completed, pending)
        rates.append((name, 'No completed orders' if rate is None else f'{rate:.1f}%'))

    return [
        ('Quote ranking (lowest total first)', ['Supplier', 'Calculation', 'Delivered total (paise)', 'Status'], ranking),
        ('Order follow-up', ['Order', 'Units outstanding', 'Overdue?'], order_rows),
        ('Supplier reliability', ['Supplier', 'On-time share'], rates),
    ]


def load_decisions(path=DECISIONS_FILE):
    path = Path(path)
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding='utf-8'))


def record_decision(supplier, reason, path=DECISIONS_FILE):
    supplier = supplier.strip()
    reason = reason.strip()
    if not supplier:
        raise ValueError('Decision log: enter a supplier name.')
    if not reason:
        raise ValueError('Decision log: enter a reason for choosing this supplier.')
    if len(reason) > 200:
        raise ValueError('Decision log: keep the reason under 200 characters.')
    decisions = load_decisions(path)
    decisions.append({'supplier': supplier, 'reason': reason})
    Path(path).write_text(json.dumps(decisions, indent=2), encoding='utf-8')
    return decisions