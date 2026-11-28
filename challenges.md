# Challenges

This file is compulsory. Write a truthful account of the work, including places where you got stuck. A challenge can be a confusing data shape, a bug that was hard to reproduce, an unfamiliar library, or an approach that did not work.

## Challenge 1: Test discovery returned zero tests from parent directory
- **What happened?** Running `py -3 -m unittest discover -v` from the parent workspace directory (`pro/`) exited with `Ran 0 tests in 0.000s` and `NO TESTS RAN`.
- **What did you try first, and what did you observe?** Checked the directory tree and saw that the cloned Git repository and all Python modules live inside the `procuredesk/` subdirectory rather than the top-level folder.
- **How did you find the cause?** Listed the workspace contents and saw `procuredesk/.git`, `workflows.py`, and `test_contract.py` one level deeper.
- **What change resolved it?** Set the working directory to `procuredesk/` before running `py -3 -m unittest discover -v`, which immediately discovered all 300 starter tests (62 passing, 238 failing).
- **What would you do differently next time?** Verify the repository root containing `app.py` and `test_*.py` before running discovery commands.

## Challenge 2: Line-ending mismatch during multi-line file edit
- **What happened?** An initial multi-line replacement on `workflows.py` failed with a target-not-found error.
- **What did you try first, and what did you observe?** Tried replacing the entire 8-line file block in one edit, which did not match because of line-ending differences (`LF` vs `CRLF`).
- **How did you find the cause?** `git diff` later confirmed Git's `LF` working-copy warning on `workflows.py`.
- **What change resolved it?** Applied focused single-statement edits for `quote`, `late`, and `reliability` individually, then inspected the updated `workflows.py` and verified with `git diff`.
- **What would you do differently next time?** Make smaller, targeted edits per function rather than matching multi-line blocks across blank lines.

## Other challenges
Checking the exact boundary rules for `late` and `reliability` required cross-checking both `ISSUES.md` and `product.py`:
- In `late(today, due, remaining, active)`, `active` is passed as a boolean by `inputs.yesno` in `product.py`, so wrapping it as `bool(active)` ensures a clean `True`/`False` return value even if truthy/falsy values are passed directly.
- In `reliability(on_time, completed, pending)`, `product.py` explicitly checks `if rate is None` to render `'No completed orders'`, confirming that `completed <= 0` must return `None` rather than `0.0`.
