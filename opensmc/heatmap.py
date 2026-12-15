"""Visible order-book liquidity and OHLCV volume proxies."""
from math import floor,isfinite

def liquidity_buckets(book, tick=100.0):
    """Bucket normalized base-quantity orders into quote-notional price bins."""
    if not isfinite(tick) or tick<=0:
        raise ValueError("Invalid bucket width")
    bins={}
    for side in ("bids","asks"):
        for p,q,*_ in book[side]:
            if not all(isfinite(x) for x in (p,q)) or p<=0 or q<0:
                raise ValueError("Invalid order level")
            k=floor(p/tick)
            bucket=bins.setdefault(k,dict(low=k*tick,high=(k+1)*tick,bids=0.0,asks=0.0))
            bucket[side]+=p*q
    return [bins[k] for k in sorted(bins)]

def candle_volume_proxy(rows):
    """Close-location weighted volume; not actual aggressor trade delta."""
    out=[]
    for i,r in enumerate(rows):
        _,o,h,l,c,v=r
        if not all(isfinite(x) for x in r) or not l<=min(o,c)<=max(o,c)<=h or v<0:
            raise ValueError("Invalid candle")
        imbalance=(2*c-h-l)/(h-l) if h>l else 0.0
        out.append(dict(index=i,volume=v,imbalance_proxy=imbalance,delta_proxy=v*imbalance))
    return out
