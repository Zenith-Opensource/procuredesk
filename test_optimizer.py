import unittest
from optimizer import optimize_order, plan_purchase


class OptimizerTests(unittest.TestCase):

    def setUp(self):
        self.suppliers = [
            {
                "name": "A",
                "price": 800,
                "freight": 5000,
                "stock": 60,
                "reliability": 95
            },
            {
                "name": "B",
                "price": 1000,
                "freight": 0,
                "stock": 100,
                "reliability": 90
            },
            {
                "name": "C",
                "price": 1200,
                "freight": 2000,
                "stock": 100,
                "reliability": 98
            }
        ]

    def test_optimal_split(self):
        result = optimize_order(self.suppliers, 100)

        self.assertEqual(result["total_cost"], 93000)
        self.assertEqual(result["allocations"], [
            {"supplier": "A", "units": 60, "cost": 53000},
            {"supplier": "B", "units": 40, "cost": 40000}
        ])

    def test_insufficient_stock(self):
        self.assertIsNone(optimize_order(self.suppliers, 300))

    def test_savings(self):
        result = plan_purchase(self.suppliers, 100)

        self.assertEqual(result["single_supplier_cost"], 100000)
        self.assertEqual(result["savings"], 7000)

    def test_budget_exceeded(self):
        result = plan_purchase(self.suppliers, 100, budget=90000)

        self.assertEqual(result["status"], "over_budget")
        self.assertEqual(result["budget_shortfall"], 3000)

    def test_budget_exact(self):
        result = plan_purchase(self.suppliers, 100, budget=93000)

        self.assertEqual(result["status"], "success")

    def test_minimum_reliability(self):
        result = plan_purchase(
            self.suppliers, 100, min_reliability=95
        )

        self.assertEqual(result["total_cost"], 103000)

    def test_no_eligible_suppliers(self):
        result = plan_purchase(
            self.suppliers, 100, min_reliability=99
        )

        self.assertEqual(result["status"], "unavailable")

    def test_unknown_reliability(self):
        suppliers = [
            {
                "name": "A",
                "price": 100,
                "freight": 0,
                "stock": 10,
                "reliability": None
            }
        ]

        result = plan_purchase(
            suppliers, 10, min_reliability=80
        )

        self.assertEqual(result["status"], "unavailable")

    def test_no_single_supplier_available(self):
        suppliers = [
            {"name": "A", "price": 100, "freight": 0, "stock": 5},
            {"name": "B", "price": 120, "freight": 0, "stock": 5}
        ]

        result = plan_purchase(suppliers, 10)

        self.assertEqual(result["total_cost"], 1100)
        self.assertIsNone(result["single_supplier_cost"])
        self.assertIsNone(result["savings"])

    def test_freight_applied_once(self):
        suppliers = [
            {"name": "A", "price": 100, "freight": 200, "stock": 10}
        ]

        result = optimize_order(suppliers, 10)

        self.assertEqual(result["total_cost"], 1200)

    def test_invalid_quantity(self):
        with self.assertRaises(ValueError):
            optimize_order(self.suppliers, 0)

    def test_negative_budget(self):
        with self.assertRaises(ValueError):
            plan_purchase(self.suppliers, 100, budget=-100)

    def test_invalid_reliability(self):
        with self.assertRaises(ValueError):
            plan_purchase(self.suppliers, 100, min_reliability=110)

    def test_freight_changes_optimal_choice(self):
        suppliers = [
            {"name": "A", "price": 50, "freight": 500, "stock": 10},
            {"name": "B", "price": 70, "freight": 0, "stock": 10}
        ]

        result = optimize_order(suppliers, 10)

        self.assertEqual(result["total_cost"], 700)
        self.assertEqual(result["allocations"][0]["supplier"], "B")


if __name__ == "__main__":
    unittest.main()