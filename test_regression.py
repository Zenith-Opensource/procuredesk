import unittest
from workflows import quote, late, reliability
from product import evaluate


def run(orders=None, minimum='70'):
    return evaluate({
        'quotes': [['A', '10', '100', '200'], ['B', '10', '110', '0']],
        'orders': orders or [['PO-1', '12', '11', '4', 'yes']],
        'history': [['A', '3', '4', '2'], ['B', '0', '0', '3']],
        'minimum': [[minimum]],
    })


class RegressionTests(unittest.TestCase):
    def test_delivery_added_once(self):
        self.assertEqual(quote(5, 200, 50), 1050)

    def test_due_today_is_not_late(self):
        self.assertFalse(late(20, 20, 3, True))

    def test_pending_orders_ignored(self):
        self.assertEqual(reliability(1, 2, 9), 50.0)

    def test_preferred_supplier(self):
        self.assertEqual(run()[3][2], [('B', '10 × 110 + 0 = 1100')])

    def test_most_late_order_first(self):
        tables = run([['PO-1', '12', '11', '4', 'yes'],
                      ['PO-2', '12', '8', '2', 'yes']])
        self.assertEqual(tables[4][2], [('PO-2', 4, 2), ('PO-1', 1, 4)])

    def test_nothing_overdue(self):
        self.assertEqual(run([['PO-3', '12', '12', '4', 'yes']])[4][2], [])

    def test_reliable_pick(self):
        self.assertEqual(run()[5][2], [('A', '75.0%', 1200, 100)])

    def test_exact_minimum_qualifies(self):
        self.assertEqual(run(minimum='75')[5][2][0][0], 'A')

    def test_no_supplier_meets_minimum(self):
        self.assertEqual(run(minimum='80')[5][2][0][0], 'No supplier meets this')

    def test_minimum_over_100_rejected(self):
        with self.assertRaises(ValueError):
            run(minimum='101')


if __name__ == '__main__':
    unittest.main()