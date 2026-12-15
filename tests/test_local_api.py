import unittest
from unittest.mock import patch
from opensmc.local_api import analysis_payload

class LocalApiTests(unittest.TestCase):
    def test_invalid_asset(self):
        with self.assertRaises(ValueError):
            analysis_payload("../BTC","1h")
    @patch("opensmc.local_api.fetch_candles",return_value=[])
    def test_empty(self,fetch):
        with self.assertRaisesRegex(ValueError,"stale"):
            analysis_payload("BTC","1h")
    @patch("opensmc.local_api.time",return_value=7200)
    @patch("opensmc.local_api.fetch_candles",return_value=[[3600000,100,101,99,100,1]])
    def test_fresh(self,fetch,clock):
        result=analysis_payload("BTC","1h")
        self.assertEqual(result["last_close"],100)
        self.assertEqual(result["plans"],[])
