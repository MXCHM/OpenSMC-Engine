def market_context(rows,period=20):
    if period<2:
        raise ValueError("Invalid period")
    out=[]
    for i in range(period,len(rows)):
        window=rows[i-period:i+1]
        change=window[-1][4]-window[0][4]
        path=sum(abs(b[4]-a[4]) for a,b in zip(window,window[1:]))
        efficiency=abs(change)/path if path else 0
        mean_volume=sum(r[5] for r in window[:-1])/period
        atr=sum(max(b[2]-b[3],abs(b[2]-a[4]),abs(b[3]-a[4])) for a,b in zip(window,window[1:]))/period
        out.append(dict(atr_pct=100*atr/window[-1][4] if window[-1][4]>0 else None,index=i,regime=("UP" if change>0 else "DOWN") if efficiency>=.4 else "RANGE",
                        efficiency=efficiency,relative_volume=window[-1][5]/mean_volume if mean_volume>0 else None))
    return out
