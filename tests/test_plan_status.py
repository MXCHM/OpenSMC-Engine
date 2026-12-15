import unittest
from opensmc.plan_status import plan_status

class PlanStatusTests(unittest.TestCase):
    def test_lifecycle(self):
        p=dict(index=0,direction="bullish",stop=90,targets=[110,120,130])
        rows=[[0,100,101,99,100,1]]
        self.assertEqual(plan_status(rows,p)["status"],"WAITING")
        rows.append([1,100,115,95,110,1])
        self.assertEqual(plan_status(rows,p)["targets_hit"],1)
        rows.append([2,110,135,89,100,1])
        self.assertEqual(plan_status(rows,p)["status"],"STOPPED")
