# AI Tool Use

## Tool used
Claude used as a coding assistant and tutor. No private data or secrets were shared, only the public assignment guide, starter code and test output.
Chat gpt used as secondary openion and formating of the md files as per my data.

## 1. Understanding the failing tests
What I asked: Why 238 out of 300 starter tests failed and how quote, late and reliability should work according to ISSUES.md.
What I changed: Wrote one-line explanations for each fix in my own words for the viva.
How I verified: Reproduced test_quote_01 (502 != 601) before the fix, then ran python3 -m unittest discover -v. The result went from 300 tests with 238 failures to 300 tests OK.

## 2. The original feature: supplier decision notes
What I asked: Help to build the feature suggested in the guide, allowing a buyer to record why they chose a more expensive but more reliable supplier.
What I accepted: The decisions.py module (read_choice, compare_choice, load_decisions, save_decision), the new “Supplier decision” input, the “Your decision” and “Saved decisions” tables, and saving only on POST.
What I changed:
    Asked for one-line expressions to be rewritten as plain for loops and if statements so I could explain every line.
    Used a list instead of a set in unique_names() because it is simpler to read (the form allows at most 200 rows).
    Added decisions.json to .gitignore because it is runtime data.
How I verified: Ran the app at http://127.0.0.1:8765 and checked:
    Normal case: A, reason gives “100 paise more than B” at 75.0%.
    Choosing the cheapest gives “Cheapest option”.
    An unknown supplier (Z,why) shows an error.
    Opening the page does not save anything; clicking Run does.
## 3. Regression tests
What I asked: New tests with inputs the supplied tests do not use, including boundary cases.
What I accepted: test_regression.py, test_decisions.py and test_product.py (32 tests).
What I changed: Simplified the table() helper in test_product.py to a plain loop.
How I verified: python3 -m unittest discover -v gives 332 tests OK. I also checked that the boundary tests would fail on the old code (for example, late(12, 12, 4, True)) returned True before and returns False now.

## 4. Display improvements
What I asked: Make the page clearer and more polished.
What I accepted: The arithmetic column (10 × 110 + 0 = 1,100), the “Preferred” marker, overdue orders shown first, the new style.css file, and row_class() in app.py to highlight the preferred quote in green and overdue orders in amber.
How I verified: Checked the page in the browser and reran the full test suite.
## 5. Documentation
What I asked: Help structuring approach.md, challenges.md, optimizations.md and this file.
What I changed: Rewrote approach.md and challenges.md in my own words and corrected details to match what actually happened.
How I verified: Checked every number in the documentation against my own test output and browser results.

## Responsibility
I ran and tested all of the submitted code myself. I can explain the three fixes in workflows.py, how my decision-notes feature works, and how data flows from the browser through app.py → product.py → workflows.py / decisions.py and back to the page. For AI-assisted parts, I checked that they work correctly in the browser and that all 332 tests pass.