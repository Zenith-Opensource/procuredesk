"""Local classroom server. Run from the folder containing workflows.py."""
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from string import Template
from urllib.parse import parse_qs
import csv
from io import StringIO
from product import TITLE, PROMPT, FIELDS, evaluate
from workflows import DECISION_LOG, save_decision

ROOT = Path(__file__).resolve().parent

def build_supplier_options(rows, selected):
    names = list(dict.fromkeys(row[0].strip() for row in rows if row and row[0].strip()))
    options = ['<option value="">-- Select a supplier --</option>']
    for name in names:
        sel = ' selected' if name == selected else ''
        options.append(f'<option value="{escape(name)}"{sel}>{escape(name)}</option>')
    return ''.join(options)

def render(values, log_path=DECISION_LOG):
    inputs = []
    chosen_supplier = values.get('supplier', '')
    decision_reason = values.get('reason', '')
    supplier_options = '<option value="">-- Select a supplier --</option>'
    for key, label, hint, example in FIELDS:
        value = values.get(key, example)
        inputs.append(f'<label for="{key}">{escape(label)}</label><small>{escape(hint)}</small>'
                      f'<textarea id="{key}" name="{key}" rows="{min(6,max(2,example.count(chr(10))+1))}" required>{escape(value)}</textarea>')
    try:
        datasets = {}
        for key, label, _, example in FIELDS:
            rows = list(csv.reader(StringIO(values.get(key, example).strip()), strict=True))
            if not rows or len(rows)>200 or any(not row or any(not v.strip() for v in row) for row in rows):
                raise ValueError(f'{label}: enter 1 to 200 complete rows.')
            datasets[key] = rows
        supplier_options = build_supplier_options(datasets['quotes'], chosen_supplier)
        if values.get('action') == 'save_decision':
            valid_suppliers = {row[0].strip() for row in datasets['quotes']}
            save_decision(chosen_supplier, decision_reason, valid_suppliers=valid_suppliers, log_path=log_path)
            chosen_supplier = ''
            decision_reason = ''
            supplier_options = build_supplier_options(datasets['quotes'], chosen_supplier)
        tables = evaluate(datasets, log_path=log_path)
        result = ''
        for title, headers, rows in tables:
            result += '<section><h2>'+escape(title)+'</h2><div class="scroll"><table><thead><tr>'+''.join('<th>'+escape(h)+'</th>' for h in headers)+'</tr></thead><tbody>'
            for row in rows:
                result += '<tr>'+''.join('<td>'+escape(str(v))+'</td>' for v in row)+'</tr>'
            result += '</tbody></table></div>'+('' if rows else '<p>No items to show.</p>')+'</section>'
    except (ValueError, csv.Error) as e:
        result = '<section role="alert"><h2>Check your input</h2><p>'+escape(str(e))+'</p></section>'
    return Template((ROOT/'index.html').read_text()).substitute(
        title=TITLE,
        prompt=PROMPT,
        fields=''.join(inputs),
        supplier_options=supplier_options,
        decision_reason=escape(decision_reason),
        result=result,
    )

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
        if self.path!='/':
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
