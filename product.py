from workflows import quote, late, reliability
from inputs import parse, whole, yesno
TITLE='ProcureDesk'
PROMPT='Choose a supplier for the campus shop, then check which deliveries need a follow-up.'
FIELDS=[
 ('quotes','Supplier quotes','Supplier, units requested, price per unit (paise), delivery per order (paise)','A,10,100,200\nB,10,110,0'),
 ('orders','Purchase orders','Order, today (day number), due day, units still due, active (yes/no)','PO-17,12,12,4,yes\nPO-18,12,11,4,yes'),
 ('history','Delivery history','Supplier, on-time deliveries, completed deliveries, pending orders','A,3,4,2\nB,0,0,3')]
def best_supplier(ranking):
    """Return the cheapest supplier, total, and saving over the next-best quote."""
    name, total = ranking[0][0], ranking[0][4]
    if len(ranking) == 1:
        return name, total, None
    return name, total, ranking[1][4] - total

def evaluate(data):
    quotes=parse(data['quotes'],[str,whole,whole,whole],'Supplier quotes')
    orders=parse(data['orders'],[str,whole,whole,whole,yesno],'Purchase orders')
    history=parse(data['history'],[str,whole,whole,whole],'Delivery history')
    ranking=[]
    for name,qty,price,delivery in quotes:
        total=quote(qty,price,delivery)
        arithmetic=f'{qty:,} x {price:,} + {delivery:,} = {total:,} paise'
        ranking.append((name,qty,price,delivery,total,arithmetic,''))
    ranking.sort(key=lambda r:r[4])
    if ranking:
        ranking[0]=(*ranking[0][:6],'Preferred')
    best = best_supplier(ranking) if ranking else None
    best_rows = []
    if best:
        saving = 'No other quote to compare' if best[2] is None else best[2]
        best_rows = [(best[0], best[1], saving)]
    rates=[]
    for name,on_time,completed,pending in history:
        if on_time>completed:
            raise ValueError('Delivery history: on-time count exceeds completed count')
        rate=reliability(on_time,completed,pending)
        rates.append((name,'No completed orders' if rate is None else f'{rate:.1f}%'))
    follow_up=[]
    for name,today,due,left,active in orders:
        overdue=late(today,due,left,active)
        if overdue:
            follow_up.append((name,left,'Yes','Call supplier'))
    return [('Recommended supplier', ['Supplier', 'Delivered total (paise)', 'Saving vs next best (paise)'], best_rows),
            ('Quote ranking (lowest delivered cost first)',['Supplier','Units','Unit price (paise)','Freight per order (paise)','Delivered total (paise)','Arithmetic','Preference'],ranking),
            ('Overdue active orders',['Order','Units outstanding','Overdue?','Follow-up'],follow_up),
            ('Supplier reliability',['Supplier','On-time share'],rates)]
