# Approach

## Problem understood
ProcureDesk helps a campus shop buyer compare supplier quotations, identify active purchase orders that need follow-up, and evaluate supplier on-time delivery reliability. In the starter codebase, all three core calculations in `workflows.py` had intentional defects:

1. **Compare delivered costs (`quote`)**: `quote(units, price, freight)` computed `units * price` and ignored the once-per-order delivery charge (`freight`). For example, Supplier A (`10` units at `100` paise + `200` paise delivery = `1,200` paise) appeared to cost `1,000` paise and ranked ahead of Supplier B (`10` units at `110` paise + `0` paise delivery = `1,100` paise).
2. **Identify overdue orders (`late`)**: `late(today, due, remaining, active)` returned `today >= due`, treating orders due today (`PO-17`, `today == due`) as overdue and ignoring whether the order was active or already delivered (`remaining == 0`).
3. **Explain supplier reliability (`reliability`)**: `reliability(on_time, completed, pending)` divided by `max(1, completed + pending)`, which penalized suppliers for pending orders and returned `0.0` instead of `None` when `completed == 0`.

Beyond fixing the three workflows, the buyer also needs a way to justify why they chose a supplier when cost and reliability conflict (for example, choosing Supplier A at `1,200` paise with `75.0%` reliability over Supplier B at `1,100` paise with no completed orders).

## Codebase map
- `workflows.py` — Core business rules (`quote`, `late`, `reliability`).
- `inputs.py` — Input validation and type conversion helpers (`parse`, `whole`, `yesno`).
- `product.py` — Connects parsed CSV input rows to `workflows.py` and builds ranked quotes, order follow-up statuses, and reliability tables (`evaluate_dashboard`, `evaluate`).
- `journal.py` — Original feature module for validating, persisting, loading, and deleting Supplier Decision Journal entries in `decision_journal.jsonl`.
- `app.py` — Standard-library `http.server` web backend (`render`, `handle_post_data`, `Handler`) serving `index.html` and `style.css`.
- `index.html` & `style.css` — Browser UI template, responsive styling, status badges, and progressive-enhancement quick-fill script.
- `demo.py` & `data.jsonl` — Offline CLI runner processing `6,000` synthetic records (`2,000` per operation).
- `test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py` — Supplied `300`-test contract suite (kept intact).
- `test_regressions.py` — Added `12` regression, validation, and end-to-end HTTP server tests.

Data flows from the browser form (`POST /`) -> `app.handle_post_data` -> `inputs.parse` -> `product.evaluate_dashboard` -> `workflows.{quote,late,reliability}` -> rendered HTML tables and KPI cards; journal submissions flow through `journal.record_decision` into `decision_journal.jsonl`.

## Plan
1. Inspect all starter files and record the baseline output of `python3 demo.py` and `python3 -m unittest discover -v` (`62` passing, `238` failing out of `300`).
2. Fix `quote`, `late`, and `reliability` in `workflows.py` while keeping their function signatures intact.
3. Verify all `300` supplied tests and `demo.py` pass before adding new features.
4. Build the **Supplier Decision Journal** in `journal.py` using JSONL storage (`decision_journal.jsonl`) to match the repository's existing JSONL convention and standard-library-only setup.
5. Upgrade `product.py`, `app.py`, `index.html`, and `style.css` to show calculation arithmetic, preferred supplier ranking, overdue vs. due-today distinctions, and the Decision Journal interface.
6. Add `test_regressions.py` covering normal, boundary, invalid-input, persistence, and HTTP server round-trip cases.

### Alternatives considered
- **SQLite vs. JSONL for Decision Journal persistence**: SQLite (`sqlite3`) would support richer querying, but a flat JSONL file (`decision_journal.jsonl`) matches `data.jsonl`, is human-readable for a viva demonstration, requires zero schema migrations, and keeps the module under ~150 lines.
- **Client-side `localStorage` vs. server-side persistence**: Storing entries in `decision_journal.jsonl` via Python POST handlers keeps business validation in Python and ensures decisions persist across browsers and restarts without requiring JavaScript.

## Implementation summary
- **Bug 1 (`workflows.py`, `quote`)**: Changed `units * price` to `units * price + freight`.
- **Bug 2 (`workflows.py`, `late`)**: Changed `today >= due` to `bool(active) and today > due and remaining > 0`.
- **Bug 3 (`workflows.py`, `reliability`)**: Returned `None` when `completed <= 0`, and otherwise returned `round(100 * on_time / completed, 1)`, excluding `pending`.
- **Original feature (`journal.py`, `app.py`, `index.html`, `style.css`)**: Added `validate_decision`, `parse_cost`, `parse_reliability`, `record_decision`, `load_decisions`, and `delete_decision`, plus one-click "Log decision" prefill buttons from the quote ranking table, validation error banners, and an empty-state guide.
- **Dashboard clarity (`product.py`)**: Added `evaluate_dashboard` with arithmetic strings (`10 × 110 + 0 = 1,100`), preferred/tie rank labels, distinct order statuses (`OVERDUE — follow up`, `Due today — still on time`, `Delivered (complete)`, `Closed / inactive`, `On track`), and KPI summary cards.

## Verification
- **Starter baseline**:
  - `python3 demo.py` -> `Processed: {'quote': 2000, 'late': 2000, 'reliability': 2000}` with buggy outputs (`quote(2, 251, 99) => 502`, `late(10, 9, 0, False) => True`, `reliability(0, 0, 0) => 0.0`).
  - `python3 -m unittest discover -v` -> `Ran 300 tests in 0.017s`, `FAILED (failures=238)`.
- **After fixes and new feature**:
  - `python3 demo.py` -> `quote(2, 251, 99) => 601`, `late(10, 9, 0, False) => False`, `late(11, 11, 1, True) => False`, `reliability(0, 0, 0) => None`, `reliability(1, 2, 1) => 50.0`.
  - `python3 -m unittest discover -v` -> `Ran 312 tests in 3.828s`, `OK` (`300` supplied tests + `12` tests in `test_regressions.py`).
