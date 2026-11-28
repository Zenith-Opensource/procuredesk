# Checks that the supplier workflow fixes keep following the assignment rules.

import unittest
import workflows
import product


class RegressionTests(unittest.TestCase):
    def test_late_order_due_today_is_not_late(self):
        # An active order with items remaining is still on time when due today.
        self.assertFalse(workflows.late(10, 10, 1, True))

    def test_pending_orders_do_not_change_reliability(self):
        # Reliability is based on completed orders only.
        self.assertEqual(workflows.reliability(3, 4, 2), 75.0)

    def test_quote_adds_delivery_once(self):
        # Delivery is charged once for the whole order.
        self.assertEqual(workflows.quote(10, 100, 200), 1200)

    def test_buyer_reason_appears_in_results(self):
        # The buyer's note should appear in the results.
        data = {
            'quotes': [['A', '10', '100', '200']],
            'orders': [['PO-17', '12', '12', '4', 'yes']],
            'history': [['A', '3', '4', '2']],
            'decision': [['I chose A because it is reliable']]
        }
        results = product.evaluate(data)
        self.assertEqual(
            results[-1][2],
            [('I chose A because it is reliable',)]
        )



