import unittest
from opensmc.replay_risk import replay_plans
from opensmc.confluence import rank_setups

class ReplayRiskTests(unittest.TestCase):
    def test_stop_first(self):
        rows=[[0,100,100,100,100,1],[1,100,140,80,110,1]]
        p=dict(index=0,direction="bullish",stop=90,targets=[110,120,130])
        r=replay_plans(rows,[p],fee=0,slippage=0)
        self.assertEqual(r[0]["reason"],"STOP")
        self.assertEqual(r[0]["entry_index"],1)
        self.assertAlmostEqual(r[0]["net_return"],-0.1)
    def test_no_future_entry(self):
        self.assertEqual(replay_plans([[0,100,100,100,100,1]],[dict(index=0)]),[])
    def test_gap(self):
        rows=[[0,100,100,100,100,1],[1,100,105,95,100,1],[2,85,90,80,85,1]]
        p=dict(index=0,direction="bullish",stop=90,targets=[130])
        r=replay_plans(rows,[p],fee=0,slippage=0)
        self.assertEqual(r[0]["exit"],85)
    def test_future_smt_ignored(self):
        r=dict(features=[],ranges=[],htf=[],sessions=[],signals=[dict(index=5,direction="bullish",score=40)],smt=[dict(index=6,direction="bullish")])
        self.assertEqual(rank_setups(r)[0]["components"]["recent_smt"],0)
