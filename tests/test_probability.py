import unittest
from opensmc.probability import estimate_outcome
from opensmc.regimes import market_context

class ProbabilityTests(unittest.TestCase):
    def test_no_future_outcomes(self):
        p=dict(index=40,direction="bullish",score=65)
        h=[dict(exit_index=i,direction="bullish",score=62,net_return=1 if i<15 else -1) for i in range(60)]
        s=estimate_outcome(p,h)
        self.assertEqual(s["samples"],40)
        self.assertEqual(s["frequency"],15/40)
        self.assertIsNone(estimate_outcome(p,h,min_samples=41)["frequency"])
    def test_context(self):
        rows=[[i,100+i,101+i,99+i,100+i,10] for i in range(21)]
        self.assertEqual(market_context(rows)[0]["regime"],"UP")
        self.assertEqual(market_context(rows)[0]["relative_volume"],1)
