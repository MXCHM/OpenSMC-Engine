"""Illustrative isolated-margin liquidation scenarios, not observed positions."""
from math import isfinite

def liquidation_scenarios(entry, leverages=(5,10,25,50), maintenance=0.005):
    if not isfinite(entry) or entry<=0 or not isfinite(maintenance) or not 0<=maintenance<1:
        raise ValueError("Invalid scenario inputs")
    out=[]
    for leverage in leverages:
        if not isfinite(leverage) or leverage<=1 or maintenance>=1/leverage:
            raise ValueError("Invalid leverage or maintenance")
        # Linear contracts, fixed maintenance rate, no fees or funding.
        out.append(dict(leverage=leverage,side="long",price=entry*(1-1/leverage)/(1-maintenance)))
        out.append(dict(leverage=leverage,side="short",price=entry*(1+1/leverage)/(1+maintenance)))
    return out
