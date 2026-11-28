import unittest
import workflows


class MyRegressionTests(unittest.TestCase):

    def test_quote_includes_freight(self):
        self.assertEqual(workflows.quote(2, 251, 99), 601)




    
    def test_quote_with_different_values(self):
    
        self.assertEqual(workflows.quote(4, 100, 50), 450)


    def test_late_order_with_outstanding_quantity(self):
        self.assertEqual(workflows.late(13, 12, 3, True), True)

    def test_inactive_order_is_not_late(self):
        self.assertEqual(workflows.late(13, 12, 3, False), False)

    def test_reliability_ignores_pending(self):
        self.assertEqual(workflows.reliability(3, 4, 2), 75.0)

    def test_reliability_rounding(self):
        self.assertEqual(workflows.reliability(2, 3, 5), 66.7)

    def test_reliability_no_completed_orders(self):
        self.assertEqual(workflows.reliability(0, 0, 3), None)        
if __name__ == "__main__":
    unittest.main()