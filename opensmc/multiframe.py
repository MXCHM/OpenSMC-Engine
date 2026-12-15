"""Closed higher-timeframe aggregation and causal SMA bias."""
from math import isfinite

def aggregate(rows, source_ms, target_ms):
    if source_ms<=0 or target_ms<source_ms or target_ms%source_ms:
        raise ValueError("Invalid timeframe ratio")
    groups={}
    for i,r in enumerate(rows):
        if len(r)!=6 or not all(isfinite(x) for x in r) or r[0]%source_ms or (i and r[0]<=rows[i-1][0]):
            raise ValueError("Invalid aligned OHLCV")
        if not r[3]<=min(r[1],r[4])<=max(r[1],r[4])<=r[2] or r[5]<0:
            raise ValueError("Invalid candle")
        groups.setdefault(r[0]//target_ms*target_ms,[]).append(r)
    out=[]
    for t,g in groups.items():
        if len(g)!=target_ms//source_ms or any(r[0]!=t+j*source_ms for j,r in enumerate(g)):
            continue
        out.append([t,g[0][1],max(r[2] for r in g),min(r[3] for r in g),g[-1][4],sum(r[5] for r in g)])
    return out

def htf_bias(rows, source_ms, target_ms, period=50):
    if period<1:
        raise ValueError("Invalid SMA period")
    higher=aggregate(rows,source_ms,target_ms)
    j=0
    closes=[]
    result=[]
    for i,r in enumerate(rows):
        while j<len(higher) and higher[j][0]+target_ms<=r[0]+source_ms:
            closes.append(higher[j][4])
            j+=1
        sma=sum(closes[-period:])/period if len(closes)>=period else None
        bias=None if sma is None else ("bullish" if closes[-1]>sma else "bearish" if closes[-1]<sma else "neutral")
        result.append(dict(index=i,sma=sma,bias=bias))
    return result
