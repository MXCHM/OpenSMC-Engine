"""Confirmed swing detection with explicit confirmation timing."""
from dataclasses import dataclass
from math import isfinite
from typing import Sequence

@dataclass(frozen=True)
class Candle:
    high: float
    low: float

    def __post_init__(self):
        if not (isfinite(self.high) and isfinite(self.low)) or self.high < self.low:
            raise ValueError("Invalid candle range")

@dataclass(frozen=True)
class Swing:
    kind: str
    pivot_index: int
    confirmed_index: int
    price: float

def confirmed_swings(candles: Sequence[Candle], left: int = 2, right: int = 2) -> list[Swing]:
    """Emit strict pivots only after right subsequent closed candles.

    Input must be chronological, closed candles. Equal highs/lows are excluded.
    Consumers must use confirmed_index, not pivot_index, for trading decisions.
    """
    if left < 1 or right < 1:
        raise ValueError("Window sizes must be positive")
    result = []
    for i in range(left, len(candles) - right):
        c = candles[i]
        neighbors = candles[i-left:i] + candles[i+1:i+right+1] if isinstance(candles, list) else list(candles[i-left:i]) + list(candles[i+1:i+right+1])
        if all(c.high > n.high for n in neighbors):
            result.append(Swing("high", i, i+right, c.high))
        if all(c.low < n.low for n in neighbors):
            result.append(Swing("low", i, i+right, c.low))
    return result
