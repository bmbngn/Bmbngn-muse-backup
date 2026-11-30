# Trend Radar — paper-trade older trending memes (BSC + Robinhood)

## Why it exists
The launch scanner (`~/workspace/paper-scanner/`) only watches pools 5–30 minutes
old. Older memes DO print — TEXEL +431% in 24h at 17 days old, JIMMY +413% on
Solana — but the scanner never looks at them. This radar watches GeckoTerminal
**trending** pools instead: tokens already moving, hours to days old.

Built 2026-11-25, paper only, separate $0.41 bankroll mirror so the two systems
are measured apart. Never a real trade, never import a wallet.

## How it runs
- `radar.py` — one poll: fetch trending pools (pages 1–2) per chain, update open
  positions by direct pool fetch, check entries.
- Cron `trend-radar-15m` — every 15 min, reports to chat only on entry / tier
  sell / close / pause / killswitch. Silent on no-change runs.
- State: `radar-state.json` (equity, cash, positions, seen, cooldowns).
- Trades: `radar-trades.jsonl`. Snapshots: `radar-snapshots.jsonl` (every
  trending pool every run — for later learning which trending tokens printed
  vs died).

## Entry gates v1 (2026-11-25)
- Age 30 min – 30 days (older than the launch scanner's window)
- FDV $100k – $5M
- 24h change +20% .. +1000%
- 1h change > -2% (not dumping right now)
- 24h volume > $50k, 24h buys > sells, reserve > $10k
- GoPlus-lite: not a honeypot, buy/sell tax ≤ 3%, top holder ≤ 15% when data
  present. Fail-closed on BSC when no data; warning-only on Robinhood.
- Max 2 open positions, 24h cooldown after closing a pool.

## Exits v1
- Stop -30% from entry. TP1 2x sell 50%, TP2 3x sell 25%.
- Remainder rides until -50% from peak, liquidity < $5k, or pair gone.
- Stall: no new high for 120 min while below 1.2x entry → close.

## Sizing & brakes (mirrors the launch scanner)
- 40% of equity below $1, $0.05 floor, $0.05 gas spare, deployed ≤ 80%.
- Pause entries after 2 consecutive losses.
- Killswitch: no new entries when equity < $0.10. John decides any reset.

## First live run (2026-11-25 13:18 WIB)
- 80 trending pools scanned (40 BSC + 40 Robinhood). One entry:
  **TEXEL / WETH on Robinhood**, FDV $923k, +430% 24h, 1h +1.0%, age 16.6d,
  stake $0.164 @ $0.0009866, GoPlus clean.
- Bug fixed same run: GeckoTerminal trending uses `reserve_in_usd`, not
  `reserve_usd` — the first run read reserve as 0 and blocked everything.
- Bug 2026-11-25 13:24 WIB: radar re-entered TEXEL 6 min after the first
  entry, charging the $0.164 stake twice (entry guard skipped cooldown
  pools but not open positions). Fixed same day: guard now skips pools
  already in positions; duplicate stake refunded, cash restored
  $0.082 → $0.246, first entry $0.0009866 @ 13:18 WIB restored.
  Verified 13:27 WIB: HOLD x0.98, no re-entry.
