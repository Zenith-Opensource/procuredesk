# ProcureDesk: correct delivery workflows and add reliable supplier selection

## Source and target

- Fork: https://github.com/SrinjoyNaskar/procuredesk
- Source branch: `evaluation/srinjoynaskar`
- Target: `Zenith-Opensource/procuredesk:main`

## Summary

- Correct delivered quote totals, overdue-order boundaries, and supplier reliability calculations.
- Show the lowest delivered-cost supplier and prioritize overdue orders by days late, then units still due.
- Add a configurable minimum on-time percentage and recommend the least expensive supplier meeting it.
- Add a light/dark theme toggle that follows the system preference by default and remembers the user's choice.
- Add 10 regression cases for workflow boundaries and supplier-selection behavior.

## Workflow fixes and edge cases

- **Delivered cost:** total is `units * unit price + delivery`; delivery is charged once per order. Zero delivery is valid. In the default example, A costs `10 * 100 + 200 = 1200` paise and B costs `10 * 110 + 0 = 1100` paise.
- **Overdue status:** an order is late only if `today > due`, units remain, and it is active. Due today, zero units outstanding, and inactive orders are not overdue.
- **Reliability:** on-time completed orders divided by completed orders, rounded to one decimal; pending orders are excluded. Zero completed orders returns no rate, and an on-time count greater than completed is rejected.

The original feature recommends the lowest delivered-cost supplier whose on-time rate is at least the entered minimum. Suppliers with no completed deliveries are excluded; equality qualifies. If no supplier qualifies, the results state that none meets the minimum.

## Test results

- **Before:** 62 passed, 238 failed (300 supplied tests; baseline recorded in `STUDENT-START.md`).
- **After:** 310 passed.
- Run from the project root: `python3 -m unittest discover -v`

## Local setup and run

Use Python 3.9 or newer. From the `procuredesk/` project root:

```sh
python3 app.py
```

Open http://127.0.0.1:8765. On Windows, run `py -3 app.py`. Run tests from the project root with `python3 -m unittest discover -v`.

## Browser demo

| Case | Steps | Expected | Observed |
|---|---|---|---|
| Normal | Start the app and submit the defaults. | B ranks first at 1100 paise; PO-18 is one day late and first in priority; A's 75.0% rate meets the 70% minimum. | B ranked at 1100, PO-18 appeared first with one day late, and A was selected at 75.0%. |
| Boundary | Set Purchase orders to `PO-TODAY,12,12,4,yes`, set Minimum on-time percentage to `75`, and click **Run example**. | Due-today order is not overdue; the priority list is empty; A qualifies exactly at 75%. | PO-TODAY showed `No`, priority was empty, and A was selected at 75.0% for 1200 paise. |

The theme toggle was also checked in both modes. It followed the system preference initially, switched on click, and preserved the selected theme after submitting the form.

![Normal browser demo](./normal-demo.png)

![Boundary browser demo: due today and exactly 75% reliability](./boundary-demo.png)

The minimum is inclusive (`rate >= minimum`), so the exact-threshold supplier is eligible. Suppliers without completed deliveries cannot qualify.
