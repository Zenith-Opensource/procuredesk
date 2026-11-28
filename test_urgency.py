import unittest

import app
from product import evaluate
from urgency import days_overdue, urgency_label


class UrgencyTests(unittest.TestCase):
    def test_normal_overdue_order(self):
        days = days_overdue(15, 10, 2, True)
        self.assertEqual(days, 5)
        self.assertEqual(urgency_label(days), "Medium")

    def test_due_today_is_on_track(self):
        days = days_overdue(10, 10, 2, True)
        self.assertEqual(days, 0)
        self.assertEqual(urgency_label(days), "On track")

    def test_urgency_level_boundaries(self):
        self.assertEqual(urgency_label(3), "Low")
        self.assertEqual(urgency_label(4), "Medium")
        self.assertEqual(urgency_label(8), "High")

    def test_inactive_or_fulfilled_order_is_on_track(self):
        self.assertEqual(days_overdue(15, 10, 2, False), 0)
        self.assertEqual(days_overdue(15, 10, 0, True), 0)
        self.assertEqual(urgency_label(0), "On track")

    def test_order_table_and_dashboard_include_urgency(self):
        data = {
            "quotes": [["A", "1", "100", "0"]],
            "orders": [["PO-1", "15", "10", "2", "yes"]],
            "history": [["A", "1", "1", "0"]],
        }
        order_table = evaluate(data)[1]
        self.assertEqual(order_table[1], ["Order", "Overdue?", "Days overdue", "Urgency"])
        self.assertEqual(order_table[2], [("PO-1", "Yes", 5, "Medium")])

        page = app.render({
            "quotes": "A,1,100,0",
            "orders": "PO-1,15,10,2,yes",
            "history": "A,1,1,0",
        })
        self.assertIn("<th>Days overdue</th>", page)
        self.assertIn('<span class="urgency urgency-medium">Medium</span>', page)


if __name__ == "__main__":
    unittest.main()
