# Optimizations

## Implemented
- Direct guards replace broad date and denominator logic.
- Quotes are ranked once and the first lowest-cost row is marked `Preferred`.
- The browser uses one calculation path, from `workflows.quote()` to `product.evaluate()` to HTML.

## Verification
No wall-clock claim is made. Evidence is test correctness and observed browser/CLI output.

## Not added
No database, JavaScript framework, or template engine was needed. The standard-library Python, HTML, and CSS implementation is sufficient.
