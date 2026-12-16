from .engine import analyze
from .setups import generate_setups
from .replay_partial import replay_partial
from .performance import performance

def walkforward(rows,source_ms,train=1000,test=500,thresholds=(50,60,70),risk_pct=1):
    """Tune each fold on past data and replay the test folds as one position stream.

    Per-fold metrics group trades by signal time, even if they exit later.
    The replay ends at the last complete test fold, not the unfinished tail.
    """
    if train<100 or test<30 or not thresholds:
        raise ValueError("Invalid windows")
    if any(b[0]-a[0]!=source_ms for a,b in zip(rows,rows[1:])):
        raise ValueError("History contains gaps; use contiguous candles")
    output=[]
    test_plans=[]
    last_end=train
    for split in range(train,len(rows)-test+1,test):
        last_end=split+test
        offset=split-train
        window=rows[offset:last_end]
        training=window[:train]
        training_result=analyze(training,source_ms=source_ms,target_ms=max(source_ms,14400000),sma_period=20)
        scores=[]
        for threshold in thresholds:
            plans=generate_setups(training,training_result,min_score=threshold)
            trades=replay_partial(training,plans)
            stats=performance(trades,risk_pct=risk_pct)
            if stats["count"]>=5:
                scores.append((stats["total_return"],threshold))
        if not scores:
            output.append(dict(start=window[train][0],status="INSUFFICIENT_TRAIN_TRADES"))
            continue
        _,chosen=max(scores)
        result=analyze(window,source_ms=source_ms,target_ms=max(source_ms,14400000),sma_period=20)
        for plan in generate_setups(window,result,min_score=chosen):
            if train<=plan["index"]<len(window):
                test_plans.append(dict(plan,index=offset+plan["index"]))
        output.append(dict(start=window[train][0],end=window[-1][0],threshold=chosen,status="TESTED"))

    # One replay keeps open positions (and their remaining size/stop) across
    # boundaries and prevents new entries while a prior position is open.
    by_fold=[[] for _ in output]
    if test_plans:
        for trade in replay_partial(rows[:last_end],test_plans,close_on_end=True):
            fold=(trade["signal_index"]-train)//test
            by_fold[fold].append(trade)
    for entry,trades in zip(output,by_fold):
        if entry["status"]=="TESTED":
            stats=performance(trades,risk_pct=risk_pct)
            entry.update({k:v for k,v in stats.items() if k!="equity_curve"})
    return output
