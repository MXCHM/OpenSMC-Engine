"""Explainable setup ranking, not calibrated probabilities."""
def rank_setups(result):
    features={x["index"]:x for x in result["features"]}
    ranges={x["index"]:x for x in result["ranges"]}
    htf={x["index"]:x for x in result["htf"]}
    sessions={x["index"]:x["active"] for x in result["sessions"]}
    out=[]
    for signal in result["signals"]:
        i,d=signal["index"],signal["direction"]
        f=features.get(i,{})
        zone=ranges.get(i,{}).get("zone")
        bias=htf.get(i,{}).get("bias")
        checks={
            "structure_score":signal["score"],
            "htf_alignment":15 if bias==d else -15 if bias in ("bullish","bearish") else 0,
            "displacement":10 if f.get("displacement")==d else 0,
            "dealing_range":10 if zone==("discount" if d=="bullish" else "premium") else 0,
            "recent_smt":10 if any(x["direction"]==d and i-10<=x["index"]<=i for x in result["smt"]) else 0,
            "active_session":5 if sessions.get(i) else 0,
        }
        out.append(dict(index=i,direction=d,score=round(max(0,min(100,sum(checks.values())/1.5)),2),components=checks,htf_bias=bias))
    return out
