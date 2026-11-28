from workflows import quote, late, reliability
from inputs import parse, whole, yesno
TITLE='ProcureDesk'
PROMPT='Choose a supplier for the campus shop, then check which deliveries need a follow-up.'
FIELDS=[
    ('quotes','Supplier quotes','Supplier, units requested, price per unit (paise), delivery per order (paise)','A,10,100,200\nB,10,110,0'),
    ('orders','Purchase orders','Order, today (day number), due day, units still due, active (yes/no)','PO-17,12,12,4,yes\nPO-18,12,11,4,yes'),
    ('history','Delivery history','Supplier, on-time deliveries, completed deliveries, pending orders','A,3,4,2\nB,0,0,3'),
    ('selection','Supplier selection reason','Selected supplier and reason for choosing them','A,Better delivery reliability')
]
def evaluate(data):
    quotes=parse(data['quotes'],[str,whole,whole,whole],'Supplier quotes')
    orders=parse(data['orders'],[str,whole,whole,whole,yesno],'Purchase orders')
    history=parse(data['history'],[str,whole,whole,whole],'Delivery history')
    selection=parse(data['selection'],[str,str],'Supplier selection')
    if len(selection) != 1:
        raise ValueError('Enter exactly one supplier selection.')
    selected_supplier, reason = selection[0]
    if selected_supplier not in [row[0] for row in quotes]:
        raise ValueError('Selected supplier does not exist.')
    if not reason:
        raise ValueError('Please enter a selection reason.')
    ranking=sorted([(name,qty,price,delivery,quote(qty,price,delivery)) for name,qty,price,delivery in quotes],key=lambda r:r[-1])
    rates=[]
    for name,on_time,completed,pending in history:
        if on_time>completed:
            raise ValueError('Delivery history: on-time count exceeds completed count')
        rate=reliability(on_time,completed,pending)
        rates.append((name,'No completed orders' if rate is None else f'{rate:.1f}%'))
    return [('Quote ranking (lowest total first)',['Supplier','Units','Unit price (paise)','Delivery (paise)','Delivered total (paise)'],ranking),
            ('Order follow-up',['Order','Overdue?'],[(name,'Yes' if late(today,due,left,active) else 'No') for name,today,due,left,active in orders]),
            ('Supplier reliability',['Supplier','On-time share'],rates),
            ('Supplier selection',['Selected supplier','Reason'],[(selected_supplier, reason)])]