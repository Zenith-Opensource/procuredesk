import unittest
import workflows


class MyRegressionTests(unittest.TestCase):

    def test_quote_includes_freight(self):
        self.assertEqual(workflows.quote(10, 100, 200), 1200)

    def test_due_today_is_not_late(self):
        self.assertFalse(workflows.late(11, 11, 4, True))

    def test_inactive_order_is_not_late(self):
        self.assertFalse(workflows.late(13, 12, 4, False))

    def test_no_remaining_units_is_not_late(self):
        self.assertFalse(workflows.late(13, 12, 0, True))

    def test_completed_orders_only(self):
        self.assertEqual(workflows.reliability(3, 4, 2), 75.0)

    def test_no_completed_orders(self):
        self.assertIsNone(workflows.reliability(0, 0, 5))


if __name__ == "__main__":
    unittest.main()