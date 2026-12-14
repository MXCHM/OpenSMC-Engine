import streamlit as st
import pandas as pd
from opensmc.market import fetch_candles
from opensmc.engine import analyze
from opensmc.backtest import replay

st.title("OpenSMC Engine — research preview")
st.caption("Experimental analytics, not investment advice.")
exchange = st.selectbox("Exchange",["binance","kraken","bybit"])
symbol = st.text_input("Symbol","BTC/USDT")
tf = st.selectbox("Timeframe",["15m","1h","4h","1d"])
if st.button("Analyze"):
    try:
        rows = fetch_candles(symbol,tf,500,exchange)
        result = analyze(rows)
        df = pd.DataFrame(rows,columns=["timestamp","open","high","low","close","volume"])
        df["timestamp"] = pd.to_datetime(df["timestamp"],unit="ms",utc=True)
        st.line_chart(df.set_index("timestamp")["close"])
        for key in result:
            st.subheader(key)
            st.dataframe(pd.DataFrame(result[key]))
        st.subheader("Illustrative historical replay")
        st.dataframe(pd.DataFrame(replay(rows,result["signals"])))
    except Exception as exc:
        st.error(str(exc))
