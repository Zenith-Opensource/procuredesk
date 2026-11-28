# Optimizations

## Implemented

- `product.evaluate` builds the quote ranking once and reuses it to identify the lowest-cost supplier(s), avoiding a second sort for the preferred-supplier result.
- Only orders that satisfy the shared overdue predicate are included in the follow-up-priority list; the resulting list is sorted by days late and then units due.
- The calculations use plain Python collections and the existing server-rendered tables. This keeps the implementation easy to inspect and avoids adding runtime dependencies for the small, bounded form inputs.

No before-and-after performance benchmark was run, so no speed or memory improvement is claimed. The points above describe the current data flow, not measured gains.

## Considered but not implemented

- **Replace sorting with a more complex selection/indexing approach:** the application needs the full quote ranking and prioritized overdue list, so sorting is required for the displayed results. The input form also limits each dataset to 200 rows.
- **Add caching or a database:** each request evaluates the submitted values directly, and the app has no persistent user data. These additions would increase complexity without a demonstrated need.
- **Add a browser-side calculation framework:** keeping calculations in the existing Python workflow avoids duplicating business rules in JavaScript.

## Future improvements

- Benchmark the evaluator with representative maximum-size inputs before considering algorithmic changes.
- If profiling shows parsing is material, consider consolidating the CSV checks in `app.render` and typed validation in `inputs.parse` while preserving clear user-facing errors.
- Add browser-level acceptance coverage for normal and boundary inputs, in addition to the current unit and contract tests.
