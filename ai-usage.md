# AI Tool Use

- **Tool used:** Antigravity AI coding assistant.
- **What was assisted:**
  1. **Environment & Git setup:** Diagnosed missing `git` on Windows, installed `Git.MinGit` via `winget`, cloned the fork `https://github.com/payal4288/procuredesk.git`, created branch `evaluation/payal4288`, configured local Git author metadata, and diagnosed the IDE `PATH` refresh needed before pushing.
  2. **Baseline inspection & bug diagnosis:** Ran `py -3 demo.py` and `py -3 -m unittest discover` to capture the starter baseline (`62` passing, `238` failing out of `300`) and traced the three defects in `workflows.py` alongside `ISSUES.md` and `product.py`.
  3. **Code cleanup & regression tests:** Standardized 4-space formatting and docstrings in `workflows.py` (preserving the implemented logic for `quote`, `late`, and `reliability`) and added `test_regressions.py` (`16` boundary and `product.evaluate()` integration tests).
  4. **Documentation:** Drafted `approach.md` (including the end-to-end data flow explanation), `challenges.md`, `optimizations.md`, and `ai-usage.md` aligned with the root templates.
- **What was accepted, changed, and verified:**
  - The core logic fixes in `workflows.py` were authored and checked against all three issue contracts.
  - Kept supplied files (`test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py`, and `data.jsonl`) intact.
  - Verified all changes locally after the final edit using `py -3 -m unittest -v test_regressions` (`16/16` passing), `py -3 -m unittest discover` (`316/316` passing), and `py -3 demo.py` (`6,000` rows processed).
