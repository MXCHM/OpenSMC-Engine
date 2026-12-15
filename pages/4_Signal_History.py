import streamlit as st
import pandas as pd
from opensmc.history import recent_signals

st.set_page_config(page_title="Signal History",layout="wide")
st.title("OpenSMC — Signal History")
st.caption("Local research candidates; not executed trades.")
st.code("python -m opensmc.watch --tf 1h --interval 300",language="bash")
st.button("Refresh / Обновить")
try:
    records=recent_signals("~/.opensmc/signals.sqlite3")
    if records:
        df=pd.DataFrame(records)
        df["timestamp"]=pd.to_datetime(df["timestamp"],unit="ms",utc=True)
        st.dataframe(df)
    else:
        st.info("No stored signals yet. Start the scanner separately.")
except Exception as exc:
    st.error(str(exc))
