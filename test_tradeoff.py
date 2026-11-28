import unittest
from tradeoff import tradeoff, describe

Q = [{"name": "A", "qty": 10, "unit": 100, "freight": 200},
     {"name": "B", "qty": 10, "unit": 110, "freight": 0}]


class TradeoffTests(unittest.TestCase):
    def test_normal_tradeoff(self):
        r = tradeoff(Q, {"A": 90.0, "B": 60.0})
        self.assertEqual(r["verdict"], "tradeoff")
        self.assertEqual(r["cheapest"]["name"], "B")
        self.assertEqual(r["reliable"]["name"], "A")
        self.assertEqual((r["extra_cost"], r["rate_gain"]), (100, 30.0))

    def test_same_supplier_wins_both(self):
        self.assertEqual(tradeoff(Q, {"A": 50.0, "B": 80.0})["verdict"], "same")

    def test_none_is_not_zero(self):
        r = tradeoff(Q, {"A": 70.0, "B": None})
        self.assertEqual(r["reliable"]["name"], "A")
        self.assertIsNone(r["rate_gain"])

    def test_no_history_at_all(self):
        self.assertEqual(tradeoff(Q, {})["verdict"], "no_history")

    def test_empty_quotes(self):
        self.assertIsNone(tradeoff([], {}))

    def test_delivery_zero_flips_to_same(self):
        q = [dict(Q[0], freight=0), Q[1]]
        self.assertEqual(tradeoff(q, {"A": 90.0, "B": 60.0})["verdict"], "same")

    def test_describe_messages(self):
        self.assertIn("100 paise more", describe(tradeoff(Q, {"A": 90.0, "B": 60.0})))
        self.assertIn("No reliability data", describe(tradeoff(Q, {})))
        self.assertIn("Add at least one quote", describe(None))


if __name__ == "__main__":
    unittest.main()