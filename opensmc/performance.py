from math import isfinite

def performance(trades, allocation=1.0, *, risk_pct=None, initial_equity=1.0):
    """Illustrative fixed fraction of equity allocated per nonoverlapping trade."""
    if not 0<allocation<=1:
        raise ValueError("Invalid allocation")
    returns=[float(t["net_return"]) for t in trades]
    if any(not isfinite(x) for x in returns):
        raise ValueError("Invalid return")
    if not isfinite(initial_equity) or initial_equity<=0 or (risk_pct is not None and not 0<risk_pct<=100):
        raise ValueError("Invalid capital or risk")
    equity=peak=initial_equity
    curve=[equity]
    drawdown=0.0
    gains=losses=0.0
    for t,r in zip(trades,returns):
        fraction=allocation
        if risk_pct is not None:
            unit=t['risk_fraction']
            if not isfinite(unit) or unit<=0:
                raise ValueError('Invalid stop risk')
            fraction=min(allocation,risk_pct/100/unit)
        pnl=equity*fraction*r
        gains+=max(pnl,0)
        losses+=max(-pnl,0)
        equity=max(0,equity+pnl)
        peak=max(peak,equity)
        drawdown=max(drawdown,1-equity/peak)
        curve.append(equity)
    return dict(count=len(returns),win_rate=sum(r>0 for r in returns)/len(returns) if returns else None,
                profit_factor=gains/losses if losses else None,total_return=equity/initial_equity-1,
                max_drawdown=drawdown,equity_curve=curve)
