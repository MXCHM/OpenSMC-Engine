def plan_status(rows, plan):
    """Next-open hypothetical entry; stop takes precedence within ambiguous bars."""
    i=plan["index"]+1
    if i>=len(rows):
        return {"status":"WAITING","targets_hit":0}
    sign=1 if plan["direction"]=="bullish" else -1
    stop=plan["stop"]
    targets=plan["targets"]
    opening=rows[i][1]
    if sign*(opening-stop)<=0 or sign*(targets[-1]-opening)<=0:
        return {"status":"SKIPPED","targets_hit":0}
    hit=0
    for j in range(i,len(rows)):
        _,o,h,l,c,_=rows[j]
        if sign*(o-stop)<=0 or (l<=stop if sign==1 else h>=stop):
            return {"status":"STOPPED","targets_hit":hit,"exit_index":j}
        extreme=h if sign==1 else l
        hit=max(hit,sum(sign*(extreme-t)>=0 for t in targets))
        if hit==len(targets):
            return {"status":"COMPLETED","targets_hit":hit,"exit_index":j}
    return {"status":"OPEN","targets_hit":hit}
