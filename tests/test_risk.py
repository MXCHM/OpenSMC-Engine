import unittest
from opensmc.risk import trade_plan

class RiskTests(unittest.TestCase):
    def test_long(self):
        p=trade_plan("bullish",100,95,1000,1,fee=0,slippage=0)
        self.assertEqual(p["quantity"],2)
        self.assertEqual(p["targets"],[105,110,115])
        self.assertEqual(p["estimated_stop_loss"],10)
    def test_short(self):
        p=trade_plan("bearish",100,105,1000,1,fee=0,slippage=0)
        self.assertEqual(p["targets"],[95,90,85])
    def test_costs(self):
        p=trade_plan("bullish",100,95,1000)
        self.assertLess(p["quantity"],2)
        self.assertLess(p["net_rr"][0],1)
    def test_cap(self):
        p=trade_plan("bullish",100,99.99,1000,fee=0,slippage=0)
        self.assertLessEqual(p["notional"],1000)
    def test_invalid_stop(self):
        with self.assertRaises(ValueError):
            trade_plan("bearish",100,95,1000)
