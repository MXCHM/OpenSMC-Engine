import streamlit as st
import pandas as pd
from opensmc.scanner import discover,scan

st.set_page_config(page_title="Market Scanner",layout="wide")
st.title("OpenSMC — Market Scanner")
st.caption("Research candidates, not live recommendations. Scores are heuristic.")
exchange=st.selectbox("Exchange",["binance","bybit","kraken"])
tf=st.selectbox("Timeframe",["15m","1h","4h","1d"],index=1)
limit=st.slider("Top markets by quote volume",5,30,20)
score=st.slider("Minimum score",0,100,60)
age=st.slider("Maximum signal age (bars)",1,10,3)
if st.button("Scan / Сканировать"):
    try:
        with st.spinner("Scanning public closed candles..."):
            symbols=discover(exchange,limit)
            result=scan(symbols,tf,exchange,score,age)
        st.write("Markets scanned:",len(symbols))
        st.dataframe(pd.DataFrame(result["candidates"]))
        if not result["candidates"]:
            st.info("No matching setups")
        if result["errors"]:
            st.warning("Some markets failed")
            st.json(result["errors"])
    except Exception as exc:
        st.error(str(exc))
