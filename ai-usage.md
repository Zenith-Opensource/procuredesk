# AI Tool Use

## Tools Used
- **ChatGPT**: Used to understand the existing ProcureDesk codebase, plan the Supplier Ratings & Reviews workflow, and outline regression test steps[cite: 7].
- **Antigravity**: Used inside the IDE/workspace to implement the supplier rating cards, customer review popup modal, sidebar layout adjustments, and rating metric styling[cite: 3, 5].

---

## 1. ChatGPT (Codebase Understanding & Feature Planning)
- **What I asked for:**
  - Explanations of how ProcureDesk handles existing routes, data flow, and startup behavior[cite: 7].
  - Step-by-step breakdown for structuring the Supplier Ratings section below Delivery History, restructuring the left sidebar, and running `unittest` regression checks[cite: 7].
- **What I accepted or changed:**
  - Accepted the phased implementation order (restructuring the sidebar first, adding supplier rating cards below Delivery History, wiring the review popup, and running regression tests before pushing)[cite: 7].
  - Adapted the supplier contact directory (`SUPPLIER_CONTACTS`) and JSON storage structure (`reviews.json`) to fit the existing Python backend in `app.py` without adding external dependencies[cite: 3].
- **How I verified the result:**
  - Traced the data flow across `app.py`, `index.html`, `style.css`, and `reviews.json` manually to confirm every endpoint and file read/write worked cleanly without breaking existing contract tests[cite: 3].

---

## 2. Antigravity (Feature Implementation & UI Enhancements)
- **What I asked for:**
  - Implementation assistance for adding supplier rating cards, the customer review submission popup modal (HTML, CSS, and JavaScript), and visual enhancements for supplier rating metrics (premium score badges, golden stars, and bold review counts)[cite: 3, 5, 7].
- **What I accepted or changed:**
  - Accepted the core modal markup, flex layout styles in `style.css` (`.feature-card-header`, `.sidebar-action-btn`), and badge/star formatting[cite: 3].
  - Manually adjusted sidebar layout alignment, verified zero-review edge cases in `app.py`, and refined how submitted reviews persist to `reviews.json`[cite: 3, 7].
- **How I verified the result:**
  - Tested the live application in the browser (`Port 5500`) to verify sidebar navigation, popup open/submit behavior, rating recalculation, and responsive layout across screen sizes[cite: 3, 7].
  - Executed the full `unittest` suite (`python -m unittest discover -v`) and targeted regression tests (`test_my_regression.py`) to confirm all existing contract tests and new feature behaviors pass[cite: 6].

---

## Privacy & Responsibility Statement
- No private keys, credentials, or sensitive personal data were shared with any AI tool. I have reviewed, tested, and verified all submitted code and documentation in this repository.