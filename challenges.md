# Challenges

This file is compulsory. Write a truthful account of the work, including places where you got stuck. A challenge can be a confusing data shape, a bug that was hard to reproduce, an unfamiliar library, or an approach that did not work.

## Challenge 1
- What happened?
The first run printed hundreds of failures, and I wasn't sure my setup was right.

- What did you try first, and what did you observe?
I checked the summary said `Ran 300 tests, FAILED (failures=238)` with no import errors, which matches STUDENT-START.md.

- How did you find the cause?
I ran one test, `test_quote_01`, and got `502 != 601`. 2 × 251 = 502, and 502 + 99 = 601, so freight was missing.

- What change resolved it?
Added (+ freight), then fixed late and reliability one at a time.

- What would you do differently next time?
Started with one named test instead of reading the whole output.

## Other challenges
Add a section for each significant obstacle. If you had no major blockers, explain what you checked to confirm the work was straightforward.

## Challenge 2: checking the date alone is not enough for "late"
Changing >= to > fixed the due-today case, but inactive orders and orders with 0 units left were still marked late. I added both as control tests in test_regression.py, then added the active and remaining > 0 checks.

## Challenge 3: a reason containing commas got cut off
The form is read as CSV, so A,Reliable, and local was split into three cells. I fixed this by joining everything after the supplier name using ‘,’.join(row[1:]).

## Challenge 4: pasted code into the wrong file
I accidentally pasted the product.py code into decisions.py, so the browser continued showing the old tables. I checked the files using head -3, moved the code to the correct files and restarted the server.

## Challenge 5: decisions saved on every page load
The example decision was being saved whenever the page was opened. I fixed this so the decision is saved only when the user clicks Run, through do_POST.