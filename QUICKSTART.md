# OpenSMC Engine — development preview

Experimental cryptocurrency research toolkit. Not a stable release or trading bot.

## Install / Установка
Python 3.10+.
```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
streamlit run app.py
```

The dashboard uses public exchange OHLCV data. Availability depends on exchange and region. No API keys required. The score is a heuristic, not a calibrated probability. Replay uses next-open entries and fixed holding periods with assumed fees and slippage; it does not model liquidation, funding, stop losses or portfolio equity.

TradingView: paste tradingview/OpenSMC.pine into Pine Editor. This is a partial companion, not feature parity with Python. Pine compilation and exchange integration require verification.

Русский: выберите биржу, пару и таймфрейм, нажмите Analyze. Система показывает структуру, ликвидность, блоки, дисбалансы и условные оценки сетапов. Результаты не являются торговыми рекомендациями. Версия экспериментальная.
