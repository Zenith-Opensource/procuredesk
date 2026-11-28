import unittest
from workflows import quote


class RegressionTests(unittest.TestCase):

    def test_quote_zero_freight(self):
        self.assertEqual(quote(3, 425, 0), 1275)

    def test_quote_zero_units(self):
        self.assertEqual(quote(0, 200, 50), 50)


if __name__ == "__main__":
    unittest.main()

import unittest
from workflows import quote, late

class RegressionTests(unittest.TestCase):

    def test_quote_zero_freight(self):
        self.assertEqual(quote(3, 425, 0), 1275)

    def test_quote_zero_units(self):
        self.assertEqual(quote(0, 200, 50), 50)

    def test_order_not_late_on_due_day(self):
        self.assertFalse(late(12, 12, 4, True))


if __name__ == "__main__":
    unittest.main()

import unittest
from workflows import quote, late, reliability
def test_reliability_pending_excluded(self):
    self.assertEqual(reliability(3, 4, 2), 75.0)
def test_reliability_no_completed_orders(self):
    self.assertIsNone(reliability(0, 0, 5))
if __name__ == "__main__":
    unittest.main()