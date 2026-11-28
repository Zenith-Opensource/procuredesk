import unittest

import workflows


class ProcureDeskRegressionTests(unittest.TestCase):
    def test_quote_freight_added_once(self):
        self.assertEqual(workflows.quote(10, 100, 200), 1200)

    def test_quote_zero_freight(self):
        self.assertEqual(workflows.quote(10, 110, 0), 1100)

    def test_late_due_day_is_not_overdue(self):
        self.assertFalse(workflows.late(17, 17, 4, True))

    def test_late_day_after_due_is_overdue(self):
        self.assertTrue(workflows.late(18, 17, 4, True))

    def test_late_inactive_is_not_overdue(self):
        self.assertFalse(workflows.late(20, 17, 4, False))

    def test_late_zero_remaining_is_not_overdue(self):
        self.assertFalse(workflows.late(20, 17, 0, True))

    def test_reliability_no_completed_orders_is_none(self):
        self.assertIsNone(workflows.reliability(0, 0, 8))

    def test_reliability_pending_not_in_denominator(self):
        self.assertEqual(workflows.reliability(3, 4, 2), 75.0)

    def test_reliability_all_completed_on_time(self):
        self.assertEqual(workflows.reliability(6, 6, 9), 100.0)

    def test_reliability_none_completed_on_time(self):
        self.assertEqual(workflows.reliability(0, 5, 12), 0.0)


class AdditionalRegressionTests(unittest.TestCase):
    def test_quote_quantity_one(self):
        self.assertEqual(workflows.quote(1, 425, 99), 524)

    def test_quote_freight_added_once_for_two_units(self):
        self.assertEqual(workflows.quote(2, 251, 99), 601)

    def test_late_negative_remaining_is_not_overdue(self):
        self.assertFalse(workflows.late(20, 17, -1, True))

if __name__ == "__main__":
    unittest.main()
