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

SUPPLIER_CONTACTS = {
    'A': {
        'company': 'Alpha Campus Supplies Ltd.',
        'email': 'orders@alphasupplies.com',
        'phone': '+91 98123 45670',
        'location': 'Sector 4 Industrial Area, New Delhi'
    },
    'B': {
        'company': 'Bright Stationery & Paper Co.',
        'email': 'support@brightpaper.com',
        'phone': '+91 98234 56781',
        'location': 'Okhla Phase 2, New Delhi'
    },
    'C': {
        'company': 'Apex Tech & Scientific Instruments',
        'email': 'procure@apextechscientific.com',
        'phone': '+91 98345 67892',
        'location': 'Electronics City, Bengaluru'
    },
    'D': {
        'company': 'Delta Ergonomics & Workspace Sol.',
        'email': 'contact@deltaworkspace.com',
        'phone': '+91 98456 78903',
        'location': 'MIDC Tech Zone, Pune'
    },
    'E': {
        'company': 'Elite Academic Press & Distributors',
        'email': 'sales@eliteacademicpress.com',
        'phone': '+91 98567 89014',
        'location': 'College Street Hub, Kolkata'
    }
}

def get_supplier_contact(name):
    key = str(name).strip().upper()
    return SUPPLIER_CONTACTS.get(key, {
        'company': f'Supplier {name} Enterprises',
        'email': f'orders@supplier{name.lower()}.com',
        'phone': '+91 98000 00000',
        'location': 'Commercial Logistics Park, India'
    })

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

    # Master modal for Supplier Ratings comparison (pops up on tap)
    result = '''
    <div class="review-modal" id="supplier-ratings-modal" role="dialog" aria-modal="true" aria-labelledby="supplier-ratings-title">
        <div class="review-modal-content modal-large">
            <button type="button" class="modal-close" aria-label="Close">&times;</button>
            <div class="modal-header">
                <div>
                    <h2 id="supplier-ratings-title">★ Supplier Ratings & Customer Feedback</h2>
                    <p class="modal-subtitle">Compare verified supplier performance, review counts, and customer feedback</p>
                </div>
            </div>
            <div class="modal-body">
                <div class="supplier-grid">
    '''

    for name, supplier_reviews in suppliers.items():
        average = sum(review['rating'] for review in supplier_reviews) / len(supplier_reviews)
        stars = '★' * round(average) + '☆' * (5 - round(average))
        modal_id = f'supplier-modal-{escape(name)}'
        contact = get_supplier_contact(name)

        bought_products = sorted(list({r.get('product') for r in supplier_reviews if r.get('product')}))
        if bought_products:
            items_preview = ' '.join(f'<span class="item-tag">{escape(p)}</span>' for p in bought_products)
        else:
            items_preview = '<span class="item-none">No previous purchases</span>'

        result += f'''
        <article class="supplier-card">
            <div class="supplier-card-header">
                <div class="supplier-avatar">{escape(name[:1].upper())}</div>
                <div class="supplier-header-text">
                    <div class="supplier-name">Supplier {escape(name)}</div>
                    <div class="supplier-contact-details">
                        <span class="contact-line">✉ <a href="mailto:{escape(contact['email'])}">{escape(contact['email'])}</a></span>
                        <span class="contact-line">📞 {escape(contact['phone'])}</span>
                        <span class="contact-line">📍 {escape(contact['location'])}</span>
                    </div>
                </div>
            </div>

            <div class="supplier-metrics-box">
                <div class="metric-block rating-block">
                    <span class="metric-title">Customer Rating</span>
                    <div class="metric-score-row">
                        <span class="metric-stars">{stars}</span>
                    </div>
                    <div class="metric-score-badge">
                        <span class="score-number">{average:.1f}</span>
                        <span class="score-out-of">/5</span>
                    </div>
                </div>
                <div class="metric-block reviews-block">
                    <span class="metric-title">Total Reviews</span>
                    <div class="metric-count-row">
                        <span class="metric-count-icon">💬</span>
                        <span class="metric-count">{len(supplier_reviews)}</span>
                    </div>
                    <span class="metric-count-label">Verified {'Reviews' if len(supplier_reviews) != 1 else 'Review'}</span>
                </div>
            </div>

            <div class="supplier-bought-section">
                <div class="supplier-metric-label">Items bought earlier:</div>
                <div class="supplier-bought-tags">{items_preview}</div>
            </div>

            <span class="supplier-badge">Customer Feedback</span>

            <button type="button"
                    class="supplier-view-button"
                    data-modal="{modal_id}">
                Check Reviews →
            </button>
        </article>
        '''

    result += '''
                </div>
            </div>
        </div>
    </div>
    '''

    # Individual review popups for each supplier
    for name, supplier_reviews in suppliers.items():
        average = sum(review['rating'] for review in supplier_reviews) / len(supplier_reviews)
        stars = '★' * round(average) + '☆' * (5 - round(average))
        modal_id = f'supplier-modal-{escape(name)}'
        contact = get_supplier_contact(name)

        result += f'''
        <div class="review-modal" id="{modal_id}" role="dialog" aria-modal="true" aria-labelledby="{modal_id}-title">
            <div class="review-modal-content">
                <button type="button" class="modal-close" aria-label="Close">&times;</button>
                <div class="modal-header">
                    <div class="supplier-avatar modal-avatar">{escape(name[:1].upper())}</div>
                    <div>
                        <h2 id="{modal_id}-title">Supplier {escape(name)} Reviews</h2>
                        <div class="supplier-contact-details modal-contact-details">
                            <span class="contact-line">🏢 <strong>{escape(contact['company'])}</strong></span> ·
                            <span class="contact-line">✉ <a href="mailto:{escape(contact['email'])}">{escape(contact['email'])}</a></span> ·
                            <span class="contact-line">📞 {escape(contact['phone'])}</span> ·
                            <span class="contact-line">📍 {escape(contact['location'])}</span>
                        </div>
                        <div class="modal-rating-summary">
                            <span class="stars">{stars}</span>
                            <strong>{average:.1f}/5</strong>
                            <span class="review-count">({len(supplier_reviews)} {'reviews' if len(supplier_reviews) != 1 else 'review'})</span>
                        </div>
                    </div>
                </div>
                <div class="modal-body">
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
                        <p class="supplier-review-text">"{escape(str(review.get('review', '')))}"</p>
                        <div class="supplier-review-footer">
                            <span class="supplier-review-product">📦 {escape(str(review.get('product', '')))}</span>
            '''

            if review.get('verified'):
                result += '<span class="supplier-badge verified-badge">✓ Verified Purchase</span>'

            result += '''
                        </div>
                    </article>
            '''

        result += '''
                    </div>
                </div>
            </div>
        </div>
        '''

    return result

def render_delivery_history_modal(history_rates, supplier_products):
    """Generates the dedicated Delivery History popup modal with no overflow."""
    result = '''
    <div class="review-modal" id="delivery-history-modal" role="dialog" aria-modal="true" aria-labelledby="delivery-modal-title">
        <div class="review-modal-content modal-large">
            <button type="button" class="modal-close" aria-label="Close">&times;</button>
            <div class="modal-header">
                <h2 id="delivery-modal-title">🚚 Delivery History & Supplier Reliability</h2>
            </div>
            <div class="modal-body">
                <div class="scroll">
                    <table class="delivery-details-table">
                        <thead>
                            <tr>
                                <th>Supplier</th>
                                <th>Items bought earlier</th>
                                <th>Credibility</th>
                            </tr>
                        </thead>
                        <tbody>
    '''

    for supp, rate_str in history_rates:
        prods = supplier_products.get(supp, [])
        contact = get_supplier_contact(supp)
        if prods:
            prods_html = ' '.join(f'<span class="item-tag">{escape(p)}</span>' for p in prods)
        else:
            prods_html = '<span class="item-none">No previous purchases</span>'

        result += f'''
                            <tr>
                                <td>
                                    <div class="table-supplier-cell">
                                        <div class="supplier-avatar table-avatar">{escape(supp[:1].upper())}</div>
                                        <div class="table-supplier-info">
                                            <strong>Supplier {escape(supp)}</strong>
                                            <div class="supplier-contact-mini">
                                                <span>✉ {escape(contact['email'])}</span>
                                                <span>📞 {escape(contact['phone'])}</span>
                                            </div>
                                        </div>
                                    </div>
                                </td>
                                <td>{prods_html}</td>
                                <td><strong>{escape(rate_str)}</strong></td>
                            </tr>
        '''

    result += '''
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>
    '''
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
        
        supplier_products = get_supplier_products()

        # Find delivery reliability rows
        history_rates = []
        for title, headers, rows in tables:
            if 'reliability' in title.lower() or 'delivery' in title.lower():
                history_rates = rows

        # Main Screen: Displays ONLY primary Quote ranking and Order follow-up tables.
        # Clean, uncluttered design with no action banners.
        result = '<section class="procurement-main-card">'
        result += '''
        <div class="main-card-header">
            <h2>Procurement Results</h2>
            <p class="results-subtitle">Delivered cost rankings and active order follow-ups.</p>
        </div>
        '''

        # Render Quote ranking and Order follow-up on the main screen
        for title, headers, rows in tables:
            # Skip delivery reliability from main screen (it pops open in modal)
            if 'reliability' in title.lower() or 'delivery' in title.lower():
                continue

            result += f'''
            <div class="result-block">
                <h3>{escape(title)}</h3>
                <div class="scroll">
                    <table>
                        <thead>
                            <tr>{''.join('<th>'+escape(h)+'</th>' for h in headers)}</tr>
                        </thead>
                        <tbody>
            '''
            for row in rows:
                result += '<tr>' + ''.join('<td>'+escape(str(v))+'</td>' for v in row) + '</tr>'
            result += f'''
                        </tbody>
                    </table>
                </div>
                {'' if rows else '<p>No items to show.</p>'}
            </div>
            '''

        result += '</section>'

        # Add the Delivery History popup modal
        result += render_delivery_history_modal(history_rates, supplier_products)

    except (ValueError, csv.Error) as e:
        result = '<section role="alert"><h2>Check your input</h2><p>'+escape(str(e))+'</p></section>'
    
    # Add Supplier Ratings modal and individual review modals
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
