# Challenges

This file is compulsory. Write a truthful account of the work, including places where you got stuck. A challenge can be a confusing data shape, a bug that was hard to reproduce, an unfamiliar library, or an approach that did not work.

## Challenge 1
- What happened?
-- I needed to understand how to determine whether a purchase order was overdue.
- What did you try first, and what did you observe?
-- I checked the conditions in the late() function and saw that an order must be past its due date, have units remaining, and be active.
- How did you find the cause?
-- I examined each condition in the function and tested them against the purchase orders in the example.
- What change resolved it?
-- I used all three conditions together to determine whether an order needed follow-up.
- What would you do differently next time?
-- I would test different combinations of due dates, remaining units, and active status earlier.

## Other challenges
Add a section for each significant obstacle. If you had no major blockers, explain what you checked to confirm the work was straightforward.

Challenge 2: Calculating supplier totals
-- I checked how unit price, units requested, and delivery charges affect the total cost.
-- I verified the calculation using both suppliers and compared their delivered totals.
-- This helped me understand why the supplier with the lowest unit price is not always the cheapest overall.

Challenge 3: Handling reliability when there are no completed orders
-- I checked what happens when the number of completed deliveries is zero.
-- I observed that calculating a percentage in this case would cause a division-by-zero problem.
-- The function handles this by returning None when there are no completed orders.
-- I would test edge cases like this earlier in future projects.