"""Configurable session windows using IANA time zones."""
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

DEFAULT_WINDOWS = (
    ("asia", "America/New_York", 20*60, 0),
    ("london", "America/New_York", 2*60, 5*60),
    ("new_york", "America/New_York", 7*60, 10*60),
)

def active_sessions(timestamp_ms, windows=DEFAULT_WINDOWS):
    """Classify a bar opening timestamp; end is exclusive."""
    instant=datetime.fromtimestamp(timestamp_ms/1000,timezone.utc)
    result=[]
    for name,zone,start,end in windows:
        if not 0<=start<1440 or not 0<=end<1440 or start==end:
            raise ValueError("Invalid session window")
        local=instant.astimezone(ZoneInfo(zone))
        minute=local.hour*60+local.minute
        if (start<=minute<end if start<end else minute>=start or minute<end):
            result.append(name)
    return result
