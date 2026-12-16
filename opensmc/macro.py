import json
from urllib.request import Request,urlopen
from datetime import datetime,timezone

def public_json(url):
    with urlopen(Request(url,headers={"User-Agent":"OpenSMC/0.9"}),timeout=10) as response:
        return json.loads(response.read(2000000))

def macro_snapshot(fetch=public_json):
    out={"received_at":datetime.now(timezone.utc).isoformat(),"errors":{}}
    try:
        item=fetch("https://api.alternative.me/fng/?limit=1")["data"][0]
        value=int(item["value"])
        if not 0<=value<=100:
            raise ValueError("Invalid sentiment")
        out["fear_greed"]={"value":value,"classification":item["value_classification"],"timestamp":int(item["timestamp"])}
    except Exception as exc:
        out["errors"]["fear_greed"]=str(exc)
    try:
        data=fetch("https://api.coingecko.com/api/v3/global")["data"]
        out["global_market"]={"btc_dominance":float(data["market_cap_percentage"]["btc"]),
            "eth_dominance":float(data["market_cap_percentage"]["eth"]),
            "market_cap_change_24h_pct":float(data["market_cap_change_percentage_24h_usd"]),
            "timestamp":data["updated_at"]}
    except Exception as exc:
        out["errors"]["global_market"]=str(exc)
    return out
