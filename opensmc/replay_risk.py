"""Single-position historical replay with conservative intrabar ordering."""
def replay_plans(rows, plans, hold=30, fee=0.001, slippage=0.0005):
    if hold<1 or not 0<=fee<1 or not 0<=slippage<1:
        raise ValueError("Invalid replay settings")
    out=[]
    last_exit=-1
    for p in sorted(plans,key=lambda x:x["index"]):
        i=p["index"]+1
        if i<=last_exit or i>=len(rows):
            continue
        if p["direction"] not in ("bullish","bearish"):
            raise ValueError("Invalid direction")
        sign=1 if p["direction"]=="bullish" else -1
        stop,target=p["stop"],p["targets"][-1]
        opening=rows[i][1]
        if sign*(opening-stop)<=0 or sign*(target-opening)<=0:
            continue
        entry=opening*(1+sign*slippage)
        if sign*(entry-stop)<=0 or sign*(target-entry)<=0:
            continue
        end=min(i+hold-1,len(rows)-1)
        exit_price=None
        for j in range(i,end+1):
            _,o,h,l,c,_=rows[j]
            if sign*(o-stop)<=0:
                exit_price,reason=o,"STOP_GAP"
            elif sign*(o-target)>=0:
                exit_price,reason=target,"TARGET"
            elif (l<=stop if sign==1 else h>=stop):
                exit_price,reason=stop,"STOP"
            elif (h>=target if sign==1 else l<=target):
                exit_price,reason=target,"TARGET"
            if exit_price is not None:
                break
        if exit_price is None:
            if end<i+hold-1:
                break
            j=end
            exit_price,reason=rows[j][4],"TIME"
        fill=exit_price*(1-sign*slippage)
        net=sign*(fill-entry)-fee*(entry+fill)
        stop_fill=stop*(1-sign*slippage)
        unit_risk=sign*(entry-stop_fill)+fee*(entry+stop_fill)
        out.append(dict(risk_fraction=unit_risk/entry,signal_index=p["index"],entry_index=i,exit_index=j,entry=entry,exit=fill,reason=reason,net_return=net/entry))
        last_exit=j
    return out
