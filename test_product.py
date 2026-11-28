"""End-to-end checks of the browser tables using the guide's worked example (no server needed)."""
import tempfile
import unittest
from pathlib import Path

from app import render
from product import evaluate

EXAMPLE = {
    'quotes': [['A', '10', '100', '200'], ['B', '10', '110', '0']],
    'orders': [['PO-17', '12', '12', '4', 'yes'], ['PO-18', '12', '11', '4', 'yes']],
    'history': [['A', '3', '4', '2'], ['B', '0', '0', '3']],
    'decision': [['A', 'More reliable']],
}


def table(tables, title_start):
    for title, headers, rows in tables:
        if title.startswith(title_start):
            return rows


class ExampleScenario(unittest.TestCase):
    def setUp(self):
        self.tables = evaluate(EXAMPLE)

    def test_b_ranked_first_with_arithmetic(self):
        first = table(self.tables, 'Quote ranking')[0]
        self.assertEqual(first[1], 'B')
        self.assertEqual(first[2], '10 × 110 + 0 = 1,100')
        self.assertEqual(first[4], 'Preferred')

    def test_free_delivery_for_a_moves_it_first(self):
        changed = dict(EXAMPLE, quotes=[['A', '10', '100', '0'], ['B', '10', '110', '0']])
        first = table(evaluate(changed), 'Quote ranking')[0]
        self.assertEqual((first[1], first[3]), ('A', '1,000'))

    def test_overdue_order_listed_first(self):
        orders = table(self.tables, 'Order follow-up')
        self.assertEqual(orders[0][0], 'PO-18')
        self.assertEqual(orders[0][4], 'Overdue - follow up')
        self.assertEqual(orders[1][4], 'On time')

    def test_reliability_text(self):
        self.assertEqual(table(self.tables, 'Supplier reliability'),
                         [('A', 4, 2, '75.0%'), ('B', 0, 3, 'No completed orders')])

    def test_decision_shows_extra_cost(self):
        self.assertEqual(table(self.tables, 'Your decision')[0][2], '100 paise more than B')


class InvalidInput(unittest.TestCase):
    def test_duplicate_supplier_rejected(self):
        bad = dict(EXAMPLE, quotes=[['A', '10', '100', '200'], ['a', '5', '90', '0']])
        with self.assertRaises(ValueError):
            evaluate(bad)

    def test_on_time_above_completed_rejected(self):
        with self.assertRaises(ValueError):
            evaluate(dict(EXAMPLE, history=[['A', '5', '4', '0']]))

    def test_browser_shows_friendly_error_for_text_in_number_column(self):
        page = render({'quotes': 'A,ten,100,200'})
        self.assertIn('Check your input', page)
        self.assertIn('Supplier quotes, row 1', page)

    def test_page_load_does_not_save(self):
        page = render({})
        self.assertIn('Your decision', page)
        self.assertNotIn('Saved decisions', page)

    def test_submit_saves_decision(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'decisions.json'
            page = render({}, path)
            self.assertTrue(path.exists())
            self.assertIn('Saved decisions', page)


if __name__ == '__main__':
    unittest.main()