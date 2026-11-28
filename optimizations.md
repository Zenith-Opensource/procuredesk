# Optimizations

## Implemented

Keeping raw reliability values alongside the display strings. product.py
previously built only a `rates` list of formatted strings such as "75.0%" and
"No completed orders". It now also keeps a `records` dict of the raw values
returned by reliability(), including None. The feature compares rates
numerically and must tell "no record" apart from a low rate; working from the
display list would have meant parsing "75.0%" back into 75.0 and comparing a
string against "No completed orders", so a string comparison would have
decided a business rule. Trade-off: two structures now describe the same data,
so a future change to the display format must leave the raw dict alone. Not
measured - each run handles a handful of suppliers, so there is no performance
claim to make; the gain is in correctness and clarity.

Clean shutdown instead of a traceback. The server prints "Press Ctrl+C to
stop", and pressing Ctrl+C printed a six-line KeyboardInterrupt traceback
through socketserver and selectors, as though something had failed.
serve_forever() is now wrapped in try/except KeyboardInterrupt and prints
"ProcureDesk stopped." Both states are reproducible by running `py -3 app.py`
and pressing Ctrl+C. Trade-off: none of substance - only KeyboardInterrupt is
caught, so a genuine crash would still surface.

## Considered but not implemented

Decimal for the reliability percentage. ISSUES.md asks for a value rounded to
one decimal, which round() already provides. Decimal would add an import and a
conversion at every call for an identical result, and the money arithmetic in
this project is integer paise throughout, so no precision is at risk.

Caching results between requests. The app is stateless by design and each run
handles at most 200 rows, so there is nothing worth caching within the scope
of this evaluation.

Replacing the scan in compare_cost_and_record with an index. The function
sorts the quotes and then walks them once. At the sizes this app accepts the
sort dominates, so an index would add code for no measurable gain.

## Future improvements

Weight the delivery record by sample size. The feature names the best record
by percentage alone, so one on-time delivery out of one outranks seventy-five
out of a hundred. Showing the completed count beside the percentage, or
requiring a minimum number of completed orders before a supplier can be named
best, would fix it. Not done here because the threshold is a business decision
and the supplied data carries no basis for choosing one.

Show the cost premium as a percentage as well as in paise. A gap of 100 paise
means something different on an 1100 paise order than on a 110000 paise one.
One extra column.

Exercise combinations in the overdue tests. The regression tests vary one
condition at a time. A small parametrised matrix over all three conditions
would be more thorough, and would need production data to show whether the
combinations occur in practice.
