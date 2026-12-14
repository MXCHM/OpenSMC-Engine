import unittest
from opensmc.structure import Candle
from opensmc.breaks import structure_breaks

class BreakTests(unittest.TestCase):
    def test_initial_and_no_repeat(self):
        candles = [Candle(3,1), Candle(5,2), Candle(4,1), Candle(7,3), Candle(8,4)]
        events = structure_breaks(candles, [2,4,3,6,7], 1, 1)
        self.assertEqual([(e.index,e.kind,e.direction) for e in events], [(3,"INITIAL","bullish")])

    def test_prefix_stability(self):
        candles = [Candle(3,1), Candle(5,2), Candle(4,1), Candle(7,3), Candle(8,4), Candle(3,0)]
        closes = [2,4,3,6,7,0.5]
        full = structure_breaks(candles, closes, 1, 1)
        for n in range(len(candles)+1):
            self.assertEqual(structure_breaks(candles[:n], closes[:n], 1, 1), [e for e in full if e.index < n])

    def test_wick_not_break(self):
        candles = [Candle(3,1), Candle(5,2), Candle(4,1), Candle(7,3)]
        self.assertEqual(structure_breaks(candles, [2,4,3,4], 1, 1), [])
