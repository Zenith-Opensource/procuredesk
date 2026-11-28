from workflows import quote, late, reliability
from inputs import parse, whole, yesno
from urgency import days_overdue, urgency_label
TITLE='ProcureDesk'
PROMPT='Choose a supplier for the campus shop, then check which deliveries need a follow-up.'
FIELDS=[
 ('quotes','Supplier quotes','Supplier, units requested, price per unit (paise), delivery per order (paise)','A,10,100,200\nB,10,110,0'),
 ('orders','Purchase orders','Order, today (day number), due day, units still due, active (yes/no)','PO-17,12,12,4,yes\nPO-18,12,11,4,yes'),
 ('history','Delivery history','Supplier, on-time deliveries, completed deliveries, pending orders','A,3,4,2\nB,0,0,3')]
def evaluate(data):
    quotes=parse(data['quotes'],[str,whole,whole,whole],'Supplier quotes')
    orders=parse(data['orders'],[str,whole,whole,whole,yesno],'Purchase orders')
    history=parse(data['history'],[str,whole,whole,whole],'Delivery history')
    ranking=sorted([(name,qty,price,delivery,quote(qty,price,delivery)) for name,qty,price,delivery in quotes],key=lambda r:(r[-1],r[0].lower()))
    rates=[]
    for name,on_time,completed,pending in history:
        if on_time>completed:
            raise ValueError('Delivery history: on-time count exceeds completed count')
        rate=reliability(on_time,completed,pending)
        rates.append((name,completed,on_time,'No completed orders' if rate is None else f'{rate:.1f}%'))
    follow_ups=[]
    for order,today,due,left,active in orders:
        days=days_overdue(today,due,left,active)
        follow_ups.append((order,'Yes' if days else 'No',days,urgency_label(days)))
    return [('Quote ranking (lowest total first)',['Supplier','Units','Unit price (paise)','Delivery (paise)','Delivered total (paise)','Calculation'],[(n,q,p,d,t,f'{q} x {p} + {d} = {t}') for n,q,p,d,t in ranking]),
            ('Order follow-up',['Order','Overdue?','Days overdue','Urgency'],follow_ups),
            ('Supplier reliability',['Supplier','Completed','On-time','Reliability'],rates)]

def evaluate_dashboard(data):
    quotes=parse(data['quotes'],[str,whole,whole,whole],'Supplier quotes')
    orders=parse(data['orders'],[str,whole,whole,whole,yesno],'Purchase orders')
    history=parse(data['history'],[str,whole,whole,whole],'Delivery history')
    ranking=sorted([(name,qty,price,delivery,quote(qty,price,delivery)) for name,qty,price,delivery in quotes],key=lambda r:(r[-1],r[0].lower()))
    rates=[]
    reliability_by_supplier={}
    for name,on_time,completed,pending in history:
        if on_time>completed:
            raise ValueError('Delivery history: on-time count exceeds completed count')
        rate=reliability(on_time,completed,pending)
        reliability_by_supplier[name]=rate
        rates.append((name,completed,on_time,'No completed orders' if rate is None else f'{rate:.1f}%'))
    order_rows=[]
    for order,today,due,left,active in orders:
        days=days_overdue(today,due,left,active)
        order_rows.append((order,today,due,left,active,days>0,days,urgency_label(days)))
    return {
        'ranking': ranking,
        'orders': order_rows,
        'rates': rates,
        'reliability': reliability_by_supplier,
        'supplier_count': len({name for name,*_ in quotes} | {name for name,*_ in history}),
        'order_count': len(orders),
        'overdue_count': sum(1 for _,today,due,left,active in orders if late(today,due,left,active)),
        'average_reliability': average_reliability(reliability_by_supplier),
    }

def average_reliability(reliability_by_supplier):
    values=[value for value in reliability_by_supplier.values() if value is not None]
    return round(sum(values)/len(values),1) if values else None
