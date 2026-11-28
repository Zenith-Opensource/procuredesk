# Approach

## Problem understood
ProcureDesk helps a campus shop buyer choose a supplier and decide which
delivery to chase. The starter had three bugs that gave the buyer wrong
information: delivered cost ignored freight, overdue orders were flagged
incorrectly, and supplier reliability counted pending orders. The buyer also
had no way to see when the cheapest supplier is not the most reliable one.

## Codebase map
- `data.jsonl`: one operation and its inputs per row.
- `demo.py`: reads the rows and calls the workflow functions.
- `workflows.py`: contains `quote()`, `late()` and `reliability()`, where the
  three bugs were.
- `app.py`: local web server. It renders any `(title, headers, rows)` table
  that `evaluate()` returns, so it needed no change.
- `product.py`: `evaluate()` parses the form rows, calls the workflow
  functions and returns the tables shown in the browser. I changed this file
  to add the trade-off table.
- `index.html`, `style.css`: page template and styling, unchanged.
- `test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py`:
  the supplied tests, left untouched.
- `tradeoff.py` and `test_tradeoff.py`: new files for my feature.

Data flow: form text -> `app.py` -> `product.evaluate()` -> `workflows.py`
(and `tradeoff.py`) -> tables -> HTML.

## Plan
1. Fix each bug separately: reproduce it with a failing test, make a focused
   change, then rerun the whole suite.
2. Build the trade-off feature in its own module so the supplied files and
   dataset stay intact, then connect it through `product.evaluate()`.
3. Alternative considered: a weighted score combining cost and reliability.
   I rejected it because the weights are arbitrary and a buyer could not
   explain the result to someone else.

## Implementation summary
**Bug fixes (`workflows.py`)**
- **Quote:** delivered cost is units x unit price + freight, charged once per
  order. `quote(2, 251, 99)` now returns 601 instead of 502.
- **Late orders:** an order is overdue only when today is strictly after the
  due day, the order is active, and a positive quantity remains. An order due
  today is still on time.
- **Reliability:** the on-time percentage is calculated over completed orders
  only and rounded to one decimal. It returns `None` when no orders are
  complete.

**Original feature: cost vs reliability trade-off (`tradeoff.py`)**
- User need: the buyer may find that the cheapest supplier is unreliable and
  needs to see what a more reliable choice would cost.
- Rules:
  - The cheapest supplier has the lowest delivered cost. Ties go to the higher
    on-time rate.
  - The most reliable supplier has the highest on-time rate among suppliers
    with history. Ties go to the cheaper one.
  - A rate of `None` means "no history". It is never treated as 0%.
- Output: a verdict of `tradeoff` (with extra cost and on-time gain), `same`
  (one supplier wins on both) or `no_history`. Empty quotes return `None`.
  `describe()` turns the verdict into one sentence for the buyer.
- Browser: `product.evaluate()` builds a rate per supplier from the delivery
  history, calls `tradeoff()`, and adds a "Cost vs reliability trade-off"
  table under the quote ranking.
- Normal case: A costs 1,200 and B costs 1,100. With A at 75.0% and B at
  50.0% on time, choosing A costs 100 paise more for 25.0 points better
  on-time delivery.
- Edge case (default data): B's history is `0,0,3`, so its rate is `None`.
  A is the most reliable, but there is no gap to report because B's rate is
  unknown.
- Changed result: setting A's delivery to 0 makes A cheapest (1,000) and most
  reliable, so the verdict becomes "No trade-off".

## Verification
- `py demo.py` after the fixes:
  ```
  {'operation': 'quote', 'inputs': [1, 250, 0]} => 250
  {'operation': 'quote', 'inputs': [2, 251, 99]} => 601
  {'operation': 'late', 'inputs': [10, 9, 0, False]} => False
  {'operation': 'late', 'inputs': [11, 11, 1, True]} => False
  {'operation': 'reliability', 'inputs': [0, 0, 0]} => None
  {'operation': 'reliability', 'inputs': [1, 2, 1]} => 50.0
  Processed: {'quote': 2000, 'late': 2000, 'reliability': 2000}
  ```
- `py -3 -m unittest discover -v`: starter baseline was 62 pass / 238 fail.
  After the fixes and new tests: `Ran 313 tests in 0.321s`, `OK`. That is the
  300 supplied tests plus 13 I added.
- Regression tests for the bug fixes are in **[test_regression_cases]**: freight
  charged once, due-day boundary, inactive orders, zero units remaining,
  completed-only reliability, and no completed orders.
- Feature tests are in `test_tradeoff.py`: normal trade-off, same supplier
  wins both, `None` not treated as 0, no history, empty quotes, freight 0
  flips to "same", the sentence wording, and an integration test that checks
  `evaluate()` returns the trade-off table.
- Browser check (`py app.py`, http://127.0.0.1:8765): default data shows B
  first at 1100 and A second at 1200, and the trade-off box shows the edge
  case. Screenshots are in the pull request.