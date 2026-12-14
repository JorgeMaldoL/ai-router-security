import unittest
from experiments import followup
from experiments.audit import trial


class FollowUpTests(unittest.TestCase):
    def test_same_results_as_original(self):
        for seed in (0, 1, 2, 42):
            original = trial(seed, True)[:3]
            for row in original:
                checked = followup.sample(75, 15, {51, 56, 61, 66, 71}, seed, row['method'])
                self.assertEqual(len(checked), 15)
                self.assertEqual(sorted(checked & {51, 56, 61, 66, 71}),
                                 list(map(int, row['alerts'].split())))

    def test_paired_summary(self):
        rows = list(followup.compare(75, 15, 'spaced', range(500)))
        self.assertEqual([r['sessions_found'] for r in rows], [100, 342, 342])
        self.assertEqual([r['changes_found'] for r in rows], [500, 497, 421])
        self.assertEqual(rows[1]['mean_delay'], 7.98)
        with self.assertRaises(ValueError):
            followup.sample(75, 0, set(), 12, 'fixed')

    def test_formatting_control(self):
        records = list(followup.formatting_control())
        self.assertEqual(len(records), 75)
        for record in records:
            self.assertTrue(record['original_valid'])
            self.assertTrue(record['same_fields'])
            self.assertFalse(record['compact_valid'])
