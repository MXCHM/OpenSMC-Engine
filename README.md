# OpenSMC Engine

Open-source cryptocurrency market research toolkit based on Smart Money Concepts. **Development preview — not a validated trading system.**

[![Tests](https://github.com/MXCHM/OpenSMC-Engine/actions/workflows/tests.yml/badge.svg)](https://github.com/MXCHM/OpenSMC-Engine/actions/workflows/tests.yml)

## Features

- Confirmed swings, BOS/CHoCH, liquidity sweeps, order blocks and FVG.
- Higher-timeframe bias, SMT, sessions and candle features.
- Public derivatives snapshots, order-book imbalance and modeled liquidation scenarios.
- Hypothetical risk plans and conservative historical replay.
- Spot market scanner, local SQLite history and periodic foreground scanning.
- Streamlit dashboard, Pine companion and Chrome popup prototypes.

## Quick start (macOS)

```bash
git clone https://github.com/MXCHM/OpenSMC-Engine.git
cd OpenSMC-Engine
bash install_mac.sh
.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1
```

See [MAC_SETUP.md](MAC_SETUP.md) for optional scanner and browser integration.

## Limitations

Scores are heuristics, not probabilities. No automated order execution, verified profitability, automatic news feed or generative AI. Liquidation scenarios are estimates, not actual positions. Short setups on spot data are hypothetical. Live exchange compatibility, Pine compilation, Chrome runtime and Apple Silicon installation require manual verification. Replay does not model funding, liquidation or partial exits.

## Development

Python 3.10–3.12 CI. Run `python -m unittest discover -s tests -v`. See [ROADMAP.md](ROADMAP.md).

MIT license. Contributions and reproducible bug reports welcome.

## Русский

Локальный инструмент исследования крипторынка. Установка описана в [MAC_SETUP.md](MAC_SETUP.md). Торговые планы гипотетические; оценка сетапа не является вероятностью прибыли. Проект не отправляет торговые ордера.
