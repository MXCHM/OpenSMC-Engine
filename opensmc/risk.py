"""Linear-contract risk sizing; no order execution."""
from math import isfinite

def trade_plan(direction, entry, stop, equity, risk_pct=1.0, rewards=(1,2,3), fee=0.001, slippage=0.0005, max_leverage=1.0):
    values=(entry,stop,equity,risk_pct,fee,slippage,max_leverage)
    if not all(isfinite(x) for x in values) or min(entry,stop,equity)<=0 or not 0<risk_pct<=100 or not 0<=fee<1 or not 0<=slippage<1 or max_leverage<1:
        raise ValueError("Invalid risk settings")
    if direction not in ("bullish","bearish"):
        raise ValueError("Invalid direction")
    sign=1 if direction=="bullish" else -1
    distance=sign*(entry-stop)
    if distance<=0:
        raise ValueError("Stop must be on the loss side")
    rewards=tuple(rewards)
    if not rewards or any(not isfinite(r) or r<=0 for r in rewards) or any(a>=b for a,b in zip(rewards,rewards[1:])):
        raise ValueError("Expected increasing positive rewards")
    targets=[entry+sign*distance*r for r in rewards]
    if min(targets)<=0:
        raise ValueError("Nonpositive target")
    entry_fill=entry*(1+sign*slippage)
    stop_fill=stop*(1-sign*slippage)
    unit_loss=sign*(entry_fill-stop_fill)+fee*(entry_fill+stop_fill)
    budget=equity*risk_pct/100
    qty=min(budget/unit_loss,equity*max_leverage/entry_fill)
    return dict(direction=direction,entry=entry,stop=stop,targets=targets,quantity=qty,
                notional=qty*entry_fill,risk_budget=budget,estimated_stop_loss=qty*unit_loss,
                gross_rr=list(rewards),net_rr=[(sign*(t*(1-sign*slippage)-entry_fill)-fee*(entry_fill+t*(1-sign*slippage)))/unit_loss for t in targets])
