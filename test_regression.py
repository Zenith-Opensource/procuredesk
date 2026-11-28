import unittest
from workflows import quote

class RegressionTests(unittest.TestCase):

    def test_quote_single_unit_with_freight(self):
        self.assertEqual(quote(1, 275, 450), 725)

if __name__ == "__main__":
    unittest.main()