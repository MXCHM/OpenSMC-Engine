"""Local persistent research signal history."""
import sqlite3
import json
from pathlib import Path

def save_candidates(path, exchange, timeframe, candidates):
    path=Path(path).expanduser()
    path.parent.mkdir(parents=True,exist_ok=True)
    inserted=[]
    with sqlite3.connect(path) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS signals (
            exchange TEXT, symbol TEXT, timeframe TEXT, timestamp INTEGER,
            direction TEXT, payload TEXT,
            PRIMARY KEY(exchange,symbol,timeframe,timestamp,direction))""")
        for p in candidates:
            cur=db.execute("INSERT OR IGNORE INTO signals VALUES (?,?,?,?,?,?)",
                (exchange,p["symbol"],timeframe,p["timestamp"],p["direction"],json.dumps(p,allow_nan=False)))
            if cur.rowcount:
                inserted.append(p)
    return inserted

def recent_signals(path, limit=100):
    if not 1<=limit<=10000:
        raise ValueError("Invalid history limit")
    path=Path(path).expanduser()
    if not path.exists():
        return []
    with sqlite3.connect(path) as db:
        rows=db.execute("SELECT exchange,timeframe,payload FROM signals ORDER BY timestamp DESC LIMIT ?",(limit,)).fetchall()
    return [dict(json.loads(p),exchange=e,timeframe=t) for e,t,p in rows]
