from .structure import Candle
from .breaks import structure_breaks
from .liquidity import liquidity_events
from .order_blocks import order_blocks
from .fvg import gaps

from .advanced import candle_features, dealing_ranges
from .sessions import active_sessions
from .multiframe import htf_bias
from .smt import smt_divergences

def analyze(rows, *, reference=None, source_ms=None, target_ms=None, sma_period=50, atr_period=14, displacement=1.5):
    """Rows: timestamp, open, high, low, close, volume. Closed candles only."""
    if any(len(r)!=6 for r in rows) or any(a[0]>=b[0] for a,b in zip(rows,rows[1:])):
        raise ValueError("Expected ordered unique OHLCV rows")
    features = candle_features(rows, atr_period, displacement)
    candles = [Candle(r[2],r[3]) for r in rows]
    opens = [r[1] for r in rows]
    closes = [r[4] for r in rows]
    breaks = structure_breaks(candles,closes)
    liquidity = liquidity_events(candles,closes)
    blocks = order_blocks(candles,opens,closes)
    fvgs = gaps(candles)
    signals = []
    for b in breaks:
        if b.kind == "INITIAL":
            continue
        side = "SSL" if b.direction == "bullish" else "BSL"
        score = 40
        score += 25 * any(e.kind=="SWEEP" and e.side==side and b.index-10<=e.index<=b.index for e in liquidity)
        score += 20 * any(g.direction==b.direction and b.index-5<=g.index<=b.index for g in fvgs)
        score += 15 * any(e.kind=="CREATED" and e.direction==b.direction and e.index==b.index for e in blocks)
        signals.append({"index":b.index,"direction":b.direction,"score":score})
    if (source_ms is None) != (target_ms is None):
        raise ValueError("Both timeframe durations are required")
    return {"breaks":breaks,"liquidity":liquidity,"blocks":blocks,"gaps":fvgs,"signals":signals,
            "features":features,"ranges":dealing_ranges(rows),
            "sessions":[dict(index=i,active=active_sessions(r[0])) for i,r in enumerate(rows)],
            "htf":htf_bias(rows,source_ms,target_ms,sma_period) if source_ms is not None else [],
            "smt":smt_divergences(rows,reference) if reference is not None else []}
