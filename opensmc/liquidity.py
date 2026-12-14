"""Price-based liquidity proxies using confirmed pivots."""
from dataclasses import dataclass
from math import isfinite
from typing import Sequence
from .structure import Candle, confirmed_swings

@dataclass(frozen=True)
class LiquidityEvent:
    index: int
    kind: str
    side: str
    price: float
    pivot_index: int

def liquidity_events(candles: Sequence[Candle], closes: Sequence[float], left: int = 2, right: int = 2, tolerance: float = 0.001) -> list[LiquidityEvent]:
    """Emit levels, equal-pivot matches, sweeps and close-through invalidations.

    Tolerance is a relative price fraction. Each level is consumed once.
    Newly confirmed levels become eligible for sweeps on the next candle.
    """
    if len(candles) != len(closes) or not isfinite(tolerance) or tolerance < 0:
        raise ValueError("Invalid input")
    by_index = {}
    for pivot in confirmed_swings(candles, left, right):
        by_index.setdefault(pivot.confirmed_index, []).append(pivot)
    active = []
    events = []
    for i, (c, close) in enumerate(zip(candles, closes)):
        if not isfinite(close) or not c.low <= close <= c.high:
            raise ValueError("Invalid close")
        remaining = []
        for p in active:
            high = p.kind == "high"
            side = "BSL" if high else "SSL"
            crossed = c.high > p.price if high else c.low < p.price
            if crossed:
                returned = close < p.price if high else close > p.price
                events.append(LiquidityEvent(i, "SWEEP" if returned else "CONSUMED", side, p.price, p.pivot_index))
            else:
                remaining.append(p)
        active = remaining
        for p in by_index.get(i, []):
            side = "BSL" if p.kind == "high" else "SSL"
            events.append(LiquidityEvent(i, "LEVEL", side, p.price, p.pivot_index))
            if any(q.kind == p.kind and abs(q.price-p.price) <= tolerance * max(abs(q.price), abs(p.price)) for q in active):
                events.append(LiquidityEvent(i, "EQH" if p.kind == "high" else "EQL", side, p.price, p.pivot_index))
            active.append(p)
    return events
