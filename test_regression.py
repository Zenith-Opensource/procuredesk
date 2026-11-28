"""Fresh boundary regressions for the three fixed workflows (inputs not used by the supplied tests)."""
import unittest

from workflows import late, quote, reliability


class QuoteRegression(unittest.TestCase):
    def test_freight_is_added_once_not_per_unit(self):
        self.assertEqual(quote(10, 100, 200), 1200)

    def test_zero_freight(self):
        self.assertEqual(quote(10, 110, 0), 1100)

    def test_zero_units_still_pays_freight(self):
        self.assertEqual(quote(0, 500, 75), 75)


class LateRegression(unittest.TestCase):
    def test_due_today_is_not_late(self):  # PO-17 in the guide
        self.assertFalse(late(12, 12, 4, True))

    def test_one_day_after_due_is_late(self):  # PO-18 in the guide
        self.assertTrue(late(12, 11, 4, True))

    def test_controls_after_due_day(self):
        self.assertFalse(late(40, 11, 4, False), 'inactive order')
        self.assertFalse(late(40, 11, 0, True), 'nothing outstanding')

    def test_before_due_is_not_late(self):
        self.assertFalse(late(5, 11, 4, True))


class ReliabilityRegression(unittest.TestCase):
    def test_pending_orders_are_ignored(self):
        self.assertEqual(reliability(3, 4, 2), 75.0)

    def test_only_pending_orders_returns_none(self):
        self.assertIsNone(reliability(0, 0, 8))

    def test_rounds_to_one_decimal(self):
        self.assertEqual(reliability(1, 6, 0), 16.7)


if __name__ == '__main__':
    unittest.main()