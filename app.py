import streamlit as st
import pandas as pd
from dataclasses import asdict, is_dataclass
from opensmc import __version__
from opensmc.analytics import enrich_plans, factor_statistics
from opensmc.fundamentals import explain_setup
from opensmc.regimes import market_context
from opensmc.performance import performance
from opensmc.plan_status import plan_status
from opensmc.chart import market_chart
from opensmc.market import fetch_candles
from opensmc.engine import analyze
from opensmc.backtest import replay
from opensmc.setups import generate_setups
from opensmc.replay_partial import replay_partial
from opensmc.replay_risk import replay_plans

st.set_page_config(page_title="OpenSMC Engine",layout="wide")
st.title(f"OpenSMC Engine — {__version__}")
st.caption("Experimental analytics / Экспериментальная аналитика. Not investment advice.")
durations={"15m":900000,"1h":3600000,"4h":14400000,"1d":86400000}
with st.sidebar:
    exchange=st.selectbox("Биржа",["binance","kraken","bybit"])
    symbol=st.text_input("Торговая пара","BTC/USDT")
    tf=st.selectbox("Таймфрейм",list(durations),index=1)
    higher=st.selectbox("Старший таймфрейм",[x for x in durations if durations[x]>=durations[tf]],index=min(1,len([x for x in durations if durations[x]>=durations[tf]])-1))
    sma=st.number_input("HTF SMA",min_value=2,max_value=200,value=50)
    atr=st.number_input("ATR period",min_value=1,max_value=100,value=14)
    displacement=st.number_input("Displacement ATR multiplier",min_value=0.1,max_value=10.0,value=1.5)
    use_smt=st.checkbox("SMT",value=True)
    reference=st.text_input("SMT reference / Сравнение","ETH/USDT")
    limit=st.number_input("Candles / Свечи",min_value=100,max_value=1000,value=500,step=100)
    min_score=st.slider("Минимальная оценка",0,100,65)
    equity=st.number_input("Расчётный депозит (USDT)",min_value=1.0,value=1000.0)
    risk_pct=st.number_input("Риск (%)",min_value=0.1,max_value=5.0,value=1.0)
    partial=st.checkbox("Частичная фиксация TP (40/30/30%)",value=True)
    breakeven=st.checkbox("Перенос SL после TP1",value=True)
    trailing=st.checkbox("Трейлинг после TP1",value=False)
    trail_pct=st.number_input("Трейлинг (%)",min_value=0.1,max_value=20.0,value=1.0)
    visible=st.slider("Chart candles / Свечей на графике",50,500,150)
    overlays=st.multiselect("Индикаторы / Overlays",["Structure","Liquidity","FVG","OB","Plans"],default=["Structure","Liquidity","FVG","OB","Plans"])
    auto=st.checkbox("Автообновление каждые 60 секунд",value=False)
    run=st.button("Анализ")

def frame(items):
    return pd.DataFrame([asdict(x) if is_dataclass(x) else x for x in items])

@st.fragment(run_every=60 if auto else None)
def analysis_panel():
    settings=(exchange,symbol,tf,higher,sma,atr,displacement,use_smt,reference,limit)
    if run or auto:
        st.session_state.pop("analysis_cache",None)
        try:
            with st.spinner("Загрузка закрытых свечей..."):
                rows=fetch_candles(symbol,tf,int(limit),exchange)
                if not rows:
                    raise ValueError("No closed candles returned")
                ref=fetch_candles(reference,tf,int(limit),exchange) if use_smt else None
                result=analyze(rows,reference=ref,source_ms=durations[tf],target_ms=durations[higher],
                               sma_period=int(sma),atr_period=int(atr),displacement=float(displacement))
            st.session_state["analysis_cache"]=(settings,rows,result)
        except Exception as exc:
            st.error(str(exc))
    cache=st.session_state.get("analysis_cache")
    if cache and cache[0]==settings:
        try:
            _,rows,result=cache
            plans=generate_setups(rows,result,equity=equity,risk_pct=risk_pct,min_score=min_score)
            plans=enrich_plans(rows,plans,breakeven=breakeven,trail=trail_pct/100 if trailing else None)
            context=market_context(rows)
            if context:
                st.write("Рыночный контекст:",context[-1])
            df=pd.DataFrame(rows,columns=["timestamp","open","high","low","close","volume"])
            df["timestamp"]=pd.to_datetime(df["timestamp"],unit="ms",utc=True)
            a,b,c=st.columns(3)
            a.metric("Последняя цена закрытия",rows[-1][4])
            b.metric("Направление старшего ТФ",result["htf"][-1]["bias"] or "Insufficient history")
            c.metric("SMT events",len(result["smt"]))
            st.caption("Historical overlays / Исторические отметки, не активные ордера")
            st.plotly_chart(market_chart(df,result,plans,visible,overlays),use_container_width=True)
            if plans:
                p=plans[-1]
                st.subheader(("LONG" if p["direction"]=="bullish" else "SHORT")+" — исторический сетап")
                status=plan_status(rows,p)
                st.write("Статус:", {"WAITING":"Ожидает следующей свечи","OPEN":"Условно открыт","STOPPED":"Стоп достигнут","COMPLETED":"Все цели достигнуты","SKIPPED":"Вход пропущен"}[status["status"]], f" | TP: {status['targets_hit']}/3")
                st.caption(f"Score: {p['score']:.1f}/100 | {df.timestamp.iloc[p['index']]}")
                e=p["empirical"]
                st.write("Историческая частота (модель частичных TP):",f"{e['frequency']:.1%}" if e["frequency"] is not None else "Недостаточно данных",f"| Сделок: {e['samples']}")
                with st.expander("Факторы сигнала и статистический интервал"):
                    st.json(explain_setup(p))
                    st.json(e)
                cols=st.columns(5)
                for col,(label,value) in zip(cols,[("Entry",p["entry"]),("SL",p["stop"])]+[(f"TP{i+1}",v) for i,v in enumerate(p["targets"])]):
                    col.metric(label,f"{value:.6g}")
            if result["htf"][-1]["bias"] is None:
                st.warning("Not enough complete higher-timeframe candles for SMA. Choose a shorter period or higher base timeframe.")
            tabs=st.tabs(["Структура","Дополнительно","SMT / HTF","Бэктест","Торговые планы"])
            for tab,keys in zip(tabs[:3],[["breaks","liquidity","blocks","gaps","signals"],["features","ranges","sessions"],["smt","htf"]]):
                with tab:
                    for key in keys:
                        st.subheader(key)
                        st.dataframe(frame(result[key]))
            with tabs[3]:
                st.caption("Fixed-horizon illustrative replay; score is a heuristic, not a probability.")
                st.dataframe(frame(replay(rows,result["signals"],min_score=min_score)))
            with tabs[4]:
                st.caption("Historical candidates at signal close; not live recommendations.")
                st.dataframe(frame(plans))
                st.subheader("Бэктест: вход на открытии следующей свечи")
                baseline=replay_plans(rows,plans)
                managed=replay_partial(rows,plans,breakeven=breakeven,trail=trail_pct/100 if trailing else None)
                comparison=[]
                for name,items in [("TP3 / SL",baseline),("Частичные TP",managed)]:
                    m=performance(items,risk_pct=risk_pct,initial_equity=equity)
                    comparison.append(dict(mode=name,trades=m["count"],return_pct=100*m["total_return"],drawdown_pct=100*m["max_drawdown"],win_rate=m["win_rate"],profit_factor=m["profit_factor"]))
                st.dataframe(frame(comparison))
                with st.expander("Статистика факторов SMC (описательная)"):
                    st.dataframe(frame(factor_statistics(plans,managed)))
                trades=frame(managed if partial else baseline)
                st.dataframe(trades)
                if not trades.empty:
                    stats=performance(trades.to_dict("records"),risk_pct=risk_pct,initial_equity=equity)
                    cols=st.columns(4)
                    cols[0].metric("Win Rate",f"{stats['win_rate']:.1%}")
                    cols[1].metric("Profit Factor",f"{stats['profit_factor']:.2f}" if stats["profit_factor"] is not None else "N/A")
                    cols[2].metric("Доходность",f"{stats['total_return']:.2%}")
                    cols[3].metric("Макс. просадка",f"{stats['max_drawdown']:.2%}")
                    st.caption("Размер позиции пересчитывается от текущего капитала и риска до SL, без плеча. Гэпы могут увеличить убыток. Просадка по закрытым сделкам.")
                    st.line_chart(stats["equity_curve"])
        except Exception as exc:
            st.error(str(exc))

analysis_panel()
