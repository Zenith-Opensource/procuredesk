# Challenges

## Challenge 1: Finding the correct repository folder
- **What happened?** The tests and demo did not run properly at first because
  my terminal was in the outer folder, not the folder containing `app.py`,
  `workflows.py` and the test files.
- **What did I try first, and what did I observe?** I ran the commands from
  the folder I had opened. The files were not found there, so discovery did
  not behave as expected.
- **How did I find the cause?** I checked the current folder against the
  repository structure and saw there was a nested `procuredesk` folder.
- **What change resolved it?** I moved into the nested `procuredesk` folder
  and ran the commands from there.
- **What would I do differently?** Check my location before running
  anything, and confirm the folder contains `workflows.py` beside the tests.

## Challenge 2: Understanding the test failures
- **What happened?** The starter showed 238 failing tests, which was too many
  to read one by one.
- **What did I try first, and what did I observe?** I read the assertion
  messages and saw the workflow functions were returning values that did not
  match the expected ones (for example `quote(2, 251, 99)` gave 502 and the
  test expected 601).
- **How did I find the cause?** I used the failing cases to work out the rule
  each function was supposed to follow, including the boundary cases.
- **What change resolved it?** I corrected each function against its contract
  instead of patching individual test cases.
- **What would I do differently?** Group the failures by workflow (quote,
  late, reliability) at the start, since the 238 failures come from three
  bugs.

## Challenge 3: Delivered cost ignored freight
- **What happened?** The quote total was too low because freight was not
  added.
- **What did I try first, and what did I observe?** I ran `quote(2, 251, 99)`
  and got 502, not 601. The difference was exactly the freight of 99 paise.
- **How did I find the cause?** I traced the arguments and return value in
  `quote()` in `workflows.py`.
- **What change resolved it?** The total is now units x unit price + freight,
  added once per order.
- **What would I do differently?** Test a zero-freight quote too, such as
  `quote(3, 425, 0)` returning 1275, to make sure a valid zero is not
  rejected.

## Challenge 4: Overdue logic only checked the date
- **What happened?** Orders were flagged for follow-up when they should not
  have been.
- **What did I try first, and what did I observe?** I tested boundary cases
  and saw an order due today was flagged, and complete or inactive orders
  could be flagged too.
- **How did I find the cause?** The function compared only the dates. It did
  not check whether units remained or whether the order was active.
- **What change resolved it?** An order is now overdue only when today is
  strictly after the due day, the order is active, and a positive quantity
  remains.
- **What would I do differently?** Write the control cases (completed and
  inactive orders after the due day) before changing the code, because a date
  check alone can pass a naive test.

## Challenge 5: Reliability counted pending orders
- **What happened?** Reliability percentages were too low.
- **What did I try first, and what did I observe?** I compared results
  against the rule: three of four completed orders on time should give 75.0%
  even if other orders are still pending.
- **How did I find the cause?** Pending orders were being included in the
  denominator.
- **What change resolved it?** The rate uses completed orders only, is
  rounded to one decimal, and returns `None` when no orders are complete.
- **What would I do differently?** Test the all-pending case first, because
  returning `None` there is the easiest rule to forget.

## Challenge 6: Showing the trade-off when a supplier has no history
- **What happened?** The comparison needs an on-time rate for each supplier,
  but a supplier with only pending orders has none, and the default data
  has exactly that case (B: `0,0,3`).
- **What did I try first, and what did I observe?** Treating a missing rate as
  0% would make B look unreliable when we simply do not know.
- **How did I find the cause?** I checked what `reliability()` returns for
  that input: `None`, not 0.
- **What change resolved it?** `None` now means "no history". It is never
  chosen as most reliable, and the message says there is no history to
  compare instead of reporting a gap.
- **What would I do differently?** Decide how to handle missing data before
  writing the comparison, and write that test first.

## Resolution
All three workflow functions were corrected and the trade-off feature was
added and connected to the browser page. `py -3 -m unittest discover -v` gives
`Ran 313 tests in 0.321s`, `OK`, and `py demo.py` prints the expected example
outputs.