# Optimizations

## Implemented

**Keeping raw reliability values alongside the display strings.**

Before: product.py built only a rates list of formatted strings such as
"75.0%" and "No completed orders".

After: it also keeps a records dict of the raw values returned by
reliability(), including None.

Why: the feature needs to compare rates numerically and to distinguish "no
record" from a low rate. Working from the display list would have meant
parsing "75.0%" back into 75.0 and testing a string against "No completed
orders" - converting a number to text and back to a number, with a string
comparison deciding a business rule. The dict costs one extra reference per
supplier and removes that fragility.

Measured: not measured. The dataset here is a handful of suppliers, so there
is no performance claim to make. The improvement is to correctness and
readability, not speed.

## Considered but not implemented

**Using Decimal for the reliability percentage.** ISSUES.md asks for a value
rounded to one decimal, which round() provides. Decimal would add an import
and conversions at every call for no change in the result, and the money
arithmetic in this project is already integer paise, so no precision is at
risk.

**A weighted score combining cost and on-time rate.** Rejected on design
grounds rather than cost: the weights would be mine, not the buyer's, and a
single number would conceal the trade-off the buyer is being asked to judge.

**Caching the reconciliation between requests.** The app is stateless by
design and each run handles at most 200 rows, so there is nothing to cache
that would be noticeable.

## Future improvements

1. **Weight the delivery record by sample size.** The feature currently picks
   the best record by percentage alone, so one on-time delivery out of one
   outranks seventy-five out of a hundred. Showing the completed count beside
   the percentage, or requiring a minimum number of completed orders before a
   supplier can be called the best, would fix it. I did not implement either
   because the threshold is a business decision and the data carries no basis
   for choosing one.

2. **Show the cost premium as a percentage as well as paise.** A gap of 100
   paise means something different on an 1100 paise order than on a 110000
   paise one. One extra column.

3. **Exercise combinations in the overdue tests.** My regression tests vary
   one condition at a time. A small parametrised matrix over the three
   conditions would be more thorough.