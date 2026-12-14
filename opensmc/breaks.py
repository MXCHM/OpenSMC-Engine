"""Close-confirmed market structure breaks."""
from dataclasses import dataclass
from math import isfinite
from typing import Sequence
from .structure import Candle, confirmed_swings

@dataclass(frozen=True)
class Break:
    index: int
    direction: str
    kind: str
    level: float
    pivot_index: int

def structure_breaks(candles: Sequence[Candle], closes: Sequence[float], left: int = 2, right: int = 2) -> list[Break]:
    """Track latest confirmed pivot per side; classify breaks by prior break direction."""
    if len(candles) != len(closes):
        raise ValueError("Length mismatch")
    swings = confirmed_swings(candles, left, right)
    pending = iter(swings)
    next_swing = next(pending, None)
    levels = {}
    bias = None
    events = []
    for i, (candle, close) in enumerate(zip(candles, closes)):
        if not isfinite(close) or not candle.low <= close <= candle.high:
            raise ValueError("Invalid close")
        while next_swing is not None and next_swing.confirmed_index <= i:
            levels[next_swing.kind] = next_swing
            next_swing = next(pending, None)
        candidates = [(side, direction) for side, direction in (("high", "bullish"), ("low", "bearish")) if side in levels and (close > levels[side].price if side == "high" else close < levels[side].price)]
        if len(candidates) != 1:
            continue
        side, direction = candidates[0]
        pivot = levels.pop(side)
        kind = "INITIAL" if bias is None else "BOS" if bias == direction else "CHoCH"
        events.append(Break(i, direction, kind, pivot.price, pivot.pivot_index))
        bias = direction
    return events
