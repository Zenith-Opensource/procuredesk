"""Connects the browser form to the business rules in workflows.py and builds the result tables."""
from datetime import datetime

from decisions import compare_choice, read_choice, save_decision
from inputs import parse, unique_names, whole, yesno
from workflows import late, quote, reliability

TITLE = 'ProcureDesk'
PROMPT = 'Choose a supplier for the campus shop, then check which deliveries need a follow-up.'
FIELDS = [
    ('quotes', 'Supplier quotes',
     'Supplier, units requested, price per unit (paise), delivery per order (paise)',
     'A,10,100,200\nB,10,110,0'),
    ('orders', 'Purchase orders',
     'Order, today (day number), due day, units still due, active (yes/no)',
     'PO-17,12,12,4,yes\nPO-18,12,11,4,yes'),
    ('history', 'Delivery history',
     'Supplier, on-time deliveries, completed deliveries, pending orders',
     'A,3,4,2\nB,0,0,3'),
    ('decision', 'Supplier decision',
     'One row: chosen supplier, why you chose it (commas allowed in the reason)',
     'A,Cheaper suppliers are untested; A has a 75% on-time record'),
]


def money(paise):
    """1100 -> '1,100'"""
    return f'{paise:,}'


def rank_quotes(quotes):
    """Return (name, units, price, delivery, total) rows, cheapest first. Ties are sorted by name."""
    rows = []
    for name, units, price, delivery in quotes:
        rows.append((name, units, price, delivery, quote(units, price, delivery)))
    return sorted(rows, key=lambda row: (row[4], row[0]))


def quote_table(ranking):
    rows = []
    for position, (name, units, price, delivery, total) in enumerate(ranking, 1):
        arithmetic = f'{units} × {price} + {delivery} = {money(total)}'
        rows.append((position, name, arithmetic, money(total), 'Preferred' if position == 1 else ''))
    return ('Quote ranking (lowest delivered total first)',
            ['Rank', 'Supplier', 'Units × unit price + delivery', 'Delivered total (paise)', 'Choice'],
            rows)


def order_table(orders):
    """Overdue orders come first (most days late at the top) so the buyer knows whom to call."""
    rows = []
    for name, today, due, left, active in orders:
        if late(today, due, left, active):
            status, days_late = 'Overdue - follow up', today - due
        elif not active or left == 0:
            status, days_late = 'Closed or complete', 0
        else:
            status, days_late = 'On time', 0
        rows.append((name, due, left, days_late, status))
    rows.sort(key=lambda row: (row[4] != 'Overdue - follow up', -row[3], row[0]))
    return ('Order follow-up (overdue first)',
            ['Order', 'Due day', 'Units outstanding', 'Days overdue', 'Status'],
            rows)


def supplier_rates(history):
    """Return {supplier: on-time percentage or None}."""
    rates = {}
    for name, on_time, completed, pending in history:
        if on_time > completed:
            raise ValueError(f'Delivery history: {name} has more on-time deliveries than completed ones.')
        rates[name] = reliability(on_time, completed, pending)
    return rates


def rate_text(rate):
    if rate is None:
        return 'No completed orders'
    return f'{rate:.1f}%'


def reliability_table(history, rates):
    rows = []
    for name, _, completed, pending in history:
        rows.append((name, completed, pending, rate_text(rates[name])))
    return ('Supplier reliability', ['Supplier', 'Completed', 'Pending (not counted)', 'On-time share'], rows)


def decision_tables(decision_rows, ranking, rates, save_path):
    if len(decision_rows) != 1:
        raise ValueError('Supplier decision: enter exactly one row.')
    supplier, reason = read_choice(decision_rows[0])
    totals = [(row[0], row[4]) for row in ranking]
    record = compare_choice(supplier, reason, totals, rates)

    if record['extra_cost'] == 0:
        cost_note = 'Cheapest option'
    else:
        cost_note = f'{money(record["extra_cost"])} paise more than {record["cheapest"]}'

    current = ('Your decision',
               ['Chosen supplier', 'Delivered total (paise)', 'Compared with cheapest', 'On-time share', 'Reason'],
               [(record['supplier'], money(record['total']), cost_note, rate_text(record['on_time']), reason)])
    if save_path is None:
        return [current]

    record['saved_at'] = datetime.now().strftime('%Y-%m-%d %H:%M')
    history = save_decision(save_path, record)
    past = []
    for d in reversed(history):
        past.append((d.get('saved_at', ''), d['supplier'], money(d['total']), money(d['extra_cost']), d['reason']))
    return [current, ('Saved decisions (newest first)',
                      ['Saved', 'Supplier', 'Total (paise)', 'Extra cost (paise)', 'Reason'], past)]


def evaluate(data, save_path=None):
    """Main entry point used by app.py. Returns a list of (title, headers, rows) tables.

    save_path: where decisions are stored. None means "do not save" (used when the page first loads).
    """
    quotes = parse(data['quotes'], [str, whole, whole, whole], 'Supplier quotes')
    orders = parse(data['orders'], [str, whole, whole, whole, yesno], 'Purchase orders')
    history = parse(data['history'], [str, whole, whole, whole], 'Delivery history')
    unique_names(quotes, 'Supplier quotes')
    unique_names(orders, 'Purchase orders')
    unique_names(history, 'Delivery history')

    ranking = rank_quotes(quotes)
    rates = supplier_rates(history)
    tables = [quote_table(ranking), order_table(orders), reliability_table(history, rates)]
    if 'decision' in data:
        tables += decision_tables(data['decision'], ranking, rates, save_path)
    return tables