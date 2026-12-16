from .engine import analyze
from .setups import generate_setups
from .replay_partial import replay_partial
from .performance import performance

def walkforward(rows,source_ms,train=1000,test=500,thresholds=(50,60,70),risk_pct=1):
    if train<100 or test<30 or not thresholds:
        raise ValueError("Invalid windows")
    if any(b[0]-a[0]!=source_ms for a,b in zip(rows,rows[1:])):
        raise ValueError("History contains gaps; use contiguous candles")
    output=[]
    for split in range(train,len(rows)-test+1,test):
        window=rows[split-train:split+test]
        result=analyze(window,source_ms=source_ms,target_ms=max(source_ms,14400000),sma_period=20)
        training=window[:train]
        training_result=analyze(training,source_ms=source_ms,target_ms=max(source_ms,14400000),sma_period=20)
        scores=[]
        for threshold in thresholds:
            plans=generate_setups(training,training_result,min_score=threshold)
            trades=replay_partial(window[:train],plans)
            stats=performance(trades,risk_pct=risk_pct)
            if stats["count"]>=5:
                scores.append((stats["total_return"],threshold))
        if not scores:
            output.append(dict(start=window[train][0],status="INSUFFICIENT_TRAIN_TRADES"))
            continue
        _,chosen=max(scores)
        plans=[p for p in generate_setups(window,result,min_score=chosen) if p["index"]>=train]
        trades=replay_partial(window,plans)
        stats=performance(trades,risk_pct=risk_pct)
        output.append(dict(start=window[train][0],end=window[-1][0],threshold=chosen,status="TESTED",**{k:v for k,v in stats.items() if k!="equity_curve"}))
    return output
