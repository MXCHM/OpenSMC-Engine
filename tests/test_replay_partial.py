import unittest
from opensmc.replay_partial import replay_partial

class PartialTests(unittest.TestCase):
    def test_partial_then_breakeven(self):
        p=dict(index=0,direction="bullish",stop=90,targets=[110,120,130])
        rows=[[0,100,101,99,100,1],[1,100,115,95,110,1],[2,110,111,99,100,1]]
        t=replay_partial(rows,[p],fee=0,slippage=0)[0]
        self.assertAlmostEqual(t["net_return"],.04)
        self.assertEqual(t["targets_hit"],1)
    def test_stop_first(self):
        p=dict(index=0,direction="bullish",stop=90,targets=[110,120,130])
        rows=[[0,100,101,99,100,1],[1,100,135,89,100,1]]
        self.assertAlmostEqual(replay_partial(rows,[p],fee=0,slippage=0)[0]["net_return"],-.1)
