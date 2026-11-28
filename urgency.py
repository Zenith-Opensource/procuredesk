from workflows import late


def days_overdue(today, due, remaining, active):
    if not late(today, due, remaining, active):
        return 0
    return today - due


def urgency_label(days):
    if days <= 0:
        return "On track"
    if days <= 3:
        return "Low"
    if days <= 7:
        return "Medium"
    return "High"
