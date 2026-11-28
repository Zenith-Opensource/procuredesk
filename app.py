"""Local classroom server. Run from the folder containing workflows.py."""
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from string import Template
from urllib.parse import parse_qs
import csv
from io import StringIO
from product import TITLE, PROMPT, FIELDS, evaluate_dashboard

ROOT = Path(__file__).resolve().parent

def render(values):
    inputs = []
    for key, label, hint, example in FIELDS:
        value = values.get(key, example)
        inputs.append(f'<label for="{key}">{escape(label)}</label><small>{escape(hint)}</small>'
                      f'<textarea id="{key}" name="{key}" rows="{min(6,max(2,example.count(chr(10))+1))}" required>{escape(value)}</textarea>')
    dashboard = ''
    try:
        datasets = {}
        for key, label, _, example in FIELDS:
            rows = list(csv.reader(StringIO(values.get(key, example).strip()), strict=True))
            if not rows or len(rows)>200 or any(not row or any(not v.strip() for v in row) for row in rows):
                raise ValueError(f'{label}: enter 1 to 200 complete rows.')
            datasets[key] = rows
        data = evaluate_dashboard(datasets)
        ranking = data['ranking']
        avg = f"{data['average_reliability']:.1f}%" if data['average_reliability'] is not None else "No completed orders"
        dashboard = f'''
        <section class="overview" aria-label="Dashboard overview">
          <article class="metric"><span>Total suppliers</span><strong>{data["supplier_count"]}</strong></article>
          <article class="metric"><span>Purchase orders</span><strong>{data["order_count"]}</strong></article>
          <article class="metric alert"><span>Overdue orders</span><strong>{data["overdue_count"]}</strong></article>
          <article class="metric"><span>Average reliability</span><strong>{escape(avg)}</strong></article>
        </section>
        <section><div class="section-heading"><div><p class="eyebrow">Cost analysis</p><h2>Supplier Quote Comparison</h2></div></div>
          <div class="scroll"><table><thead><tr><th>Rank</th><th>Supplier</th><th>Units</th><th>Unit price</th><th>Delivery</th><th>Delivered cost</th><th>Calculation</th></tr></thead><tbody>
          {''.join(f"<tr><td>{i}</td><td><strong>{escape(name)}</strong>{'<span class=\"badge cheapest\">Cheapest</span>' if i == 1 else ''}</td><td>{qty}</td><td>{price} paise</td><td>{delivery} paise</td><td><strong>{total} paise</strong></td><td>{qty} x {price} + {delivery} = {total}</td></tr>" for i,(name,qty,price,delivery,total) in enumerate(ranking,1))}
          </tbody></table></div>{'<p class="empty">No quotations to compare.</p>' if not ranking else ''}
        </section>
        <section><div class="section-heading"><div><p class="eyebrow">Fulfilment</p><h2>Purchase Order Tracker</h2></div></div>
          <div class="scroll"><table><thead><tr><th>Purchase order</th><th>Due day</th><th>Outstanding</th><th>Status</th><th>Days overdue</th><th>Urgency</th></tr></thead><tbody>
          {''.join(f"<tr class=\"{'overdue-row' if overdue else ''}\"><td><strong>{escape(order)}</strong></td><td>{due}</td><td>{left}</td><td>{'<span class=\"badge danger\">Overdue</span>' if overdue else '<span class=\"badge\">On track</span>'}</td><td>{days}</td><td><span class=\"urgency urgency-{urgency.lower().replace(' ', '-')}\">{escape(urgency)}</span></td></tr>" for order,today,due,left,active,overdue,days,urgency in data['orders'])}
          </tbody></table></div>
        </section>
        <section><div class="section-heading"><div><p class="eyebrow">Supplier performance</p><h2>Supplier Reliability</h2></div></div>
          <div class="scroll"><table><thead><tr><th>Supplier</th><th>Completed</th><th>On-time</th><th>Reliability</th></tr></thead><tbody>
          {''.join(f"<tr><td><strong>{escape(name)}</strong></td><td>{completed}</td><td>{on_time}</td><td>{escape(rate)}{('<div class=\"progress\"><span style=\"width:'+rate[:-1]+'%\"></span></div>' if rate.endswith('%') else '')}</td></tr>" for name,completed,on_time,rate in data['rates'])}
          </tbody></table></div>{'<p class="empty">No supplier history provided.</p>' if not data['rates'] else ''}
        </section>
        '''
    except (ValueError, csv.Error) as e:
        dashboard = '<section class="error-panel" role="alert"><h2>Check your input</h2><p>'+escape(str(e))+'</p></section>'
    return Template((ROOT/'index.html').read_text()).substitute(title=TITLE,prompt=PROMPT,fields=''.join(inputs),dashboard=dashboard)

class Handler(BaseHTTPRequestHandler):
    def respond(self, data, content_type):
        self.send_response(200)
        self.send_header('Content-Type',content_type)
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path=='/style.css':
            self.respond((ROOT/'style.css').read_bytes(),'text/css')
        elif self.path=='/':
            self.respond(render({}).encode(),'text/html; charset=utf-8')
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != '/':
            return self.send_error(404)
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0 <= size <= 64000:
                return self.send_error(413)
            values=parse_qs(self.rfile.read(size).decode(),keep_blank_values=True)
        except (ValueError,UnicodeError):
            return self.send_error(400)
        self.respond(render({key:v[0] for key,v in values.items()}).encode(),'text/html; charset=utf-8')

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=8765)
    port=parser.parse_args().port
    server=HTTPServer(('127.0.0.1',port),Handler)
    print(f'{TITLE} is running at http://127.0.0.1:{port}. Press Ctrl+C to stop.',flush=True)
    server.serve_forever()
