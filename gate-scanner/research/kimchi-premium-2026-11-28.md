# Kimchi premium test — 2026-11-28

**Question (John, 2026-11-28 ~12:17 WIB):** the kimchi premium generated a lot of buzz last year and earlier this year — is it a real signal?

**Verdict: the mania effect is REAL historically, but it has nearly stopped happening — and what it measures isn't Bitcoin at all.**

## What was tested

Premium(t) = Upbit KRW-BTC close / (Coinbase BTC-USD close × USD/KRW) − 1, daily closes aligned on UTC date, 2018-01-01 → 2026-11-27 (3,253 days). Forward returns start t+1, no peeking. Same harness bar as weather/ballistic: ML AUC ≥ 0.53 on a purged time split, correlations judged day-level.

Data (all free, no keys): Upbit public candles, Coinbase public candles, Frankfurter/ECB USD-KRW fixing (FRED DEXKOUS timed out; ECB fixing used, weekends forward-filled). Script: `research/kimchi_test.py` (+ `kimchi_tail.py` for the tail after a crash on an unused line — see below). Series saved in `research/kimchi-data/`.

## The premium itself

- Mean +1.74%, median +1.12%, range −6.40% to +57.66% (widest 2018-01-08).
- Current (27 Nov 2026): **+1.82%**, 63.5th percentile of history. 2026 max +3.66%. No mania in 2026.
- Days ≥10%: 62 in 9 years. Days ≥5%: 263.

## Mania is real — in the old data

| Band | Horizon | Mania forward return | All days | Median mania |
|---|---|---|---|---|
| ≥10% (n=62) | 7d | −6.02% | +0.69% | −6.07% |
| ≥10% (n=62) | 30d | −19.69% | +3.47% | −15.79% |
| ≥10% (n=62) | 90d | −30.11% | +13.42% | −40.37% |

Correlations (premium level vs forward BTC return, day-level): 1d r=−0.038 p=0.031 (fails Bonferroni), 7d r=−0.148, 30d r=−0.228, 90d r=−0.210 (all p<1e-16 — but those p-values ride on overlapping windows, so the honest check is non-overlapping: every 30th day, 30d r=−0.284 p=0.0028 n=108; 90d r=−0.280 p=0.098 n=36).

## …but it has nearly stopped happening

- **≥10% last fired 2024-03-19** (11.68%). Only **2 days ≥10% since 2023-01-01**. 60 of the 62 mania days are pre-July 2022; the newer-half 30d return is −0.08% (n=2 — meaningless).
- ≥5% band (n=263): 30d −10.67% vs +3.47% all days; older half −14.00% (n=172) vs newer half −4.39% (n=91); 90d −11.24% vs +13.42%, newer +1.53%. Fading with decent n, not just a small-sample artefact. Last ≥5% day: 2025-10-30 (5.69%). 2025–26 max was 8.76% on 2025-02-02.
- So the contrarian top signal exists in history and has decayed as Korean markets institutionalised — same direction as the web numbers quoted earlier, stronger: not just weaker, nearly extinct.

## ML: one model passes the bar, the other doesn't

Target: next-30d BTC return > 0. Features (point-in-time): premium level, 7d premium change, 90d premium percentile. Train ≤2024 (purged 30d around the cut), test 2025–2026 (n=666, base up-rate 49.2%).

- **LogReg test AUC 0.5767** (train 0.6063) — **above the 0.53 bar**, no big overfit gap.
- XGBoost test AUC 0.4996 (train 0.7753) — textbook overfit, fails.

Honest caveats before anyone treats 0.577 as a trade: test labels overlap (30d windows on consecutive days), so the effective sample is far smaller than 666; the non-overlapping correlation above is the cleaner evidence and it agrees in sign. No entry/exit rule, sizing or fees were tested — this is a direction signal on a slow-moving level, not a strategy. And the extreme readings that drive it barely occur any more.

## What the premium actually is: a dollar premium, not a Bitcoin premium

- USDT premium (Upbit KRW-USDT vs Coinbase USDT-USD × FX): correlation with the BTC premium **0.9989**, mean absolute difference **0.07pp**. The BTC "premium" is the USDT premium wearing a different ticker. Korean buyers are paying up for dollar access, not for Bitcoin.
- Altcoin check (last 365 days, daily closes): ETH +0.29%, XRP +0.27%, SOL +0.28%, DOGE +0.38% average premium — vs BTC ~+0.18% in 2026. **Correction to the web figure quoted in chat (+22.44% average across Upbit's top 30): it does not reproduce on daily closes.** Whatever that number measured (intraday spikes, a cherry-picked window, or a different formula), the daily-close reality is sub-1% for the majors. Do not use +22% as a fact.

## Bottom line for John

1. Kimchi mania was a genuine contrarian top signal (≥10% → ~−20% over 30d, ~−30% over 90d), but it last fired in March 2024 and has fired twice since 2023. There is no live signal now (1.82%).
2. The premium is a dollar-access premium (USDT), not a Bitcoin premium — if it ever mattered again, watch USDT/KRW, which is the same series with less noise.
3. LogReg clears the harness bar (0.577), the first of our placebo-style tests to do so — but on overlapping labels and a fading phenomenon, so it is a "real relationship, no trade" verdict, not an edge.
4. No follow-up worth running unless the premium spikes again: a ≥5% reading would be the trigger to re-check, not a standing watch.

## Method notes / limitations

- FX is the ECB daily fixing (Frankfurter), not the intraday rate; weekends forward-filled. Coinbase stands in for "global" BTC price; Upbit-vs-Binance would differ slightly.
- Daily closes only: no intraday premium spikes, no order-book or flow data.
- Mid-run bug: the first script crashed on an unused `mania["date"].median()` line (datetime median) after printing the 7d mania row; the tail script re-ran the remaining tests from the saved CSVs. All numbers above are from the corrected runs.
- The +22.44% alt-premium figure from the web was checked against daily closes and did not reproduce — treated as wrong, not as a data gap.
