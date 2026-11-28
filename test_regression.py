"""Regression tests added while fixing the three assigned issues and the feature."""
import unittest

from recommend import compare_cost_and_record
from workflows import late, quote, reliability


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


class ReliabilityRegressionTests(unittest.TestCase):
    """Issue 3: completed orders only, None when none are complete."""

    def test_pending_orders_are_excluded_from_the_rate(self):
        # Nine pending orders must not dilute three on-time of four completed.
        self.assertEqual(reliability(3, 4, 9), 75.0)

    def test_no_completed_orders_returns_none(self):
        # A supplier with only pending orders has no record to report yet.
        self.assertIsNone(reliability(0, 0, 8))

    def test_rate_is_rounded_to_one_decimal(self):
        self.assertEqual(reliability(1, 3, 0), 33.3)

    def test_every_completed_order_on_time_is_a_full_rate(self):
        self.assertEqual(reliability(5, 5, 7), 100.0)


class CostOfReliabilityTests(unittest.TestCase):
    """Feature: show what choosing the cheapest quote costs in delivery record."""

    def test_cheapest_quote_without_a_record_is_flagged(self):
        # The supplied example: B is cheaper but has never completed an order.
        rows = compare_cost_and_record([("A", 1200), ("B", 1100)],
                                       {"A": 75.0, "B": None})
        self.assertEqual([row[0] for row in rows], ["B", "A"])
        self.assertEqual(rows[0][4], "Lowest cost, but no completed orders yet")
        self.assertEqual(rows[1][2], 100)

    def test_cheapest_quote_with_the_best_record_needs_no_warning(self):
        rows = compare_cost_and_record([("A", 1200), ("B", 1100)],
                                       {"A": 40.0, "B": 90.0})
        self.assertEqual(rows[0][4], "Lowest cost and the best delivery record")

    def test_cheapest_quote_names_the_more_reliable_supplier(self):
        rows = compare_cost_and_record([("A", 1200), ("B", 1100)],
                                       {"A": 90.0, "B": 40.0})
        self.assertEqual(rows[0][4], "Lowest cost, but A delivers on time more often")

    def test_equal_totals_are_not_reported_as_costing_more(self):
        # Boundary: a zero price gap must not read as "Costs 0 paise more".
        rows = compare_cost_and_record([("A", 1100), ("B", 1100)],
                                       {"A": 90.0, "B": 50.0})
        self.assertEqual(rows[1][4], "Same cost at 50.0% on time")

    def test_no_quotes_returns_no_rows(self):
        # Boundary: an empty quote list must not raise.
        self.assertEqual(compare_cost_and_record([], {}), [])


if __name__ == "__main__":
    unittest.main()
