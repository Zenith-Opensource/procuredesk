# Challenges

This file is compulsory. Write a truthful account of the work, including places where you got stuck. A challenge can be a confusing data shape, a bug that was hard to reproduce, an unfamiliar library, or an approach that did not work.

## Challenge 1
- What happened? The largest obstacle was that several contract failures looked similar even though each workflow needed a different boundary rule.
- What did you try first, and what did you observe? I ran the full suite first for the baseline, but that output was too large to identify each fix. I then ran named tests such as `test_late_07`, `test_late_04`, and `test_reliability_13`.
- How did I find the cause? Reading the implementations showed `late()` used `>=`, while `reliability()` divided by `completed + pending` and used a max-based denominator. The named failures distinguished due-day, zero-remainings, pending, and no-completed cases.
- What change resolved it? I made separate guarded fixes in `workflows.py`, reran each named test, then reran discovery.
- What would I do differently next time? I would capture each named reproduction first and keep a short test/evidence log immediately, instead of relying on the compact full-suite output.

## Other challenges
The browser feature needed a POST that preserved the current quote, order, and history data. I represented that state with hidden fields in the decision form. I also had to ensure unknown suppliers and empty reasons appeared as normal validation results rather than exceptions. I verified these through HTTP POSTs and saw clear role-alert messages.
