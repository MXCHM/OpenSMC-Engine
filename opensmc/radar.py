"""Cross-exchange snapshots with explicit coverage and freshness."""
from concurrent.futures import ThreadPoolExecutor
from time import time
from math import isfinite
from .derivatives import snapshot

DEFAULT_MARKETS={"binance":"BTC/USDT:USDT","bybit":"BTC/USDT:USDT","okx":"BTC/USDT:USDT","bitget":"BTC/USDT:USDT","gate":"BTC/USDT:USDT","hyperliquid":"BTC/USDC:USDC"}

def collect(markets=None, depth=0.005, fetch=snapshot):
    markets=DEFAULT_MARKETS if markets is None else markets
    def one(item):
        exchange,symbol=item
        try:
            return fetch(exchange,symbol,depth)
        except Exception as exc:
            return dict(exchange=exchange,symbol=symbol,errors={"snapshot":str(exc)})
    with ThreadPoolExecutor(max_workers=6) as pool:
        return list(pool.map(one,markets.items()))

def summarize(snapshots, now_ms=None, max_age_ms=60000):
    """Combine only fresh USDT books for the same base asset.
    USDC books and unverified OI units remain separate.
    """
    now_ms=int(time()*1000) if now_ms is None else now_ms
    bids=asks=0.0
    used=[]
    base=None
    for s in snapshots:
        symbol=s.get("symbol","")
        if not symbol.endswith("/USDT:USDT"):
            continue
        book=s.get("book")
        if not book:
            continue
        ts=book.get("timestamp")
        if ts is None or not 0<=now_ms-ts<=max_age_ms:
            continue
        b,a=book.get("bid_notional"),book.get("ask_notional")
        if b is None or a is None or not all(isfinite(x) and x>=0 for x in (b,a)):
            continue
        asset=symbol.split("/")[0]
        if base is not None and asset!=base:
            raise ValueError("Mixed base assets")
        base=asset
        bids+=b
        asks+=a
        used.append(s["exchange"])
    return dict(base=base,quote="USDT",bid_notional=bids,ask_notional=asks,
                imbalance=(bids-asks)/(bids+asks) if bids+asks else None,
                included=used,coverage=len(used),requested=len(snapshots))
