import unittest
from opensmc.scanner import top_symbols,scan

class ScannerTests(unittest.TestCase):
    def test_universe(self):
        markets={"A/USDT":{"spot":True,"quote":"USDT"},"B/USDT":{"spot":True,"quote":"USDT"},"C/USDT":{"spot":False,"quote":"USDT"}}
        tickers={s:{"quoteVolume":v} for s,v in zip(markets,[10,20,100])}
        self.assertEqual(top_symbols(markets,tickers,1),["B/USDT"])
    def test_partial_failure(self):
        def fetch(symbol,*args):
            if symbol=="BAD":
                raise RuntimeError("offline")
            return []
        r=scan(["OK","BAD"],fetch=fetch)
        self.assertEqual(r["candidates"],[])
        self.assertEqual(r["errors"],{"OK":"No closed candles","BAD":"offline"})
    def test_stale(self):
        r=scan(["BTC/USDT"],fetch=lambda *args:[[0,100,100,100,100,1]],now_ms=20000000)
        self.assertIn("Stale",r["errors"]["BTC/USDT"])
