"""Local classroom server. Run from the folder containing workflows.py."""
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from string import Template
from urllib.parse import parse_qs
import csv
from io import StringIO
from product import (TITLE, PROMPT, FIELDS, SORT_BY_OPTIONS,
                     SORT_DIRECTION_OPTIONS, DEFAULT_SORT_BY,
                     DEFAULT_SORT_DIRECTION, evaluate)

ROOT = Path(__file__).resolve().parent
EDITOR_FIELDS = {
    'quotes': ('Quote', (
        ('Supplier name', 'text'),
        ('Units requested', 'number'),
        ('Unit price (paise)', 'number'),
        ('Delivery charge (paise)', 'number'),
    )),
    'orders': ('Purchase order', (
        ('Order ID', 'text'),
        ('Today (day number)', 'number'),
        ('Due day', 'number'),
        ('Units still due', 'number'),
        ('Active?', 'yesno'),
    )),
    'history': ('Supplier history', (
        ('Supplier name', 'text'),
        ('On-time deliveries', 'number'),
        ('Completed deliveries', 'number'),
        ('Pending orders', 'number'),
    )),
}

def render(values):
    def select_input(name, label, options, selected):
        choices=''.join(
            f'<option value="{escape(value)}"{" selected" if value==selected else ""}>'
            f'{escape(option_label)}</option>'
            for value,option_label in options
        )
        return f'<label for="{name}">{escape(label)}</label><select id="{name}" name="{name}" form="procuredesk-form">{choices}</select>'

    ranking_controls = ''.join([
        select_input('sort_by','Sort by',SORT_BY_OPTIONS,
                     values.get('sort_by',DEFAULT_SORT_BY)),
        select_input('sort_direction','Sort direction',SORT_DIRECTION_OPTIONS,
                     values.get('sort_direction',DEFAULT_SORT_DIRECTION)),
    ])

    inputs = []
    for key, label, hint, example in FIELDS:
        value = values.get(key, example)
        record_label, columns = EDITOR_FIELDS[key]
        try:
            rows = list(csv.reader(StringIO(value.strip()), strict=True))
            if any(len(row) != len(columns) for row in rows):
                raise csv.Error('wrong number of columns')
            inputs.append(
                f'<section class="input-section" aria-labelledby="{key}-heading">'
                f'<h3 id="{key}-heading">{escape(label)}</h3><p>{escape(hint)}</p>'
                f'<div class="record-list" data-record-list="{key}" data-record-name="{escape(record_label)}">'
            )
            for row in rows:
                inputs.append(render_record(record_label, columns, row))
            inputs.append(
                f'</div><button type="button" class="secondary-button" data-add-record="{key}">'
                f'Add {escape(record_label.lower())}</button>'
                f'<textarea id="{key}" name="{key}" hidden>{escape(value)}</textarea>'
                f'<template data-row-template="{key}">{render_record(record_label, columns, ['' for _ in columns])}'
                f'</template></section>'
            )
        except csv.Error:
            inputs.append(
                f'<section class="input-section" aria-labelledby="{key}-heading">'
                f'<h3 id="{key}-heading">{escape(label)}</h3><p>{escape(hint)}</p>'
                f'<textarea id="{key}" name="{key}" rows="{min(6,max(2,example.count(chr(10))+1))}" required>{escape(value)}</textarea>'
                f'</section>'
            )
    try:
        datasets = {}
        for key, label, _, example in FIELDS:
            rows = list(csv.reader(StringIO(values.get(key, example).strip()), strict=True))
            if not rows or len(rows)>200 or any(not row or any(not v.strip() for v in row) for row in rows):
                raise ValueError(f'{label}: enter 1 to 200 complete rows.')
            datasets[key] = rows
        tables = evaluate(
            datasets,
            sort_by=values.get('sort_by',DEFAULT_SORT_BY),
            direction=values.get('sort_direction',DEFAULT_SORT_DIRECTION),
        )
        result = ''
        for title, headers, rows in tables:
            result += '<section><h2>'+escape(title)+'</h2>'
            if title == 'Quote ranking':
                result += '<div class="ranking-controls">'+ranking_controls+'</div>'
            result += '<div class="scroll"><table><thead><tr>'+''.join('<th>'+escape(h)+'</th>' for h in headers)+'</tr></thead><tbody>'
            for row in rows:
                result += '<tr>'+''.join('<td>'+escape(str(v))+'</td>' for v in row)+'</tr>'
            result += '</tbody></table></div>'+('' if rows else '<p>No items to show.</p>')+'</section>'
    except (ValueError, csv.Error) as e:
        result = '<section role="alert"><h2>Check your input</h2><p>'+escape(str(e))+'</p></section>'
    return Template((ROOT/'index.html').read_text()).substitute(title=TITLE,prompt=PROMPT,fields=''.join(inputs),result=result)

def render_record(record_label, columns, values):
    fields = []
    for (label, input_type), value in zip(columns, values):
        if input_type == 'yesno':
            options = ''.join(
                f'<option value="{option}"{" selected" if value == option else ""}>{option.title()}</option>'
                for option in ('yes', 'no')
            )
            control = f'<select data-column required aria-label="{escape(label)}">{options}</select>'
        else:
            inputmode = ' inputmode="numeric"' if input_type == 'number' else ''
            control = (
                f'<input type="text"{inputmode} data-column required '
                f'aria-label="{escape(label)}" value="{escape(value)}">'
            )
        fields.append(f'<label>{escape(label)}{control}</label>')
    return (
        f'<fieldset class="record-row"><legend>{escape(record_label)}</legend>'
        f'<div class="record-fields">{"".join(fields)}</div>'
        '<button type="button" class="remove-button" aria-label="Remove this row">Remove</button>'
        '</fieldset>'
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
        elif self.path=='/app.js':
            self.respond((ROOT/'app.js').read_bytes(),'text/javascript; charset=utf-8')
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
