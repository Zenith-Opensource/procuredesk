# Challenges

## Challenge 1: Understanding the initial test failures

When I first ran the test suite, 238 out of 300 tests failed.
Initially, I was unsure whether there was a problem with my
setup.

After reading the student guide and ISSUES.md, I understood
that these failures were intentional and were caused by three
incorrect functions in workflows.py.

I fixed each function separately and ran the tests after
every change. This helped me identify which failures were
resolved.

Next time, I would read the issue descriptions and expected
test results before starting development.

## Challenge 2: Understanding overdue order conditions

I was initially confused about why the overdue condition
required > instead of >=.

After checking an example where today and the due date were
both 15, I understood that the supplier still had time to
deliver on that day.

I also understood that completed and inactive orders should
not be considered overdue.

Testing different combinations helped me understand why
all three conditions were necessary.

## Challenge 3: Regression test indentation

After adding four regression tests for overdue orders,
only one test was being executed.

I found that the new test functions were outside the
RegressionTests class because of incorrect indentation.

After correcting the indentation, all five regression
tests were discovered and executed successfully.

Next time, I would check the number of discovered tests
after adding new test cases.

## Challenge 4: Handling recommendation edge cases

While testing different purchasing strategies, I encountered
an ERR_EMPTY_RESPONSE error in the browser.

While reviewing the recommendation code, I found that the
balanced score was being displayed outside its intended
conditional block.

I corrected the indentation so that the balanced score
was only calculated and displayed for the balanced strategy.

I also handled suppliers with no completed orders by
returning an unavailable recommendation when necessary.

This taught me the importance of testing edge cases and
checking variable scope.

## Challenge 5: Incorrect table rendering

While adding color-coded status badges, the dashboard
stopped displaying most of the table values.

The issue was caused by incorrect indentation in the
nested loops responsible for generating HTML table cells.

After moving the cell generation statement inside the
inner loop, all columns were displayed correctly.

Next time, I would verify the rendered output immediately
after modifying the HTML generation logic.

## Challenge 6: Improving input forms

The original interface required users to manually enter
comma-separated values, which was inconvenient.

I introduced structured input fields using JavaScript
while keeping the existing CSV format internally.

This allowed me to improve the user experience without
rewriting the existing Python backend.

I tested the interface and checked that the existing
calculations continued to work.

## Challenge 7: Finding the optimal supplier allocation

Selecting suppliers based only on their unit prices
was not sufficient because stock limitations and delivery
charges also affect the total cost.

I used dynamic programming to compare different quantity
allocations and store the cheapest possible combinations.

This helped me understand how a larger problem can be
divided into smaller subproblems.

I verified the algorithm using different supplier prices,
stock quantities and delivery charges.

## Challenge 8: Importing the optimizer function

While testing the optimizer, I encountered an ImportError
when importing the newly added plan_purchase function.

The Python interactive shell was already running with
the previously imported version of the module.

Restarting the Python shell resolved the issue.

Next time, I would restart the shell after modifying
an imported module.

## Challenge 9: Optimizer table rendering

While styling the new optimizer panels, the recommendation
results appeared as unformatted text.

The HTML table generation statement was incorrectly placed
inside the else block.

I corrected the indentation so that every result table
received its HTML structure regardless of its CSS class.

After restarting the server, both the recommendation and
optimizer panels were displayed correctly.