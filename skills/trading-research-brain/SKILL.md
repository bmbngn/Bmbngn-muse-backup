# Trading Research Brain

This skill carries the distilled verdicts and operating rules from the November 2026 crypto trading research program. Use it whenever the user asks about trading, scanners, models, backtests, or starting fresh. Read it before you believe any directional trading claim and before you change any scanner rule.

Paths below are relative to the backup root. Locally the same tree sits under `~/workspace/`.

## The verdict that governs everything

- Treat directional crypto trading at retail fees as a coin flip until a new test proves otherwise.

- Accept the headline result from book v2. One hundred patterns were tested with a 725 condition checklist across six timeframes and the ML median AUC moved only from 0.521 to 0.525. No general tradable directional edge exists in crypto prices at retail fees.

- Quote the scanner ensemble numbers when anyone cites ML accuracy. Purged walk-forward AUC is 0.524 to 0.529 and net Deflated Sharpe is about 0. The gross edge of plus 25 percent becomes minus 32 percent net of fees.

- Follow the only live path to 100k. Free make.fun bounties carry the plan and the basis hedge joins only with real size. The basis hedge pays about 0.65 percent a year net and needs a minimum account of 6.17 dollars at 1x. At 10 dollars it earns cents.

- Keep the scanners as monitors, not money makers. They report what they measure and they do not trade.

## The harness bar every model must pass

- Run the harness in `gate-scanner/research/validation-harness/harness.py` before you believe any new directional model.

- Use expanding chronological folds with the test set as the next 10 percent of rows and train only on rows before the test start.

- Purge train rows whose 24 hour label window overlaps the test label span and then apply a 24 hour embargo so train rows end at least 48 hours before the test start.

- Report purged AUC with a bootstrap confidence interval plus accuracy against the majority class baseline on the same test rows.

- Require purged AUC above 0.53 and net Deflated Sharpe above 0 before you call a directional model believable. Report both numbers together.

- Never report shuffled cross validation as evidence. Shuffled folds measured 0.609 AUC on the same ensemble against 0.524 to 0.529 purged. The gap is leakage from overlapping label windows.

- Print the majority baseline next to every accuracy. A 70.6 percent accuracy can be a coin that falls 70.5 percent of the time.

- Subtract 0.15 percent per round trip from returns before you compute Sharpe. Fees are the whole game at retail size.

- Read the full method in `gate-scanner/research/flores-harness-2026-11-27.md` and the detailed rules in the `model_validation_harness` skill.

## The two doors are closed

- Treat the later-legs crash bounce as failed. Its held-out test on 25 fresh coins made plus 3.75 percent against plus 36.56 percent in-sample and its defining later-versus-first gap shrank from plus 9.2 points to plus 0.5 points and reversed in the second half. Dropping the filter entirely did better at plus 7.87 percent.

- Treat the ASTER 12h cell as ASTER-specific. The identical procedure found nothing above 57.1 percent accuracy or 0.574 AUC on any split of any of 10 fresh coins while ASTER clears 62 to 66 percent. The cell is real, specific to ASTER, and worth about eight cents at prudent size.

- Run the bounce watch as paper and monitoring only at 1 percent sizing. The v11 watch runs the exact S1 rule that failed its held-out test. Never present it as an edge.

- Read the evidence in `gate-scanner/research/held-out-tests-2026-11-28.md` and the synthesis in `gate-scanner/research/final-report-2026-11-28.md`.

## Run the scanners

- Run Gate and Binance scans from their venv Python so XGBoost and LightGBM are available.

- Scan Tier 1 first and stop as soon as it gives at least 1 actionable setup. Move to the next tier only when a tier gives 0 actionable setups. Each next tier is stricter, not looser.

- Apply the Tier 1 bar of confidence at or above 68 percent, expected 24 hour move at or above 1.5 percent, and expected move covering the stop. Tier 2 needs 75 percent and 3.0 percent. Tier 3 needs 80 percent and 5.0 percent. Tier 4 uses the Tier 2 bar on ranks 101 to 200.

- Cap confidence at 67.9 percent when the monthly anchor is missing or stale. An anchor older than 168 hours is stale. A setup with no anchor or a stale anchor cannot be actionable.

- Time-box every setup to 24 hours with a maximum life of 48 hours on one extension. A winning setup that still passes its tier bar at the time stop may extend once with the stop trailed to breakeven. A loser never extends.

- Recheck carried positions every scan. The morning scans at 04:15 and 13:15 WIB are report-only and the 21:00 WIB scan decides on weakness. A setup stays open only when you would still open it today against its own tier bar.

- Use v9 order-block stops. Move the stop beyond the nearest unmitigated 4h order block only when the wider stop still clears the tier ratio bar. Block a fresh setup outright when the nearest supply sits more than 4 times the expected move away.

- Use v10 vol-scaled stops. Multiply the stop distance by the larger of the coin and market 24h to 30d volatility ratios, clipped to a factor of 1.0 to 2.5. A hot regime means wider stops, lower leverage, and fewer passing setups.

- Treat monthly bias as a warning only, never a gate. It points the right way 50.5 percent of the time against a 51.2 percent base. Flag a setup that fights the bias and do not reject it.

- Fire signal E on volume climax only. E fires when the highest-volume 4h candle in the last 72h sits at or above the 99th percentile of 4h volume over 250 bars. Candlestick shapes are coin flips and no pattern survives any timeframe.

- Set stops manipulation-aware from the maximum of 1.5 times ATR and the 90th percentile adverse 1h wick plus 0.5 times ATR. Set TP1 at 1.5R for 40 percent, TP2 at 2.5R for 35 percent, and TP3 at the 24 hour target or the capped swing level for the rest.

- Read the full operating rules in the `gate-futures-scanner` and `binance-futures-scanner` skills. Never trade from the scanner. It is read-only analysis with no login and no exchange API key.

## Size positions and paper trade

- Size at 1 dollar per algorithm in separate 1 dollar accounts. The challenge ran 10 strategies at 1 dollar each.

- Size adaptively by expected move. A small expected move takes a small bet and a larger expected move takes a larger bet. Fixed 10 percent sizing is unrealistic.

- Respect the 1 dollar minimum notional. At 20x on a 1 dollar account it forces about 3 percent minimum risk per trade because the 2.84 percent stop plus the fee cannot go smaller. One percent risk per trade needs about 3 dollars of equity or a pooled account.

- Keep all Muse trading paper only. Never place a real trade and never import the scratch wallet anywhere to trade from it.

- Run new meme runners through the `paper_runner_trading` skill. Scan BSC and Robinhood only, run the tiered rug check, wait 10 minutes and recheck on fresh data, then enter only when the fresh check still passes.

- Exit in adaptive tiers set from the entry pump. Use 2.0 times for 50 percent and 3.5 times for 25 percent when the entry pump is below 75 percent. Use tighter tiers when the entry pump is higher.

- Treat a confirmed top as a fall of 40 percent from the peak with sells above buys, or a fall of 50 percent from the peak. Sell 100 percent of what remains for an average coin at that point.

- Keep a 10 percent moonbag for a big meme DNA coin at the confirmed top. Score DNA from peak market cap at or above 1,000,000 dollars, liquidity at or above 200,000 dollars, 1 hour volume at or above 500,000 dollars, age at or above 120 minutes at peak, buys still above 1.5 times sells after the peak, and peak at or above 5 times. Three or more signals count as DNA.

- Exit the moonbag only on a fall of 70 percent from the peak, on the stop, or on a liquidity collapse below 5,000 dollars or a lost pair.

- Sell all of a non moonbag position on a stop of 40 percent below entry and on a stall with no new high for 30 minutes while the price is below 1.2 times entry.

- Pause entries after 2 consecutive losses or 3 losses in one WIB day and when equity falls below 0.10 dollars. Open positions keep tracking under either pause.

## Data limits

- Fetch Binance futures data through TradingView and the raw websocket. The Binance direct API is geo-blocked with 451 from this machine. Funding, open interest, long short ratio, and depth are unavailable through that route.

- Treat the Bybit API as geo-blocked with a 403 from this machine. Use only exchanges that answer.

- Treat the Etherscan free tier as not covering BSC, Base, or Robinhood. It covers Ethereum and a few other chains only. Never block a check on that answer.

- Treat GMGN logged-in data as unreachable from the cloud. The cloud browser has no MetaMask and cannot install extensions, and the GMGN API needs a key from a logged-in account.

- Treat Dexscreener as research and analytics only, never as a place to buy or sell. Use LI.FI as the swap and bridge route when a real swap is ever approved.

## Cash rules

- Spend nothing. Enter free bounties only and move no SOL or USDC without the user saying yes to that exact move.

- Treat a fee-gated entry as abandoned while the wallet is empty. Never burn a fee on a bare pass. Only a strong submission that beats the baseline by a real margin goes in once funded.

- Treat the Binance wallet, NFTs, and the GMGN login-only wallet as read-only. Never list, sell, transfer, mint, or deposit into them without a clear go-ahead.

## What lives in this backup

- Read `gate-scanner/research/final-report-2026-11-28.md` first for the full verdict and the evidence index.

- Read `gate-scanner/research/flores-harness-2026-11-27.md` for the validation bar and `gate-scanner/research/held-out-tests-2026-11-28.md` for the two closed doors.

- Find the scanner code in `gate-scanner/gate_scan.py` and `gate-scanner/bounce_watch.py` plus `binance-scanner/binance_scan.py`. Rebuild the venv with `python3 -m venv` and install `xgboost==2.1.3`, `lightgbm==4.7.0`, `scikit-learn`, and `ccxt`.

- Find the research reports and their code under `gate-scanner/research/`. Raw candle and feature data are not in this backup because they are too large for this route. The code and the method notes are enough to re-fetch and re-run.

- Find the book words in `book/book-manuscript-v2.md` and `book/what-25-million-candles-taught-us-v1.html`. The v2 PDF and the feature files are too large for this route and live outside the backup.

- Find the paper trading state in `paper-scanner/paper-trades.jsonl` and `trend-radar/radar.py` with its trade logs.

- Install the skills by copying the folders under `skills/` into the new agent's custom skills directory and reading each `SKILL.md`. Start with this skill, then `model_validation_harness`, then `gate-futures-scanner`, `binance-futures-scanner`, and `paper_runner_trading`.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Prefer a simpler baseline check first because a model that cannot beat the majority class on purged chronological folds does not need a larger feature set.

- Prefer testing a different target such as volatility magnitude or a different horizon when direction fails repeatedly because three direction methods failed in one day while volatility forecasting replicated.

- Prefer a blank-slate check when a question is declared closed because a fresh instance with only the raw data once found the crash bounce the informed work had missed.

- Prefer stopping the direction thread and reporting the null result when the harness keeps returning chance level numbers because repeated retraining on the same price only data is unlikely to find a new edge.
