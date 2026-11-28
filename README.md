# ProcureDesk

A buyer has five quotations for one item and several partially delivered orders. Help the buyer compare delivered costs, see what is overdue and judge supplier reliability.

## Start the browser app

Run `python3 app.py` from the repository root using Python 3.9 or newer (Windows: `py -3 app.py`). Open http://127.0.0.1:8765. See [STUDENT-START.md](STUDENT-START.md) for the full setup.

## Issue 1 · Compare delivered costs

For a single order in paise, return units times unit price plus the once-per-order delivery charge.
In the browser app, choose the quote-ranking field and sort direction. By default, quotes are ordered by lowest delivered total first.

## Issue 2 · Identify overdue orders

Day numbers use the same calendar. An order is overdue strictly after its due day when units remain outstanding and the order is active.

## Issue 3 · Explain supplier reliability

Return the percentage of completed orders delivered on time, rounded to one decimal. Return None when no orders are complete. Pending orders are excluded.

## Your contribution

Fix the three workflows and build one original feature using HTML/CSS and Python. Keep the supplied tests intact and add regression tests. Follow [CONTRIBUTING.md](CONTRIBUTING.md) and the [issue briefs](ISSUES.md).
