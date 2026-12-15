import sqlite3
from pathlib import Path

def download_history(exchange,symbol,tf,start_ms,end_ms,path="~/.opensmc/candles.sqlite3",max_pages=2000):
    import ccxt
    if exchange not in ("binance","bybit","kraken") or start_ms>=end_ms:
        raise ValueError("Invalid archive settings")
    client=getattr(ccxt,exchange)({"enableRateLimit":True,"options":{"defaultType":"spot"}})
    step=client.parse_timeframe(tf)*1000
    end_ms=min(end_ms,client.milliseconds())
    path=Path(path).expanduser()
    path.parent.mkdir(parents=True,exist_ok=True)
    cursor=start_ms
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE IF NOT EXISTS candles(exchange TEXT,symbol TEXT,tf TEXT,ts INTEGER,o REAL,h REAL,l REAL,c REAL,v REAL,PRIMARY KEY(exchange,symbol,tf,ts))")
        for _ in range(max_pages):
            if cursor>=end_ms:
                break
            batch=client.fetch_ohlcv(symbol,tf,since=cursor,limit=500)
            if not batch:
                break
            rows=[r[:6] for r in batch if cursor<=r[0] and r[0]+step<=end_ms]
            db.executemany("INSERT OR REPLACE INTO candles VALUES(?,?,?,?,?,?,?,?,?)",[(exchange,symbol,tf,*r) for r in rows])
            db.commit()
            nxt=max(r[0] for r in batch)+step
            if nxt<=cursor:
                break
            cursor=nxt
    return load_history(exchange,symbol,tf,start_ms,end_ms,step,path)

def load_history(exchange,symbol,tf,start_ms,end_ms,step,path="~/.opensmc/candles.sqlite3"):
    path=Path(path).expanduser()
    if not path.exists():
        return []
    with sqlite3.connect(path) as db:
        return [list(r) for r in db.execute("SELECT ts,o,h,l,c,v FROM candles WHERE exchange=? AND symbol=? AND tf=? AND ts>=? AND ts<=? ORDER BY ts",(exchange,symbol,tf,start_ms,end_ms-step))]
