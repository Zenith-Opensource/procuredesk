"""Local classroom server. Run from the folder containing workflows.py."""
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from string import Template
from urllib.parse import parse_qs
import csv
import json
from io import StringIO
from product import TITLE, PROMPT, FIELDS, evaluate

ROOT = Path(__file__).resolve().parent

def get_supplier_products():
    reviews_file = ROOT / 'reviews.json'
    if not reviews_file.exists():
        return {}
    try:
        reviews = json.loads(reviews_file.read_text(encoding='utf-8'))
        products_by_supplier = {}
        for r in reviews:
            supp = r.get('supplier')
            prod = r.get('product')
            if supp and prod:
                products_by_supplier.setdefault(supp, set()).add(prod)
        return {s: sorted(list(p)) for s, p in products_by_supplier.items()}
    except Exception:
        return {}

def render_reviews():
    reviews_file = ROOT / 'reviews.json'

    if not reviews_file.exists():
        return ''

    try:
        reviews = json.loads(reviews_file.read_text(encoding='utf-8'))
    except Exception:
        return ''

    suppliers = {}

    for review in reviews:
        name = review['supplier']
        suppliers.setdefault(name, []).append(review)

    result = '''
    <section class="supplier-directory" id="supplier-ratings">
        <h2>Supplier Ratings & Reviews</h2>
        <p class="supplier-subtitle">
            Compare suppliers at a glance based on verified customer feedback
        </p>
        <div class="supplier-grid">
    '''

    for name, supplier_reviews in suppliers.items():
        average = sum(
            review['rating'] for review in supplier_reviews
        ) / len(supplier_reviews)

        stars = '★' * round(average) + '☆' * (5 - round(average))
        modal_id = f'supplier-modal-{escape(name)}'

        # Unique products bought from this supplier
        bought_products = sorted(list({r.get('product') for r in supplier_reviews if r.get('product')}))
        if bought_products:
            items_preview = ' '.join(f'<span class="item-tag">{escape(p)}</span>' for p in bought_products)
        else:
            items_preview = '<span class="item-none">No previous purchases</span>'

        result += f'''
        <article class="supplier-card">
            <div class="supplier-card-header">
                <div class="supplier-avatar">
                    {escape(name[:1].upper())}
                </div>

                <div>
                    <div class="supplier-name">
                        Supplier {escape(name)}
                    </div>

                    <div class="supplier-rating">
                        <span>★</span> {average:.1f}/5
                    </div>

                    <div class="supplier-review-count">
                        {len(supplier_reviews)} {'reviews' if len(supplier_reviews) != 1 else 'review'}
                    </div>
                </div>
            </div>

            <div class="supplier-metrics">
                <div>
                    <div class="supplier-metric-label">
                        Customer Rating
                    </div>
                    <div class="supplier-metric-value">
                        {stars}
                    </div>
                </div>

                <div>
                    <div class="supplier-metric-label">
                        Total Reviews
                    </div>
                    <div class="supplier-metric-value">
                        {len(supplier_reviews)}
                    </div>
                </div>
            </div>

            <div class="supplier-bought-section">
                <div class="supplier-metric-label">Items bought earlier:</div>
                <div class="supplier-bought-tags">{items_preview}</div>
            </div>

            <span class="supplier-badge">
                Customer Feedback
            </span>

            <button type="button"
                    class="supplier-view-button"
                    data-modal="{modal_id}">
                Check Reviews →
            </button>
        </article>
        '''

        # Dedicated review popup for ONLY this supplier
        result += f'''
        <div class="review-modal" id="{modal_id}" role="dialog" aria-modal="true" aria-labelledby="{modal_id}-title">
            <div class="review-modal-content">
                <button type="button"
                        class="modal-close"
                        aria-label="Close">&times;</button>

                <div class="modal-header">
                    <div class="supplier-avatar modal-avatar">{escape(name[:1].upper())}</div>
                    <div>
                        <h2 id="{modal_id}-title">
                            Supplier {escape(name)} Reviews
                        </h2>
                        <div class="modal-rating-summary">
                            <span class="stars">{stars}</span>
                            <strong>{average:.1f}/5</strong>
                            <span class="review-count">({len(supplier_reviews)} {'reviews' if len(supplier_reviews) != 1 else 'review'})</span>
                        </div>
                    </div>
                </div>

                <div class="modal-reviews-list">
        '''

        for review in supplier_reviews:
            rating = int(review.get('rating', 0))
            review_stars = '★' * rating + '☆' * (5 - rating)

            result += f'''
                    <article class="supplier-review-card">
                        <div class="supplier-review-header">
                            <span class="supplier-review-stars">{review_stars}</span>
                            <span class="supplier-review-date">{escape(str(review.get('date', '')))}</span>
                        </div>

                        <p class="supplier-review-text">
                            "{escape(str(review.get('review', '')))}"
                        </p>

                        <div class="supplier-review-footer">
                            <span class="supplier-review-product">📦 {escape(str(review.get('product', '')))}</span>
            '''

            if review.get('verified'):
                result += '''
                            <span class="supplier-badge verified-badge">
                                ✓ Verified Purchase
                            </span>
                '''

            result += '''
                        </div>
                    </article>
            '''

        result += '''
                </div>
            </div>
        </div>
        '''

    result += '</div></section>'

    return result

def render(values):
    inputs = []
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
        tables = evaluate(datasets)
        
        # Get items bought earlier per supplier from reviews
        supplier_products = get_supplier_products()

        # Combine all three result sections in ONE place
        result = '<section class="combined-results-card" id="procurement-overview">'
        result += '''
        <div class="combined-results-header">
            <h2>Procurement Results & Delivery History</h2>
            <p class="results-subtitle">All quotation rankings, order tracking, and delivery history consolidated in one place</p>
        </div>
        <div class="combined-results-body">
        '''

        for title, headers, rows in tables:
            # Check if this is the delivery history table
            if 'reliability' in title.lower() or 'delivery' in title.lower():
                display_title = '🚚 Delivery History & Supplier Reliability'
                block_id = ' id="delivery-history-section"'
                headers = ['Supplier', 'Items bought earlier', 'On-time share']
                new_rows = []
                for row in rows:
                    supp = row[0]
                    prods = supplier_products.get(supp, [])
                    if prods:
                        prods_html = ' '.join(f'<span class="item-tag">{escape(p)}</span>' for p in prods)
                    else:
                        prods_html = '<span class="item-none">No previous purchases</span>'
                    new_rows.append((supp, prods_html, row[1]))
                rows = new_rows
            elif 'quote' in title.lower():
                display_title = '📊 Quote ranking (lowest total first)'
                block_id = ' id="quote-ranking-section"'
            else:
                display_title = '📦 Order follow-up'
                block_id = ' id="order-followup-section"'

            result += f'''
            <div class="result-block"{block_id}>
                <h3>{display_title}</h3>
                <div class="scroll">
                    <table>
                        <thead>
                            <tr>{''.join('<th>'+escape(h)+'</th>' for h in headers)}</tr>
                        </thead>
                        <tbody>
            '''
            for row in rows:
                result += '<tr>'
                for v in row:
                    val_str = str(v)
                    # If already formatted HTML tag, don't double escape
                    if '<span' in val_str:
                        result += f'<td>{val_str}</td>'
                    else:
                        result += f'<td>{escape(val_str)}</td>'
                result += '</tr>'
            result += f'''
                        </tbody>
                    </table>
                </div>
                {'' if rows else '<p>No items to show.</p>'}
            </div>
            '''

        result += '</div></section>'

    except (ValueError, csv.Error) as e:
        result = '<section role="alert"><h2>Check your input</h2><p>'+escape(str(e))+'</p></section>'
    
    # Place rating supplier section under delivery history
    result += render_reviews()
    return Template((ROOT/'index.html').read_text(encoding='utf-8')).substitute(title=TITLE,prompt=PROMPT,fields=''.join(inputs),result=result)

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
        elif self.path=='/' or self.path.startswith('/?'):
            self.respond(render({}).encode('utf-8'),'text/html; charset=utf-8')
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path!='/':
            return self.send_error(404)
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0 <= size <= 64000:
                return self.send_error(413)
            values=parse_qs(self.rfile.read(size).decode('utf-8'),keep_blank_values=True)
        except (ValueError,UnicodeError):
            return self.send_error(400)
        self.respond(render({key:v[0] for key,v in values.items()}).encode('utf-8'),'text/html; charset=utf-8')

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=8765)
    port=parser.parse_args().port
    server=HTTPServer(('127.0.0.1',port),Handler)
    print(f'{TITLE} is running at http://127.0.0.1:{port}. Press Ctrl+C to stop.',flush=True)
    server.serve_forever()
