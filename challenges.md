# Challenges

## Challenge 1 - A green test suite while the browser was still wrong

- What happened? After writing the feature I ran the full suite and got
  316 tests passing with zero failures. I opened the browser expecting four
  tables and saw only three. The feature was not on the page at all.

- What did you try first, and what did you observe? I assumed a stale
  server and restarted it. The page was unchanged. I then printed the table
  titles that evaluate() actually returns, with a one-line command that
  bypasses the server entirely. It returned three titles, not four.

- How did you find the cause? recommend.py and test_regression.py had been
  updated, but product.py had not. The supplied test modules import workflows
  directly and my feature tests import recommend directly, so nothing in the
  suite ever calls product.py. The suite could be fully green while the module
  that assembles the page had never been changed.

- What change resolved it? Wiring compare_cost_and_record into
  product.py.evaluate() and returning it as a fourth table.

- What would you do differently next time? Check the rendered page before
  trusting a green suite. The tests cover the business rules; they do not
  cover the assembly of the page the user sees. That gap is a property of how
  this codebase is layered, not an accident of my testing.

## Challenge 2 - Edits to workflows.py did not change the page

- What happened? After fixing quote() I refreshed the browser and the
  ranking was unchanged.

- What did you try first, and what did you observe? I re-read the fix and
  re-ran the single failing test. The test passed. So the code was right and
  the page was wrong, which ruled out the fix itself.

- How did you find the cause? app.py imports product.py, which imports
  workflows.py, at process start. Python caches imported modules for the life
  of the process, so a running server keeps the version it loaded and a
  browser refresh re-renders from that cached module. Later in the day the
  same thing happened again with a server process I had left running on port
  8765; starting on port 8766 confirmed the file on disk was correct.

- What change resolved it? Stopping the server and starting it again after
  every change to the Python modules.

- What would you do differently next time? Build the restart into the loop
  from the start, and check for an already-running process before assuming a
  code problem.

## Challenge 3 - Deciding whether the delivery charge is per unit or per order

- What happened? ISSUES.md says "the once-per-order delivery charge", but
  I wanted something stronger than a reading of the wording before changing a
  pricing rule, because units * (price + freight) is an equally natural fix.

- What did you try first, and what did you observe? I checked the browser
  example first. For a single order of ten units both readings look plausible
  at a glance, so it did not settle anything.

- How did you find the cause? The scale test quote(21, 1540, 269) expects
  32609. 21 * 1540 = 32340, and the difference is 269 - exactly one delivery
  charge. A per-unit reading would have expected 21 * (1540 + 269) = 37989.
  The test data settles the question independently of the prose.

- What change resolved it? return units * price + freight, and a
  regression test named test_delivery_charge_is_added_once_not_per_unit that
  fails if anyone later makes the per-unit change.

- What would you do differently next time? Nothing here. Checking a
  contract against the data rather than only the wording is what I would do
  again.

## Challenge 4 - Three defects hiding in one expression

- What happened? late() returned `today >= due`. I expected one defect and
  found three: the comparison was inclusive where the contract says strictly
  after, and both the remaining and active parameters were ignored entirely.

- What did you try first, and what did you observe? My first instinct was
  to change >= to > and move on. Running the suite showed a large number of
  late failures still remaining, which told me the boundary was not the only
  problem.

- How did you find the cause? Three scale failures each isolate one
  condition, holding the others in an overdue state:

      late(51, 51, 22, True)   expected False -> the >= boundary
      late(54, 52, 0,  True)   expected False -> remaining ignored
      late(53, 50, 21, False)  expected False -> active ignored

- What change resolved it? return active and remaining > 0 and today > due.

- What would you do differently next time? Read the whole cluster of
  failures for a function before changing anything, rather than fixing the
  first symptom I recognise.

## Other challenges

I predicted the drop in failures before each fix and compared it against the
measured result: 82 for Issue 1, 73 for Issue 2 and the remaining 83 for
Issue 3. All three matched, which told me each cluster had a single cause
rather than several overlapping ones. A mismatch would have meant my
understanding was wrong and would have been worth stopping for.

The one remaining limitation I am aware of is in the feature rather than the
fixes: it names the best delivery record by percentage alone, with no weight
for how many orders that percentage is based on. It is recorded in
optimizations.md as the first thing I would improve.
