# Optimizations

## Implemented
I replaced denominator guessing and broad date logic with direct guards. This makes `workflows.py` easier to defend and removes incorrect pending-order and due-day behavior.

I ranked quote rows once in `product.evaluate()` and marked the first delivered-cost result preferred. This verifies in the browser that B is 1,100 paise and A is 1,200 paise, with each quote appearing once. I checked the ranking response and saw B and A exactly once.

I separated `DecisionStore` from HTTP parsing in `decisions.py`. This keeps storage and validation small and testable. The UI now shows cost, on-time rate, and reason together.

I did not measure wall-clock timing. I measured test counts and result correctness, so I do not report an invented speed improvement.

## Considered but not implemented
I considered multiplying freight in a loop or storing delivery charges in a database, but neither is needed for this assignment and each would add avoidable complexity.

I considered changing `render()` to a template engine or adding JavaScript. The existing server and standard-library HTML generation were sufficient, so I kept the implementation Python/HTML/CSS only.

## Future improvements
I would persist decisions to a small JSON file or database so they survive server restarts. I would add duplicate-supplier validation, accessible form focus behavior, and browser-level tests. I would also format all displayed currency consistently and add a small ranking test that asserts every input supplier occurs exactly once.
