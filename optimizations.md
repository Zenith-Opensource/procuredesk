# Optimizations

## Implemented
- **Early-return guard and minimal arithmetic in `workflows.py`**:
  - `reliability` returns `None` immediately when `completed <= 0`, avoiding unnecessary `round(...)` and `max(1, completed + pending)` work and removing the `pending` addition completely.
  - `late` orders the boolean short-circuit checks as `bool(active) and remaining > 0 and today > due` so inactive or already-fulfilled orders short-circuit without further comparison.
  - All three functions remain $O(1)$ time and $O(1)$ space.
- **Measured test verification**:
  - The full contract suite (`300` tests) ran in `0.004s` after fixing `workflows.py` (down from `0.058s` on the failing baseline due to formatting 238 failure tracebacks), and `308` tests (including `test_regressions.py`) ran in `0.005s`.

## Considered but not implemented
- **Batch/vectorized evaluation in `workflows.py`**:
  - Considered rewriting `workflows.py` to accept lists of orders or quotes in bulk, but did not implement it because `test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py`, `product.py`, and `demo.py` all rely on the scalar function signatures `quote(units, price, freight)`, `late(today, due, remaining, active)`, and `reliability(on_time, completed, pending)`.
- **Pre-compiling or caching `index.html` in `app.py`**:
  - `app.py` reads `index.html` on each request, which is negligible for a local classroom server (`1`–`200` rows per request) and outside the scope of fixing the workflow logic and regression tests.

## Future improvements
- **Browser UI original feature**: Add an interactive filter or summary badge in `product.py` / `index.html` (e.g., filtering overdue orders or highlighting the lowest-cost supplier) backed by additional unit tests.
- **Input validation in `workflows.py`**: If `workflows.py` is later used outside `product.py`, add explicit validation for negative values or `on_time > completed` directly at the workflow boundary (currently enforced in `inputs.whole` and `product.evaluate`).
