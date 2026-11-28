from workflows import quote, late, reliability
from recommend import compare_cost_and_record
from inputs import parse, whole, yesno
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
    ranking=sorted([(name,qty,price,delivery,quote(qty,price,delivery)) for name,qty,price,delivery in quotes],key=lambda r:r[-1])
    rates=[]
    records={}
    for name,on_time,completed,pending in history:
        if on_time>completed:
            raise ValueError('Delivery history: on-time count exceeds completed count')
        rate=reliability(on_time,completed,pending)
        records[name]=rate
        rates.append((name,'No completed orders' if rate is None else f'{rate:.1f}%'))
    return [('Quote ranking (lowest total first)',['Supplier','Units','Unit price (paise)','Delivery (paise)','Delivered total (paise)'],ranking),
            ('Order follow-up',['Order','Overdue?'],[(name,'Yes' if late(today,due,left,active) else 'No') for name,today,due,left,active in orders]),
            ('Supplier reliability',['Supplier','On-time share'],rates),
            ('Cost of reliability',['Supplier','Delivered total (paise)','Extra vs cheapest (paise)','On-time share','What this means'],
             compare_cost_and_record([(row[0],row[-1]) for row in ranking],records))]
