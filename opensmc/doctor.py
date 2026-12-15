"""Opt-in live diagnostics; no credentials or orders."""
import argparse
import importlib.metadata
import json
import platform
import sys
from time import time
from .market import fetch_candles

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--live",action="store_true")
    args=parser.parse_args()
    report={"python":sys.version,"platform":platform.platform(),"architecture":platform.machine(),"dependencies":{},"exchanges":{}}
    ok=True
    for name in ("ccxt","streamlit","pandas"):
        try:
            report["dependencies"][name]=importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            report["dependencies"][name]="missing"
            ok=False
    if args.live:
        for exchange in ("binance","bybit","kraken"):
            try:
                rows=fetch_candles("BTC/USDT","1h",10,exchange)
                age=int(time()*1000)-rows[-1][0]-3600000 if rows else None
                fresh=age is not None and 0<=age<=7200000
                report["exchanges"][exchange]={"closed_rows":len(rows),"age_ms":age,"ok":fresh}
                ok=ok and fresh
            except Exception as exc:
                report["exchanges"][exchange]={"ok":False,"error":str(exc)}
                ok=False
    print(json.dumps(report,indent=2))
    return 0 if ok else 1

if __name__=="__main__":
    raise SystemExit(main())
