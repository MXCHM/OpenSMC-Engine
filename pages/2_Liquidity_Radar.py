import streamlit as st
import pandas as pd
from opensmc.radar import collect, summarize, DEFAULT_MARKETS
from opensmc.liquidations import liquidation_scenarios

st.set_page_config(page_title="Liquidity Radar",layout="wide")
st.title("OpenSMC — Liquidity Radar")
st.caption("Public derivatives snapshots. Visible orders are not liquidation positions.")
asset=st.text_input("Base asset / Актив","BTC").strip().upper()
selected=st.multiselect("Exchanges / Биржи",list(DEFAULT_MARKETS),default=list(DEFAULT_MARKETS))
depth=st.slider("Book depth (%)",0.1,2.0,0.5,0.1)/100
if st.button("Refresh / Обновить"):
    markets={e:asset+"/"+DEFAULT_MARKETS[e].split("/",1)[1] for e in selected}
    with st.spinner("Fetching public market data..."):
        st.session_state["radar_snapshots"]=collect(markets,depth)
        st.session_state["radar_depth"]=depth
snapshots=st.session_state.get("radar_snapshots",[])
if snapshots:
    summary=summarize(snapshots)
    st.caption(f"Snapshot depth: {st.session_state['radar_depth']:.2%}. Refresh manually.")
    a,b,c=st.columns(3)
    a.metric("Fresh comparable books",f"{summary['coverage']}/{summary['requested']}")
    b.metric("Bid notional (USDT)",f"{summary['bid_notional']:,.0f}")
    c.metric("Book imbalance",f"{summary['imbalance']:.1%}" if summary["imbalance"] is not None else "Unavailable")
    records=[]
    for s in snapshots:
        book=s.get("book") or {}
        funding=s.get("funding") or {}
        oi=s.get("open_interest") or {}
        records.append(dict(exchange=s["exchange"],symbol=s["symbol"],mid=book.get("mid"),
                            funding_rate=funding.get("fundingRate"),funding_timestamp=funding.get("fundingTimestamp"),
                            oi_amount=oi.get("openInterestAmount"),oi_value=oi.get("openInterestValue"),
                            imbalance=book.get("imbalance"),book_timestamp=book.get("timestamp"),
                            errors=str(s.get("errors",{}))))
    st.dataframe(pd.DataFrame(records))
    st.caption("Funding periods and OI units may differ. Values are not summed.")
    available=[s for s in snapshots if s.get("book")]
    if available:
        chosen=st.selectbox("Order book source",[s["exchange"] for s in available])
        s=next(s for s in available if s["exchange"]==chosen)
        book=s["book"]
        st.subheader("Visible liquidity by price / Плотность заявок")
        buckets=pd.DataFrame(book.get("buckets",[]))
        if not buckets.empty:
            st.bar_chart(buckets.set_index("low")[["bids","asks"]])
        st.subheader("Hypothetical liquidation levels")
        entry=st.number_input("Assumed entry",min_value=0.00000001,value=float(book["mid"]),format="%.8f",key="entry_"+s["symbol"]+chosen)
        maintenance=st.slider("Maintenance margin (%)",0.0,1.5,0.5,0.1)/100
        st.dataframe(pd.DataFrame(liquidation_scenarios(entry,maintenance=maintenance)))
        st.warning("Illustrative isolated-margin scenarios, not observed liquidations or exchange-specific liquidation prices.")
else:
    st.info("Select exchanges and refresh to load a snapshot.")

from opensmc.market import fetch_candles
from opensmc.basis import close_basis
from opensmc.heatmap import candle_volume_proxy

st.divider()
st.subheader("Spot vs Perpetual / Базис")
basis_exchange=st.selectbox("Basis exchange",["binance","bybit"])
basis_tf=st.selectbox("Basis timeframe",["15m","1h","4h"])
if st.button("Load basis / Загрузить базис"):
    try:
        spot=fetch_candles(asset+"/USDT",basis_tf,200,basis_exchange)
        perp=fetch_candles(asset+"/USDT:USDT",basis_tf,200,basis_exchange)
        basis=pd.DataFrame(close_basis(spot,perp))
        if basis.empty:
            st.warning("No matching closed candles")
        else:
            basis["timestamp"]=pd.to_datetime(basis["timestamp"],unit="ms",utc=True)
            st.line_chart(basis.set_index("timestamp")["basis_pct"])
            st.dataframe(basis)
        st.subheader("Spot candle volume proxy")
        st.caption("Close-location proxy, not aggressor trade delta.")
        volume=pd.DataFrame(candle_volume_proxy(spot))
        if not volume.empty:
            st.bar_chart(volume.set_index("index")["delta_proxy"])
    except Exception as exc:
        st.error(str(exc))
