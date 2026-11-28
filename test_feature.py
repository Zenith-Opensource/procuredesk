import unittest
from product import best_supplier


class BestSupplierTests(unittest.TestCase):
    def test_normal_case(self):
        ranking = [('B', 10, 110, 0, 1100), ('A', 10, 100, 200, 1200)]
        self.assertEqual(best_supplier(ranking), ('B', 1100, 100))

    def test_single_quote(self):
        ranking = [('A', 10, 100, 200, 1200)]
        self.assertEqual(best_supplier(ranking), ('A', 1200, None))

    def test_tie_picks_first_and_saves_zero(self):
        ranking = [('A', 1, 500, 0, 500), ('B', 1, 500, 0, 500)]
        self.assertEqual(best_supplier(ranking), ('A', 500, 0))


if __name__ == '__main__':
    unittest.main()
