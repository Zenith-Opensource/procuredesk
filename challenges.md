# Challenges

## Challenge 1: Running test discovery from the workspace parent

- **What happened?** Running `python3 -m unittest discover -v` from the parent workspace found zero tests and exited unsuccessfully.
- **What did you try first, and what did you observe?** I used the default discovery command from the current workspace directory; the tests are nested in `procuredesk/`, so discovery did not enter that folder.
- **How did you find the cause?** The workspace contains the project as a subdirectory, while the tests and application are rooted inside it.
- **What change resolved it?** Ran `python3 -m unittest discover -s procuredesk -v`, which discovered and passed all 310 tests. Running the documented command from inside `procuredesk/` is another valid option.
- **What would you do differently next time?** Confirm the command's working directory before treating a zero-test result as a project test failure.

## Challenge 2: Checking result-table assertions

- **What happened?** The first run of the new regression module reported failures in the preferred-supplier and overdue-order table assertions.
- **What did you try first, and what did you observe?** I ran the tests against the then-current evaluator output. The assertions were expecting preferred-supplier arithmetic and prioritized overdue orders, but the evaluator was returning a different set and ordering of result tables at that point.
- **How did you find the cause?** I compared the assertion indexes and row shapes with the evaluator's returned table structure.
- **What change resolved it?** The current evaluator exposes those feature tables at the asserted indexes. Re-running the full suite against the current code passes all 310 tests, including the 10 current regression cases.
- **What would you do differently next time?** Inspect and document the result shape alongside the test expectations before running an integration assertion, especially when an evaluator returns several positional tables.

## Other checks

## Challenge 3: Demonstrating the minimum threshold boundary in the browser

- **What happened?** The new supplier picker depends on both reliability and delivered cost, so the exact threshold needed checking through the submitted form, not just a helper function.
- **What did you try first, and what did you observe?** I ran the app with its default inputs, then submitted a second case with one order due today and the minimum reliability set to 75.
- **How did you find the cause?** The results table showed the order as not overdue and reported supplier A at exactly 75.0%.
- **What change resolved it?** No code change was needed during the demo. The browser confirmed that equality with the threshold qualifies and that a due-today order is not overdue. Full-page captures are saved as [normal-demo.png](./normal-demo.png) and [boundary-demo.png](./boundary-demo.png).
- **What would you do differently next time?** Capture browser evidence as part of the acceptance check rather than leaving it until after automated tests.
