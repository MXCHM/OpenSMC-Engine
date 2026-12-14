"""Public exchange data only; no credentials or order execution."""
def fetch_candles(symbol="BTC/USDT", timeframe="1h", limit=500, exchange="binance"):
    import ccxt
    if exchange not in {"binance","kraken","bybit"}:
        raise ValueError("Unsupported exchange")
    client = getattr(ccxt, exchange)({"enableRateLimit":True})
    rows = client.fetch_ohlcv(symbol,timeframe,limit=limit)
    duration = client.parse_timeframe(timeframe)*1000
    now = client.milliseconds()
    return [row for row in rows if row[0]+duration <= now]
