import unittest
from opensmc.multiframe import aggregate, htf_bias
from opensmc.smt import smt_divergences

def rows(values):
    return [[i*60,c,c+1,c-1,c,1] for i,c in enumerate(values)]

class MultiTests(unittest.TestCase):
    def test_partial(self):
        self.assertEqual(len(aggregate(rows([1,2,3]),60,120)),1)
    def test_bias_prefix(self):
        data=rows([1,2,3,4,5,6,7])
        for n in range(len(data)+1):
            self.assertEqual(htf_bias(data[:n],60,120,2),htf_bias(data,60,120,2)[:n])
    def test_missing_bar(self):
        self.assertEqual(aggregate([rows([1,2])[1]],60,120),[])
    def test_smt(self):
        a,b=rows([2,5,2,6,2]),rows([2,5,2,4,2])
        self.assertEqual(smt_divergences(a,b,1,1),[dict(index=4,pivot_index=3,direction="bearish")])
        self.assertEqual(smt_divergences(a[:4],b[:4],1,1),[])
