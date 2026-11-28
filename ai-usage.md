# AI Tool Use

- **Tool used:** Google Gemini
- **Parts assisted with:** Understanding the codebase structure, designing the Supplier decision log feature, drafting the `app.py`/`product.py`/`index.html`/`style.css` changes, writing `test_regressions.py`, and structuring the root documentation.
- **What I asked for and what I accepted/changed:** I shared the repository files and Student Guide, asked for step-by-step guidance on fixing the three workflows, building the original feature, and writing regression tests. I reviewed and applied the changes across the files and added `decisions.json` to `.gitignore`.
- **How I verified the result:**
  1. Ran `py -3 -m unittest discover -v` and confirmed all 306 tests pass (300 supplied + 6 new regression tests).
  2. Ran `py -3 app.py` and manually tested both the normal case (saving and refreshing a supplier decision) and the edge case (submitting a whitespace-only reason) in the browser at `http://127.0.0.1:8765`.
  3. Reviewed the code diffs to make sure I can explain and defend every change in the viva.
