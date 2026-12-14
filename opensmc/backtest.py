"""Illustrative non-overlapping fixed-horizon trades, next-open execution."""
def replay(rows, signals, min_score=65, hold=10, fee=0.001, slippage=0.0005):
    if hold<1 or fee<0 or not 0<=slippage<1:
        raise ValueError("Invalid parameters")
    trades = []
    last_exit = -1
    for s in sorted(signals,key=lambda s:s["index"]):
        start = s["index"]+1
        end = start+hold
        if s["score"]<min_score or start<=last_exit or end>=len(rows):
            continue
        sign = 1 if s["direction"]=="bullish" else -1
        entry = rows[start][1]*(1+sign*slippage)
        exit = rows[end][1]*(1-sign*slippage)
        if entry<=0 or exit<=0:
            raise ValueError("Nonpositive price")
        net = sign*(exit-entry)/entry-fee*(1+exit/entry)
        trades.append({"entry":start,"exit":end,"direction":s["direction"],"net_return":net})
        last_exit = end
    return trades
