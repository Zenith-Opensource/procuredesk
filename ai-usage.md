# AI Tool Use

AI assistance was used during this project via Antigravity (Gemini-based coding agent) in the local workspace.

## How AI was used
1. **Repository inspection and baseline verification**: Used AI-executed terminal commands to inspect starter files, confirm Git branch/remote configuration (`evaluation/samridhi799` on `samridhi799/procuredesk`), and capture the starter baseline (`62` passing, `238` failing out of `300` tests).
2. **Bug fixes (`workflows.py`)**: Reviewed AI-proposed fixes for `quote`, `late`, and `reliability` against `ISSUES.md`, `test_contract.py`, `test_extended_contract.py`, and `test_scale_contract.py`.
3. **Supplier Decision Journal & UI (`journal.py`, `product.py`, `app.py`, `index.html`, `style.css`)**: Used AI assistance to implement JSONL persistence, input validation, dashboard KPI cards, order status classification, and responsive CSS styling.
4. **Regression tests and documentation (`test_regressions.py`, Markdown guides)**: Used AI assistance to draft `12` regression/integration tests and structure the required documentation and viva study guides.

## What was verified independently
- Ran `python3 demo.py` before and after edits and checked the printed outputs (`quote(2, 251, 99) => 601`, `late(10, 9, 0, False) => False`, `late(11, 11, 1, True) => False`, `reliability(0, 0, 0) => None`, `reliability(1, 2, 1) => 50.0`, `Processed: {'quote': 2000, 'late': 2000, 'reliability': 2000}`).
- Ran `python3 -m unittest discover -v` after edits and verified all `312` tests (`300` unmodified starter tests + `12` new regression/integration tests) passed without skipping or weakening any supplied assertions.
- Verified the live browser interface on `http://127.0.0.1:8765` across normal, boundary, and error-handling inputs.
