def quote(units, price, freight):       
    # return units * price 
    return units * price + freight      # 1 Change 
# Calulate the amount of all product delivered together is single delivery charge for all of them


def late(today, due, remaining, active):        #a buyer decide which supplier to contact.
    # return today >= due
    return remaining > 0  and active == True and today > due       # 2 change
# An order is late only if it's active, has items left, and is past its due day.
    

def reliability(on_time, completed, pending):
    # return round(100 * on_time / max(1, completed + pending), 1)
    if completed == 0:
        return None
    return round(100*on_time / completed, 1)    # 3 change
# Calculate the on-time percentage using completed orders only.