"""Public derivatives data; no credentials or trading operations."""
from math import isfinite
from .heatmap import liquidity_buckets

EXCHANGES=("binance","bybit","okx","bitget","gate","hyperliquid")

def book_imbalance(book, depth=0.005):
    """Quote notional within a symmetric fractional distance from midprice."""
    if not isfinite(depth) or not 0<depth<1:
        raise ValueError("Invalid depth")
    bids,asks=book["bids"],book["asks"]
    if not bids or not asks:
        raise ValueError("Empty order book")
    for levels in (bids,asks):
        if any(not isfinite(p) or not isfinite(q) or p<=0 or q<0 for p,q,*_ in levels):
            raise ValueError("Invalid book level")
    bid=max(x[0] for x in bids)
    ask=min(x[0] for x in asks)
    if bid>=ask:
        raise ValueError("Crossed book")
    mid=(bid+ask)/2
    b=sum(p*q for p,q,*_ in bids if p>=mid*(1-depth))
    a=sum(p*q for p,q,*_ in asks if p<=mid*(1+depth))
    return dict(mid=mid,bid_notional=b,ask_notional=a,imbalance=(b-a)/(b+a) if b+a else None)

def snapshot(exchange, symbol="BTC/USDT:USDT", depth=0.005):
    """Linear perpetuals only. Unsupported endpoints return explicit errors."""
    import ccxt
    if exchange not in EXCHANGES:
        raise ValueError("Unsupported exchange")
    client=getattr(ccxt,exchange)({"enableRateLimit":True,"options":{"defaultType":"swap"}})
    client.load_markets()
    market=client.market(symbol)
    if not market.get("swap") or not market.get("linear"):
        raise ValueError("Expected linear perpetual market")
    result={"exchange":exchange,"symbol":symbol,"errors":{}}
    for key,method in (("funding","fetch_funding_rate"),("open_interest","fetch_open_interest"),("book","fetch_order_book")):
        try:
            data=getattr(client,method)(symbol)
            if key=="book":
                size=market.get("contractSize")
                if not size or size<=0:
                    raise ValueError("Missing contract size")
                normalized={side:[[p,q*size] for p,q,*_ in data[side]] for side in ("bids","asks")}
                result[key]=book_imbalance(normalized,depth)
                result[key]["timestamp"]=data.get("timestamp")
                result[key]["buckets"]=liquidity_buckets(normalized,tick=result[key]["mid"]*0.001)
            else:
                result[key]={k:data.get(k) for k in ("timestamp","fundingRate","fundingTimestamp","markPrice","openInterestAmount","openInterestValue")}
        except Exception as exc:
            result[key]=None
            result["errors"][key]=str(exc)
    result["received_at"]=client.milliseconds()
    return result
