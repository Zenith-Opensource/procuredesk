"""Regression tests for the original feature: supplier decision notes."""
import json
import tempfile
import unittest
from pathlib import Path

from decisions import compare_choice, load_decisions, read_choice, save_decision

RANKING = [('B', 1100), ('A', 1200)]   # cheapest first
RATES = {'A': 75.0, 'B': None}


class CompareChoice(unittest.TestCase):
    def test_normal_case_more_reliable_but_more_expensive(self):
        record = compare_choice('A', 'Better on-time record', RANKING, RATES)
        self.assertEqual(record['extra_cost'], 100)
        self.assertEqual(record['cheapest'], 'B')
        self.assertEqual(record['on_time'], 75.0)

    def test_choosing_the_cheapest_costs_nothing_extra(self):
        self.assertEqual(compare_choice('B', 'Lowest price', RANKING, RATES)['extra_cost'], 0)

    def test_name_match_ignores_case(self):
        self.assertEqual(compare_choice('a', 'reason', RANKING, RATES)['supplier'], 'A')

    def test_unknown_supplier_is_rejected(self):
        with self.assertRaises(ValueError):
            compare_choice('Z', 'reason', RANKING, RATES)


class ReadChoice(unittest.TestCase):
    def test_reason_with_commas_is_kept_whole(self):
        self.assertEqual(read_choice(['A', ' fast', ' reliable', ' local']), ('A', 'fast, reliable, local'))

    def test_missing_reason_is_rejected(self):
        with self.assertRaises(ValueError):
            read_choice(['A'])


class SaveAndLoad(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = Path(self.folder.name) / 'decisions.json'

    def tearDown(self):
        self.folder.cleanup()

    def record(self, reason='Better on-time record'):
        return compare_choice('A', reason, RANKING, RATES)

    def test_missing_file_means_no_history(self):
        self.assertEqual(load_decisions(self.path), [])

    def test_saved_decision_can_be_revisited(self):
        save_decision(self.path, self.record())
        self.assertEqual(load_decisions(self.path)[0]['reason'], 'Better on-time record')

    def test_rerunning_same_choice_does_not_duplicate(self):
        save_decision(self.path, self.record())
        save_decision(self.path, self.record())
        self.assertEqual(len(load_decisions(self.path)), 1)

    def test_only_newest_entries_are_kept(self):
        for n in range(5):
            save_decision(self.path, self.record(f'reason {n}'), keep=3)
        reasons = [d['reason'] for d in load_decisions(self.path)]
        self.assertEqual(reasons, ['reason 2', 'reason 3', 'reason 4'])

    def test_damaged_file_does_not_crash(self):
        self.path.write_text('{not json')
        self.assertEqual(load_decisions(self.path), [])

    def test_file_is_plain_json_list(self):
        save_decision(self.path, self.record())
        self.assertIsInstance(json.loads(self.path.read_text()), list)


if __name__ == '__main__':
    unittest.main()