def quote(units, price, freight):
    return units * price + freight

def late(today, due, remaining, active):
    return (today > due and remaining>0 and active==True)

def reliability(on_time, completed, pending):
    if completed!=0:
        return round(100 * on_time / completed, 1) 
    else:
        return(None)
