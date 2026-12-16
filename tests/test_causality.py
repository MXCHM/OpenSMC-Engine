import random
import unittest
from opensmc.analytics import enrich_plans
from opensmc.replay_partial import replay_partial
from opensmc.engine import analyze
from opensmc.setups import generate_setups

class CausalityTests(unittest.TestCase):
    def test_prefix_invariance(self):
        rng=random.Random(42)
        rows=[]
        price=100
        for i in range(160):
            close=price+rng.uniform(-3,3)
            rows.append([i*900000,price,max(price,close)+rng.random(),min(price,close)-rng.random(),close,100])
            price=close
        def run(data):
            return analyze(data,source_ms=900000,target_ms=3600000,sma_period=3)
        full=run(rows)
        plans=generate_setups(rows,full,min_score=0)
        for n in (40,80,120):
            partial=run(rows[:n])
            for key in ("breaks","liquidity","blocks","gaps","signals","features","ranges","sessions","htf","smt"):
                expected=[x for x in full[key] if (x["index"] if isinstance(x,dict) else x.index)<n]
                self.assertEqual(partial[key],expected,key)
            self.assertEqual(generate_setups(rows[:n],partial,min_score=0),[p for p in plans if p["index"]<n])
            prefix_plans=generate_setups(rows[:n],partial,min_score=0)
            self.assertEqual(enrich_plans(rows[:n],prefix_plans),[p for p in enrich_plans(rows,plans) if p["index"]<n])
            self.assertEqual(replay_partial(rows[:n],prefix_plans),[t for t in replay_partial(rows,plans) if t["exit_index"]<n])
