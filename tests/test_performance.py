import unittest
from opensmc.performance import performance

class PerformanceTests(unittest.TestCase):
    def test_metrics(self):
        p=performance([{"net_return":.1},{"net_return":-.1}])
        self.assertAlmostEqual(p["total_return"],-.01)
        self.assertAlmostEqual(p["max_drawdown"],.1)
        self.assertEqual(p["win_rate"],.5)
        self.assertAlmostEqual(p["profit_factor"],1/1.1)
    def test_empty(self):
        self.assertIsNone(performance([])["win_rate"])
