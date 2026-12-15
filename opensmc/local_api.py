"""Read-only loopback API for the browser companion."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from threading import BoundedSemaphore
from time import time

_slots = BoundedSemaphore(2)
import json
import re
from .market import fetch_candles
from .engine import analyze
from .setups import generate_setups

def analysis_payload(asset, timeframe):
    if not re.fullmatch(r"[A-Z0-9]{2,15}",asset) or timeframe not in ("15m","1h","4h","1d"):
        raise ValueError("Invalid asset or timeframe")
    rows=fetch_candles(asset+"/USDT",timeframe,500,"binance")
    duration={"15m":900000,"1h":3600000,"4h":14400000,"1d":86400000}[timeframe]
    if not rows or not 0<=int(time()*1000)-rows[-1][0]-duration<=2*duration:
        raise ValueError("Missing or stale closed candles")
    result=analyze(rows)
    plans=generate_setups(rows,result)
    return dict(asset=asset,timeframe=timeframe,last_timestamp=rows[-1][0] if rows else None,
                last_close=rows[-1][4] if rows else None,plans=plans[-5:])

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get("Host")!="127.0.0.1:8765":
            self.send_error(403)
            return
        if self.headers.get("Sec-Fetch-Site") == "cross-site" and not self.headers.get("Origin","").startswith("chrome-extension://"):
            self.send_error(403)
            return
        if len(self.path)>1024:
            self.send_error(414)
            return
        parsed=urlparse(self.path)
        try:
            if parsed.path=="/health":
                payload={"status":"ok"}
            elif parsed.path=="/analysis":
                q=parse_qs(parsed.query)
                if not _slots.acquire(blocking=False):
                    self.send_error(429)
                    return
                try:
                    payload=analysis_payload(q.get("asset",["BTC"])[0],q.get("tf",["1h"])[0])
                finally:
                    _slots.release()
            else:
                self.send_error(404)
                return
            status=200
        except ValueError as exc:
            status,payload=400,{"error":str(exc)}
        except Exception:
            status,payload=502,{"error":"Market data unavailable"}
        body=json.dumps(payload,allow_nan=False).encode()
        self.send_response(status)
        self.send_header("Content-Type","application/json")
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__=="__main__":
    ThreadingHTTPServer(("127.0.0.1",8765),Handler).serve_forever()
