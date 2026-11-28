# Approach

## Problem understood
The main problem was that the starter code had issues in three important areas. It did not calculate the total delivered cost correctly, it incorrectly identified late orders, and it calculated supplier reliability using the wrong formula.

I fixed these issues as follows:

1. Supplier cost: Added freight charges to the total cost calculation (units * price + freight) to identify the actual cheapest supplier.
2. Late orders: Updated the condition to flag only active orders with pending quantities that are past their due date.
3. Supplier reliability: Changed the calculation to consider only completed orders and return None when no orders have been completed.

## Codebase map
The application starts with app.py, where the user enters information through the browser. The data is passed to product.py, which processes it using inputs.py.

After processing the data, the application calls workflows.py to calculate supplier quotes, identify late orders and check supplier reliability.

The decisions.py module handles my additional feature, allowing users to save reasons for choosing a particular supplier. Finally, app.py displays all the results in the browser.

For example, when the input is A,10,100,200, the application reads it as supplier A, 10 units, a price of 100 per unit and 200 freight charges. The final cost is calculated as 10 × 100 + 200 = 1,200.

## Plan
I started by running the existing tests to find the problems. One test, test_quote_01, returned 502 instead of 601 because the freight charge was missing.

I fixed each function separately and reran the tests to check the changes.

I also improved the interface by adding a preferred supplier marker, showing late orders first, displaying days late and making supplier reliability easier to understand.

I created a separate module for my feature and added regression tests to check different inputs and edge cases.

For suppliers with the same total cost, I used the supplier name for sorting to keep the results consistent.

I chose JSON to store supplier decisions because it makes saving and retrieving records easier.

### My additional feature: Supplier Decision Notes
I added a feature that allows buyers to record why they selected a particular supplier.

Sometimes a buyer may choose a more expensive supplier because they are more reliable. This feature helps save the reason behind that decision.

It shows the extra cost compared to the cheapest supplier along with the on-time delivery percentage.

For example, if the buyer selects Supplier A and enters the reason as “More reliable”, the application shows that A costs 100 paise more than B and has a 75.0% on-time delivery rate.

I also handled cases such as selecting the cheapest supplier, entering an unknown supplier, missing or corrupted JSON files and reasons containing commas.

The decision history is saved in decisions.json only when the user clicks Run. Opening or refreshing the page does not create new records.

## Implementation summary
I made changes to the following files:

* workflows.py for fixing supplier costs, late orders and reliability calculations.
* decisions.py for adding the supplier decision notes feature.
* product.py and inputs.py for processing the data.
* app.py for displaying the updated results.
* .gitignore for managing files ignored by Git.
* test_regression.py, test_decisions.py and test_product.py for testing the changes.

I organised the work into three commits covering the main fixes, the new feature and the additional tests.

## Verification
Before making the changes, 238 out of 300 existing tests were failing.

After fixing the main issues, all 300 tests passed. I then added 32 more tests for the new feature and regression testing, bringing the total to 332 tests. All tests passed successfully.

Commands used:

* python3 -m unittest discover -v
* python3 app.py (then opened http://127.0.0.1:8765)

I also ran the application locally and checked the results.

The application correctly showed Supplier B as the cheapest at 1,100, identified PO-18 as one day late, displayed Supplier A’s reliability as 75.0% and showed that Supplier B had no completed orders.

When I changed Supplier A’s delivery charge to zero, the application updated the ranking and showed Supplier A as the cheapest at 1,000.
