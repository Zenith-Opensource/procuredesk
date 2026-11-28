# Optimizations

## Implemented

### 1. Improved calculation accuracy

I corrected the three main functions in workflows.py.
Initially, 238 out of 300 tests failed. After fixing the
bugs, all 300 original tests passed.

I also added 18 new tests to check boundary cases and
the recommendation feature.

### 2. Improved input experience

The original interface required users to enter
comma-separated values manually.

I replaced these with structured input fields and
add/remove buttons using JavaScript. This makes data
entry easier and reduces formatting mistakes.

The data is still converted into CSV internally,
so the existing backend did not require major changes.

### 3. Improved code organization

I implemented the supplier recommendation logic in a
separate file called recommendation.py.

This makes the feature easier to understand, test
and modify without affecting the original workflows.

### 4. Improved result presentation

I added dashboard summary cards, status badges,
reliability progress bars and collapsible input sections.

These changes make important information easier to
identify and reduce unnecessary scrolling.

### Before and after

| Metric | Before | After |
|---|---:|---:|
| Original tests passing | 62 | 300 |
| Original tests failing | 238 | 0 |
| Additional tests | 0 | 32 |
| Total passing tests | 62 | 332 |
| Purchasing strategies | 1 | 3 |
| Input method | Manual CSV | Structured forms |
| Stock-aware optimization | Not available | Available |
| Budget checking | Not available | Available |

I did not perform execution-time or memory benchmarks,
so I cannot claim any measured performance improvement.

### 5. Multi-Supplier Purchase Optimization

I implemented a dynamic programming algorithm to find
the minimum-cost purchasing combination across suppliers.

Unlike selecting suppliers based only on unit price,
the optimizer also considers delivery charges and
available stock.

It reuses the existing quote function instead of
duplicating the delivered-cost calculation.

The required quantity is limited to 500 units and
the optimizer supports up to 50 eligible suppliers
to keep the computation manageable.

Example:

- Cheapest feasible single-supplier cost: Rs. 110
- Optimized purchasing cost: Rs. 106
- Savings: Rs. 4

This is an improvement in purchasing cost, not a
measured improvement in program execution time.

## Considered but not implemented

- Using React for the frontend, but vanilla JavaScript
  was sufficient and avoided additional dependencies.

- Using FastAPI instead of the existing Python server,
  but the existing server met the project requirements.

- Adding a database to store supplier and order history,
  but permanent storage was outside the current scope.

- Using machine learning for supplier recommendations,
  but a simple rule-based algorithm was easier to
  understand, test and explain.

- A greedy approach that selects suppliers based on the
  lowest unit price. I did not use this because it may
  produce incorrect results when delivery charges and
  stock limitations are involved.

## Future improvements

With more time, I would consider:

- Adding a database to store supplier and order history.
- Allowing users to customize cost and reliability weights.
- Exporting procurement reports as CSV or PDF.
- Adding search and filtering for suppliers and orders.
- Adding automated reminders for overdue orders.
- Adding automated browser tests for frontend interactions.
- Measuring performance with larger datasets.
- Improving recommendations by considering the number
  of completed orders behind each reliability percentage.
- Optimize the algorithm for larger purchase quantities.
- Support suppliers offering bulk purchase discounts.
- Support purchases involving multiple different products.
- Consider delivery time alongside cost and reliability.