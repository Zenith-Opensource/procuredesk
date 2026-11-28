# Approach

## Problem understood

ProcureDesk is a procurement management application that helps
buyers compare supplier prices, identify overdue orders and
check supplier reliability.

The project had three intentional bugs in `workflows.py`.
My approach was to fix these bugs first, test them individually
and then add a new feature and improve the user interface.

## Codebase map

- `workflows.py` - Contains the three main calculation functions.
- `demo.py` - Runs the functions using the provided dataset.
- `data.jsonl` - Contains sample data.
- `inputs.py` - Parses and validates user inputs.
- `product.py` - Processes inputs and prepares the results.
- `app.py` - Runs the Python server and renders the webpage.
- `index.html` - Contains the webpage structure.
- `style.css` - Handles the styling.
- `script.js` - Handles interactive input fields.
- `recommendation.py` - Contains the supplier recommendation logic.
- `test_regression.py` - Tests the three bug fixes.
- `test_recommendation.py` - Tests the new feature.
- `optimizer.py` - Finds the minimum-cost purchase allocation
  across multiple suppliers using dynamic programming.
- `test_optimizer.py` - Contains tests for the purchase optimizer.

The user enters data through the frontend. `app.py` receives
the input and passes it to `product.py`, which calls the
required functions and returns the results to the browser.

## Plan

1. Fork and clone the repository.
2. Run the existing tests and understand the failures.
3. Fix the three bugs one by one.
4. Add regression tests for each bug.
5. Verify the results in the browser.
6. Implement and test the supplier recommendation feature.
7. Improve the UI to make the application easier to use.
8. Commit and push each major change separately.

I kept the existing Python backend instead of introducing
another framework because it was sufficient for the project.

## Implementation summary

### Bug 1: Delivered cost

The original function did not include delivery charges.

I changed the calculation to:

    units * price + freight

For example, `quote(2, 251, 99)` previously returned 502
but now returns 601.

Commit: `965e750`

### Bug 2: Overdue orders

The original function considered an order overdue even on
its due date. It also ignored the remaining quantity and
whether the order was active.

I corrected the condition to:

    today > due and remaining > 0 and active

All three conditions must be true for an order to be overdue.

Commit: `4b91a30`

### Bug 3: Supplier reliability

The original calculation included pending orders, which
resulted in an incorrect reliability percentage.

I excluded pending orders and used:

    round(100 * on_time / completed, 1)

If there are no completed orders, the function returns
`None` to avoid division by zero and represent unknown
reliability.

Commit: `56f7f59`

### Browser improvements

I added delivered-cost calculations, preferred supplier
identification and outstanding quantities to the results.

Commit: `3c9d29d`

### Original feature 1: Smart Supplier Recommendation

I added a recommendation system because the cheapest
supplier may not always be the most reliable.

The buyer can choose between three strategies:

- Cost-first: selects the cheapest supplier.
- Reliability-first: selects the most reliable supplier.
- Balanced: gives equal importance to cost and reliability.

For the balanced strategy, I used:

    Cost score = (lowest cost / supplier cost) * 100

    Balanced score = 0.5 * cost score + 0.5 * reliability

Suppliers with no known reliability are excluded from
reliability-first and balanced recommendations.

The application also displays the reason behind each
recommendation.

Commits: `1bf02fa`, `9141eb6`

### Original Feature 2: Multi-Supplier Split Order Optimizer

A single supplier may not always have enough stock to fulfil
the entire order.

To solve this problem, I implemented a purchase optimizer
using dynamic programming.

The optimizer considers:

- Required quantity.
- Available stock of each supplier.
- Unit price and delivery charges.
- Maximum budget.
- Minimum supplier reliability.

The algorithm stores the minimum cost of purchasing different
quantities and updates the result whenever a cheaper
combination is found.

For example, buying 100 units from Supplier B costs Rs. 110.
By purchasing 60 units from A and 40 units from B, the
optimizer reduces the total cost to Rs. 106, saving Rs. 4.

It also handles insufficient stock, budget limitations and
suppliers with unknown reliability.

The feature was integrated into the existing dashboard
using structured stock inputs and optimization settings.

Files: optimizer.py, test_optimizer.py, product.py,
app.py, index.html, script.js and style.css.

### UI improvements

I improved the interface by adding:

- Structured input fields with add and remove buttons.
- Color-coded status badges.
- Supplier reliability progress bars.
- Dashboard summary cards.
- Collapsible input sections.
- A highlighted recommendation panel.

I used HTML, CSS and vanilla JavaScript while keeping
the existing Python backend.

Commits: `9d45229`, `985cdfb`, `834cdc2`, `2685331`



## Verification

Commands used:

```bash
python3 -m unittest discover -v
python3 -m unittest -v test_regression
python3 -m unittest -v test_recommendation
python3 app.py
```

### Test results

| Stage | Passed | Failed |
|---|---:|---:|
| Initial tests | 62 | 238 |
| After Bug 1 | 144 | 156 |
| After Bug 2 | 218 | 83 |
| After all bug fixes and regression tests | 309 | 0 |
| After recommendation feature tests | 318 | 0 |
| After purchase optimizer tests | 332 | 0 |

I added 9 regression tests for the original bugs,
9 tests for the recommendation engine and 14 tests
for the purchase optimizer.

The final test suite contains 332 tests, including
32 newly added tests.

I also manually verified the browser results and tested
different purchasing strategies and input values.

All changes were committed and pushed to the branch
`evaluation/notdoneyet-wq`.