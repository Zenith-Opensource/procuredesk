# ProcureDesk

A buyer has supplier quotations for an item, active and completed purchase orders, and delivery history records. ProcureDesk helps the buyer compare full delivered costs, spot overdue active orders that need follow-up, measure on-time supplier reliability, and record supplier selection decisions.

## Setup and launch

Use Python 3.9 or newer (all dependencies come from the Python standard library; no `pip install` is required).

```bash
python3 app.py
```

On Windows, replace `python3` with `py -3`. Open **http://127.0.0.1:8765** in your browser. If port `8765` is busy, run:

```bash
python3 app.py --port 8766
```

## Run tests and offline demo

```bash
python3 -m unittest discover -v
python3 demo.py
```

- Starter baseline (before fixes): `62` passing and `238` intentional failures out of `300` supplied tests.
- Current state: `312` passing tests (`300` supplied contract tests + `12` regression and HTTP integration tests in `test_regressions.py`).

## Workflows implemented

1. **Compare delivered costs (`workflows.quote`)**: Calculates `units * unit_price + freight` (charging delivery once per order), ranks suppliers from lowest to highest total, shows the arithmetic (`10 × 110 + 0 = 1,100`), and highlights the preferred supplier.
2. **Identify overdue orders (`workflows.late`)**: Marks an order overdue only when `active` is `True`, `today > due`, and `remaining > 0`. Orders due today (`PO-17`), closed/inactive orders, and orders with `0` units remaining are not overdue.
3. **Explain supplier reliability (`workflows.reliability`)**: Computes `round(100 * on_time / completed, 1)` from completed orders only (excluding pending orders), returning `None` (rendered as `No completed orders`) when `completed == 0`.
4. **Supplier Decision Journal (`journal.py`)**: Lets the buyer record why a supplier was chosen—especially when paying slightly more for higher proven reliability—with input validation, one-click quote prefill, persistent storage in `decision_journal.jsonl`, and entry deletion.

## Documentation

- Contribution & evaluation docs: [approach.md](approach.md), [challenges.md](challenges.md), [optimizations.md](optimizations.md), [ai-usage.md](ai-usage.md)
- Viva & mentor guides: [VIVA_PREPARATION.md](VIVA_PREPARATION.md), [MENTOR_PRESENTATION.md](MENTOR_PRESENTATION.md), [PRESENTATION_SCRIPT.md](PRESENTATION_SCRIPT.md), [DEMO_SCRIPT.md](DEMO_SCRIPT.md), [CODEBASE_WALKTHROUGH.md](CODEBASE_WALKTHROUGH.md), [MENTOR_QA.md](MENTOR_QA.md)
