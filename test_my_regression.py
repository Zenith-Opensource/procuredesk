import unittest
import workflows


class MyRegressionTests(unittest.TestCase):

    # --- Quote Calculation Tests: (qty * price) + freight ---
    def test_quote_includes_freight(self):
        # Verifies freight (99) is added to item total (2 * 251 = 502) -> 601
        self.assertEqual(workflows.quote(2, 251, 99), 601)

    def test_quote_with_different_values(self):
        # Verifies formula holds with different inputs: (4 * 100) + 50 -> 450
        self.assertEqual(workflows.quote(4, 100, 50), 450)

    # --- Late Order Detection Tests: (current_day, due_day, remaining_qty, is_active) ---
    def test_late_order_with_outstanding_quantity(self):
        # Past due (13 > 12), items still owed (3), and active (True) -> Late (True)
        self.assertEqual(workflows.late(13, 12, 3, True), True)

    def test_inactive_order_is_not_late(self):
        # Past due with items owed, but order is inactive (False) -> Not late (False)
        self.assertEqual(workflows.late(13, 12, 3, False), False)

    # --- Reliability Score Tests: (on_time / completed) * 100 ---
    def test_reliability_ignores_pending(self):
        # Ignores the 2 pending orders; calculates (3 / 4) * 100 -> 75.0
        self.assertEqual(workflows.reliability(3, 4, 2), 75.0)

    def test_reliability_rounding(self):
        # Rounds repeating decimal (2 / 3) * 100 to 1 decimal place -> 66.7
        self.assertEqual(workflows.reliability(2, 3, 5), 66.7)

    def test_reliability_no_completed_orders(self):
        # Prevents ZeroDivisionError when completed orders = 0 -> returns None
        self.assertEqual(workflows.reliability(0, 0, 3), None)


# Runs all test methods above when this script is executed directly
if __name__ == "__main__":
    unittest.main()