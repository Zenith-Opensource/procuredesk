# Approach

## Problem understood
ProcureDesk helps a buyer compare supplier quotations, identify overdue purchase orders, and evaluate supplier on-time delivery reliability. Three core workflow functions in `workflows.py` had intentional defects:
1. **Delivered cost (`quote`)**: Multiplied `units * price` in paise but omitted the once-per-order `freight` charge.
2. **Overdue check (`late`)**: Used `today >= due`, which incorrectly flagged orders on the due day itself and ignored whether the order was still `active` or had `remaining > 0` units due.
3. **Supplier reliability (`reliability`)**: Included `pending` orders in the denominator (`completed + pending`) and used `max(1, ...)` so suppliers with `0` completed orders received `0.0` instead of `None`.

## Codebase map
- `workflows.py`: Core pure functions (`quote`, `late`, `reliability`) implementing the three business calculations.
- `inputs.py`: CSV row parsing and validation helpers (`parse`, `whole`, `yesno`).
- `product.py`: Defines `TITLE`, `PROMPT`, `FIELDS`, and `evaluate(datasets)`, which parses user inputs, invokes `workflows.py`, ranks quotes by delivered total, formats overdue flags (`Yes`/`No`), and formats reliability percentages (`No completed orders` when `None`).
- `app.py`: Local HTTP server (`HTTPServer` on `127.0.0.1:8765`) rendering `index.html` and `style.css`, validating `1` to `200` CSV rows per textarea, and passing parsed datasets to `product.evaluate`.
- `demo.py`: Offline script streaming 6,000 rows (`2,000` per operation) from `data.jsonl` through `workflows.py` and printing the first two results per operation.
- `test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py`: Supplied 300-test `unittest` contract suite (kept unmodified).
- `test_regressions.py`: Added regression test suite covering normal and boundary cases for `workflows.py` and `product.evaluate`.

## Plan
1. Read `ISSUES.md` and `workflows.py` to confirm exact function signatures and contracts.
2. Run the baseline test suite (`py -3 -m unittest discover -v`) inside `procuredesk/` to reproduce the starter failures without altering supplied tests or `data.jsonl`.
3. Update `quote`, `late`, and `reliability` in `workflows.py` with minimal, readable expressions that satisfy every boundary condition.
4. Add `test_regressions.py` with unit tests for each fixed workflow and integration tests for `product.evaluate`.
5. Re-run the full test suite and `demo.py`, then document the work in the root markdown files.

## Implementation summary
- **`workflows.py`** (also committed in `5c4b6ed`):
  - `quote(units, price, freight)`: Changed `return units * price` to `return units * price + freight`.
  - `late(today, due, remaining, active)`: Changed `return today >= due` to `return bool(active) and remaining > 0 and today > due`.
  - `reliability(on_time, completed, pending)`: Added an early `if completed <= 0: return None` guard and changed the calculation to `return round(100 * on_time / completed, 1)`.
- **`test_regressions.py`**:
  - Added `WorkflowRegressionTests` (6 tests covering normal and boundary inputs for `quote`, `late`, and `reliability`).
  - Added `ProductEvaluationRegressionTests` (2 tests covering `product.evaluate` quote ranking, overdue formatting, `No completed orders` handling, and invalid `on_time > completed` rejection).

## Verification
- **Baseline suite** (`py -3 -m unittest discover -v` before editing `workflows.py`):
  - `Ran 300 tests in 0.058s` — **62 passed, 238 failed**.
- **After fixing `workflows.py`**:
  - `py -3 -m unittest discover -v`: `Ran 300 tests in 0.004s` — **OK** (300 passed, 0 failed).
- **Offline demo** (`py -3 demo.py`):
  - `{'operation': 'quote', 'inputs': [1, 250, 0]} => 250`
  - `{'operation': 'quote', 'inputs': [2, 251, 99]} => 601`
  - `{'operation': 'late', 'inputs': [10, 9, 0, False]} => False`
  - `{'operation': 'late', 'inputs': [11, 11, 1, True]} => False`
  - `{'operation': 'reliability', 'inputs': [0, 0, 0]} => None`
  - `{'operation': 'reliability', 'inputs': [1, 2, 1]} => 50.0`
  - `Processed: {'quote': 2000, 'late': 2000, 'reliability': 2000}`
- **After adding `test_regressions.py`**:
  - `py -3 -m unittest discover -v`: `Ran 308 tests in 0.005s` — **OK** (308 passed, 0 failed).
