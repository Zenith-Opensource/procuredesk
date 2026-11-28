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
