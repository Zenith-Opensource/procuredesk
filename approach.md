# Approach

## Problem understood
I needed to make ProcureDesk calculate one purchase accurately and present the result clearly enough for a buyer to compare suppliers, spot overdue purchases, and record a reason for the selected supplier.

The quote calculation had to add freight once per order. An order had to become overdue only after its due day, while active and with units remaining. Reliability had to use completed orders only, and pending orders had to be excluded.

## Codebase map
I read `workflows.py`, `product.py`, `app.py`, `demo.py`, `index.html`, `style.css`, `inputs.py`, the supplied contract tests, `data.jsonl`, and the assignment documents.

For the CLI flow, `data.jsonl` supplies JSON operation records to `demo.py`, which dispatches each call to `workflows.py`. For the browser flow, `index.html` posts text-area values to `app.py`. `app.py` parses CSV rows and calls `product.evaluate()`. `product.py` calls `quote()`, `late()`, and `reliability()`, builds ranked tables, and returns the rows that `app.py` converts to HTML.

## Plan
I fixed one workflow bug at a time and reproduced each contract case before editing. I used direct named unit tests, then ran the full suite after every fix. I added boundary regressions in `test_regression_procuredesk.py`.

For the web page, I kept the starter's table-returning structure and changed `product.py` to add arithmetic and a preferred marker. I kept parsing and validation in `inputs.py` and `app.py` because they already raised clear `ValueError` messages. For decisions, I added `decisions.py` so supplier, reason, cost, and reliability validation could be tested independently of HTTP rendering.

## Implementation summary
I changed `workflows.quote()` to return `units * price + freight`. This affects Issue 1.

I changed `workflows.late()` to require `active`, `remaining > 0`, and `today > due`. This affects Issue 2.

I changed `workflows.reliability(on_time, completed, pending)` to return `None` when `completed == 0`, and otherwise divide on-time completed orders by completed orders. `pending` remains argument-compatible but does not enter the denominator. This affects Issue 3.

I updated `product.evaluate()` to show supplier arithmetic, sort once by delivered cost, mark the first row preferred, show only overdue active purchase orders, and display `"No completed orders"` for suppliers with no completed history. I updated `app.py`, `index.html`, and `style.css` for the form, preferred highlight, and decision history. `decisions.py` stores decisions in memory for the running process.

## Verification
The baseline was 300 tests with 62 passing and 238 failures. After all workflow fixes, the supplied suite passed. Including my 10 workflow regressions and 6 decision regressions, discovery ran 316 tests successfully.

I ran `python3 demo.py` and observed `quote(2,251,99) => 601`, a zero-outstanding/closed late case as `False`, and `reliability(0,0,0) => None`.

I ran `python3 app.py --port 8765` and posted the A/B scenario. B appeared first with `10 x 110 + 0 = 1,100 paise`, and A appeared second with `10 x 100 + 200 = 1,200 paise`. PO-18 was listed as overdue with 4 units and "Call supplier"; A showed 75.0% and B showed "No completed orders".
