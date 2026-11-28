# Challenges

## Challenge 1: Reliability denominator
- **What happened:** The starter reliability function divided on-time orders by completed plus pending orders.
- **What I tried:** I checked supplied contract expectations and the data flow in `product.py`.
- **Root cause:** The denominator included pending orders, and `max(1, ...)` masked zero-completed behavior.
- **Solution:** The function now validates counts, returns `None` for zero completed orders, and divides only by completed orders.

## Challenge 2: Overdue boundaries
- **What happened:** The overdue function used `today >= due`, causing due-today and other boundary cases to be incorrect.
- **What I tried:** I compared the supplied late cases and the issue wording.
- **Root cause:** The function ignored outstanding quantity and active status and used non-strict comparison.
- **Solution:** It now uses `active and today > due and remaining > 0`.

## Challenge 3: Delivered quote cost
- **What happened:** The quote function omitted delivery charges, and the ranking could not explain the selected cost.
- **What I tried:** I traced the direct quote tests into `product.py`.
- **Root cause:** `workflows.quote` returned only `units * price`.
- **Solution:** The function now adds freight once, and the dashboard displays each formula.

## Challenge 4: Original feature integration
- **What happened:** The original app had no persisted decision workflow.
- **What I tried:** I kept the existing CSV architecture and added a separate decision form and JSON-backed module instead of replacing the app.
- **Root cause:** Decision state had no existing storage or route.
- **Solution:** `decisions.py` validates and stores decisions; `app.py` renders and reviews them.

No other significant implementation blockers remained.
