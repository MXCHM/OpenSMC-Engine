import unittest
from opensmc.heatmap import liquidity_buckets,candle_volume_proxy
from opensmc.basis import close_basis

class HeatmapBasisTests(unittest.TestCase):
    def test_buckets(self):
        r=liquidity_buckets({"bids":[[99,2]],"asks":[[101,3]]},10)
        self.assertEqual(r[0]["bids"],198)
        self.assertEqual(r[1]["asks"],303)
    def test_volume(self):
        r=candle_volume_proxy([[0,10,12,8,12,5],[1,10,10,10,10,4]])
        self.assertEqual(r[0]["delta_proxy"],5)
        self.assertEqual(r[1]["delta_proxy"],0)
    def test_basis(self):
        spot=[[0,100,100,100,100,1]]
        perp=[[0,101,101,101,101,1],[1,102,102,102,102,1]]
        r=close_basis(spot,perp)
        self.assertEqual(len(r),1)
        self.assertAlmostEqual(r[0]["basis_pct"],1)
