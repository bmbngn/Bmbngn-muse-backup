#!/usr/bin/env python3
"""Render per-pattern-a-i.md from per-pattern-a-i.json + btc_season_stats.json."""
import json, os

BASE = "/home/hatch/workspace/gate-scanner/research/book-200coin-fullwindow"
d = json.load(open(os.path.join(BASE, "per-pattern-a-i.json")))
stats = json.load(open(os.path.join(BASE, "per-pattern-a-i-work", "btc_season_stats.json")))
# global + BTC up-base per TF (for the 'how to read' box)
bases = {}
for tf in ["15m", "1h", "4h", "12h"]:
    r = json.load(open(os.path.join(BASE, "patterns", f"results_{tf}.json")))
    bases[tf] = (100 * r["base_rates"]["global"]["up_4bar"],
                 100 * r["base_rates"]["per_coin"]["BTC"]["up_4bar"])

def fmt(v):
    return f"{v:.2f}" if v is not None else "—"

def cell(c):
    if c["win_pct"] is None:
        return "— (n=0)"
    return (f"{c['win_pct']:.2f}% {c['diff_pp']:+.2f}pp "
            f"[{c['wilson_lo']:.2f}–{c['wilson_hi']:.2f}] n={c['n']:,}")

pats = sorted(d["patterns"], key=lambda p: p["pattern"])
L = []
L.append("# Per-pattern results, 9 columns (a–i) — next-4-bar outcome")
L.append("")
L.append("100 patterns × 200 full-coverage coins (124 old + 76 new), "
         "1 Mar 2024 – 27 Nov 2026. Source files: "
         "`patterns/results_15m.json`, `results_1h.json`, `results_4h.json`, "
         "`results_12h.json` (1d/3d used only to verify the recomputation method — "
         "see Verification). Machine-readable version: `per-pattern-a-i.json` "
         "(same numbers, plus 1-bar secondary fields per column).")
L.append("")
L.append("## How to read a cell")
L.append("")
L.append("- **Win%** = share of pattern occurrences whose price moved in the pattern's "
         "predicted direction 4 bars later. Ties (close unchanged) are excluded from "
         "numerator and denominator. **n** = all pattern occurrences (the workers' "
         "headline n). **n_eff** = non-tie outcomes, stored in the JSON, is the "
         "denominator of the win% and of the Wilson interval.")
L.append("- **+pp / −pp** = win% minus base% (diff in percentage points). "
         "Base% = the unconditional rate of moving in the predicted direction on the "
         "same timeframe/scope: P(up) for BULL / CONT-BULL / NEUT, P(down) for "
         "BEAR / CONT-BEAR. BTC columns use BTC's own base, not the pooled base. "
         "Base% itself is in the JSON (one value per cell).")
L.append("- **[lo–hi]** = Wilson 95% confidence interval on the win% (z=1.96, "
         "denominator n_eff). **Every cell is shown, even n<100** — the interval, "
         "not suppression, is the honesty mechanism. A cell with n=3 and win 66.67% "
         "has an interval roughly [21–94]: it says almost nothing.")
L.append("- **NEUT** patterns (A01 Doji, A03 Spinning Top, C11 Long-Legged Doji, "
         "C12 Rickshaw Man, C29 High-Wave Candle) predict indecision, not direction: "
         "their win% is P(up) and their diff is P(up) minus P(up) base. They are "
         "marked NEUT and must be excluded from any directional ranking.")
L.append("- **— (n=0)**: the pattern never occurs in that cell (72 of 900 cells, "
         "all with n=0 — mostly rare multi-candle patterns on BTC alone at 4h/12h, "
         "and B09/B14/S11/C26/A06/B16 globally at 4h/12h).")
L.append("- Pooled up-base (P(up) over 4 bars, global / BTC): "
         + "; ".join(f"{tf} {g:.2f}% / {b:.2f}%" for tf, (g, b) in bases.items())
         + ". BEAR-pattern bases are 100 minus these.")
L.append("")
L.append("## ⚠️ Column (a) double-counting caveat — read before citing column (a)")
L.append("")
L.append("Column (a) pools 15m + 1h + 4h + 12h by summing positives and "
         "non-tie outcomes across the four timeframes (base = n-weighted mean of "
         "the four TF bases). **The same market event is therefore counted up to "
         "four times** — once at each resolution — so column (a)'s n is inflated "
         "and its Wilson interval is too narrow: the four TFs are not independent "
         "observations. Treat column (a) as a cross-resolution summary, not as "
         "4× the evidence. The single-timeframe columns (b)–(i) do not have this "
         "problem; any claim should be checked against the TF it actually lives on.")
L.append("")
L.append("## Full table — 100 patterns × 9 columns (next-4-bar win%, diff vs base, Wilson 95% CI, n)")
L.append("")
L.append("| Pattern | (a) Global pooled 15m+1h+4h+12h | (b) Global 15m | (c) BTC 15m | (d) Global 1h | (e) BTC 1h | (f) Global 4h | (g) BTC 4h | (h) Global 12h | (i) BTC 12h |")
L.append("|---|---|---|---|---|---|---|---|---|---|")
for p in pats:
    cs = p["columns"]
    L.append(f"| **{p['pattern']}** {p['name']} ({p['class']}) | "
             + " | ".join(cell(cs[c]) for c in "abcdefghi") + " |")
L.append("")
L.append("## BTC read-out — the high-FDV test")
L.append("")
L.append("For each pattern × timeframe, the BTC column (c/e/g/i) is compared with "
         "the global column at the same timeframe (b/d/f/h). A pair 'disagrees' when "
         "the two diffs have opposite signs, or |BTC diff − global diff| ≥ 5pp. "
         "**185 of 400 pairs disagree — but 138 of them have BTC n<100**, i.e. the "
         "BTC side is a handful of events and the disagreement is noise. "
         "47 pairs have BTC n≥100; they are listed below.")
L.append("")
L.append("### The 10 pairs where the gap is ≥ 5pp (BTC n≥100) — the only ones that look like a real high-FDV difference")
L.append("")
L.append("| Pattern | TF | Global diff (win%, base%, n) | BTC diff (win%, base%, n) | Gap |")
L.append("|---|---|---|---|---|")
big = [x for x in d["summary"]["btc_vs_global_disagreements"]
       if (x["btc_n"] or 0) >= 100 and abs(x["diff_gap_pp"]) >= 5.0]
big.sort(key=lambda x: -abs(x["diff_gap_pp"]))
for x in big:
    neut = " *(NEUT — diff is P(up) vs base, not a directional edge)*" if x["class"] == "NEUT" else ""
    L.append(f"| **{x['pattern']}** {x['name']}{neut} | {x['timeframe']} | "
             f"{x['global_diff_pp']:+.2f}pp ({x['global_win_pct']:.2f}%, base {x['global_base_pct']:.2f}%, n={x['global_n']:,}) | "
             f"{x['btc_diff_pp']:+.2f}pp ({x['btc_win_pct']:.2f}%, base {x['btc_base_pct']:.2f}%, n={x['btc_n']:,}) | "
             f"{x['diff_gap_pp']:+.2f}pp |")
L.append("")
L.append("Even these ten are weak evidence: BTC n is 102–291, so a BTC Wilson "
         "interval at that n is roughly ±9pp wide — every one of the ten gaps fits "
         "inside it. Two of the ten are NEUT patterns (C29, A01), where the 'diff' "
         "is not a directional edge at all. The "
         "largest-BTC-n disagreements are all small gaps: S12 15m (BTC n=5,248, "
         "gap +0.73pp), B13 15m (n=4,964, +2.15pp), B02 15m (n=2,619, +1.02pp), "
         "S08 15m (n=2,560, +2.32pp). Where BTC is actually well-measured, it "
         "agrees with the global column within ~2pp. **Verdict: no systematic "
         "high-FDV effect — BTC does not behave differently from the pooled "
         "200-coin universe on any pattern where it is measured well enough to tell.**")
L.append("")
L.append("### The other 37 pairs with BTC n≥100 (all opposite-sign, gap < 5pp)")
L.append("")
L.append("Global diff is near zero and BTC diff is near zero on the other side — "
         "sign flips around zero, not real disagreement:")
L.append("")
L.append("| Pattern | TF | Global diff | BTC diff | BTC n |")
L.append("|---|---|---|---|---|")
small = [x for x in d["summary"]["btc_vs_global_disagreements"]
         if (x["btc_n"] or 0) >= 100 and abs(x["diff_gap_pp"]) < 5.0]
small.sort(key=lambda x: -abs(x["diff_gap_pp"]))
for x in small:
    L.append(f"| {x['pattern']} {x['name']} | {x['timeframe']} | "
             f"{x['global_diff_pp']:+.2f}pp | {x['btc_diff_pp']:+.2f}pp | {x['btc_n']:,} |")
L.append("")
L.append("### The remaining 138 disagreeing pairs (BTC n<100)")
L.append("")
L.append("Listed compactly (pattern, TF, global diff, BTC diff, BTC n). All are "
         "small-n BTC cells — e.g. C05 BTC 15m is 69.05% / +18.66pp on n=42, "
         "C22 BTC 12h is 33.33% / −16.47pp on n=3 — and none of them can support a "
         "high-FDV claim. Full numbers for every pair are in "
         "`per-pattern-a-i.json` → `summary.btc_vs_global_disagreements`.")
L.append("")
rest = [x for x in d["summary"]["btc_vs_global_disagreements"] if (x["btc_n"] or 0) < 100]
rest.sort(key=lambda x: (x["pattern"], x["timeframe"]))
L.append("; ".join(f"{x['pattern']} {x['timeframe']} (G {x['global_diff_pp']:+.1f}pp, "
                   f"BTC {x['btc_diff_pp']:+.1f}pp, n={x['btc_n']})" for x in rest) + ".")
L.append("")
L.append("## Top 20 by column (a) win% (n≥100 in column (a) only)")
L.append("")
L.append("Ranked on the pooled column — see the double-counting caveat above. "
         "No NEUT pattern reaches the top 20 (their pooled P(up) sits at 48.96–49.06%). "
         "Note how the top of the list is dominated by small-n patterns (C26 n=166, "
         "C32 n=194, S04 n=288, A15 n=131) whose Wilson intervals span ~10pp or more; "
         "the large-n entries (A16 n=47,731, C16 n=189,837, S05 n=720,427) sit at "
         "52–55% with tight intervals.")
L.append("")
L.append("| # | Pattern | Class | (a) win% | (a) base% | Diff | Wilson 95% CI | n |")
L.append("|---|---|---|---|---|---|---|---|")
for t in d["summary"]["top20_col_a_win_pct_n_ge_100"]:
    L.append(f"| {t['rank']} | **{t['pattern']}** {t['name']} | {t['class']} | "
             f"{t['win_pct']:.2f}% | {t['base_pct']:.2f}% | {t['diff_pp']:+.2f}pp | "
             f"[{t['wilson_lo']:.2f}–{t['wilson_hi']:.2f}] | {t['n']:,} |")
L.append("")
L.append("## BTC-season coverage of the window (1 Mar 2024 – 27 Nov 2026)")
L.append("")
L.append("The window is 1,002 daily BTC bars (Binance BTCUSDT 1d klines, "
         "`research/data/btc_klines1d/`). It opens at $62,388 (1 Mar 2024) and closes "
         "at $59,923 (27 Nov 2026) — essentially round-tripping to its starting level. "
         "In between it contains a full bull–bear arc: the March 2024 top (close "
         "$73,072 on 13 Mar, intraday high $73,650), a −26% correction into the "
         "summer (close $53,963 on 6 Sep 2024, intraday low $49,000 on 5 Aug 2024), "
         "the run to a new top (close $106,144 on 21 Jan 2025), a −28% pullback "
         "(close $76,322 on 8 Apr 2025), the cycle high (close $124,659 on 6 Oct 2025, "
         "intraday high $126,200), and then the deepest drawdown in the window, "
         "−53% from the October 2025 peak close to $58,625 on 30 Jun 2026, followed "
         "by a bounce to $83,624 (Sep 2026 month-end) and a second leg down to "
         "$59,923 at the window's end. So the claim that 1,000 days is roughly one "
         "BTC season holds in shape — the window contains an ATH, a full run-up, and "
         "a deep drawdown back toward the starting level — with two qualifications: "
         "it actually contains two ATH regimes (March 2024 and October 2025, not one), "
         "and the 'following season's ATL' is not yet a confirmed bottom inside the "
         "window, since the June 2026 low ($58,625) was followed by a recovery and a "
         "second decline that ends at $59,923, still above that low. A reader should "
         "treat the window as one bull leg plus one bear leg, not as a closed cycle.")
L.append("")
L.append("## Verification")
L.append("")
L.append("- **Recomputation:** all 1,200 cells (100 patterns × 6 TFs × global + BTC) "
         "were recomputed from raw counts (positives / non-tie outcomes); "
         "**0 mismatches** vs the stored win rates (>0.01pp).")
L.append("- **Diff check:** 288 cells in the 1d/3d files carry a stored "
         "`diff_4bar_pp` (147 at 1d, 141 at 3d); recomputed diffs match all of them "
         "(0 mismatches >0.01pp). The 15m/1h/4h/12h files store no diff, so the diffs "
         "here are recomputed as win% − base% throughout.")
L.append("- **Headline cells vs worker .md reports — all match:** C22 12h 69.32% "
         "n=457 (diff +16.05pp); S04 15m 60.93% n=234 (+10.19pp); C05 15m 54.31% "
         "n=5,820 (+5.05pp); C05 12h 61.61% n=324 (+14.88pp); C22 4h 57.46% n=958 "
         "(+5.48pp); C05 4h 53.90% n=881 (+5.88pp).")
L.append("- **A20 Falling Window 3d is NOT in this table** (1d/3d are out of scope "
         "for columns a–i). In its source file it is 41.21% vs a 59.43% base, "
         "diff −18.21pp; the 1d/3d report's n=2,097 is the raw occurrence count, "
         "while n_4bar=2,093 (4 occurrences lack a 4-bar forward window) — win% "
         "and diff match exactly either way.")
L.append("- **n<100 cells per column** (out of 100 patterns): "
         + ", ".join(f"({c}) {d['summary']['cells_with_n_lt_100_per_column'][c]}"
                     for c in "abcdefghi")
         + ". Column (a) has only 2 (A06 n=71, B14 n=65); column (i) BTC 12h has 91 — "
           "at 12h, BTC alone almost never completes these patterns.")
L.append("- **Schema notes:** P1 (15m/1h) and P2 (4h/12h) store "
         "`positives_4bar` + `up/down_count_4bar` and leave `pos_4bar` NULL when "
         "n<100 (per-coin) and always for NEUT; P3 (1d/3d) stores "
         "`pos_count_4bar`/`neg_count_4bar` + `diff_4bar_pp`. All win% here are "
         "recomputed from the counts, so the NULL rates were never needed — e.g. "
         "S04 BTC 15m is 100% on n=1 (1 positive of 1 non-tie outcome), recovered "
         "from its counts despite a NULL stored rate. For NEUT, positives = up-count. "
         "No cell's counts and rates disagreed, so nothing had to be flagged on that count.")
L.append("- **1-bar secondary:** next-1-bar win%, base%, diff and Wilson intervals "
         "are in the JSON per column (`pos_1bar_pct` etc.); they are not tabulated "
         "here — the 4-bar numbers are the required ones.")
L.append("")

open(os.path.join(BASE, "per-pattern-a-i.md"), "w").write("\n".join(L))
print("wrote md, lines:", len(L))
print("big-gap pairs:", len(big), "| small-gap BTC n>=100:", len(small), "| small-n pairs:", len(rest))
