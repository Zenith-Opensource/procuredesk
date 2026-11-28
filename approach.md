# Approach

## Problem understood

A campus-shop buyer must answer three questions before placing an order: which
supplier is actually cheapest, which deliveries need chasing today, and which
suppliers arrive on time.

Running the starter dashboard shows all three answers are wrong. Quote ranking
puts supplier A first at 1000 paise while its own Delivery column reads 200.
Order follow-up marks PO-17 overdue although today is its due day. Supplier
reliability reports A at 50.0% when 3 of its 4 completed orders were on time.

Nothing crashes and every number looks plausible, which is why these defects
survive a casual look at the page. Each one changes a real buyer decision: the
wrong supplier is recommended, the wrong order is chased, and a dependable
supplier is made to look unreliable.
This document records the first issue. The remaining two are in progress.
## Codebase map
Two entry paths reach the same three functions.

Browser path:
  index.html (page template) + style.css
    -> app.py        HTTP server; renders the form, reads the POST body,
                     splits each textarea into CSV rows, and catches
                     ValueError and csv.Error to show "Check your input"
    -> product.py    FIELDS defines the three textareas; evaluate() converts
                     rows to typed tuples, calls the workflows, and returns
                     three (title, headers, rows) tables
    -> inputs.py     parse() applies per-column converters; whole() rejects
                     negative numbers; yesno() maps yes/no to a bool
    -> workflows.py  quote(), late(), reliability() - the business rules

Offline path:
  data.jsonl -> demo.py -> workflows.py
  Each line is one record, {"operation": ..., "inputs": [...]}. demo.py
  dispatches by operation name with getattr and prints the first two of each.

The three test modules import workflows directly, so they bypass app.py and
product.py entirely. That is why all 238 baseline failures live in
workflows.py and no change to the server or the parsing layer was required.

## Plan
One issue per commit, running the full suite after each, so that every change
has a measured effect rather than a claimed one.

I predict the failure drop before making each fix and compare it against the
actual result. A mismatch would mean my understanding of the cause is wrong,
not just my code, and is worth stopping for.

Order: quote() first. It has the simplest contract, so it gives a clean read
on how much of the suite each function owns before tackling the two with
multiple conditions.

Alternative considered and rejected: adding the delivery charge in
product.py, where the ranking table is built on line 13. That would have made
the browser look correct while leaving quote() broken for demo.py and for
every test, and it would have placed a pricing rule in the presentation
layer. ISSUES.md states the contract for quote() itself, so the fix belongs
there.


## Implementation summary
### Issue 1 - Compare delivered costs

Commit: "Add the once-per-order delivery charge to delivered cost"
File: workflows.py, function quote()

Observed: the dashboard ranked A first at 1000 paise while showing a Delivery
of 200 in the same row - the table contradicted itself. Reproduced directly
with quote(2, 251, 99), which returned 502 where the contract expects 601.

Root cause: quote() returned units * price and never referenced its freight
parameter, so the delivery charge was dropped for every quotation.

Evidence that the charge applies once per order and not per unit: the scale
case quote(21, 1540, 269) expects 32609. 21 * 1540 = 32340, and the remaining
269 is exactly one delivery charge. A per-unit reading would have expected
21 * (1540 + 269) = 37989. The contract wording in ISSUES.md agrees, but the
test data settles it independently.

Change: return units * price + freight.

Why quotes with free delivery passed before the fix: when freight is 0 the
dropped term makes no difference, so quote(3, 425, 0) = 1275 was correct by
accident. That case is kept as a control in the regression tests to confirm
the fix did not break free delivery.


## Verification
Environment: Windows, Python 3.14, standard library only.

Commands:
  py -3 -m unittest discover -v
  py -3 app.py      (http://127.0.0.1:8765)

| Stage | Tests | Failures |
| --- | --- | --- |
| Untouched starter | 300 | 238 |
| After Issue 1 | 303 | 156 |

Issue 1 cleared 82 failures. I predicted before the change that roughly a
third of the suite exercised quote(); the measured drop confirmed it. The
test count rises from 300 to 303 because of the three regression tests added
below; no supplied test was removed or modified.

Browser check after the fix: B is ranked first at 1100 paise (10 x 110 + 0)
and A second at 1200 paise (10 x 100 + 200), matching the walkthrough in the
student guide.

Tests added - test_regression.py, QuoteRegressionTests:
  test_delivery_charge_is_included                 freight > 0 is added
  test_delivery_charge_is_added_once_not_per_unit  guards against units * (price + freight)
  test_zero_delivery_is_still_valid                control, free delivery still works