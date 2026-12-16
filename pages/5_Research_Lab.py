import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta, timezone
from opensmc.archive import download_history, load_history
from opensmc.engine import analyze
from opensmc.setups import generate_setups
from opensmc.replay_partial import replay_partial
from opensmc.probability import estimate_outcome, label_trades
from opensmc.regimes import market_context
from opensmc.walkforward import walkforward

st.set_page_config(page_title="Research Lab",layout="wide")
st.title("OpenSMC — Лаборатория стратегии")
st.caption("Историческое исследование, не прогноз прибыли. Биржи могут ограничивать глубину истории.")
exchange=st.selectbox("Биржа",["binance","bybit","kraken"])
symbol=st.text_input("Пара","BTC/USDT")
tf=st.selectbox("Таймфрейм",["15m","1h","4h","1d"],index=1)
step={"15m":900000,"1h":3600000,"4h":14400000,"1d":86400000}[tf]
today=datetime.now(timezone.utc).date()
start=st.date_input("Начало UTC",today-timedelta(days=365))
end=st.date_input("Конец UTC (не включая)",today)
def ms(d):
    return int(datetime(d.year,d.month,d.day,tzinfo=timezone.utc).timestamp()*1000)
train=st.number_input("Обучающее окно (свечи)",min_value=100,max_value=10000,value=1000,step=100)
test=st.number_input("Тестовое окно (свечи)",min_value=30,max_value=5000,value=500,step=50)
risk=st.number_input("Риск (%)",min_value=.1,max_value=5.,value=1.)
download=st.button("Загрузить историю")
run=st.button("Тестировать локальную историю")
study=st.button("Статистика сигналов и рыночный режим")
if download or run or study:
    try:
        if start>=end:
            raise ValueError("Начало должно предшествовать концу")
        with st.spinner("Обработка истории..."):
            rows=download_history(exchange,symbol,tf,ms(start),ms(end)) if download else load_history(exchange,symbol,tf,ms(start),ms(end),step)
        st.metric("Свечей в архиве за период",len(rows))
        if rows:
            st.write("Фактическое покрытие UTC:",pd.to_datetime(rows[0][0],unit="ms",utc=True),pd.to_datetime(rows[-1][0],unit="ms",utc=True))
            gaps=sum(b[0]-a[0]!=step for a,b in zip(rows,rows[1:]))
            st.metric("Разрывы истории",gaps)
            if rows[0][0]>ms(start)+step or rows[-1][0]+step<ms(end):
                st.warning("Архив не покрывает весь запрошенный период.")
        if study:
            sample=rows[-5000:]
            if not sample or any(b[0]-a[0]!=step for a,b in zip(sample,sample[1:])):
                raise ValueError("Нужна непрерывная история")
            with st.spinner("Расчёт статистики..."):
                result=analyze(sample,source_ms=step,target_ms=max(step,14400000),sma_period=20)
                plans=generate_setups(sample,result,min_score=50)
                history=label_trades(plans,replay_partial(sample,plans))
                contexts=market_context(sample)
                if contexts:
                    st.write("Последний рыночный режим",contexts[-1])
                if plans:
                    st.write("Последний исторический сетап",estimate_outcome(plans[-1],history))
                st.caption("Частота положительных сделок по направлению и диапазону Score; минимум 30 завершённых сделок. Интервал Wilson ориентировочный, зависимость сделок не учтена. Последние 5000 свечей.")
                st.dataframe(pd.DataFrame([dict(index=p["index"],direction=p["direction"],score=p["score"],**estimate_outcome(p,history)) for p in plans]))
        if run:
            with st.spinner("Walk-forward тестирование..."):
                results=walkforward(rows,step,train=int(train),test=int(test),risk_pct=risk)
            if results:
                st.caption(
                    "Позиции переходят между окнами. Сделка учитывается в окне её сигнала, "
                    "даже если закрылась позже. Остаток позиции закрывается по последней "
                    "цене закрытия последнего полного окна с учётом издержек."
                )
                st.dataframe(pd.DataFrame(results))
            else:
                st.warning("Недостаточно свечей для одного полного окна.")
    except Exception as exc:
        st.error(str(exc))
