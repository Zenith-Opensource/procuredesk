# Regression Tests

`test_regressions.py` contains extra checks for the fixes and the buyer decision reason feature. These tests help catch problems if someone changes the code later.

## Test structure

The file uses Python’s `unittest` library. Each test is a function whose name starts with `test_`. `assertEqual` checks that two values match, and `assertFalse` checks that a result is false.

## Tests

### Order due today is not late

This test checks an active order that still has items due, but whose due day is today. It should not be marked late because the due day has not passed.

### Pending orders do not change reliability

This test checks that the reliability percentage uses completed orders only. For example, 3 on-time deliveries out of 4 completed orders is 75%, even if there are 2 pending orders.

### Delivery is charged once

This test checks that delivery is added once to the total order cost. For 10 items at 100 paise each and 200 paise delivery, the total is 1,200 paise.

### Buyer reason appears in the results

This test gives the program a buyer decision reason, runs `product.evaluate()`, and checks that the reason appears in the results.

## Run the tests

Run only these extra tests with:

```text
py -3 -m unittest test_regressions -v
```

Run all project tests with:

```text
py -3 -m unittest discover -v
```