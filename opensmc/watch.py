"""Foreground periodic scanner; stop with Ctrl-C."""
import argparse
import time
import json
from .scanner import discover,scan
from .history import save_candidates

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--exchange",choices=["binance","bybit","kraken"],default="binance")
    parser.add_argument("--tf",choices=["15m","1h","4h","1d"],default="1h")
    parser.add_argument("--interval",type=int,default=300)
    parser.add_argument("--db",default="~/.opensmc/signals.sqlite3")
    args=parser.parse_args()
    if args.interval<60:
        parser.error("Interval must be at least 60 seconds")
    try:
        while True:
            try:
                result=scan(discover(args.exchange),args.tf,args.exchange)
                new=save_candidates(args.db,args.exchange,args.tf,result["candidates"])
                print(json.dumps({"new":new,"errors":result["errors"]},allow_nan=False),flush=True)
            except Exception as exc:
                print(json.dumps({"error":str(exc)}),flush=True)
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("Scanner stopped.")

if __name__=="__main__":
    main()
