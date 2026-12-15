# macOS local preview / Установка на Mac

Requires Python 3.10+ and internet access. No exchange credentials required.

```bash
git clone https://github.com/MXCHM/OpenSMC-Engine.git
cd OpenSMC-Engine
bash install_mac.sh
.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1
```

Optional scanner in a separate terminal from the project directory:
```bash
.venv/bin/python -m opensmc.watch --tf 1h --interval 300
```

Optional browser API:
```bash
.venv/bin/python -m opensmc.local_api
```

In Chrome open chrome://extensions, enable developer mode and load the browser directory as an unpacked extension. Pine source is in tradingview/OpenSMC.pine; paste into TradingView Pine Editor and compile manually.

The scanner event calendar accepts a JSON array with timestamp (UTC Unix milliseconds), impact (high/medium/low), and title. Manual scanner only; periodic watcher does not apply the calendar.

Preview limitations: no verified live exchange compatibility, no automatic news feed, no generative AI, no automatic execution, no validated profitability. Pine and browser integration require manual testing. Stop execution may differ from modeled prices. Keep the computer awake for periodic scans.
