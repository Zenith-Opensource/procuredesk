# Optimizations

## Implemented
- Corrected workflow calculations to integer-based delivered costs and strict overdue boundaries.
- Replaced the reliability denominator `completed + pending` with completed-only calculations.
- Added one-decimal rounding and explicit `None` handling for no completed orders.
- Added visible formula text to every quote ranking row.
- Added dashboard metrics, overdue highlighting, reliability progress bars, and responsive layouts.
- Added JSON persistence for supplier decisions with server-side validation and review cards.

Measured evidence: the supplied suite improved from 62/300 passing to 313/313 passing after adding 13 regression tests. The browser rendered the sample ranking B (1100 paise) ahead of A (1200 paise).

## Considered but not implemented
- SQLite or a database server were considered but not used. JSON avoids setup and dependencies for this local, low-volume application.
- JavaScript client-side calculations were considered but not used, keeping Python as the source of truth and server rendering as the verifiable result path.

## Future improvements
- Add supplier names to the purchase-order CSV format with backward-compatible parsing.
- Add edit/delete actions for saved decisions.
- Replace multiline CSV editing with individual add/edit/remove controls.
- Add persistence locking and migration for concurrent multi-user use.
