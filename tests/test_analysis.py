import unittest
from experiments.analyze import interval, analyze


class AnalysisTests(unittest.TestCase):
    def test_interval_boundaries(self):
        self.assertEqual(interval(0, 500)[0], 0)
        self.assertEqual(interval(500, 500)[1], 100)
        lo, hi = interval(342, 500)
        self.assertTrue(lo < 68.4 < hi)

    def test_saved_analysis(self):
        summary = analyze()
        self.assertIn('Random ahead: 96; tied: 376; adaptive ahead: 28', summary)
        self.assertIn('Follow-up: 81000 schedule evaluations', summary)
