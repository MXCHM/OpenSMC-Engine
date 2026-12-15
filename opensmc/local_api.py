"""Read-only loopback API for the browser companion."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from dataclasses import asdict, is_dataclass
import json
import re
from .market import fetch_candles
from .engine import analyze
from .setups import generate_setups

def analysis_payload(asset, timeframe):
    if not re.fullmatch(r"[A-Z0-9]{2,15}",asset) or timeframe not in ("15m","1h","4h","1d"):
        raise ValueError("Invalid asset or timeframe")
    rows=fetch_candles(asset+"/USDT",timeframe,500,"binance")
    result=analyze(rows)
    plans=generate_setups(rows,result)
    return dict(asset=asset,timeframe=timeframe,last_timestamp=rows[-1][0] if rows else None,
                last_close=rows[-1][4] if rows else None,plans=plans[-5:])

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get("Host")!="127.0.0.1:8765":
            self.send_error(403)
            return
        parsed=urlparse(self.path)
        try:
            if parsed.path=="/health":
                payload={"status":"ok"}
            elif parsed.path=="/analysis":
                q=parse_qs(parsed.query)
                payload=analysis_payload(q.get("asset",["BTC"])[0],q.get("tf",["1h"])[0])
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
