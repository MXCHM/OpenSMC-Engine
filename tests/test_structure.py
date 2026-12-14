import unittest
from opensmc import Candle, Swing, confirmed_swings

class StructureTests(unittest.TestCase):
    def test_confirmation(self):
        candles = [Candle(2, 1), Candle(5, 2), Candle(3, 1)]
        self.assertEqual(confirmed_swings(candles[:2], 1, 1), [])
        self.assertEqual(confirmed_swings(candles, 1, 1), [Swing("high", 1, 2, 5)])

    def test_equal_highs(self):
        self.assertEqual(confirmed_swings([Candle(2, 1), Candle(5, 1), Candle(5, 1)], 1, 1), [])

    def test_low(self):
        self.assertEqual(confirmed_swings([Candle(5, 3), Candle(4, 1), Candle(5, 2)], 1, 1), [Swing("low", 1, 2, 1)])

    def test_invalid_range(self):
        with self.assertRaises(ValueError):
            Candle(1, 2)

if __name__ == "__main__":
    unittest.main()
