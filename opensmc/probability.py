"""Empirical positive-net-return frequency, not a forecast guarantee."""
from math import sqrt

def estimate_outcome(plan, historical, min_samples=30):
    if min_samples<1:
        raise ValueError("Invalid sample minimum")
    band=int(plan["score"]//10)
    sample=[t for t in historical if t["exit_index"]<plan["index"]
            and t["direction"]==plan["direction"] and int(t["score"]//10)==band]
    n=len(sample)
    wins=sum(t["net_return"]>0 for t in sample)
    if n<min_samples:
        return dict(samples=n,wins=wins,frequency=None,interval=None)
    p=wins/n
    z=1.96
    center=(p+z*z/(2*n))/(1+z*z/n)
    radius=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return dict(samples=n,wins=wins,frequency=p,interval=[max(0,center-radius),min(1,center+radius)])

def label_trades(plans,trades):
    by_index={p["index"]:p for p in plans}
    return [dict(t,direction=by_index[t["signal_index"]]["direction"],
                 score=by_index[t["signal_index"]]["score"]) for t in trades]
