import unittest
from opensmc.macro import macro_snapshot
from opensmc.local_ai import explain_local

class MacroTests(unittest.TestCase):
    def test_partial(self):
        def fetch(url):
            if "alternative.me" in url:
                return {"data":[{"value":"42","value_classification":"Fear","timestamp":"123"}]}
            raise OSError("offline")
        result=macro_snapshot(fetch)
        self.assertEqual(result["fear_greed"]["value"],42)
        self.assertIn("global_market",result["errors"])
    def test_invalid_model(self):
        with self.assertRaises(ValueError):
            explain_local({}, "invalid model!")
