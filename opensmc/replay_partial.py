from math import isfinite

def replay_partial(rows, plans, hold=30, fee=.001, slippage=.0005,
                   weights=(.4,.3,.3), breakeven=True, trail=None, *,
                   close_on_end=False):
    """Single position; stop first on ambiguous bars; stop changes apply next bar.

    By default, omit positions without a completed outcome. Finite backtests can
    opt in to closing any remainder at the last available close instead.
    """
    if hold<1 or not 0<=fee<1 or not 0<=slippage<1 or len(weights)!=3 or any(w<=0 for w in weights) or abs(sum(weights)-1)>1e-9 or (trail is not None and not 0<trail<1):
        raise ValueError("Invalid replay settings")
    out=[]
    last_exit=-1
    for p in sorted(plans,key=lambda p:p["index"]):
        i=p["index"]+1
        if i<=last_exit or i>=len(rows):
            continue
        if p["direction"] not in ("bullish","bearish"):
            raise ValueError("Invalid direction")
        sign=1 if p["direction"]=="bullish" else -1
        stop=p["stop"]
        targets=p["targets"]
        if len(targets)!=3 or any(not isfinite(x) or x<=0 for x in [stop,*targets]) or any(sign*(b-a)<=0 for a,b in zip(targets,targets[1:])):
            raise ValueError("Invalid stop or target sequence")
        opening=rows[i][1]
        entry=opening*(1+sign*slippage)
        if len(targets)!=3 or sign*(opening-stop)<=0 or sign*(entry-stop)<=0 or sign*(targets[0]-opening)<=0 or sign*(targets[0]-entry)<=0:
            continue
        risk=(sign*(entry-stop*(1-sign*slippage))+fee*(entry+stop*(1-sign*slippage)))/entry
        remaining=1.
        net=0.
        hit=0
        exits=[]
        def close_part(price,weight,j,reason):
            fill=price*(1-sign*slippage)
            exits.append(dict(index=j,price=fill,weight=weight,reason=reason))
            return weight*(sign*(fill-entry)-fee*(entry+fill))/entry
        end=min(i+hold-1,len(rows)-1)
        for j in range(i,end+1):
            _,o,h,l,c,_=rows[j]
            if sign*(o-stop)<=0 or (l<=stop if sign==1 else h>=stop):
                net+=close_part(o if sign*(o-stop)<=0 else stop,remaining,j,"STOP")
                remaining=0
                break
            extreme=h if sign==1 else l
            while hit<3 and sign*(extreme-targets[hit])>=0:
                net+=close_part(targets[hit],weights[hit],j,f"TP{hit+1}")
                remaining-=weights[hit]
                hit+=1
            if hit==3:
                remaining=0
                break
            if hit and breakeven:
                # Fee-adjusted stop trigger for the remaining position.
                be=entry*(1+sign*fee)/(1-sign*fee)/(1-sign*slippage)
                stop=max(stop,be) if sign==1 else min(stop,be)
            if hit and trail is not None:
                candidate=extreme*(1-sign*trail)
                stop=max(stop,candidate) if sign==1 else min(stop,candidate)
            timed_out=j==i+hold-1
            if timed_out or (close_on_end and j==len(rows)-1):
                net+=close_part(c,remaining,j,"TIME" if timed_out else "END_OF_TEST")
                remaining=0
        if remaining>1e-9:
            break
        out.append(dict(signal_index=p["index"],entry_index=i,exit_index=j,entry=entry,
                        net_return=net,risk_fraction=risk,targets_hit=hit,exits=exits))
        last_exit=j
    return out
