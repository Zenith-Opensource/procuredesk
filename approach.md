# Approach

## Problem understood
ProcureDesk helps a campus shop buyer compare supplier quotations, identify overdue purchase orders, and evaluate supplier reliability. In the starter code, all three workflows had defects:
1. `quote()` ignored the once-per-order delivery charge (`freight`), ranking Supplier A (`1,000` paise) ahead of Supplier B (`1,100` paise) when Supplier A's true delivered cost was `1,200` paise.
2. `late()` only checked `today >= due`, falsely flagging orders due today, fully delivered orders (`remaining == 0`), and inactive/closed orders (`active == False`) as overdue.
3. `reliability()` included `pending` orders in the denominator and returned `0.0` instead of `None` when `completed == 0`.

Beyond fixing these bugs, the buyer needed clearer tables (delivered-cost arithmetic, preferred supplier status, and units outstanding) plus a way to record and revisit *why* they chose a supplier when lowest cost and highest reliability point in different directions.

## Codebase map
- `index.html` & `style.css`: Browser UI template and styling.
- `app.py`: Local Python `http.server` app that parses CSV textarea inputs, calls `product.evaluate()`, and renders HTML tables (plus handles `POST /decision` for the decision log).
- `inputs.py`: CSV row parsing and validation helpers (`parse`, `whole`, `yesno`).
- `product.py`: Connects parsed browser inputs to `workflows.py`, builds output tables, and manages `decisions.json` via `load_decisions()` and `record_decision()`.
- `workflows.py`: Core business logic (`quote`, `late`, `reliability`).
- `demo.py` & `data.jsonl`: Offline runner and 6,000-row synthetic dataset.
- `test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py`: 300 supplied contract tests (kept intact).
- `test_regressions.py`: Added boundary and feature regression tests.

## Plan
1. Fix `quote`, `late`, and `reliability` in `workflows.py` to match the contracts in `ISSUES.md`.
2. Upgrade `product.py` tables to show delivered-cost arithmetic, `Preferred` status, and `Units outstanding`.
3. Build the **Supplier decision log** feature across `product.py`, `app.py`, `index.html`, and `style.css` using a local `decisions.json` file and Post/Redirect/Get (`303`) to prevent duplicate submissions on refresh.
   - *Alternative considered:* Storing decisions only in memory (lost on server restart) or adding a database like SQLite (unnecessary complexity for a lightweight local tool). JSON file storage keeps it dependency-free and persistent.
4. Add `test_regressions.py` covering workflow boundaries and normal/invalid decision log cases.

## Implementation summary
- `workflows.py`: Fixed `quote()` (`units * price + freight`), `late()` (`today > due and remaining > 0 and bool(active)`), and `reliability()` (returns `None` when `completed == 0`, otherwise `round(100 * on_time / completed, 1)`).
- `product.py`: Added calculation string and `Preferred` status to quote ranking, `Units outstanding` to order follow-up, and `load_decisions()` / `record_decision()` with validation.
- `app.py`, `index.html`, `style.css`: Added the Supplier decision log form, validation error alert, saved decisions table, and `POST /decision` route.
- `.gitignore`: Added `decisions.json` so local test entries are not committed.
- `test_regressions.py`: Added 6 regression tests covering workflow edge cases and the decision log.

## Verification
- **Starter baseline:** `py -3 -m unittest discover -v` → **300 tests (62 passing, 238 failing)**.
- **After fixes & feature:** `py -3 -m unittest discover -v` → **306 tests OK** (300 supplied + 6 new regression tests).
- **Offline demo:** `py -3 demo.py` → `Processed: {'quote': 2000, 'late': 2000, 'reliability': 2000}` with `quote(2, 251, 99) => 601`.
- **Browser app (`py -3 app.py` at `http://127.0.0.1:8765`):**
  - Normal case: Supplier B ranked first (`10 x 110 + 0 = 1100`, `Preferred`), PO-18 marked `Yes` (`4` units outstanding), Supplier A at `75.0%`. Saved decision for Supplier `A` (`75.0% on-time vs B with no history (+100 paise)`) persisted across page refresh.
  - Edge case: Submitting spaces-only `"   "` for the reason displayed the alert `Decision log: enter a reason for choosing this supplier.` without saving a blank row.