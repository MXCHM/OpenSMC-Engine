"""Public spot universe and historical setup scanner."""
from math import isfinite
from time import time
from .analytics import enrich_plans
from .correlation import return_correlation
from .market import fetch_candles
from .engine import analyze
from .setups import generate_setups

def top_symbols(markets,tickers,limit=20):
    if not 1<=limit<=100:
        raise ValueError("Invalid universe size")
    ranked=[]
    for symbol,m in markets.items():
        if not m.get("spot") or m.get("quote")!="USDT" or m.get("active") is False:
            continue
        volume=tickers.get(symbol,{}).get("quoteVolume")
        if isinstance(volume,(int,float)) and isfinite(volume) and volume>0:
            ranked.append((symbol,volume))
    return [s for s,v in sorted(ranked,key=lambda x:(-x[1],x[0]))[:limit]]

def scan(symbols, timeframe="1h", exchange="binance", min_score=60, max_age_bars=3, fetch=fetch_candles, now_ms=None, correlation_gate=False):
    durations={"15m":900000,"1h":3600000,"4h":14400000,"1d":86400000}
    if timeframe not in durations or max_age_bars<1:
        raise ValueError("Invalid scanner settings")
    source=durations[timeframe]
    target=max(source,14400000)
    benchmark=fetch('BTC/USDT',timeframe,500,exchange) if correlation_gate else []
    candidates,errors=[],{}
    for symbol in dict.fromkeys(symbols):
        try:
            rows=fetch(symbol,timeframe,500,exchange)
            if not rows:
                raise ValueError('No closed candles')
            if not 0<=(int(time()*1000) if now_ms is None else now_ms)-(rows[-1][0]+source)<=2*source:
                raise ValueError('Stale or future candle data')
            result=analyze(rows,source_ms=source,target_ms=target,sma_period=20)
            plans=generate_setups(rows,result,min_score=min_score)
            plans=enrich_plans(rows,plans)
            recent=[p for p in plans if len(rows)-1-p["index"]<max_age_bars]
            if recent:
                p=recent[-1]
                corr=None
                if correlation_gate:
                    cutoff=rows[p["index"]][0]
                    ref=[r for r in benchmark if r[0]<=cutoff]
                    corr=return_correlation(rows[:p["index"]+1],ref)
                    if corr is None or not ref or ref[-1][0]!=cutoff:
                        raise ValueError("Insufficient aligned BTC history")
                    if abs(corr)>=0.7:
                        trend=ref[-1][4]-ref[-21][4]
                        sign=1 if p["direction"]=="bullish" else -1
                        if sign*corr*trend<=0:
                            continue
                candidates.append(dict(p,symbol=symbol,age_bars=len(rows)-1-p["index"],btc_correlation=corr))
        except Exception as exc:
            errors[symbol]=str(exc)
    return dict(candidates=sorted(candidates,key=lambda p:(-p["score"],p["age_bars"],p["symbol"])),errors=errors)

def discover(exchange="binance",limit=20):
    import ccxt
    if exchange not in ("binance","bybit","kraken"):
        raise ValueError("Unsupported exchange")
    client=getattr(ccxt,exchange)({"enableRateLimit":True,"options":{"defaultType":"spot"}})
    markets=client.load_markets()
    return top_symbols(markets,client.fetch_tickers(),limit)
