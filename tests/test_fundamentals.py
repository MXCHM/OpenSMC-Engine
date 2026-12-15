import unittest
from opensmc.fundamentals import event_filter,explain_setup

class FundamentalTests(unittest.TestCase):
    def test_window(self):
        e=[dict(timestamp=3600000,impact="high",title="Example")]
        self.assertTrue(event_filter(e,1800000)["blocked"])
        self.assertFalse(event_filter(e,1799999)["blocked"])
    def test_low_impact(self):
        self.assertFalse(event_filter([dict(timestamp=0,impact="low")],0)["blocked"])
    def test_explanation(self):
        p=dict(direction="bullish",score=70,entry=100,stop=90,targets=[110],components={"htf_alignment":15,"recent_smt":0})
        self.assertEqual(explain_setup(p)["reasons"],[{"factor":"htf_alignment","points":15}])
