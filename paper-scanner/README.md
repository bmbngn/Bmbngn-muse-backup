# Paper-only BSC meme scanner — $0.41 -> $10 test (3-4 days)
Paper only. No trades, no wallet, no keys. Started 2026-11-17 19:47 WIB.
- Source: GeckoTerminal public API, networks/bsc/new_pools (no key).
- Rules (Strategy B, 2026-11-17 chat): reserve > $10k, age > 60 min, buys in last hour >= 1, volume h1 > $0.
- NOT checked by this API: holders count, honeypot, top-holder concentration, liquidity lock. Those need a Dexscreener pair check before any real trade is ever considered — and no real trade is planned in this test.
- Paper rules for the test: hypothetical $0.23 BSC only (the Robinhood $0.18 is separate, USDG/Uniswap $300 min). Target +25x is the $10 goal; log entry price, +2x/+5x/+25x marks, and -20% cut. One paper position at a time, max 1-2/day.
- First scan 2026-11-17 19:47 WIB: 20 newest pools, 0 passed. Pages 2-5 (100 pools) also 0 passed — newest pools are minutes old and mostly <$10k reserve. Grokia/WBNB was closest: +64% in 1h, 24 buys/30 sells, reserve $9,718, age 3.7 min — fails age + liquidity, sells > buys, so NOT a paper entry.
- Run: python3 scan.py  (writes last-scan.json)
- Scan 2026-11-20 06:47 WIB: 20 newest pools, 0 passed. All pools 2.5-15.0 min old; several over $10k reserve (largest TAPEX/WBNB $27,957) but all fail the 60-min age rule, so NOT a paper entry. $10 target runs to Nov 20-21.
