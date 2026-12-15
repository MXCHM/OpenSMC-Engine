import unittest
from opensmc.radar import collect,summarize

class RadarTests(unittest.TestCase):
    def test_partial_failure(self):
        def fetch(exchange,symbol,depth):
            if exchange=="bad":
                raise RuntimeError("offline")
            return dict(exchange=exchange,symbol=symbol)
        r=collect({"good":"BTC/USDT:USDT","bad":"BTC/USDT:USDT"},fetch=fetch)
        self.assertEqual(len(r),2)
        self.assertIn("snapshot",r[1]["errors"])
    def test_coverage(self):
        def s(exchange,symbol,ts):
            return dict(exchange=exchange,symbol=symbol,book=dict(timestamp=ts,bid_notional=30,ask_notional=10))
        r=summarize([s("a","BTC/USDT:USDT",99),s("b","BTC/USDC:USDC",99),s("c","BTC/USDT:USDT",0)],now_ms=100,max_age_ms=10)
        self.assertEqual(r["included"],["a"])
        self.assertEqual(r["imbalance"],0.5)
    def test_empty(self):
        self.assertIsNone(summarize([])["imbalance"])
