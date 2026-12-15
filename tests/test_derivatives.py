import unittest
from opensmc.derivatives import book_imbalance
from opensmc.liquidations import liquidation_scenarios

class DerivativesTests(unittest.TestCase):
    def test_book(self):
        r=book_imbalance({"bids":[[99,2],[90,100]],"asks":[[101,1],[110,100]]},0.02)
        self.assertEqual(r["bid_notional"],198)
        self.assertEqual(r["ask_notional"],101)
        self.assertAlmostEqual(r["imbalance"],97/299)
    def test_crossed(self):
        with self.assertRaises(ValueError):
            book_imbalance({"bids":[[101,1]],"asks":[[100,1]]})
    def test_scenarios(self):
        r=liquidation_scenarios(100,(10,),0)
        self.assertAlmostEqual(r[0]["price"],90)
        self.assertAlmostEqual(r[1]["price"],110)
    def test_maintenance(self):
        r=liquidation_scenarios(100,(10,),0.005)
        self.assertGreater(r[0]["price"],90)
        self.assertLess(r[1]["price"],110)
