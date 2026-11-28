def quote(units, price, freight):
    return units * price + freight

def late(today, due, remaining, active):
    return today > due and remaining > 0 and active

def reliability(on_time, completed, pending):
    if completed == 0:
        return None
    return round(100 * on_time / completed, 1)

def supplier_rating(on_time, completed):
    score = reliability(on_time, completed, 0)

    if score is None:
        return {
            "stars": 0,
            "label": "Not Rated"
        }

    if score >= 90:
        return {"stars": 5, "label": "Excellent"}

    elif score >= 80:
        return {"stars": 4, "label": "Very Good"}

    elif score >= 70:
        return {"stars": 3, "label": "Good"}

    elif score >= 50:
        return {"stars": 2, "label": "Average"}

    else:
        return {"stars": 1, "label": "Needs Improvement"}
