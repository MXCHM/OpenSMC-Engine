import unittest
from opensmc.structure import Candle
from opensmc.liquidity import liquidity_events

class LiquidityTests(unittest.TestCase):
    def test_sweep_once(self):
        candles = [Candle(3,1), Candle(5,2), Candle(4,1), Candle(6,2), Candle(7,2)]
        events = liquidity_events(candles, [2,4,3,4,4], 1, 1)
        self.assertEqual([(e.index,e.side) for e in events if e.kind == "SWEEP"], [(3,"BSL")])

    def test_equal_highs(self):
        candles = [Candle(3,1), Candle(5,2), Candle(4,1), Candle(5,2), Candle(4,1)]
        events = liquidity_events(candles, [2,4,3,4,3], 1, 1)
        self.assertTrue(any(e.kind == "EQH" and e.index == 4 for e in events))

    def test_close_through(self):
        candles = [Candle(3,1), Candle(5,2), Candle(4,1), Candle(7,2)]
        events = liquidity_events(candles, [2,4,3,6], 1, 1)
        self.assertTrue(any(e.kind == "CONSUMED" for e in events))
        self.assertFalse(any(e.kind == "SWEEP" for e in events))

    def test_prefix_stability(self):
        candles = [Candle(3,1), Candle(5,2), Candle(4,1), Candle(6,2), Candle(4,1)]
        closes = [2,4,3,4,3]
        full = liquidity_events(candles, closes, 1, 1)
        for n in range(len(candles)+1):
            self.assertEqual(liquidity_events(candles[:n], closes[:n], 1, 1), [e for e in full if e.index < n])
