# Approach

## Problem understood
ProcureDesk helps a buyer compare supplier quotations, identify overdue purchase orders, evaluate delivery reliability, and document supplier selections. The starter implementation had incorrect arithmetic and boundary logic in the three workflow functions.

## Codebase map
- `README.md`, `STUDENT-START.md`, `ISSUES.md`, and `CONTRIBUTING.md` define the assignment and setup.
- `workflows.py` contains the three core calculations.
- `inputs.py` parses CSV rows and validates whole numbers and yes/no values.
- `product.py` transforms browser inputs into ranking, follow-up, and reliability results.
- `app.py` provides the Python HTTP server and renders server-side HTML.
- `index.html` and `style.css` define the dashboard.
- `decisions.py` persists supplier decisions in JSON.
- The contract modules run supplied and scale tests against `workflows.py`.

Browser values flow through `app.py` -> CSV parsing in `product.py` -> `inputs.py` and `workflows.py`; the resulting data is rendered into dashboard tables. Decision forms are posted separately to `decisions.py`, then persisted in `supplier-decisions.json`.

## Plan
The implementation began by recording the original 300-test baseline. Core fixes were made directly in `workflows.py`, with input validation in the workflow and CSV parser. The dashboard was extended around the existing HTML/Python server rather than introducing a framework. Decisions use a local JSON file because it is lightweight, dependency-free, and appropriate for this local application.

## Implementation summary
- Bug 1: `quote(units, price, freight)` now computes `units * price + freight` and rejects negative values.
- Bug 2: `late(today, due, remaining, active)` now requires an active order, `today > due`, and `remaining > 0`.
- Bug 3: `reliability(on_time, completed, pending)` divides by completed orders only, returns `None` for zero completions, rounds to one decimal, and validates counts.
- Supplier Decision Tracker: `decisions.py` validates and persists supplier, costs, reason, and optional reliability. `app.py` renders saved decisions and distinguishes selected, cheapest, extra cost, and reliability.

## Verification
Original baseline: `python -m unittest discover -v` ran 300 tests with 62 passing and 238 failing.

Final full suite: `python -m unittest discover -v` ran 313 tests with all passing.

Regression coverage is in `test_procuredesk_regression.py` for quote arithmetic, zero delivery, ranking, overdue boundaries, inactive and completed orders, no-completed reliability, rounding, pending orders, invalid counts, decision persistence, and invalid decision fields.

The demo was rerun successfully. The browser was launched with `python app.py --port 8765` and checked by HTTP. It ranked B at 1100 paise ahead of A at 1200 paise, marked PO-18 overdue, showed A at 75.0%, and displayed "No completed orders" for B. Saving A at 1200 paise against B at 1100 paise displayed a 100-paise additional cost and 75.0% reliability.
