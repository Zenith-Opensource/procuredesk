# Approach

## Problem understood

ProcureDesk helps a buyer compare supplier quotations by total delivered cost, identify active orders that are actually overdue, and compare supplier on-time delivery rates. Delivery is charged once per quote. An order due today is not late; an order is late only when its due day has passed, units remain outstanding, and it is active. Pending orders are not part of the reliability denominator.

The browser workflow also needs to make the decisions understandable: show the lowest-cost supplier with the arithmetic, order overdue work by urgency, and retain the complete quote and order views for context.

## Codebase map

- [app.py](./app.py) serves the local form, reads submitted CSV-style text, enforces request and row limits, calls the product evaluator, and renders escaped HTML.
- [index.html](./index.html) is the HTML template and manages the accessible theme toggle; [style.css](./style.css) provides the responsive layout and light/dark color palettes.
- [inputs.py](./inputs.py) converts rows to typed values and reports row-specific input errors.
- [workflows.py](./workflows.py) contains the small calculation rules: quote total, overdue predicate, and reliability percentage.
- [product.py](./product.py) parses the quote, order, delivery-history, and minimum-reliability inputs; builds the result tables; and chooses the lowest-cost qualifying supplier.
- [test_contract.py](./test_contract.py), [test_extended_contract.py](./test_extended_contract.py), [test_scale_contract.py](./test_scale_contract.py), and [test_regression.py](./test_regression.py) cover the workflow contracts and the feature/regression cases.

Data flows from the form fields through `app.render`, which parses and bounds the submitted rows, into `product.evaluate`. The evaluator uses `inputs.parse` for typed validation and calls `workflows` for calculations. It returns titled tables; `app.render` escapes their contents before inserting them into the HTML template.

## Three workflow fixes

1. **Delivered quote total.** `quote` returns `units * unit_price + delivery`. Delivery is a once-per-order charge, not a per-unit charge. This avoids overstating costs for larger quantities. Edge cases include zero delivery and nonzero delivery; the normal browser example gives A `10 * 100 + 200 = 1200` paise and B `10 * 110 + 0 = 1100` paise.
2. **Overdue detection.** `late` is true only when `today > due`, units remain, and the order is active. The strict comparison is intentional: an order due today is still on time. Zero units and inactive orders are not overdue even when their due dates have passed.
3. **Supplier reliability.** `reliability` divides on-time completed orders by completed orders and rounds the percentage to one decimal. Pending orders are not included; with zero completed orders it returns `None`. Product validation also rejects an on-time count greater than the completed count.

These are small, independently testable rules in `workflows.py`; `product.py` reuses them for its tables so the UI does not implement a second version of the business logic.

## Local setup and required workflows

This checkout is the **ProcureDesk** assignment. Use Python 3.9 or newer. From the project root:

```sh
python3 app.py
```

Open http://127.0.0.1:8765. On Windows, use `py -3 app.py`. Run the test suite from that same project root with:

```sh
python3 -m unittest discover -v
```

The required workflows are delivered-cost comparison (including the once-per-order delivery charge), active overdue-order follow-up, and on-time supplier reliability. The original feature is a reliable-supplier pick using a user-entered minimum on-time percentage.

## Plan

1. Keep the three business rules small and independently testable in `workflows.py`.
2. Normalize and validate each input dataset before calculating results, so malformed values produce actionable errors rather than partial output.
3. Rank quotes by units times unit price plus one delivery charge. Reuse that ranking to display the cheapest supplier(s) and their arithmetic.
4. Apply the same overdue predicate to both the full order view and the follow-up list. Sort the follow-up list by descending days late and then descending units still due.
5. Calculate each supplier's on-time percentage from completed orders only, returning no percentage when there are no completed orders.
6. Add a validated minimum on-time threshold and choose the least expensive supplier meeting it. A supplier with no completed orders is not eligible; a supplier exactly at the minimum is eligible.
7. Cover the boundary conditions and feature output with regression tests, then run the full suite.

The implementation reuses the existing server-rendered table flow rather than adding a client-side framework, persistence layer, or dependencies. The assigned issue briefs are in [ISSUES.md](./ISSUES.md); no issue IDs, commit links, or pull request links were provided for this documentation.

## Fork and branch

- Fork remote: https://github.com/SrinjoyNaskar/procuredesk
- Working branch: `evaluation/srinjoynaskar`
- Pull request target: `Zenith-Opensource/procuredesk:main`

## Implementation summary

- [workflows.py](./workflows.py): computes delivered quote totals, applies the strict overdue boundary, and calculates reliability to one decimal place while excluding pending orders.
- [product.py](./product.py): displays delivered-cost rankings, overdue orders and reliability, and selects the cheapest supplier whose completed-order reliability meets the entered minimum.
- [index.html](./index.html) and [style.css](./style.css): provide a system-aware theme toggle, persist an explicit choice across form submissions, and expose its state through `aria-pressed`.
- [test_regression.py](./test_regression.py): contains 10 regression cases covering calculation boundaries, prioritized overdue orders, and reliable-supplier eligibility including the exact-threshold case.

## Verification

- Baseline from [STUDENT-START.md](./STUDENT-START.md): **62 passed and 238 failed** (300 supplied tests).
- Ran `python3 -m unittest discover -v` from the `procuredesk/` project root: **310 tests passed** (including 10 regression tests).
- Started the browser with `python3 app.py` from the project root and checked these cases:

  | Case | Input | Expected | Observed |
  |---|---|---|---|
  | Normal | Default quotes, orders, history, and 70% minimum | B ranks first at 1100 paise; PO-18 is overdue by one day; A meets the minimum at 75.0%. | B ranked at 1100, A at 1200; PO-18 appeared first in follow-up priority; A was selected at 75.0%. |
  | Boundary | Order `PO-TODAY,12,12,4,yes`; minimum `75` | Due-today order is not overdue; no item appears in priority; A qualifies exactly at 75%. | Order showed `No`, priority was empty, and A was selected at 75.0% with total 1200 paise. |

- Full-page browser captures: [normal-demo.png](./normal-demo.png) and [boundary-demo.png](./boundary-demo.png).
- Manually verified the theme toggle in the browser: it initially followed the browser's dark preference, switched to light on click, and remained light after submitting the example form.
