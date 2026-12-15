# Manual acceptance checks

Run after MAC_SETUP.md installation.

1. Run `.venv/bin/python -m opensmc.doctor --live`. Record architecture, dependency versions and per-exchange status. Regional exchange restrictions may cause failures.
2. Launch Streamlit. Analyze BTC/USDT on 1h, inspect structure, risk plans and replay. Open every page; manually refresh radar and scanner.
3. Start local API. Open http://127.0.0.1:8765/health; expect status ok. Load browser directory in Chrome developer mode. Request BTC 1h and compare returned last close with dashboard on Binance.
4. Paste tradingview/OpenSMC.pine into Pine Editor and compile. On a Binance BTCUSDT chart verify confirmed-bar labels, FVG, risk levels and alerts. Pine and Python are not identical implementations.
5. Start watcher and verify history refresh and deduplication across repeated scans.

Record PASS/FAIL and error messages for each step. No step is assumed passed merely because this document exists.
