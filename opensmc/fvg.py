from dataclasses import dataclass
from .structure import Candle

@dataclass(frozen=True)
class Gap:
    index: int
    direction: str
    low: float
    high: float

def gaps(candles):
    result = []
    for i in range(2, len(candles)):
        a, c = candles[i-2], candles[i]
        if c.low > a.high:
            result.append(Gap(i, "bullish", a.high, c.low))
        elif c.high < a.low:
            result.append(Gap(i, "bearish", c.high, a.low))
    return result

def gap_updates(candles):
    active = []
    result = []
    by_index = {g.index:g for g in gaps(candles)}
    for i,c in enumerate(candles):
        remaining = []
        for g, touched in active:
            full = c.low <= g.low if g.direction == "bullish" else c.high >= g.high
            partial = c.low < g.high if g.direction == "bullish" else c.high > g.low
            if full:
                result.append((i,"FILLED",g))
            else:
                if partial and not touched:
                    result.append((i,"PARTIAL",g))
                remaining.append((g,touched or partial))
        active = remaining
        if i in by_index:
            active.append((by_index[i],False))
    return result
