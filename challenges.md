# Challenges

## Challenge 1: Covering all boundary controls in `late()` and `reliability()`
- **What happened?** Fixing only the date comparison in `late()` (`today > due`) still leaves control cases broken when an order is past its due day but either already delivered (`remaining == 0`) or closed (`active == False`). Similarly, fixing only the denominator in `reliability()` still risks returning `0.0` or raising `ZeroDivisionError` when `completed == 0` and `pending > 0`.
- **What did you try first, and what did you observe?** Inspected `test_contract.py` (`test_late_00`, `test_late_01`, `test_reliability_00`) and `demo.py` outputs (`late(10, 9, 0, False) => True`, `reliability(0, 0, 0) => 0.0`).
- **How did you find the cause?** Traced the contract rules in `ISSUES.md` and checked `test_scale_contract.py` control scenarios, which explicitly test due-day equality, zero remaining units, inactive orders past due, and zero completed orders alongside pending orders.
- **What change resolved it?** Combined all three conditions in `late()` (`today > due and remaining > 0 and active`), added an explicit `if completed == 0: return None` guard in `reliability()`, and added boundary tests in `test_regressions.py` to prevent regressions.
- **What would you do differently next time?** Write out the full truth table of boundary inputs before editing the condition.

## Challenge 2: Windows Git installation, IDE `PATH`, and GitHub push authentication
- **What happened?** `git` was not installed on the laptop initially. The default `winget install Git.Git` installer failed with exit code `1` because it requested administrator elevation, and after installing `Git.MinGit` per-user, already-open IDE terminals did not see `git` in `PATH`. Pushing also failed in non-interactive mode until GitHub credentials were authenticated.
- **What did you try first, and what did you observe?** Checked `git --version` (`CommandNotFoundException`) and ran `winget install Git.Git` (failed requiring admin).
- **How did you find the cause?** Checked installed packages and Windows User `Path` in Registry: `Git.MinGit` succeeded without admin and added `...\Git.MinGit_...\cmd` to User `Path`, while the running IDE held the pre-install environment block.
- **What change resolved it?** Installed `Git.MinGit`, refreshed `$env:Path` from Registry (`Machine` + `User`) inside the PowerShell session, configured local git `user.name`/`user.email`, and authenticated `git push -u origin HEAD` via Git Credential Manager.
- **What would you do differently next time?** Verify `git --version` and `cmdkey /list` during initial environment checks and restart the IDE immediately after updating `PATH`.

## Other challenges
- **Preserving baseline tests:** Kept `test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py`, and `data.jsonl` completely unmodified while placing all new assertions in `test_regressions.py` so `unittest discover` runs both suites (`316` total tests) cleanly.
