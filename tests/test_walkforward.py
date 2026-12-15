import unittest
from opensmc.walkforward import walkforward

class WalkForwardTests(unittest.TestCase):
    def test_short_history(self):
        self.assertEqual(walkforward([],3600000,train=100,test=30),[])
    def test_gap(self):
        rows=[[0,100,101,99,100,1],[7200000,100,101,99,100,1]]
        with self.assertRaises(ValueError):
            walkforward(rows,3600000,train=100,test=30)
