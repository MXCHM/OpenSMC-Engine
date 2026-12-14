import unittest
from opensmc.structure import Candle
from opensmc.fvg import gaps,gap_updates
from opensmc.backtest import replay
from opensmc.engine import analyze

class PreviewTests(unittest.TestCase):
    def test_gap(self):
        c=[Candle(2,1),Candle(4,2),Candle(5,3),Candle(4,1)]
        self.assertEqual(gaps(c)[0].low,2)
        self.assertEqual(gap_updates(c)[0][1],"FILLED")
    def test_next_open(self):
        rows=[[i,10+i,11+i,9+i,10+i,1] for i in range(5)]
        trades=replay(rows,[{"index":0,"direction":"bullish","score":100}],hold=1,fee=0,slippage=0)
        self.assertEqual(trades[0]["entry"],1)
        self.assertAlmostEqual(trades[0]["net_return"],1/11)
    def test_empty(self):
        self.assertEqual(analyze([])["signals"],[])
