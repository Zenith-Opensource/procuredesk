# AI Usage Disclosure

## Tools used
- ChatGPT: bug fixes and related tests
- Claude (Anthropic): original feature, browser wiring and documentation

## Usage

**ChatGPT**
- Helped me understand the assignment requirements and interpret the test
  failures.
- Helped me reason about the three workflow bugs (delivered cost, overdue
  orders, supplier reliability) and fix them in `workflows.py`.
- Helped me develop the regression tests for the boundary cases.

**Claude**
- **Feature ideas:** I asked for feature suggestions that fit the brief and
  chose the cost vs reliability trade-off comparison.
- **Feature design and code:** I asked for the rules and code for
  `tradeoff.py` and `test_tradeoff.py`. **[I used the code as provided and checked it by running the tests."]**
- **Browser wiring:** I pasted `app.py` and `product.py` and Claude suggested
  changing `evaluate()` in `product.py` to add the trade-off table. I applied
  that change and checked it in the browser.
- **Documentation:** I pasted the Markdown templates and my own notes and
  asked for drafts of `approach.md`, `challenges.md` and
  `optimizations.md`. I checked the drafts against what I actually did and
  edited them.
- **Running the project:** I asked how to collect sample output and
  screenshots for my evidence.

## What I accepted and what I changed
- I accepted the trade-off rules: the cheapest supplier has the lowest
  delivered cost, the most reliable has the highest on-time rate among
  suppliers with history, and a rate of `None` means "no history", never 0%.
- I did not paste any private data or secrets into either tool.

## Verification
- `py demo.py` matched the expected results, for example
  `quote(2, 251, 99)` returns 601 and
  `Processed: {'quote': 2000, 'late': 2000, 'reliability': 2000}`.
- `py -3 -m unittest discover -v` gave `Ran 313 tests in 0.321s`, `OK`.
- I ran the app with `py app.py` and checked the quote ranking, the
  trade-off box, the overdue table and the reliability table in the browser,
  including the edge case (B has no history).
- I read and traced the code from both tools with sample inputs, and I can
  explain it and predict a changed result before running it.