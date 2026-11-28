import unittest
from workflows import quote, late

class RegressionTests(unittest.TestCase):

    def test_quote_single_unit_with_freight(self):
        self.assertEqual(quote(1, 275, 450), 725)

    def test_late_on_due_day(self):
        self.assertFalse(late(25, 25, 7, True))

    def test_late_completed_order(self):
        self.assertFalse(late(26, 25, 0, True))

    def test_late_inactive_order(self):
        self.assertFalse(late(26, 25, 7, False))

    def test_late_overdue_active_order(self):
        self.assertTrue(late(26, 25, 7, True))

if __name__ == "__main__":
    unittest.main()