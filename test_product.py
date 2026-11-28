"""Tests for ProcureDesk's user-facing results."""

import unittest

from product import evaluate


class OrderFollowUpTests(unittest.TestCase):
    def test_only_overdue_orders_get_a_polite_follow_up(self):
        tables = evaluate({
            'quotes': [['Supplier A', '1', '10', '0']],
            'orders': [
                ['PO-OVERDUE', '12', '11', '1', 'yes'],
                ['PO-DUE-TODAY', '12', '12', '1', 'yes'],
                ['PO-COMPLETE', '12', '10', '0', 'yes'],
                ['PO-INACTIVE', '12', '10', '1', 'no'],
            ],
            'history': [['Supplier A', '0', '0', '0']],
        })

        self.assertEqual(tables[1][2], [
            (
                'PO-OVERDUE',
                'Yes',
                'Hello, could you please share an update on PO-OVERDUE? '
                'This order is past its due date. Thank you.',
            ),
            ('PO-DUE-TODAY', 'No', 'No follow-up required.'),
            ('PO-COMPLETE', 'No', 'No follow-up required.'),
            ('PO-INACTIVE', 'No', 'No follow-up required.'),
        ])


class QuoteRankingSortTests(unittest.TestCase):
    def setUp(self):
        self.data = {
            'quotes': [
                ['Supplier B', '2', '100', '10'],
                ['Supplier A', '1', '100', '200'],
                ['Supplier C', '3', '50', '5'],
            ],
            'orders': [['PO-1', '12', '12', '1', 'yes']],
            'history': [['Supplier A', '0', '0', '0']],
        }

    def test_defaults_to_lowest_delivered_total(self):
        ranking = evaluate(self.data)[0][2]
        self.assertEqual([row[0] for row in ranking], [
            'Supplier C', 'Supplier B', 'Supplier A',
        ])

    def test_can_sort_by_supplier_in_descending_order(self):
        ranking = evaluate(self.data, sort_by='supplier', direction='descending')[0][2]
        self.assertEqual([row[0] for row in ranking], [
            'Supplier C', 'Supplier B', 'Supplier A',
        ])

    def test_rejects_unknown_sort_field(self):
        with self.assertRaisesRegex(ValueError, 'valid sort field'):
            evaluate(self.data, sort_by='unknown')

    def test_rendered_form_reflects_selected_sort(self):
        from app import render

        page = render({
            'quotes': 'Supplier B,2,100,10\nSupplier A,1,100,200\nSupplier C,3,50,5',
            'orders': 'PO-1,12,12,1,yes',
            'history': 'Supplier A,0,0,0',
            'sort_by': 'unit_price',
            'sort_direction': 'descending',
        })
        self.assertIn('<option value="unit_price" selected>Unit price</option>', page)
        self.assertIn('<option value="descending" selected>Descending</option>', page)
        results = page.split('<article aria-label="Results">', 1)[1]
        self.assertLess(results.index('Supplier B'), results.index('Supplier C'))

    def test_rendered_form_separates_quote_fields_and_supports_adding_rows(self):
        from app import render

        page = render({})

        self.assertIn('data-record-list="quotes"', page)
        self.assertIn('data-record-name="Quote"', page)
        self.assertIn('aria-label="Units requested"', page)
        self.assertIn('aria-label="Unit price (paise)"', page)
        self.assertIn('data-add-record="quotes"', page)
        self.assertIn('data-row-template="quotes"', page)
