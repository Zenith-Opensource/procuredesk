# Approach

## Problem understood
Shop owners and procurement buyers using ProcureDesk compare vendor quotations and purchase orders, but lack reliable trust and performance signals before selecting a supplier. Without historical buyer feedback, verified purchase indicators, or aggregated rating metrics, buyers cannot distinguish consistently dependable suppliers from underperforming ones.

To solve this, ProcureDesk needed an end-to-end **Supplier Ratings & Reviews** feature that:
- Displays verified supplier metadata, average star ratings, review counts, and recommendation/score badges directly on supplier views.
- Allows buyers to submit structured customer reviews via a dedicated modal popup.
- Persists submitted reviews across sessions and recalculates supplier rating metrics dynamically without breaking existing quotation or purchase-tracking workflows.

## Codebase map
I inspected the core application, data persistence, frontend templates, and contract test suite to understand how data moves through ProcureDesk:
- **`app.py`**: Main Python backend server and request handler. Manages routes, supplier contact metadata (`SUPPLIER_CONTACTS`), review submission endpoints, and rating aggregation logic.
- **`product.py` / `workflows.py` / `inputs.py`**: Core domain evaluation logic, procurement workflow rules, and input validation helpers.
- **`reviews.json` & `data.jsonl`**: Persistent JSON storage files holding structured customer review entries (ratings, comments, verified buyer flags, timestamps) alongside base procurement records.
- **`index.html` & `style.css`**: Frontend UI templates and stylesheets rendering the restructured left sidebar, supplier rating cards (golden stars, bold review counts, premium score badges), and the customer review popup modal.
- **`test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py`, `test_my_regression.py`**: Automated `unittest` suites validating existing API contracts, scale behavior, and new supplier-review regression scenarios.

### Data Flow
1. **Page Load / Supplier View (`index.html` -> `app.py`)**: When a buyer opens ProcureDesk, the frontend requests supplier and quotation data. `app.py` reads `reviews.json`, aggregates per-supplier review counts, average star ratings, and score badges, and merges them with `SUPPLIER_CONTACTS`.
2. **UI Rendering (`app.py` -> `index.html` & `style.css`)**: The frontend renders supplier cards below the delivery history section, displaying golden star ratings, bold review counts, verified buyer badges, and score indicators.
3. **Review Submission (`index.html` Popup -> `app.py` -> `reviews.json`)**: Clicking the review button opens the customer review popup modal. Submitting the form sends the payload to `app.py`, which validates the fields, appends the structured record to `reviews.json`, and returns updated metrics so the UI reflects the new rating immediately.

## Plan
1. **Data & Backend Aggregation (`app.py`, `reviews.json`)**: Define a clean JSON schema for supplier reviews (including supplier ID, numeric rating, review text, and verified status) and compute average ratings, total counts, and recommendation badges in `app.py` with safe zero-review fallbacks.
2. **UI & Modal Integration (`index.html`, `style.css`)**: Restructure the left sidebar for clearer navigation, add Supplier Ratings cards below Delivery History, and build an accessible modal popup for submitting reviews without full-page disruption.
3. **Metric Polish**: Enhance supplier rating displays with color-coded score badges, golden stars, and bold review counts for