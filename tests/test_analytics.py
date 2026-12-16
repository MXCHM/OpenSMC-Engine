import unittest
from opensmc.analytics import enrich_plans,factor_statistics

class AnalyticsTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(enrich_plans([],[]),[])
    def test_factors(self):
        p=[dict(index=1,components={"htf":15}),dict(index=2,components={"htf":15})]
        t=[dict(signal_index=1,net_return=.1),dict(signal_index=2,net_return=-.05)]
        s=factor_statistics(p,t)[0]
        self.assertEqual(s["samples"],2)
        self.assertEqual(s["win_rate"],.5)
        self.assertAlmostEqual(s["mean_net_return"],.025)
