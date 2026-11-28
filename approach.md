# Approach
## Problem understood

ProcureDesk is a procurement management prototype designed for people who own small shops or run stores. These business owners often struggle to keep track of their supply chain, including when products are expected to arrive, which orders are delayed, which deliveries need follow-up, and which suppliers they can rely on.

The objective was to fix three issues affecting the accuracy of the procurement workflows:

1. Incorrect supplier quote calculations, leading to incorrect supplier rankings.
2. Incorrect late-order detection, causing orders that did not actually require follow-up to be flagged.
3. Incorrect supplier reliability calculations, resulting in misleading reliability percentages.

The goal was to make these workflows provide accurate information so that buyers could make better purchasing and supplier-related decisions.

## Codebase map

I started by reading the `README.md` file to understand the project, followed by the issue descriptions to understand the three problems that needed to be addressed.

The main files I inspected were:

- **`README.md`** – Provided an overview of the project and its purpose.
- **`ISSUES.md` / issue descriptions** – Explained the three assigned problems and the expected behaviour.
- **`demo.py`** – Reads the input data and calls the corresponding functions from `workflows.py`. It also displays sample outputs for the workflows.(two output per function)
- **`data.jsonl`** – Contains the input records used by the demo.
- **`workflows.py`** – Contains the three functions responsible for the quote calculation, late-order detection and supplier reliability calculation.
- **Test files** – Contain test cases used to verify whether the functions produce the expected results.

The overall data flow is:

`data.jsonl(input records) → demo.py(parsing those records) → workflows.py(Function are stored)→ return result → output`(by `demo.py`)

The demo passes the required inputs to the functions in `workflows.py`, which process them and return the results displayed by the demo.

## Plan

My first step was to run `demo.py` and observe its outputs. It provided two sample cases for each of the three workflows, which helped me identify the incorrect behaviour without initially having to go through every test case.

After comparing the outputs with the expected business logic, I inspected the three functions in `workflows.py` to identify the source of each problem.

My implementation plan was to:

1. Understand the expected behaviour of each workflow from its issue description.
2. Compare the expected behaviour with the existing function logic.
3. Make focused changes to the three functions without unnecessarily modifying the rest of the project.
4. Run the complete test suite using, '`python3 -m unittest -v`'.
5. Investigate any remaining failing test cases and make the necessary corrections.
6. Run the tests again to verify the final implementation.

I chose to inspect the demo outputs first because they provided simple examples of the problems, making it easier to understand what was going wrong before investigating the underlying functions.

## Implementation summary

I made changes to all three functions in `workflows.py`.

### 1. Quote calculation

**Problem:** The original function calculated the total using only the quantity and unit price. It ignored the freight charge.

**Change:** I updated the calculation to include freight:

`total = units * price + freight`

This ensures that the delivery charge is included once in the total cost, resulting in more accurate supplier comparisons and rankings.

### 2. Late-order detection

**Problem:** The original function only checked whether today's date was greater than or equal to the due date. It did not consider whether any items were still outstanding or whether the order was active.

**Change:** I added all three required conditions:

- Today's date must be strictly greater than the due date.
- Remaining quantity must be greater than zero.
- The order must be active.

This ensures that only genuinely overdue orders requiring follow-up are identified.

### 3. Supplier reliability

**Problem:** The original function used `completed + pending` as the denominator. However, pending orders cannot be included because their delivery performance is not yet known.

It also returned a numerical result when there were no completed orders, even though supplier reliability could not be determined in that situation.

**Change:** I updated the calculation to use only completed orders:

`reliability = round(100 * on_time / completed, 1)`

I also added a condition to return `None` when the number of completed orders is zero.

This prevents pending orders from affecting the reliability percentage and avoids calculating reliability when there is no completed delivery history.

## Verification

After making the initial corrections, I ran the complete test suite using:

`python3 -m unittest -v`

This executed approximately 300 test cases.

(While reviewing the results, I noticed that there was still a failing test case related to the third function, `reliability()`. I investigated the remaining issue and corrected the function to handle the case where there were zero completed orders.)

I then ran the test suite again to verify the changes.

**Final observed result:**

- 300 tests executed.
- All tests passed.
- No failing test cases remained.

The final test output showed:

`Ran 300 tests in 0.067s`

`OK`

This confirmed that the three corrected workflows were behaving as expected across the supplied test cases.
