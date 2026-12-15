"""Causal candle features and confirmed dealing ranges."""
from math import isfinite
from .structure import Candle, confirmed_swings

def candle_features(rows, period=14, displacement=1.5):
    """Use prior ATR for displacement; timestamps are closed OHLCV bars."""
    if period < 1 or not isfinite(displacement) or displacement <= 0:
        raise ValueError("Invalid feature settings")
    ranges, out = [], []
    for i, row in enumerate(rows):
        _, o, h, l, c, v = row
        if not all(isfinite(x) for x in row) or not l <= min(o,c) <= max(o,c) <= h or v < 0:
            raise ValueError("Invalid OHLCV")
        if i and row[0] <= rows[i-1][0]:
            raise ValueError("Unordered timestamps")
        atr = sum(ranges[-period:])/period if len(ranges)>=period else None
        body = abs(c-o)
        span = h-l
        upper, lower = h-max(o,c), min(o,c)-l
        prev = rows[i-1] if i else None
        engulf = None
        if prev:
            po, pc = prev[1], prev[4]
            if c>o and pc<po and o<=pc and c>=po:
                engulf = "bullish"
            elif c<o and pc>po and o>=pc and c<=po:
                engulf = "bearish"
        pin = None
        if span>0 and body<=span/3:
            if lower>=2*span/3: pin="bullish"
            elif upper>=2*span/3: pin="bearish"
        impulse = ("bullish" if c>o else "bearish") if atr and body>=atr*displacement else None
        out.append(dict(index=i, prior_atr=atr, engulfing=engulf, pin_bar=pin, displacement=impulse))
        ranges.append(max(span,abs(h-prev[4]),abs(l-prev[4])) if prev else span)
    return out

def dealing_ranges(rows, left=2, right=2):
    """Latest confirmed high/low pair; no retroactive assignment."""
    pivots = confirmed_swings([Candle(r[2],r[3]) for r in rows],left,right)
    by_index = {}
    for p in pivots:
        by_index.setdefault(p.confirmed_index,[]).append(p)
    high = low = None
    out = []
    for i,r in enumerate(rows):
        for p in by_index.get(i,[]):
            if p.kind=="high": high=p.price
            else: low=p.price
        if high is None or low is None or high<=low:
            continue
        mid=(high+low)/2
        zone="outside" if not low<=r[4]<=high else ("premium" if r[4]>mid else "discount" if r[4]<mid else "equilibrium")
        out.append(dict(index=i,high=high,low=low,equilibrium=mid,zone=zone))
    return out
