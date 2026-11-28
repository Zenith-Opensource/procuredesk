"""Original feature: record why the buyer chose a supplier, and revisit past choices."""
import json


def read_choice(row):
    """Split one form row 'Supplier, reason...' into (supplier, reason)."""
    supplier = row[0].strip()
    reason = ','.join(row[1:]).strip()
    if not reason:
        raise ValueError('Supplier decision: write a reason after the supplier name, e.g. "B,Free delivery".')
    return supplier, reason


def compare_choice(supplier, reason, ranking, rates):
    """ranking: list of (name, total) cheapest first. rates: dict of name -> on-time % or None."""
    totals = {}
    for name, total in ranking:
        totals[name.lower()] = (name, total)
    if supplier.lower() not in totals:
        known = ', '.join(name for name, _ in ranking)
        raise ValueError(f'Supplier decision: "{supplier}" is not in the quotes. Choose one of: {known}.')
    name, total = totals[supplier.lower()]
    cheapest_name, cheapest_total = ranking[0]
    return {
        'supplier': name,
        'reason': reason,
        'total': total,
        'cheapest': cheapest_name,
        'extra_cost': total - cheapest_total,
        'on_time': rates.get(name),
    }


def load_decisions(path):
    """Return saved decisions, or an empty list if the file is missing or damaged."""
    try:
        with open(path, encoding='utf-8') as source:
            history = json.load(source)
    except (FileNotFoundError, json.JSONDecodeError):
        return []
    if isinstance(history, list):
        return history
    return []


def save_decision(path, record, keep=20):
    """Add a decision to the file (keeps the newest 20). Same choice twice is not saved again."""
    history = load_decisions(path)
    same_as_last = False
    if history:
        last = history[-1]
        if last['supplier'] == record['supplier'] and last['reason'] == record['reason'] and last['total'] == record['total']:
            same_as_last = True
    if not same_as_last:
        history.append(record)
        history = history[-keep:]
        with open(path, 'w', encoding='utf-8') as target:
            json.dump(history, target, indent=2)
    return history