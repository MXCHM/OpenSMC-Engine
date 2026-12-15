"""Hypothetical plans at signal close, not executed orders."""
from .structure import Candle, confirmed_swings
from .confluence import rank_setups
from .risk import trade_plan

def generate_setups(rows, result, equity=1000, risk_pct=1, min_score=60, atr_buffer=0.25, max_leverage=1):
    if not 0<=min_score<=100 or not 0<=atr_buffer<=10:
        raise ValueError("Invalid setup settings")
    pivots=confirmed_swings([Candle(r[2],r[3]) for r in rows])
    features={f["index"]:f for f in result["features"]}
    out=[]
    for s in rank_setups(result):
        i,d=s["index"],s["direction"]
        if s["score"]<min_score:
            continue
        atr=features.get(i,{}).get("prior_atr")
        if atr is None or atr<=0:
            continue
        kind="low" if d=="bullish" else "high"
        eligible=[p for p in pivots if p.kind==kind and p.confirmed_index<=i]
        if not eligible:
            continue
        p=eligible[-1]
        entry=rows[i][4]
        stop=p.price-atr*atr_buffer if d=="bullish" else p.price+atr*atr_buffer
        if stop<=0 or (d=="bullish" and stop>=entry) or (d=="bearish" and stop<=entry):
            continue
        if d=="bearish" and entry-3*(stop-entry)<=0:
            continue
        plan=trade_plan(d,entry,stop,equity,risk_pct,max_leverage=max_leverage)
        out.append(dict(s,**plan,timestamp=rows[i][0],stop_pivot_index=p.pivot_index))
    return out
