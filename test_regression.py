"""Regression tests added while fixing the three assigned issues."""
import unittest

from workflows import late, quote


class QuoteRegressionTests(unittest.TestCase):
    """Issue 1: delivered cost must add the delivery charge once per order."""

    def test_delivery_charge_is_included(self):
        # The original defect dropped freight entirely.
        self.assertEqual(quote(4, 250, 175), 1175)

    def test_delivery_charge_is_added_once_not_per_unit(self):
        # Guards the wrong fix: units * (price + freight) would give 1700.
        self.assertEqual(quote(4, 250, 175), 4 * 250 + 175)

    def test_zero_delivery_is_still_valid(self):
        # Control: free delivery worked before the fix and must still work.
        self.assertEqual(quote(4, 250, 0), 1000)


class LateRegressionTests(unittest.TestCase):
    """Issue 2: overdue only after the due day, while active and owing units."""

    def test_due_day_itself_is_not_overdue(self):
        # The boundary: the supplier still has the whole of the due day.
        self.assertFalse(late(30, 30, 5, True))

    def test_day_after_due_is_overdue(self):
        self.assertTrue(late(31, 30, 5, True))

    def test_delivered_order_is_not_overdue_even_after_the_due_day(self):
        # Control: nothing outstanding means nothing to chase.
        self.assertFalse(late(35, 30, 0, True))

    def test_inactive_order_is_not_overdue_even_after_the_due_day(self):
        # Control: a closed order is outside this report.
        self.assertFalse(late(35, 30, 5, False))


if __name__ == "__main__":
    unittest.main()