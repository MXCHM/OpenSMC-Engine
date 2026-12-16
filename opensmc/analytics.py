from .probability import estimate_outcome,label_trades
from .regimes import market_context
from .replay_partial import replay_partial

def enrich_plans(rows,plans,breakeven=True,trail=None):
    """Same sample and replay policy for every estimate; no future outcomes."""
    history=label_trades(plans,replay_partial(rows,plans,breakeven=breakeven,trail=trail))
    contexts={c["index"]:c for c in market_context(rows)}
    return [dict(p,market_context=contexts.get(p["index"]),
                 empirical=estimate_outcome(p,history)) for p in plans]

def factor_statistics(plans,trades):
    """Descriptive associations, not causal effects or independent tests."""
    by_index={p["index"]:p for p in plans}
    groups={}
    for t in trades:
        for factor,points in by_index[t["signal_index"]].get("components",{}).items():
            key=(factor,"positive" if points>0 else "negative" if points<0 else "zero")
            groups.setdefault(key,[]).append(t["net_return"])
    return [dict(factor=k[0],state=k[1],samples=len(v),
                 win_rate=sum(x>0 for x in v)/len(v),mean_net_return=sum(v)/len(v))
            for k,v in sorted(groups.items())]
