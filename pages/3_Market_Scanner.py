import streamlit as st
import pandas as pd
import json
from opensmc.history import save_candidates
from opensmc.plan_status import plan_status
from time import time
from opensmc.fundamentals import event_filter, explain_setup
from opensmc.scanner import discover,scan

st.set_page_config(page_title="Market Scanner",layout="wide")
st.title("OpenSMC — Market Scanner")
st.caption("Research candidates, not live recommendations. Scores are heuristic.")
exchange=st.selectbox("Exchange",["binance","bybit","kraken"])
tf=st.selectbox("Timeframe",["15m","1h","4h","1d"],index=1)
limit=st.slider("Top markets by quote volume",5,30,20)
score=st.slider("Minimum score",0,100,60)
age=st.slider("Maximum signal age (bars)",1,10,3)
correlation_gate=st.checkbox("Фильтр корреляции BTC (30 доходностей, порог 0.7)",value=False)
calendar=st.file_uploader("Optional event calendar JSON (UTC epoch milliseconds, impact, title)",type=["json"])
auto=st.checkbox("Автоматическое сканирование каждые 5 минут")
run=st.button("Scan / Сканировать")
@st.fragment(run_every=300 if auto else None)
def scanner_panel():
    if not (run or auto):
        return
    try:
        events=json.loads(calendar.getvalue()) if calendar is not None else []
        if not isinstance(events,list):
            raise ValueError("Expected event list")
        gate=event_filter(events,int(time()*1000))
        if calendar is None:
            st.warning("No event calendar supplied; news risk unknown.")
        elif gate["blocked"]:
            st.warning("High-impact event window: candidates suppressed.")
            st.json(gate["events"])
            st.stop()
        with st.spinner("Scanning public closed candles..."):
            symbols=discover(exchange,limit)
            result=scan(symbols,tf,exchange,score,age,correlation_gate=correlation_gate)
        new=save_candidates("~/.opensmc/signals.sqlite3",exchange,tf,result["candidates"])
        st.metric("Новые уникальные сетапы",len(new))
        if new:
            st.toast(f"Новые сетапы: {len(new)}")
        st.write("Markets scanned:",len(symbols))
        st.dataframe(pd.DataFrame(result["candidates"]))
        for p in result["candidates"]:
            with st.expander(p["symbol"]+" — "+p["direction"]):
                st.json(explain_setup(p))
        if not result["candidates"]:
            st.info("No matching setups")
        if result["errors"]:
            st.warning("Some markets failed")
            st.json(result["errors"])
    except Exception as exc:
        st.error(str(exc))

scanner_panel()
