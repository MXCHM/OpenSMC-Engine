"""Pearson correlation of aligned close-to-close returns."""
from math import isfinite,sqrt

def return_correlation(primary,reference,period=30):
    if period<2:
        raise ValueError("Invalid period")
    def returns(rows):
        if any(len(r)!=6 or not isfinite(r[4]) or r[4]<=0 for r in rows) or any(a[0]>=b[0] for a,b in zip(rows,rows[1:])):
            raise ValueError("Invalid ordered candles")
        return {(a[0],b[0]):b[4]/a[4]-1 for a,b in zip(rows,rows[1:])}
    a,b=returns(primary),returns(reference)
    keys=sorted(a.keys() & b.keys())[-period:]
    if len(keys)<period:
        return None
    x,y=[a[k] for k in keys],[b[k] for k in keys]
    mx,my=sum(x)/period,sum(y)/period
    dx,dy=[v-mx for v in x],[v-my for v in y]
    den=sqrt(sum(v*v for v in dx)*sum(v*v for v in dy))
    return max(-1,min(1,sum(u*v for u,v in zip(dx,dy))/den)) if den else None
