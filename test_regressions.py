import unittest
import workflows


class RegressionTests(unittest.TestCase):
    def test_late_order_due_today_is_not_late(self):
        # An active order with items remaining is still on time when due today.
        self.assertFalse(workflows.late(10, 10, 1, True))

    def test_pending_orders_do_not_change_reliability(self):
        # Reliability is based on completed orders only.
        self.assertEqual(workflows.reliability(3, 4, 2), 75.0)