"""Regression and boundary tests for ProcureDesk workflows and product evaluation."""

import csv
from io import StringIO
import unittest

import product
import workflows


class QuoteRegressionTests(unittest.TestCase):
    def test_campus_shop_comparison_favors_free_delivery(self):
        supplier_a = workflows.quote(10, 100, 200)
        supplier_b = workflows.quote(10, 110, 0)
        self.assertEqual(supplier_a, 1200)
        self.assertEqual(supplier_b, 1100)
        self.assertLess(supplier_b, supplier_a)

    def test_zero_freight_is_valid(self):
        self.assertEqual(workflows.quote(3, 425, 0), 1275)

    def test_freight_is_added_once_per_order(self):
        self.assertEqual(workflows.quote(5, 200, 75), 1075)

    def test_zero_units_still_includes_order_freight(self):
        self.assertEqual(workflows.quote(0, 500, 150), 150)


class LateRegressionTests(unittest.TestCase):
    def test_due_today_is_not_overdue(self):
        self.assertFalse(workflows.late(12, 12, 4, True))

    def test_before_due_day_is_not_overdue(self):
        self.assertFalse(workflows.late(11, 12, 4, True))

    def test_past_due_with_remaining_units_and_active_is_overdue(self):
        self.assertTrue(workflows.late(13, 12, 4, True))

    def test_completed_order_past_due_is_not_overdue(self):
        self.assertFalse(workflows.late(13, 12, 0, True))

    def test_inactive_order_past_due_is_not_overdue(self):
        self.assertFalse(workflows.late(15, 12, 4, False))

    def test_inactive_and_completed_past_due_is_not_overdue(self):
        self.assertFalse(workflows.late(20, 10, 0, False))


class ReliabilityRegressionTests(unittest.TestCase):
    def test_pending_orders_do_not_reduce_completed_rate(self):
        self.assertEqual(workflows.reliability(3, 4, 2), 75.0)
        self.assertEqual(workflows.reliability(3, 4, 99), 75.0)

    def test_no_completed_orders_returns_none_even_with_pending(self):
        self.assertIsNone(workflows.reliability(0, 0, 8))
        self.assertIsNone(workflows.reliability(0, 0, 0))

    def test_rounds_to_one_decimal_place(self):
        self.assertEqual(workflows.reliability(2, 3, 5), 66.7)
        self.assertEqual(workflows.reliability(1, 3, 0), 33.3)

    def test_all_late_or_all_on_time_completed_orders(self):
        self.assertEqual(workflows.reliability(0, 4, 2), 0.0)
        self.assertEqual(workflows.reliability(4, 4, 2), 100.0)


class ProductEvaluationRegressionTests(unittest.TestCase):
    def test_starter_fields_end_to_end(self):
        datasets = {
            key: list(csv.reader(StringIO(example), strict=True))
            for key, _, _, example in product.FIELDS
        }
        sections = product.evaluate(datasets)

        self.assertEqual(
            sections[0][2],
            [("B", 10, 110, 0, 1100), ("A", 10, 100, 200, 1200)],
        )
        self.assertEqual(sections[1][2], [("PO-17", "No"), ("PO-18", "Yes")])
        self.assertEqual(
            sections[2][2],
            [("A", "75.0%"), ("B", "No completed orders")],
        )

    def test_on_time_exceeding_completed_raises_value_error(self):
        datasets = {
            "quotes": [["A", "10", "100", "0"]],
            "orders": [["PO-1", "12", "12", "1", "yes"]],
            "history": [["A", "5", "4", "1"]],
        }
        with self.assertRaises(ValueError):
            product.evaluate(datasets)


if __name__ == "__main__":
    unittest.main()
