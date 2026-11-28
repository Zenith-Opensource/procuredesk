def quote(units, price, freight):
    # return units * price
    return units * price + freight  # 1st change.
# units are paid per item but freight is paid once per order so we add it. 

def late(today, due, remaining, active):
    # return today >= due
    return active and remaining >0 and today >due   # 2nd change.
# order is overdue only after the due date so ">", and only if it still active and units are still owed.  

def reliability(on_time, completed, pending):
    # return round(100 * on_time / max(1, completed + pending), 1)
    if completed == 0:
        return None
    return round(100 * on_time/ completed, 1)
    # 3rd change
# pending order did not arrive yet so we are dividing by completed orders only and returning None when there are 
# no completed orders.