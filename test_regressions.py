"""Regression tests covering normal and boundary cases for ProcureDesk workflows."""

import tempfile
import unittest
from html import escape
from pathlib import Path

import app
import product
import workflows


class WorkflowRegressionTests(unittest.TestCase):
    """Verify fixed contracts and boundary conditions for quote, late, and reliability."""

    def test_quote_adds_once_per_order_freight(self):
        self.assertEqual(workflows.quote(10, 100, 200), 1200)

    def test_quote_zero_freight_and_zero_units_boundaries(self):
        self.assertEqual(workflows.quote(10, 110, 0), 1100)
        self.assertEqual(workflows.quote(0, 500, 150), 150)

    def test_late_strictly_after_due_active_with_remaining(self):
        self.assertTrue(workflows.late(13, 12, 4, True))

    def test_late_boundary_cases_return_false(self):
        # On the due day itself (not strictly after)
        self.assertFalse(workflows.late(12, 12, 4, True))
        # Before the due day
        self.assertFalse(workflows.late(11, 12, 4, True))
        # Past due, active, but zero remaining units
        self.assertFalse(workflows.late(15, 12, 0, True))
        # Past due, remaining > 0, but inactive order
        self.assertFalse(workflows.late(15, 12, 4, False))

    def test_reliability_excludes_pending_and_rounds_to_one_decimal(self):
        self.assertEqual(workflows.reliability(2, 3, 10), 66.7)
        self.assertEqual(workflows.reliability(3, 4, 2), 75.0)
        self.assertEqual(workflows.reliability(0, 4, 5), 0.0)

    def test_reliability_returns_none_when_no_completed_orders(self):
        self.assertIsNone(workflows.reliability(0, 0, 0))
        self.assertIsNone(workflows.reliability(0, 0, 7))


class ProductEvaluationRegressionTests(unittest.TestCase):
    """Verify end-to-end table evaluation in product.evaluate."""

    def test_evaluate_ranks_quotes_flags_overdue_and_formats_reliability(self):
        datasets = {
            "quotes": [
                ["Alpha", "10", "110", "0"],
                ["Beta", "10", "100", "50"],
            ],
            "orders": [
                ["PO-101", "12", "12", "4", "yes"],
                ["PO-102", "13", "12", "4", "yes"],
                ["PO-103", "13", "12", "0", "yes"],
                ["PO-104", "13", "12", "4", "no"],
            ],
            "history": [
                ["Alpha", "3", "4", "9"],
                ["Beta", "0", "0", "3"],
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            tables = product.evaluate(datasets, log_path=Path(tmp) / "decisions.json")
        quote_title, _, quote_rows = tables[0]
        order_title, _, order_rows = tables[1]
        history_title, _, history_rows = tables[2]

        self.assertEqual(quote_title, "Quote ranking (lowest total first)")
        self.assertEqual(
            quote_rows,
            [
                ("Beta", 10, 100, 50, 1050),
                ("Alpha", 10, 110, 0, 1100),
            ],
        )

        self.assertEqual(order_title, "Order follow-up")
        self.assertEqual(
            order_rows,
            [
                ("PO-101", "No"),
                ("PO-102", "Yes"),
                ("PO-103", "No"),
                ("PO-104", "No"),
            ],
        )

        self.assertEqual(history_title, "Supplier reliability")
        self.assertEqual(
            history_rows,
            [
                ("Alpha", "75.0%"),
                ("Beta", "No completed orders"),
            ],
        )

    def test_evaluate_rejects_on_time_exceeding_completed(self):
        datasets = {
            "quotes": [["Alpha", "1", "100", "0"]],
            "orders": [["PO-1", "5", "4", "1", "yes"]],
            "history": [["Alpha", "5", "4", "0"]],
        }
        with self.assertRaises(ValueError):
            product.evaluate(datasets)


class DecisionLogRegressionTests(unittest.TestCase):
    """Verify saving, loading, and validating Buyer Decision Log entries."""

    def test_save_valid_decision_persists_and_renders_on_dashboard(self):
        with tempfile.TemporaryDirectory() as tmp:
            log_path = Path(tmp) / "decisions.json"
            reason = "Paid 100 paise extra for 95% on-time delivery"
            html = app.render(
                {"action": "save_decision", "supplier": "A", "reason": reason},
                log_path=log_path,
            )
            self.assertIn("Buyer decision log", html)
            self.assertIn(reason, html)
            saved = workflows.load_decisions(log_path)
            self.assertEqual(len(saved), 1)
            self.assertEqual(saved[0]["supplier"], "A")
            self.assertEqual(saved[0]["reason"], reason)

    def test_rejects_empty_reason_without_saving(self):
        with tempfile.TemporaryDirectory() as tmp:
            log_path = Path(tmp) / "decisions.json"
            html = app.render(
                {"action": "save_decision", "supplier": "A", "reason": "   "},
                log_path=log_path,
            )
            self.assertIn("Check your input", html)
            self.assertIn("Decision log: reason cannot be empty.", html)
            self.assertEqual(workflows.load_decisions(log_path), [])

    def test_rejects_blank_or_unknown_supplier_without_saving(self):
        with tempfile.TemporaryDirectory() as tmp:
            log_path = Path(tmp) / "decisions.json"
            for bad_supplier, expected_msg in (
                ("", "Decision log: supplier cannot be blank."),
                ("UnknownCo", "Decision log: unknown supplier 'UnknownCo'."),
            ):
                page = app.render(
                    {"action": "save_decision", "supplier": bad_supplier, "reason": "Fastest delivery"},
                    log_path=log_path,
                )
                self.assertIn("Check your input", page)
                self.assertIn(escape(expected_msg), page)
            self.assertEqual(workflows.load_decisions(log_path), [])


if __name__ == "__main__":
    unittest.main()
