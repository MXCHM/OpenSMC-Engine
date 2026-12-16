import streamlit as st
from opensmc.macro import macro_snapshot
from opensmc.local_ai import explain_local
from opensmc.derivatives import snapshot
from opensmc.fundamentals import explain_setup

st.set_page_config(page_title="Macro & AI",layout="wide")
st.title("OpenSMC — Macro & AI")
st.caption("Текущие внешние данные, не исторический бэктест. Не торговая рекомендация.")
if st.button("Обновить рыночные данные"):
    with st.spinner("Загрузка..."):
        st.session_state["macro_snapshot"]=macro_snapshot()
macro=st.session_state.get("macro_snapshot")
if macro:
    st.json(macro)
exchange=st.selectbox("Биржа деривативов",["binance","bybit","okx","bitget","gate"])
symbol=st.text_input("Линейный perpetual","BTC/USDT:USDT")
if st.button("Загрузить Funding / OI"):
    try:
        st.session_state["macro_derivatives"]=snapshot(exchange,symbol)
    except Exception as exc:
        st.error(str(exc))
derivatives=st.session_state.get("macro_derivatives")
if derivatives:
    st.json(derivatives)
model=st.text_input("Локальная модель Ollama","qwen2.5:3b")
st.caption("Требуется запущенный Ollama на 127.0.0.1:11434. Модель может ошибаться.")
if st.button("Объяснить данные локальной нейросетью"):
    try:
        context={"macro":macro,"derivatives":derivatives}
        cache=st.session_state.get("analysis_cache")
        if cache:
            from opensmc.setups import generate_setups
            settings,rows,result=cache
            plans=generate_setups(rows,result)
            if plans:
                context["historical_setup"]={"settings":settings,"timestamp":plans[-1]["timestamp"],"analysis":explain_setup(plans[-1])}
        with st.spinner("Локальная модель анализирует данные..."):
            st.write(explain_local(context,model))
    except Exception as exc:
        st.error(str(exc))
