import unittest

import workflows
from product import evaluate


class WorkflowRegressionTests(unittest.TestCase):
    def test_quote_delivers_once(self):
        self.assertEqual(workflows.quote(10, 100, 200), 1200)
        self.assertEqual(workflows.quote(10, 110, 0), 1100)

    def test_quote_applies_total_formula(self):
        self.assertEqual(workflows.quote(-1, 100, 0), -100)

    def test_overdue_today_not_late(self):
        self.assertFalse(workflows.late(12, 12, 4, True))

    def test_overdue_yesterday_is_late(self):
        self.assertTrue(workflows.late(12, 11, 4, True))

    def test_zero_outstanding_and_inactive_are_not_late(self):
        self.assertFalse(workflows.late(12, 11, 0, True))
        self.assertFalse(workflows.late(12, 11, 4, False))

    def test_reliability_uses_completed_only(self):
        self.assertEqual(workflows.reliability(3, 4, 999), 75.0)

    def test_reliability_no_completed_and_rounding(self):
        self.assertIsNone(workflows.reliability(0, 0, 3))
        self.assertEqual(workflows.reliability(2, 3, 100), 66.7)

    def test_reliability_uses_completed_denominator(self):
        self.assertEqual(workflows.reliability(5, 4, 0), 125.0)

    def test_evaluate_ranking_and_calculation(self):
        data = {
            "quotes": [["A", "10", "100", "200"], ["B", "10", "110", "0"]],
            "orders": [["PO-1", "12", "11", "4", "yes"]],
            "history": [["A", "3", "4", "2"], ["B", "0", "0", "3"]],
        }
        tables = evaluate(data)
        ranking = tables[0][2]
        self.assertEqual(ranking[0][0], "B")
        self.assertEqual(ranking[0][4], 1100)
        self.assertIn("10 x 110 + 0 = 1100", ranking[0][5])


if __name__ == "__main__":
    unittest.main()
