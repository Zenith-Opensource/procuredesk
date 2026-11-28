
import unittest
from workflows import supplier_rating


class SupplierRatingTests(unittest.TestCase):

    def test_excellent(self):
        self.assertEqual(
            supplier_rating(95, 100),
            {"stars": 5, "label": "Excellent"}
        )

    def test_very_good(self):
        self.assertEqual(
            supplier_rating(85, 100),
            {"stars": 4, "label": "Very Good"}
        )

    def test_good(self):
        self.assertEqual(
            supplier_rating(75, 100),
            {"stars": 3, "label": "Good"}
        )

    def test_average(self):
        self.assertEqual(
            supplier_rating(60, 100),
            {"stars": 2, "label": "Average"}
        )

    def test_needs_improvement(self):
        self.assertEqual(
            supplier_rating(40, 100),
            {"stars": 1, "label": "Needs Improvement"}
        )

    def test_no_completed_orders(self):
        self.assertEqual(
            supplier_rating(0, 0),
            {"stars": 0, "label": "Not Rated"}
        )


if __name__ == "__main__":
    unittest.main()
