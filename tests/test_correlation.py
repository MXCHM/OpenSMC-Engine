import unittest
from opensmc.correlation import return_correlation

class CorrelationTests(unittest.TestCase):
    def test_identical(self):
        rows=[[i,p,p,p,p,1] for i,p in enumerate([100,110,105,120])]
        self.assertAlmostEqual(return_correlation(rows,rows,3),1)
    def test_missing(self):
        self.assertIsNone(return_correlation([],[],3))
