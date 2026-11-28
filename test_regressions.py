import tempfile
import unittest
from pathlib import Path

import product
import workflows


class WorkflowBoundaryTests(unittest.TestCase):
    def test_quote_zero_freight_and_once_per_order(self):
        self.assertEqual(workflows.quote(3, 425, 0), 1275)
        self.assertEqual(workflows.quote(10, 100, 200), 1200)
        self.assertEqual(workflows.quote(0, 500, 150), 150)

    def test_late_boundaries(self):
        # Due today is not overdue
        self.assertFalse(workflows.late(12, 12, 4, True))
        # Past due, but no units remaining
        self.assertFalse(workflows.late(13, 12, 0, True))
        # Past due with units remaining, but closed/inactive
        self.assertFalse(workflows.late(13, 12, 4, False))
        # Strictly after due day, active, and units remaining
        self.assertTrue(workflows.late(13, 12, 1, True))

    def test_reliability_boundaries(self):
        # Pending orders alone cannot produce a completed-order rate
        self.assertIsNone(workflows.reliability(0, 0, 8))
        # Pending orders are excluded from the denominator
        self.assertEqual(workflows.reliability(3, 4, 10), 75.0)
        # Rounded to one decimal place
        self.assertEqual(workflows.reliability(2, 3, 5), 66.7)


class FeatureRegressionTests(unittest.TestCase):
    def test_evaluate_shows_arithmetic_preferred_and_units_outstanding(self):
        data = {
            'quotes': [['A', '10', '100', '200'], ['B', '10', '110', '0']],
            'orders': [['PO-17', '12', '12', '4', 'yes'], ['PO-18', '12', '11', '4', 'yes']],
            'history': [['A', '3', '4', '2'], ['B', '0', '0', '3']],
        }
        tables = product.evaluate(data)
        ranking_rows = tables[0][2]
        order_rows = tables[1][2]

        self.assertEqual(ranking_rows[0], ('B', '10 x 110 + 0', 1100, 'Preferred'))
        self.assertEqual(ranking_rows[1], ('A', '10 x 100 + 200', 1200, ''))
        self.assertEqual(order_rows, [('PO-17', 4, 'No'), ('PO-18', 4, 'Yes')])

    def test_decision_log_normal_save_and_reload(self):
        with tempfile.TemporaryDirectory() as tmp:
            log_path = Path(tmp) / 'decisions.json'
            self.assertEqual(product.load_decisions(log_path), [])

            product.record_decision(' A ', ' 75.0% on-time vs no history for B ', log_path)
            saved = product.load_decisions(log_path)
            self.assertEqual(
                saved,
                [{'supplier': 'A', 'reason': '75.0% on-time vs no history for B'}],
            )

    def test_decision_log_rejects_blank_or_overlong_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            log_path = Path(tmp) / 'decisions.json'

            with self.assertRaises(ValueError):
                product.record_decision('   ', 'Lower risk', log_path)
            with self.assertRaises(ValueError):
                product.record_decision('A', '   ', log_path)
            with self.assertRaises(ValueError):
                product.record_decision('A', 'x' * 201, log_path)

            # Nothing should have been written on invalid input
            self.assertEqual(product.load_decisions(log_path), [])


if __name__ == '__main__':
    unittest.main()