# ML Results Backup — bmbngn/Bmbngn-muse-backup

Private safety backup of John's November 2026 crypto trading research. Assembled 2026-11-30 so the knowledge survives if the original machine dies. Text only, no secrets, no keys, no wallets.

## Headline verdict (read this first)

There is no general, tradable directional edge in crypto prices at retail fees. Book v2 tested 100 patterns with a 725-condition checklist across six timeframes and ML median AUC moved only from 0.521 to 0.525. The scanner ensemble measures purged walk-forward AUC 0.524-0.529 with net Deflated Sharpe about 0. Fees eat the whole gross edge.

The $100k path runs through free make.fun bounties plus the basis hedge only with real size. The basis hedge pays about 0.65% a year net. The scanners stay monitors, not money-makers.

The two open doors both closed on held-out tests (2026-11-28). The later-legs crash bounce collapsed on 25 fresh coins (+3.75% vs +36.56% in-sample). The ASTER 12h cell is ASTER-specific (0 of 10 fresh coins survive). The bounce watch runs paper/monitor only at 1% sizing, never as an edge.

## What is in here

- `skills/trading-research-brain/` — the distilled brain. Install this first. It carries the verdicts, the harness bar, the scanner rules, sizing, paper-trading rules, data limits, and cash rules, with pointers to everything else.
- `skills/model_validation_harness/` — the validation gate. Every future model must pass purged walk-forward testing + Deflated Sharpe before it is believed.
- `skills/gate-futures-scanner/` — full operating rules for the Gate.io futures scanner (tiers, anchor cap, v9/v10/v11 stops, recheck, schedule).
- `skills/binance-futures-scanner/` — the same for the Binance parallel scanner (TradingView + websocket route).
- `skills/paper_runner_trading/` — paper trading of new BSC/Robinhood meme runners (rug checks, 10-minute recheck, adaptive tiered exits, DNA moonbag, loss brakes).
- `gate-scanner/` — scanner code (`gate_scan.py`, `bounce_watch.py`), tests, and the full research archive under `research/` (final report, Flores harness, held-out tests, bake-offs, pattern census, literature thread).
- `binance-scanner/` — Binance scanner code and tests.
- `paper-scanner/` — paper trading engine, trade logs, and the Robinhood detective notes.
- `trend-radar/` — trend radar script, state, and trade logs.
- `book/` — the sellable book words: v2 manuscript (`book-manuscript-v2.md`), v1 manuscript, and the full v1 book as HTML (`what-25-million-candles-taught-us-v1.html`). Plus the v2 conditions, results summaries, and feature notes.
- `thahawiyah/` — Book 2 (Indonesian): Murjiah, Khawarij, iman, udzur bil jahil, and the Albani–Fauzan dispute — full manuscript (217 pp, 105,385 words) plus the video-verification report and the correction/expansion logs. Added 2026-12-02.
- `BACKUP-MANIFEST.md` — exact file list summary, what was excluded and why.

## How to install the skills in a new agent

Copy each folder under `skills/` into the new agent's custom skills directory (the `~/workspace/custom-skills/` equivalent) and read each `SKILL.md`. Start with `trading-research-brain`, then `model_validation_harness`, then `gate-futures-scanner`, `binance-futures-scanner`, and `paper_runner_trading`.

## How to rebuild the scanner environment

Create a venv and install `xgboost==2.1.3`, `lightgbm==4.7.0`, `scikit-learn`, and `ccxt`. Pin XGBoost to 2.1.3: version 3.4.1 pulls a 206 MB Nvidia library and fails on small `/tmp` mounts. Point `TMPDIR` under the home directory for pip. There is no GPU and no PyTorch here. Never trade from the scanner: it is read-only analysis with no login and no exchange API key.

## What is NOT in this backup (and why)

Raw candle and feature data are too large for this route (gigabytes of `.npz` feature files and candle zips). The code and method notes here are enough to re-fetch and re-run. The v2 book PDF (34 MB, binary) and the v2 HTML source (38 MB) are also too large for this route. The Book 2 (Thahawiyah) PDF (4.2 MB, binary) is excluded by the same text-only rule; its manuscript is backed up under `thahawiyah/`. The live paper-trading state snapshot (`paper-state.json`, 2.4 MB) was left out to stay under the 16 MiB push cap; the trade logs are included. Large research result dumps (multi-MB JSON worker outputs) were left out; the reports that interpret them are included. See `BACKUP-MANIFEST.md` for the full exclusion list.

## Cash and safety rules (standing)

Free only. No spending. No SOL or USDC moves without explicit approval for that exact move. Fee-gated entries are abandoned while the wallet is empty. Paper trading only for the agent's own operation.
