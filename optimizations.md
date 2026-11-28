# Optimizations

## Implemented

### 1. Single-pass dashboard evaluation (`product.evaluate_dashboard`)
- **Before**: `product.evaluate` returned minimal 2-column or 5-column tables without calculation arithmetic, rank labels, tie handling, order due-today context, or summary metrics. The buyer had to mentally check `10 × 100 + 200` and scan row-by-row to distinguish an order due today (`PO-17`) from an overdue order (`PO-18`).
- **After**: `product.evaluate_dashboard` computes ranked quotes with explicit arithmetic (`10 × 110 + 0 = 1,100`), marks `#1 (Preferred)` vs. `#1 (Tied lowest)` and `(+100 paise)` differences, classifies each purchase order (`OVERDUE — follow up`, `Due today — still on time`, `On track`, `Delivered (complete)`, `Closed / inactive`), and surfaces 4 KPI summary cards at the top of the page.
- **Trade-off**: Slightly larger HTML payload and richer `product.py` return structure (`evaluate_dashboard`), while preserving `product.evaluate(data)` for backwards compatibility with any caller expecting `(title, headers, rows)` tuples.

### 2. Progressive one-click journal prefill (`index.html` + `app.py`)
- **Before**: No mechanism existed to log why a buyer selected a supplier.
- **After**: Each row in the Quote Ranking table includes a **Log decision** button that populates `Selected supplier`, `Quoted delivered cost`, `Supplier reliability`, and `Compared against` into the Decision Journal form and scrolls to the `Decision reason` field. The underlying HTML `<form>` remains 100% functional without JavaScript.
- **Trade-off**: Adds ~25 lines of vanilla JS in `index.html` in exchange for faster buyer entry and fewer copy-paste mistakes during demos.

### 3. Deterministic test verification
- No synthetic micro-benchmarks were invented. Measured full-suite runtime via `python3 -m unittest discover -v`:
  - Baseline (`300` starter tests): `0.017s` (`62` passing, `238` failing).
  - Final (`312` tests including live localhost `HTTPServer` integration tests): `3.828s` (`312` passing, `0` failing).

## Considered but not implemented
- **In-memory caching of `data.jsonl` or `decision_journal.jsonl`**: Skipped because `demo.py` streams `data.jsonl` line-by-line in under a fraction of a second (`6,000` rows) and the local buyer journal contains small single-user logs where direct file reads avoid stale-cache bugs.
- **Client-side sorting/filtering framework**: Skipped to keep the app dependency-free (Python standard library + plain HTML/CSS) and easily inspectable.

## Future improvements
- Add an **Export decisions to CSV** endpoint (`GET /journal.csv`) so buyers can attach procurement justifications to purchase approvals.
- Support editing existing journal entries in place and filtering saved entries by supplier name.
- Add SQLite storage if multi-user concurrent writes or thousands of historical procurement records are needed.
