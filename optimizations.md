# Optimizations

## Implemented
These are improvements in reliability and clarity. I did not measure speed,
so I make no speed claims.

- **Delivered cost is correct:** freight is now added once per order, so the
  ranking shows the real cost. Before: `quote(2, 251, 99)` gave 502. After:
  601 (`py demo.py`).
- **Overdue checks are precise:** an order is flagged only when today is
  strictly after the due day, the order is active, and units remain. This
  removes false follow-ups for orders due today, complete orders and inactive
  orders.
- **Reliability is trustworthy:** pending orders are excluded, and the
  function returns `None` instead of an invalid percentage when no orders are
  complete.
- **Cost vs reliability trade-off (`tradeoff.py`):** the buyer sees the
  cheapest and the most reliable supplier side by side in the browser, with
  the extra cost and the on-time gain. A `None` rate is shown as "no
  history", never as 0%.
- **Regression tests:** independent tests cover the boundary cases above, and
  the feature has its own tests in `test_tradeoff.py`, including one that
  checks the browser table is produced.

**Verification:** `py demo.py` processed
`{'quote': 2000, 'late': 2000, 'reliability': 2000}` after the fixes, and
`py -3 -m unittest discover -v` gave `Ran 313 tests in 0.321s`, `OK`,
compared with the starter baseline of 62 pass / 238 fail.

**Trade-off:** the feature adds one new module and a few more tests, but it
leaves the supplied files and dataset untouched, and `app.py` needed no
change. It depends on the corrected `quote()` and `reliability()`, so it only
works after those fixes.

## Considered but not implemented
- **Weighted score combining cost and reliability:** rejected because the
  weights are arbitrary and a buyer could not easily explain the result.
- **Speed optimization:** not attempted. The workflows are simple arithmetic
  and I had no evidence of a slowdown. Without a before-and-after timing of
  the same command, I would not claim an improvement.

## Future improvements
- Let the buyer save the reason for choosing a supplier, so the decision can
  be revisited later.
- Let the buyer set their own reliability threshold for the warning (for
  example, flag suppliers below 80%).
- Weight reliability by how many orders were completed, since 100% from one
  order is weaker evidence than 90% from twenty.
- Show the trade-off box with a highlighted style in `style.css`.