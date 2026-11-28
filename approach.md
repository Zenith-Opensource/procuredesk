# Approach

## Problem understood
In your own words, describe the user problem and the behavior that needs to change.
-- ProcureDesk helps the campus shop choose the best supplier, identify overdue purchase orders, and evaluate supplier reliability.

The program needs three functions:
- quote() – calculates the total purchase cost, including delivery charges.
- late() – checks whether a purchase order is overdue, has units remaining, and is still active.
- reliability() – calculates the percentage of on-time deliveries.

## Codebase map
List the files or modules you inspected and explain how data moves through the application.
-- The provided code contains three functions:
- quote(units, price, freight) – multiplies units by unit price and adds delivery cost.
- late(today, due, remaining, active) – checks the conditions for an overdue order.
- reliability(on_time, completed, pending) – calculates on-time delivery percentage, returning None if there are no completed orders.

## Plan
Describe the implementation steps and why you chose them. Include important alternatives you considered.
-- Calculate the total cost for every supplier.
-- Sort suppliers by the lowest delivered total.
-- Check each purchase order for overdue status.
-- Calculate supplier reliability using completed and on-time deliveries.
-- Handle the case where a supplier has no completed orders.

## Implementation summary
Link each change to its GitHub issue, commit, or PR file. Explain how the pieces fit together.
- Quote Calculation: quote() calculates (units × price) + freight.
- Order follow-up: late() checks whether today is past the due date, units remain, and the order is active.
- Reliability: reliability() calculates 100 × on_time / completed, rounded to one decimal place. If completed is zero, it returns None.

## Verification
List commands run, tests added or changed, and observed results. Include screenshots or sample output where useful.
Inputs
Supplier quotes
Supplier, units requested, price per unit (paise), delivery per order (paise)
A,10,100,200
B,10,110,0
Purchase orders
Order, today (day number), due day, units still due, active (yes/no)
PO-17,12,12,4,yes
PO-18,12,11,4,yes
Delivery history
Supplier, on-time deliveries, completed deliveries, pending orders
A,3,4,2
B,0,0,3
Run example
Quote ranking (lowest total first)
Supplier	Units	Unit price (paise)	Delivery (paise)	Delivered total (paise)
B	10	110	0	1100
A	10	100	200	1200
Order follow-up
Order	Overdue?
PO-17	No
PO-18	Yes
Supplier reliability
Supplier	On-time share
A	75.0%
B	No completed orders