import tempfile
import unittest
from pathlib import Path
from opensmc.history import save_candidates,recent_signals

class HistoryTests(unittest.TestCase):
    def test_deduplication(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"signals.db"
            p=dict(symbol="BTC/USDT",timestamp=123,direction="bullish",score=70)
            self.assertEqual(len(save_candidates(path,"binance","1h",[p])),1)
            self.assertEqual(save_candidates(path,"binance","1h",[p]),[])
            self.assertEqual(len(save_candidates(path,"binance","4h",[p])),1)
            self.assertEqual(len(recent_signals(path)),2)
