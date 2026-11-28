# AI Tool Use

AI assistance was used for this work.

- **What it was asked to do:** Create regression tests from supplied scenarios, help complete the project notes, and verify the normal and boundary workflows in the running browser app.
- **What was accepted or changed:** The supplied regression scenarios were added; the current regression module contains 10 cases, including exact-threshold eligibility. AI assistance also operated the browser form and captured [normal-demo.png](./normal-demo.png) and [boundary-demo.png](./boundary-demo.png). The final notes distinguish observed results from unmeasured performance claims.
- **How it was verified:** Ran `python3 -m unittest discover -v` from the project root: **310 tests passed**. In the browser, the default case displayed PO-18 as overdue and prioritized, and the boundary case (`PO-TODAY,12,12,4,yes`, minimum `75`) displayed `No` for overdue and selected supplier A at 75.0%.

The final review and responsibility for these tests and documentation remain with the project author.
