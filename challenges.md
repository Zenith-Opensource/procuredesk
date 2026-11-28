# Challenges

This file is compulsory. Write a truthful account of the work, including places where you got stuck. A challenge can be a confusing data shape, a bug that was hard to reproduce, an unfamiliar library, or an approach that did not work.

## Challenge 1: Zero-Review & Missing `reviews.json` Edge Cases
- **What happened?**
  When loading supplier cards for vendors with no prior feedback—or when `reviews.json` was empty or missing—the rating calculation risked raising a `ZeroDivisionError` or displaying broken star and badge values on the dashboard.
- **What did you try first, and what did you observe?**
  I initially computed the average rating directly by dividing total star points by the list length of matching reviews and rendering the score badge unconditionally. On suppliers with `0` reviews, the division failed or produced empty/NaN display states instead of a clean fallback.
- **How did you find the cause?**
  I tested supplier cards with empty review lists and inspected how `app.py` read and grouped records from `reviews.json` when no entries existed for a supplier ID.
- **What change resolved it?**
  Added explicit guard clauses in `app.py` so that if `reviews.json` does not exist or a supplier has `0` reviews, the aggregation safely returns `0.0` average rating, `0` review count, and a neutral default badge state without dividing by zero.
- **What would you do differently next time?**
  Define the empty-state schema and write zero-item edge-case unit tests in `test_my_regression.py` before wiring up the frontend UI components.

## Other challenges

### Challenge 2: Left Sidebar Restructuring & Customer Review Popup Layering
- **What happened?**
  After restructuring the left sidebar and placing Supplier Ratings below Delivery History, opening the customer review popup modal caused layout alignment shifts and stacking conflicts with existing sidebar elements[cite: 7].
- **What did you try first, and what did you observe?**
  I added the modal HTML directly