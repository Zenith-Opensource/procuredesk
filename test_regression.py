"""Regression tests added while fixing the three assigned issues."""
import unittest

from workflows import quote


class QuoteRegressionTests(unittest.TestCase):
    """Issue 1: delivered cost must add the delivery charge once per order."""

    def test_delivery_charge_is_included(self):
        # The original defect: freight was dropped entirely.
        self.assertEqual(quote(4, 250, 175), 1175)

    def test_delivery_charge_is_added_once_not_per_unit(self):
        # Guards the wrong fix: units * (price + freight) would give 1700.
        self.assertEqual(quote(4, 250, 175), 4 * 250 + 175)

    def test_zero_delivery_is_still_valid(self):
        # Control: free delivery must keep working after the fix.
        self.assertEqual(quote(4, 250, 0), 1000)


if __name__ == "__main__":
    unittest.main()