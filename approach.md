# Approach

- **Fork URL:** https://github.com/payal4288/procuredesk
- **Branch:** `evaluation/payal4288`
- **Target Base for PR:** `Zenith-Opensource/procuredesk:main`
- **Behaviours Completed:**
  1. **Compare delivered costs (`workflows.quote`)** — returns `units * price + freight` (paise) with once-per-order delivery added.
  2. **Identify overdue orders (`workflows.late`)** — returns `True` only when `today > due`, `remaining > 0`, and `active` is truthy.
  3. **Calculate supplier reliability (`workflows.reliability`)** — excludes pending orders from the denominator, returns `None` when `completed == 0`, and rounds `100 * on_time / completed` to 1 decimal place.

## Problem understood

ProcureDesk helps a campus shop buyer make two recurring decisions: choosing the lowest-cost supplier quote (including per-order delivery charges) and identifying which active purchase orders are genuinely overdue while reviewing each supplier's on-time delivery reliability.

In the starter repository, all three workflow functions in `workflows.py` contained intentional defects:
1. `quote(units, price, freight)` ignored `freight`, causing quotes with delivery charges (such as Supplier A at `10 * 100 + 200 = 1200` paise) to look cheaper (`1000` paise) than free-delivery alternatives (Supplier B at `10 * 110 + 0 = 1100` paise).
2. `late(today, due, remaining, active)` used `today >= due` and ignored both `remaining` and `active`, flagging orders due today, already-completed orders (`remaining == 0`), and inactive/closed orders as overdue.
3. `reliability(on_time, completed, pending)` divided by `max(1, completed + pending)`, diluting completed-order reliability with pending orders and returning `0.0` instead of `None` when `completed == 0`.

## Codebase map

| File | Role |
|---|---|
| `index.html` & `style.css` | HTML template (`$title`, `$prompt`, `$fields`, `$result`) and stylesheet served by the local HTTP server. |
| `app.py` | Local `HTTPServer` on `127.0.0.1:8765` handling `GET /`, `GET /style.css`, and `POST /`; parses CSV form fields and renders HTML tables. |
| `inputs.py` | Row/column validation and type conversion helpers (`parse`, `whole`, `yesno`). |
| `product.py` | Defines starter form defaults (`FIELDS`) and `evaluate(datasets)` which calls `workflows.py` and formats the three output tables. |
| `workflows.py` | Core business logic functions: `quote`, `late`, and `reliability`. |
| `demo.py` & `data.jsonl` | Offline runner reading 6,000 synthetic JSONL records (`2,000` per operation) and invoking `workflows.<operation>(*inputs)`. |
| `test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py` | Supplied 300-test verification suite (kept intact). |
| `test_regressions.py` | Added regression and boundary test suite (16 tests covering all three workflows and `product.evaluate`). |

## Data flow explanation

### 1. Browser request -> Python calculation -> Rendered HTML (`app.py` flow)

1. **Initial page load (`GET /`):** `Handler.do_GET()` in `app.py` calls `render({})`, which uses default `FIELDS` from `product.py` (`quotes`, `orders`, `history`) to populate `<textarea>` inputs inside `index.html`.
2. **Form submission (`POST /`):** When the buyer edits rows and clicks **Run example**, the browser posts URL-encoded form data to `/`. `Handler.do_POST()` enforces a `64000`-byte body limit and parses form parameters using `urllib.parse.parse_qs(..., keep_blank_values=True)`.
3. **CSV row validation (`app.py`):** `render()` reads each field (`quotes`, `orders`, `history`) via `csv.reader(StringIO(...), strict=True)` and validates 1 to 200 complete rows with no blank cells.
4. **Schema parsing (`inputs.py` -> `product.py`):** `product.evaluate(datasets)` calls `inputs.parse()` to enforce column counts and convert values:
   - `quotes`: `[str, whole, whole, whole]` -> `(supplier, qty, unit_price, delivery)`
   - `orders`: `[str, whole, whole, whole, yesno]` -> `(order_id, today, due, remaining, active)`
   - `history`: `[str, whole, whole, whole]` -> `(supplier, on_time, completed, pending)` (also rejects `on_time > completed` with `ValueError`)
5. **Workflow execution (`workflows.py`):**
   - `quote(qty, price, delivery)` computes delivered cost; `product.evaluate()` sorts quotes ascending by delivered total (e.g., `B` at `1100` before `A` at `1200`).
   - `late(today, due, left, active)` returns `True`/`False`, mapped to `'Yes'`/`'No'` per order (e.g., `PO-17` on due day `12 == 12` -> `'No'`; `PO-18` past due `12 > 11` with `4` left and `active=True` -> `'Yes'`).
   - `reliability(on_time, completed, pending)` computes the percentage rounded to 1 decimal or `None`, formatted as `'No completed orders'` when `None` or `f'{rate:.1f}%'` otherwise (e.g., `A: (3, 4, 2)` -> `'75.0%'`; `B: (0, 0, 3)` -> `'No completed orders'`).
6. **HTML response (`app.py`):** `render()` escapes all table headers and cell values with `html.escape()` and injects the three `<section>` tables into `index.html`.

### 2. Offline batch & test flow (`demo.py` / `unittest`)

- `demo.py` streams `data.jsonl` line-by-line, parses each JSON object (`{"operation": ..., "inputs": [...]}`), invokes `getattr(workflows, row["operation"])(*row["inputs"])`, prints the first two records per operation, and reports `Processed: {'quote': 2000, 'late': 2000, 'reliability': 2000}`.
- `test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py`, and `test_regressions.py` invoke `workflows.quote`, `workflows.late`, `workflows.reliability`, and `product.evaluate` directly.

## Plan

1. Clone the fork `https://github.com/payal4288/procuredesk.git` and create branch `evaluation/payal4288`.
2. Capture the baseline using `py -3 demo.py` and `py -3 -m unittest discover` (`62` passing / `238` failing out of `300`).
3. Fix each function in `workflows.py` against its issue contract while preserving all supplied test files and `data.jsonl`.
4. Add `test_regressions.py` with fresh boundary cases and `product.evaluate()` integration tests.
5. Re-run `unittest` and `demo.py`, then document the work in the four root Markdown files.

## Implementation summary

- **`workflows.py`:**
  - `quote(units, price, freight)`: updated to `return units * price + freight`.
  - `late(today, due, remaining, active)`: updated to `return today > due and remaining > 0 and active`.
  - `reliability(on_time, completed, pending)`: returns `None` when `completed == 0`, otherwise `round(100 * on_time / completed, 1)`.
  - Standardized 4-space indentation and added concise docstrings.
- **`test_regressions.py`:** Added `16` regression tests across `QuoteRegressionTests`, `LateRegressionTests`, `ReliabilityRegressionTests`, and `ProductEvaluationRegressionTests`.

## Verification

- **Baseline before fixes:**
  - `py -3 -m unittest discover` -> `Ran 300 tests in 0.112s` -> `FAILED (failures=238)` (`62` passing).
  - `py -3 demo.py` -> `quote(2, 251, 99) => 502`, `late(10, 9, 0, False) => True`, `reliability(0, 0, 0) => 0.0`.
- **After fixes and new regression tests:**
  - `py -3 -m unittest -v test_regressions` -> `Ran 16 tests in 0.002s` -> `OK`.
  - `py -3 -m unittest discover` -> `Ran 316 tests in 0.005s` -> `OK` (`300` supplied + `16` new regression tests passing).
  - `py -3 demo.py` -> `quote(2, 251, 99) => 601`, `late(10, 9, 0, False) => False`, `late(11, 11, 1, True) => False`, `reliability(0, 0, 0) => None`, `reliability(1, 2, 1) => 50.0`, `Processed: {'quote': 2000, 'late': 2000, 'reliability': 2000}`.
  - `product.evaluate()` on starter `FIELDS` -> Quote ranking `[('B', 10, 110, 0, 1100), ('A', 10, 100, 200, 1200)]`, Order follow-up `[('PO-17', 'No'), ('PO-18', 'Yes')]`, Supplier reliability `[('A', '75.0%'), ('B', 'No completed orders')]`.
