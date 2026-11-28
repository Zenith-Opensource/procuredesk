# Optimizations

## Implemented
- **Early return and zero-division safety in `workflows.reliability`:** Replaced `round(100 * on_time / max(1, completed + pending), 1)` with an explicit `if completed == 0: return None` guard followed by `round(100 * on_time / completed, 1)`. This removes the `max(1, ...)` workaround, avoids an unnecessary division when no orders are completed, and enforces the contract directly.
- **Consistent formatting and docstrings in `workflows.py`:** Standardized 4-space indentation and added one-line docstrings to `quote`, `late`, and `reliability` for readability without changing function signatures.
- **Dedicated boundary and integration regression suite (`test_regressions.py`):** Added `16` focused tests covering normal scenarios (campus shop quote comparison), boundary conditions (zero freight, zero units, due-day equality, completed/inactive controls past due, pending-only history), and end-to-end `product.evaluate()` validation (`on_time > completed`).
- **Verification note:** No runtime micro-benchmark was conducted, so no timing improvement is claimed; functional correctness was verified with `py -3 -m unittest discover` (`Ran 316 tests in 0.005s`, `OK`) and `py -3 demo.py` (`6,000` rows processed).

## Considered but not implemented
- **Memoization (`functools.lru_cache`) on `workflows.py` functions:** Deferred because each function performs constant-time $O(1)$ arithmetic or boolean evaluation; caching adds memory overhead and wrapper complexity without meaningful benefit at current dataset sizes (`6,000` rows).
- **Modifying `product.py` table schemas prematurely:** Kept existing `product.evaluate()` column tuples stable during the mid-evaluation milestone so existing starter behavior remains verifiable alongside `test_regressions.py`.

## Future improvements
- Display the per-quote delivered-cost arithmetic expression (e.g., `10 x 110 + 0 = 1100`) and highlight the preferred supplier directly in the browser results table (`product.py` / `app.py`).
- Include the `units remaining` column in the overdue order follow-up table so buyers can prioritize high-quantity late deliveries immediately.
- Add an original browser feature allowing the buyer to record a supplier selection rationale (e.g., choosing a more reliable supplier at a higher delivered cost) with regression test coverage.
