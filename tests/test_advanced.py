import unittest
from opensmc.advanced import candle_features, dealing_ranges

class AdvancedTests(unittest.TestCase):
    def test_engulfing(self):
        rows=[[0,4,5,1,2,1],[1,1,6,1,5,1]]
        self.assertEqual(candle_features(rows)[1]["engulfing"],"bullish")

    def test_prior_atr(self):
        rows=[[0,2,3,1,2,1],[1,2,8,2,8,1]]
        result=candle_features(rows,period=1)
        self.assertEqual(result[1]["prior_atr"],2)
        self.assertEqual(result[1]["displacement"],"bullish")

    def test_prefix_invariance(self):
        rows=[[i,c,c+1,c-1,c,1] for i,c in enumerate([4,7,4,1,4,8,4,2,5])]
        for n in range(len(rows)+1):
            self.assertEqual(candle_features(rows[:n]),candle_features(rows)[:n])
            self.assertEqual(dealing_ranges(rows[:n],1,1),[x for x in dealing_ranges(rows,1,1) if x["index"]<n])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            candle_features([[0,2,1,0,2,1]])
