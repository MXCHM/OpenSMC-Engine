"""User-supplied event calendar; no fabricated live news."""
from math import isfinite

def event_filter(events, timestamp_ms, before_minutes=30, after_minutes=30):
    if not all(isfinite(x) and x>=0 for x in (before_minutes,after_minutes)) or not isfinite(timestamp_ms):
        raise ValueError("Invalid event window")
    active=[]
    for event in events:
        t=event["timestamp"]
        if not isfinite(t):
            raise ValueError("Invalid event timestamp")
        if event.get("impact")=="high" and t-before_minutes*60000<=timestamp_ms<=t+after_minutes*60000:
            active.append(event)
    return dict(blocked=bool(active),events=active)

def explain_setup(plan):
    """Deterministic explanation of existing factors, not an AI forecast."""
    components=plan.get("components",{})
    reasons=[{"factor":k,"points":v} for k,v in components.items() if v!=0]
    return dict(direction=plan["direction"],score=plan["score"],reasons=reasons,
                entry=plan["entry"],stop=plan["stop"],targets=plan["targets"],
                warning="Heuristic score, not a calibrated probability. Historical candidate.")
