import unittest
from recommendation import cost_score, balanced_score, recommend_supplier


class RecommendationTests(unittest.TestCase):

    def setUp(self):
        self.suppliers = [
            {"name": "A", "cost": 1000, "reliability": 40},
            {"name": "B", "cost": 1100, "reliability": 98},
            {"name": "C", "cost": 1400, "reliability": 85}
        ]

    def test_cost_strategy(self):
        result = recommend_supplier(self.suppliers, "cost")
        self.assertEqual(result["name"], "A")

    def test_reliability_strategy(self):
        result = recommend_supplier(self.suppliers, "reliability")
        self.assertEqual(result["name"], "B")

    def test_balanced_strategy(self):
        result = recommend_supplier(self.suppliers, "balanced")
        self.assertEqual(result["name"], "B")

    def test_unknown_reliability(self):
        suppliers = [
            {"name": "A", "cost": 1000, "reliability": None}
        ]
        self.assertIsNone(recommend_supplier(suppliers, "balanced"))

    def test_empty_suppliers(self):
        self.assertIsNone(recommend_supplier([]))

    def test_zero_cost(self):
        self.assertEqual(cost_score(0, 0), 100.0)

    def test_equal_reliability(self):
        suppliers = [
            {"name": "A", "cost": 1500, "reliability": 90},
            {"name": "B", "cost": 1000, "reliability": 90}
        ]
        result = recommend_supplier(suppliers, "reliability")
        self.assertEqual(result["name"], "B")

    def test_balanced_score(self):
        self.assertAlmostEqual(balanced_score(1100, 1000, 98), 94.45, places=2)

    def test_invalid_strategy(self):
        with self.assertRaises(ValueError):
            recommend_supplier(self.suppliers, "invalid")


if __name__ == "__main__":
    unittest.main()