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

    def test_end_of_test_closes_only_remainder_and_preserves_default(self):
        p=dict(index=0,direction="bullish",stop=90,targets=[110,120,130])
        rows=[[0,100,101,99,100,1],[1,100,115,95,105,1]]
        self.assertEqual(replay_partial(rows,[p]),[])
        t=replay_partial(rows,[p],fee=.001,slippage=.0005,close_on_end=True)[0]
        self.assertEqual([(e["reason"],e["weight"]) for e in t["exits"]],
                         [("TP1",.4),("END_OF_TEST",.6)])
        self.assertEqual(t["exit_index"],1)
        self.assertAlmostEqual(t["exits"][1]["price"],105*.9995)
        entry=100*1.0005
        proceeds=(.4*110+.6*105)*.9995
        self.assertAlmostEqual(t["net_return"],(proceeds-entry-.001*(entry+proceeds))/entry)
