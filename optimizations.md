# Optimizations

## Implemented
- **Post/Redirect/Get (`303`) for `/decision`:** Redirecting back to `/` after saving a decision prevents accidental duplicate entries if the buyer refreshes the browser.
- **Input validation & HTML escaping:** Stripping whitespace, rejecting blank or overlong (>200 chars) reasons, and escaping all rendered values with `html.escape()` improves reliability and prevents broken HTML or empty log rows.
- **Isolated test storage:** Using `tempfile.TemporaryDirectory()` in `test_regressions.py` ensures regression tests are repeatable and leave no leftover files.

## Considered but not implemented
- **SQLite database for the decision log:** Considered storing decisions in SQLite for querying and filtering, but deferred it to keep the project lightweight and easy to inspect with a single JSON file.
- **Delete/edit buttons per decision row:** Considered adding row-level delete actions, but kept the feature focused on recording and revisiting decisions within the evaluation scope.

## Future improvements
- Add timestamps to each saved decision and link each entry to the exact quote/reliability snapshot active at the time.
- Add a combined "Best Value" filter that lets the buyer set a minimum reliability percentage (e.g., 80%) and automatically highlights the cheapest qualifying supplier.