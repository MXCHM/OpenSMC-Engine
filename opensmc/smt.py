"""Timestamp-aligned intermarket divergence at confirmed primary pivots."""
from .structure import Candle, confirmed_swings

def smt_divergences(primary, reference, left=2, right=2):
    """Compare reference extremes at consecutive primary pivot timestamps.
    Missing reference bars suppress comparisons; inputs must be closed bars.
    """
    for rows in (primary,reference):
        if any(len(r)!=6 for r in rows) or any(a[0]>=b[0] for a,b in zip(rows,rows[1:])):
            raise ValueError("Expected ordered OHLCV")
    ref={r[0]:Candle(r[2],r[3]) for r in reference}
    pivots=confirmed_swings([Candle(r[2],r[3]) for r in primary],left,right)
    previous={}
    result=[]
    for p in pivots:
        t=primary[p.pivot_index][0]
        old=previous.get(p.kind)
        previous[p.kind]=p
        if old is None or t not in ref or primary[old.pivot_index][0] not in ref:
            continue
        a,b=ref[primary[old.pivot_index][0]],ref[t]
        if p.kind=="high" and p.price>old.price and b.high<=a.high:
            direction="bearish"
        elif p.kind=="low" and p.price<old.price and b.low>=a.low:
            direction="bullish"
        else:
            continue
        result.append(dict(index=p.confirmed_index,pivot_index=p.pivot_index,direction=direction))
    return result
