# AI Tool Use

AI coding assistance (Antigravity / Gemini) was used during this task for the following steps:

1. **Repository inspection and baseline verification**:
   - Asked the assistant to read `ISSUES.md`, `workflows.py`, `CONTRIBUTING.md`, `app.py`, `product.py`, and `inputs.py`, and to run the baseline `py -3 -m unittest discover -v` command.
   - Verified the baseline result directly in terminal output: `300` tests ran, `62` passed, `238` failed.

2. **Fixing the three workflow bugs in `workflows.py`**:
   - Asked the assistant to update `quote`, `late`, and `reliability` in `workflows.py` according to `ISSUES.md` without modifying `data.jsonl` or the supplied contract tests (`test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py`).
   - Reviewed the resulting `git diff` in `workflows.py` (1 file changed, 5 insertions, 3 deletions) and verified all `300` supplied tests passed (`Ran 300 tests in 0.004s - OK`).

3. **Regression test authoring and documentation**:
   - Asked the assistant to add `test_regressions.py` (normal and boundary cases for `workflows.py` and `product.evaluate`) and populate `approach.md`, `challenges.md`, `optimizations.md`, and `ai-usage.md` using the repository's root templates.
   - Verified all changes by running `py -3 demo.py` and `py -3 -m unittest discover -v` (`Ran 308 tests in 0.005s - OK`) and checking `git status` to ensure no supplied data or contract test files were altered.
