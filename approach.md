# Approach

## Problem understood
ProcureDesk helps buyers compare supplier prices, spot late orders, and check how reliable suppliers are. I fixed the quote total so delivery is charged once per order. An order is late only if it is active, still has items to deliver, and its due date has passed. Supplier reliability is based only on completed orders, not pending ones.

I also added a field where buyers can explain why they chose a supplier. They can see this reason with the results.

## Codebase map
* workflows.py contains the quote, late-order, and supplier reliability calculations.
* inputs.py parses and checks the submitted data.
* product.py defines the input fields and creates result tables by calling the workflow functions.
* app.py builds the form from the fields in product.py, sends submitted values to evaluate(), and displays the result tables.
* index.html is the page template used by the app.
* test_regressions.py contains additional tests for the corrected rules and the buyer decision reason.

The browser form is created from the fields in product.py. When the buyer submits it, app.py passes the data to product.evaluate(). That function calls the workflows and returns tables for the browser to show.

## Plan
I read the assignment rules and checked how the existing tests call the workflow functions. I corrected the calculations in workflows.py and added tests in a separate file, keeping the supplied tests unchanged. For my additional feature, I added a buyer decision reason field in product.py and included the entered reason in the results.

## Implementation summary
* In workflows.py, quote totals include the full item cost plus one delivery charge.
* In workflows.py, an order is late only if it is active, has units remaining, and today is after the due day.
* In workflows.py, supplier reliability uses completed orders only and returns None when there are no completed orders.
* In test_regressions.py, I added tests for an order due today, pending orders not affecting reliability, delivery being charged once, and the buyer’s reason appearing in the results.
* In product.py, I added a field for the buyer’s reason and a result table to display it. The reason is shown with the current result; it is not saved permanently.

## Verification
I ran the regression tests and the full test suite using py -3 -m unittest discover -v. The full suite ran 302 tests and completed successfully. I also checked that quote(10, 100, 200) returns 1200, and late(12, 12, 4, True) returns False. I ran the browser app and confirmed that the buyer’s reason appeared in the results.