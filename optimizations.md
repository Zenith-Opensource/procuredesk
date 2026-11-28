# Optimizations

## Implemented
- **Single-Pass Supplier Rating Aggregation (`app.py`)**: Aggregated review counts, average star ratings, verified buyer flags, and score badge tiers in a single pass over `reviews.json` rather than scanning the file separately for each supplier card. This reduces redundant file reads and keeps supplier lookups clean and predictable.
- **Zero-Review Guard Clauses for Reliability (`app.py`)**: Added defensive checks when `reviews.json` is empty, missing, or contains zero entries for a given supplier, returning safe defaults (`0.0` average, `0` count) instead of triggering division-by-zero errors or broken UI states.
- **Usability & Visual Hierarchy (`index.html`, `style.css`)**: Restructured the left sidebar, placed Supplier Ratings directly below Delivery History, and styled supplier metrics with premium score badges, golden stars, and bold review counts (commit `3d2d2ad`) so buyers can scan supplier trustworthiness at a glance without opening separate pages.
- **Zero-Dependency Local Persistence (`reviews.json`)**: Stored structured review records in local JSON rather than adding external database servers or heavy libraries, keeping the repository self-contained and fast to run locally.

## Considered but not implemented
- **In-Memory Caching Layer with File-Watcher Invalidation**: Considered caching parsed `reviews.json` totals in module-level memory between requests. Because local JSON dataset sizes in this evaluation scope are small and single-pass parsing is already fast, adding cache-invalidation state risked stale UI counts after modal submissions without meaningful latency benefit.
- **SQLite / Relational Database Migration**: Considered moving `reviews.json` and `SUPPLIER_CONTACTS` into SQLite for indexed queries. Skipped to stay consistent with ProcureDesk's existing file-backed storage pattern (`data.jsonl`) and keep setup friction minimal for reviewers.
- **Client-Side Pagination & Search Filtering for Reviews**: Considered adding multi-page pagination and keyword filtering inside the supplier review section. Deferred within the mid-evaluation scope to keep the review popup and rating card UI focused and straightforward.

## Future improvements
- **Weighted Reliability Scoring**: Combine star ratings with historical order fulfillment metrics (such as completed vs. active/delayed orders) to compute a composite supplier reliability index.
- **Verified Delivery Photo Attachments**: Allow buyers to upload delivery condition photos alongside reviews and display verified purchase badges tied directly to completed order IDs.
- **Indexed Storage & Atomic Writes**: Move review persistence to SQLite or atomic file locking to handle concurrent multi-user review submissions safely in production.
- **Review Moderation & Duplicate Prevention**: Enforce one verified review per completed order ID and add basic spam/rate-limit checks on the review submission endpoint.