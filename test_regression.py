import unittest
from workflows import quote, late, reliability

class RegressionTests(unittest.TestCase):

    def test_quote_single_unit_with_freight(self):
        self.assertEqual(quote(1, 275, 450), 725)

    def test_late_on_due_day(self):
        self.assertFalse(late(25, 25, 7, True))

    def test_late_completed_order(self):
        self.assertFalse(late(26, 25, 0, True))

    def test_late_inactive_order(self):
        self.assertFalse(late(26, 25, 7, False))

    def test_late_overdue_active_order(self):
        self.assertTrue(late(26, 25, 7, True))

    def test_reliability_pending_excluded(self):
        self.assertEqual(reliability(7, 8, 12), 87.5)

    def test_reliability_no_completed_orders(self):
        self.assertIsNone(reliability(0, 0, 15))

    def test_reliability_rounding(self):
        self.assertEqual(reliability(5, 6, 3), 83.3)

    def test_reliability_zero_on_time(self):
        self.assertEqual(reliability(0, 7, 3), 0.0)

if __name__ == "__main__":
    unittest.main()