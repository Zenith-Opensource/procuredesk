# Approach

## Local setup
- Requires Python 3.9+.
- Start: `python3 app.py --port 8765`.
- Open `http://127.0.0.1:8765`.
- Test: `python3 -m unittest discover -v`.
- Optional CLI trace: `python3 demo.py`.

## Three fixes
1. **Delivered cost:** `quote(units, price, freight)` now returns `units * price + freight`. Freight is added once. Edge case: zero freight returns the item cost; quantity or freight must not be multiplied per item.
2. **Overdue:** `late(today, due, remaining, active)` requires `active`, `remaining > 0`, and `today > due`. Edge cases: due day is not overdue; zero/negative remaining and inactive orders are not overdue.
3. **Reliability:** `reliability(on_time, completed, pending)` returns `None` at zero completed orders and otherwise returns rounded `100 * on_time / completed`. Pending orders do not enter the denominator. Edge cases: no history and no on-time deliveries.

## Original feature
The browser highlights the lowest delivered-cost quote as **Preferred**, shows the exact arithmetic, sorts once from lowest cost, and uses bold green styling. It makes the required quote workflow easier to compare; all ranking is traced from `app.py` input to `product.evaluate()` to `workflows.quote()`.

## Required workflows in browser
1. Enter or keep the A/B supplier quotes, purchase orders, and delivery history.
2. Submit to render quote ranking, overdue active orders, and supplier reliability.
3. Use the default:
   - B: `10 x 110 + 0 = 1,100 paise` (expected; observed as first/preferred).
   - A: `10 x 100 + 200 = 1,200 paise` (expected; observed second).
4. Add/confirm an overdue row: `today 18`, `due 17`, `remaining 4`, `active yes`.
   - Expected/observed: overdue, follow-up `Call supplier`.
5. Confirm reliability: A `3/4` => `75.0%`; B `0/0` => `No completed orders`.

## Boundary demonstrations
- Quote: `2 x 251 + 99` => expected/observed `601 paise`.
- Overdue: today equal to due with remaining units => expected/observed `False`.
- Overdue: zero remaining or inactive => expected/observed `False`.
- Reliability: no completed orders but pending > 0 => expected/observed `None`.
