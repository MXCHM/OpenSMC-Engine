"""Spot/perpetual close basis on matching closed candle timestamps."""
from math import isfinite

def close_basis(spot, perpetual):
    for rows in (spot,perpetual):
        if any(len(r)!=6 or not isfinite(r[0]) or not isfinite(r[4]) or r[4]<=0 for r in rows):
            raise ValueError("Invalid OHLCV")
        if any(a[0]>=b[0] for a,b in zip(rows,rows[1:])):
            raise ValueError("Expected ordered unique timestamps")
    prices={r[0]:r[4] for r in spot}
    return [dict(timestamp=r[0],spot=prices[r[0]],perpetual=r[4],
                 basis_pct=100*(r[4]/prices[r[0]]-1))
            for r in perpetual if r[0] in prices]
