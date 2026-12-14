"""Heuristic order blocks anchored to confirmed structure breaks."""
from dataclasses import dataclass
from math import isfinite
from typing import Sequence
from .structure import Candle
from .breaks import structure_breaks

@dataclass(frozen=True)
class BlockEvent:
    index: int
    kind: str
    direction: str
    origin: int
    low: float
    high: float

def order_blocks(candles: Sequence[Candle], opens: Sequence[float], closes: Sequence[float], left: int = 2, right: int = 2, atr_period: int = 14, min_atr: float = 1.0, lookback: int = 20) -> list[BlockEvent]:
    if len(candles) != len(opens) or len(candles) != len(closes) or atr_period < 1 or lookback < 1 or not isfinite(min_atr) or min_atr < 0:
        raise ValueError("Invalid input")
    for c, o in zip(candles, opens):
        if not isfinite(o) or not c.low <= o <= c.high:
            raise ValueError("Invalid open")
    breaks = {b.index: b for b in structure_breaks(candles, closes, left, right)}
    active = []
    events = []
    ranges = []
    used = set()
    for i, c in enumerate(candles):
        remaining = []
        for block, touched in active:
            invalid = closes[i] < block.low if block.direction == "bullish" else closes[i] > block.high
            overlap = c.low <= block.high and c.high >= block.low
            if invalid:
                events.append(BlockEvent(i, "INVALIDATED", block.direction, block.origin, block.low, block.high))
                continue
            if overlap and not touched:
                events.append(BlockEvent(i, "MITIGATED", block.direction, block.origin, block.low, block.high))
                touched = True
            remaining.append((block, touched))
        active = remaining
        b = breaks.get(i)
        if b and len(ranges) >= atr_period:
            atr = sum(ranges[-atr_period:]) / atr_period
            bullish = b.direction == "bullish"
            if (closes[i]-opens[i] if bullish else opens[i]-closes[i]) >= min_atr * atr:
                for j in range(i-1, max(-1, i-lookback-1), -1):
                    if (closes[j] < opens[j] if bullish else closes[j] > opens[j]):
                        key = (b.direction, j)
                        if key not in used:
                            block = BlockEvent(i, "CREATED", b.direction, j, candles[j].low, candles[j].high)
                            events.append(block)
                            active.append((block, False))
                            used.add(key)
                        break
        prev = closes[i-1] if i else opens[i]
        ranges.append(max(c.high-c.low, abs(c.high-prev), abs(c.low-prev)))
    return events
