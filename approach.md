# Approach

## Problem understood
ProcureDesk helps a buyer compare supplier quotes, find orders that need follow-up, and check supplier delivery reliability. The starter workflow calculations did not follow those rules correctly, so I fixed the calculations in `workflows.py`.

## Codebase map
The user enters quotes, purchase orders, and delivery history in the browser form. `app.py` reads those values and passes them to `product.py`. The `evaluate()` function in `product.py` parses the rows and calls `quote()`, `late()`, and `reliability()` from `workflows.py`. It returns tables, which `app.py` displays in the browser.

## Plan
I checked the issue descriptions and the supplied tests, then updated each workflow to match the expected behavior. I kept the existing function names and arguments so `product.py` can continue calling them.

## Implementation summary
- `quote()` now returns the unit cost multiplied by quantity, plus the delivery charge once per order.
- `late()` returns true only when today is after the due day, units are still outstanding, and the order is active.
- `reliability()` calculates the on-time percentage from completed orders only. It returns `None` when there are no completed orders, avoiding division by zero.

I have not implemented the required original feature yet.

## Verification
I ran `py -3 -m unittest discover -v`. The run reported 300 tests and ended with `OK`. These are the supplied tests; I have not added my own regression tests yet. I still need to demonstrate the workflows in the browser and record the observed results.
