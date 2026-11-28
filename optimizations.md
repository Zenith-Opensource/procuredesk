# Optimizations

## Implemented
* Clarity for the buyer: an arithmetic column (10 × 110 + 0 = 1,100), a “Preferred” marker, overdue orders listed first with days overdue, and the pending count shown next to the on-time rate.
* Reproducible ranking: ties are sorted by name with key=lambda row: (row[4], row[0]), so the same input always gives the same order.
* Input reliability: duplicate supplier or order names are rejected with a clear message (unique_names in inputs.py).
* Storage reliability: a missing or damaged decisions.json returns an empty history instead of crashing; only the newest 20 decisions are kept; running the same decision twice doesn’t create a duplicate.

## Considered but not implemented
* Set instead of list in unique_names: set lookup is O(1) and list lookup is O(n). Measured on my laptop:
    * python3 -m timeit -s “d=list(range(5000))” “4999 in d” → ___ µs
    * python3 -m timeit -s “d=set(range(5000))” “4999 in d” → ___ µs
    The set is much faster, but the form accepts at most 200 rows, so I kept the list because it’s simpler to read.
* SQLite instead of JSON: overkill for one local buyer.
* One score that combines cost and reliability: the weights would be my opinion, so the buyer records their own reason instead.

## Future improvements
* A dropdown of suppliers in the decision box.
* Real dates instead of day numbers.
* Move the code into src/ and the tests into tests/.