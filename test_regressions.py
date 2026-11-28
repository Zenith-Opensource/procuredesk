"""Regression tests for ProcureDesk bug fixes, product integration, and Decision Journal."""

import csv
from io import StringIO
from pathlib import Path
import tempfile
import threading
import unittest
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from http.server import HTTPServer

import app
import journal
import product
import workflows


class WorkflowRegressionTests(unittest.TestCase):
    """Boundary and scenario regressions for the three fixed workflows."""

    def test_quote_buyer_walkthrough_ranks_b_before_a(self):
        supplier_a = workflows.quote(10, 100, 200)
        supplier_b = workflows.quote(10, 110, 0)
        self.assertEqual(supplier_a, 1200)
        self.assertEqual(supplier_b, 1100)
        self.assertLess(supplier_b, supplier_a)

    def test_quote_zero_freight_flips_ranking_to_a(self):
        supplier_a = workflows.quote(10, 100, 0)
        supplier_b = workflows.quote(10, 110, 0)
        self.assertEqual(supplier_a, 1000)
        self.assertLess(supplier_a, supplier_b)

    def test_quote_zero_units_and_large_order(self):
        self.assertEqual(workflows.quote(3, 425, 0), 1275)
        self.assertEqual(workflows.quote(0, 100, 200), 200)
        self.assertEqual(workflows.quote(500, 12500, 3500), 6253500)

    def test_late_boundary_conditions(self):
        # Due today with outstanding units and active -> NOT overdue
        self.assertFalse(workflows.late(12, 12, 4, True))
        # Past due with outstanding units and active -> overdue
        self.assertTrue(workflows.late(12, 11, 4, True))
        # Past due but fully delivered -> NOT overdue
        self.assertFalse(workflows.late(13, 12, 0, True))
        # Past due with remaining units but inactive/closed -> NOT overdue
        self.assertFalse(workflows.late(15, 12, 4, False))
        # Before due day -> NOT overdue
        self.assertFalse(workflows.late(10, 12, 4, True))

    def test_reliability_excludes_pending_and_handles_zero_completed(self):
        self.assertEqual(workflows.reliability(3, 4, 2), 75.0)
        self.assertIsNone(workflows.reliability(0, 0, 8))
        self.assertIsNone(workflows.reliability(0, 0, 0))
        self.assertEqual(workflows.reliability(2, 3, 10), 66.7)
        self.assertEqual(workflows.reliability(0, 4, 3), 0.0)
        self.assertEqual(workflows.reliability(5, 5, 1), 100.0)


class ProductDashboardTests(unittest.TestCase):
    """Integration tests for product.evaluate_dashboard and input validation."""

    def _parse_example(self, quotes_csv, orders_csv, history_csv):
        return {
            "quotes": list(csv.reader(StringIO(quotes_csv), strict=True)),
            "orders": list(csv.reader(StringIO(orders_csv), strict=True)),
            "history": list(csv.reader(StringIO(history_csv), strict=True)),
        }

    def test_starter_dashboard_output(self):
        data = self._parse_example(
            "A,10,100,200\nB,10,110,0",
            "PO-17,12,12,4,yes\nPO-18,12,11,4,yes",
            "A,3,4,2\nB,0,0,3",
        )
        dash = product.evaluate_dashboard(data)
        self.assertEqual(dash["cheapest_supplier"], "B")
        self.assertEqual(dash["lowest_total"], 1100)
        self.assertEqual(dash["ranked_quotes"][0]["arithmetic"], "10 × 110 + 0 = 1,100")
        self.assertEqual(dash["ranked_quotes"][1]["arithmetic"], "10 × 100 + 200 = 1,200")
        self.assertEqual(len(dash["overdue_items"]), 1)
        self.assertEqual(dash["overdue_items"][0]["order"], "PO-18")
        self.assertEqual(dash["due_today_count"], 1)
        self.assertEqual(dash["reliability_map"]["A"], "75.0%")
        self.assertEqual(dash["reliability_map"]["B"], "No completed orders")

    def test_rejects_on_time_greater_than_completed(self):
        data = self._parse_example(
            "A,10,100,0",
            "PO-17,12,12,4,yes",
            "A,5,4,1",
        )
        with self.assertRaises(ValueError):
            product.evaluate_dashboard(data)


class DecisionJournalTests(unittest.TestCase):
    """Unit and persistence tests for the Supplier Decision Journal feature."""

    def test_record_and_reload_reliable_over_cheapest(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            jpath = Path(tmpdir) / "decision_journal.jsonl"
            entry = journal.record_decision(
                selected_supplier="A",
                quoted_cost="1200",
                supplier_reliability="75.0%",
                reason="Selected A (+100 paise) because 75.0% on-time record avoids stockout.",
                compared_supplier="B",
                cheapest_cost="1100",
                path=jpath,
            )
            loaded = journal.load_decisions(jpath)
            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0]["id"], entry["id"])
            self.assertEqual(loaded[0]["selected_supplier"], "A")
            self.assertEqual(loaded[0]["quoted_cost"], 1200)
            self.assertEqual(loaded[0]["supplier_reliability"], 75.0)
            self.assertEqual(loaded[0]["compared_supplier"], "B")
            self.assertEqual(loaded[0]["cheapest_cost"], 1100)

    def test_no_completed_orders_reliability_and_delete(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            jpath = Path(tmpdir) / "decision_journal.jsonl"
            first = journal.record_decision(
                selected_supplier="B",
                quoted_cost="1,100",
                supplier_reliability="No completed orders",
                reason="Lowest quote for low-risk stationery replenishment.",
                path=jpath,
            )
            second = journal.record_decision(
                selected_supplier="C",
                quoted_cost="1300",
                supplier_reliability="90",
                reason="Backup supplier chosen for urgent campus delivery.",
                path=jpath,
            )
            loaded = journal.load_decisions(jpath)
            self.assertEqual([e["selected_supplier"] for e in loaded], ["C", "B"])
            self.assertIsNone(loaded[1]["supplier_reliability"])

            self.assertTrue(journal.delete_decision(first["id"], path=jpath))
            self.assertFalse(journal.delete_decision("missing-id", path=jpath))
            remaining = journal.load_decisions(jpath)
            self.assertEqual([e["id"] for e in remaining], [second["id"]])

    def test_validation_rejects_invalid_and_empty_inputs(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            jpath = Path(tmpdir) / "decision_journal.jsonl"
            invalid_cases = [
                ("", "1200", "75.0", "Valid reason here"),
                ("A", "-10", "75.0", "Valid reason here"),
                ("A", "abc", "75.0", "Valid reason here"),
                ("A", "1200", "105", "Valid reason here"),
                ("A", "1200", "-1", "Valid reason here"),
                ("A", "1200", "", "Valid reason here"),
                ("A", "1200", "75.0", "   "),
                ("A", "1200", "75.0", "ok"),
            ]
            for supplier, cost, rel, reason in invalid_cases:
                with self.assertRaises(ValueError):
                    journal.record_decision(supplier, cost, rel, reason, path=jpath)
            self.assertEqual(journal.load_decisions(jpath), [])

    def test_corrupted_jsonl_line_is_ignored_gracefully(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            jpath = Path(tmpdir) / "decision_journal.jsonl"
            jpath.write_text('{"bad json\n', encoding="utf-8")
            self.assertEqual(journal.load_decisions(jpath), [])


class WebServerIntegrationTests(unittest.TestCase):
    """End-to-end HTTP tests against the local ProcureDesk web server."""

    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.journal_path = Path(self.tmpdir.name) / "decision_journal.jsonl"

        class TestHandler(app.Handler):
            journal_path = self.journal_path

            def log_message(self, format, *args):
                return

        self.server = HTTPServer(("127.0.0.1", 0), TestHandler)
        self.port = self.server.server_port
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.tmpdir.cleanup()

    def test_get_and_post_workflows_and_journal(self):
        base_url = f"http://127.0.0.1:{self.port}"
        with urlopen(base_url + "/") as resp:
            self.assertEqual(resp.status, 200)
            body = resp.read().decode("utf-8")
            self.assertIn("Preferred: B (1,100 paise)", body)
            self.assertIn("OVERDUE — follow up (4 units)", body)
            self.assertIn("Due today — still on time", body)
            self.assertIn("75.0%", body)
            self.assertIn("No completed orders", body)
            self.assertIn("No supplier decisions recorded yet", body)

        # POST updated quote (A delivery changed 200 -> 0)
        payload = urlencode(
            {
                "action": "evaluate",
                "quotes": "A,10,100,0\nB,10,110,0",
                "orders": "PO-17,12,12,4,yes\nPO-18,12,11,4,yes",
                "history": "A,3,4,2\nB,0,0,3",
            }
        ).encode("utf-8")
        req = Request(base_url + "/", data=payload, method="POST")
        with urlopen(req) as resp:
            body = resp.read().decode("utf-8")
            self.assertIn("Preferred: A (1,000 paise)", body)

        # POST valid decision journal entry
        journal_payload = urlencode(
            {
                "action": "add_decision",
                "quotes": "A,10,100,200\nB,10,110,0",
                "orders": "PO-17,12,12,4,yes\nPO-18,12,11,4,yes",
                "history": "A,3,4,2\nB,0,0,3",
                "selected_supplier": "A",
                "quoted_cost": "1200",
                "supplier_reliability": "75.0%",
                "compared_supplier": "B",
                "cheapest_cost": "1100",
                "reason": "Worth +100 paise for proven 75.0% on-time delivery.",
            }
        ).encode("utf-8")
        req = Request(base_url + "/", data=journal_payload, method="POST")
        with urlopen(req) as resp:
            body = resp.read().decode("utf-8")
            self.assertIn("Saved decision for supplier A (1,200 paise).", body)
            self.assertIn("Worth +100 paise for proven 75.0% on-time delivery.", body)

        # POST invalid decision journal entry shows alert without crashing
        bad_payload = urlencode(
            {
                "action": "add_decision",
                "selected_supplier": "A",
                "quoted_cost": "-5",
                "supplier_reliability": "75.0",
                "reason": "Short",
            }
        ).encode("utf-8")
        req = Request(base_url + "/", data=bad_payload, method="POST")
        with urlopen(req) as resp:
            body = resp.read().decode("utf-8")
            self.assertIn("Quoted delivered cost cannot be negative.", body)


if __name__ == "__main__":
    unittest.main()
