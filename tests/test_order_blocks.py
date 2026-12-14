import unittest
from opensmc.structure import Candle
from opensmc.order_blocks import order_blocks

class OrderBlockTests(unittest.TestCase):
    def test_lifecycle(self):
        candles = [Candle(3,1), Candle(5,2), Candle(4,1), Candle(7,3), Candle(5,2), Candle(3,0)]
        opens = [1,2,4,3,5,3]
        closes = [2,4,2,6,3,0.5]
        events = order_blocks(candles, opens, closes, 1, 1, 2, 0)
        self.assertEqual([(e.index,e.kind,e.origin) for e in events if e.direction == "bullish"], [(3,"CREATED",2),(4,"MITIGATED",2),(5,"INVALIDATED",2)])
        for n in range(len(candles)+1):
            self.assertEqual(order_blocks(candles[:n], opens[:n], closes[:n], 1, 1, 2, 0), [e for e in events if e.index < n])

    def test_invalid_open(self):
        with self.assertRaises(ValueError):
            order_blocks([Candle(3,1)], [4], [2])
