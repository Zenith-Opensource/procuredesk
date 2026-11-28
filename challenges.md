# Challenges

## Challenge 1: Server still showing old UI after editing files
- **What happened?** After updating `product.py`, `app.py`, and `index.html` to add the Supplier decision log, refreshing the browser did not show the new section.
- **What did you try first, and what did you observe?** I refreshed `http://127.0.0.1:8765`, and the page still rendered the old starter tables.
- **How did you find the cause?** I checked the VS Code terminal and saw that `app.py` was still running from before my edits; Python's built-in `http.server` does not auto-reload modified modules.
- **What change resolved it?** I stopped the server with `Ctrl+C` and restarted it with `py -3 app.py`.
- **What would you do differently next time?** Restart the local server immediately after editing Python backend files before testing in the browser.

## Challenge 2: Keeping local test data out of Git
- **What happened?** Testing the Supplier decision log in the browser created a local `decisions.json` file in the repository root.
- **What did you try first, and what did you observe?** `git status` showed `decisions.json` as an untracked file that could accidentally be committed with test entries.
- **How did you find the cause?** `record_decision()` writes to `decisions.json` beside `product.py`, and it was not listed in `.gitignore`.
- **What change resolved it?** Added `decisions.json` to `.gitignore` and used `tempfile.TemporaryDirectory()` in `test_regressions.py` so unit tests never touch the working directory.
- **What would you do differently next time?** Add any runtime data files to `.gitignore` at the same time as implementing persistence.
