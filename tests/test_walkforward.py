import unittest
from unittest.mock import patch

from opensmc.performance import performance
from opensmc.replay_partial import replay_partial
from opensmc.walkforward import walkforward

class WalkForwardTests(unittest.TestCase):
    def test_short_history(self):
        self.assertEqual(walkforward([],3600000,train=100,test=30),[])
    def test_gap(self):
        rows=[[0,100,101,99,100,1],[7200000,100,101,99,100,1]]
        with self.assertRaises(ValueError):
            walkforward(rows,3600000,train=100,test=30)

    @staticmethod
    def rows(count):
        return [[i*3600000,100,101,99,100,1] for i in range(count)]

    @staticmethod
    def plan(index,targets=(102,103,104)):
        return dict(index=index,direction="bullish",stop=95,targets=targets)

    def simulate(self,rows,test_signals):
        def plans(window,result,min_score):
            if len(window)==100:
                return [self.plan(i,(100.4,100.6,100.8)) for i in range(1,6)]
            offset=window[0][0]//3600000
            return [self.plan(i-offset) for i in test_signals if offset<=i<offset+len(window)]

        with patch("opensmc.walkforward.generate_setups",side_effect=plans):
            return walkforward(rows,3600000,train=100,test=30,thresholds=(60,))

    def test_partial_position_crosses_boundary_and_blocks_overlapping_entry(self):
        rows=self.rows(160)
        rows[129][2]=102.5  # TP1 in the first fold.
        rows[130][1],rows[130][3],rows[130][4]=101,100.5,101  # Remaining position still open at start of fold two.
        rows[134][2]=105    # A later, nonoverlapping position reaches all targets.
        signals=(128,130,133)
        expected=replay_partial(rows,[self.plan(i) for i in signals])
        self.assertEqual([(t["signal_index"],t["exit_index"]) for t in expected],[(128,131),(133,134)])
        self.assertEqual([x["reason"] for x in expected[0]["exits"]],["TP1","STOP"])
        result=self.simulate(rows,signals)
        self.assertEqual([r["count"] for r in result],[1,1])
        for fold, trade in zip(result,expected):
            self.assertAlmostEqual(fold["total_return"],performance([trade],risk_pct=1)["total_return"])

    def test_signal_on_last_candle_can_enter_at_next_fold_open(self):
        rows=self.rows(160)
        rows[130][2]=105
        result=self.simulate(rows,(129,))
        self.assertEqual([r["count"] for r in result],[1,0])
        self.assertGreater(result[0]["total_return"],0)

    def test_end_of_last_complete_fold_closes_remainder_without_using_tail(self):
        rows=self.rows(161)
        rows[159][4]=99.5
        rows[160][2]=110  # A target hit in the unfinished tail must not count.
        result=self.simulate(rows,(158,159))
        self.assertEqual([r["count"] for r in result],[0,1])
        self.assertEqual(result[-1]["end"],rows[159][0])
        self.assertLess(result[-1]["total_return"],0)
