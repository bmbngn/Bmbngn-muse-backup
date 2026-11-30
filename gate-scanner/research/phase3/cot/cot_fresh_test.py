#!/usr/bin/env python3
"""Phase 3 Job 1(a) — frozen-model holdout validation of the COT trio (V2).

Protocol (fixed before running):
- Model: Track C's exact V2 feature set (BASE 9 price + MKT 8 market features)
  and harness ensemble (XGB 120/d3/lr0.08/sub0.9 + LGBM same + LogReg C=0.5,
  soft vote, seeds 0). Also the bake-off S2 variant: pooled LogReg only.
- FROZEN model: trained ONCE on date <= 2026-06-29 (2-day embargo before the
  2026-07-01 test start; the 2026-06-30 rows are excluded entirely).
  No refits, no peeking at the holdout.
- Test: 2026-07-01 -> 2026-11-24 only. 2026-11-25 is DROPPED: the panel's y for
  that date is a fabricated 0 (ret_next is NaN — the har-rv daily files end
  2026-11-25, so there is no 2026-11-26 close to label it).
- Two panels:
  (a) STALE: Track C's panel_daily.csv as-is — COT forward-filled after the
      ByKaranteli freeze at 2026-09-01.
  (b) LIVE: same panel, but COT columns rebuilt from CFTC's own free TFF bulk
      file (fut_fin_txt_2026.zip, fetched 2026-11-27, reports through
      2026-11-17). Overlap with ByKaranteli 2026-01-06..2026-09-01 verified
      315/315 cells identical, so the rebuild uses ByKaranteli <= 2026-09-01
      + CFTC > 2026-09-01 with Track C's exact transform (ratios, weekly OI
      change, +7d publication lag, daily ffill).
- Sub-windows: A = 2026-07-01..2026-09-01 (live COT in both panels — the two
  runs must agree); B = 2026-09-02..2026-11-24 (stale vs live COT differ).
- Metrics: pooled AUC + row bootstrap CI (200) + day-block bootstrap CI (2000,
  seed 0), accuracy vs majority baseline, per-coin AUC, daily +/-1 equal-weight
  strategy net of 0.15% round-trip/day (min 4 coins/day): net Sharpe, DSR
  N=50/200, total net return, equity curve (holdout only).
- Control: V0 BASE-only ensemble on the same frozen split, same panels.
"""
import json, math, os
import numpy as np
import pandas as pd
from scipy.stats import norm, skew, kurtosis
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score

ND = os.path.expanduser("~/workspace/gate-scanner/research/new-data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/phase3/cot")
os.makedirs(OUT, exist_ok=True)

_src = open(os.path.join(ND, "incremental_test.py")).read()
_ns = {}
exec(_src.split("\npanel = ")[0], _ns)
BASE, MKT = _ns["BASE"], _ns["MKT"]
ensemble, fit_predict, boot_auc, dsr_from_oos = (
    _ns["ensemble"], _ns["fit_predict"], _ns["boot_auc"], _ns["dsr_from_oos"])
rng = np.random.default_rng(0)

TRAIN_END = pd.Timestamp("2026-06-29")   # 2-day embargo before 2026-07-01
TEST_START = pd.Timestamp("2026-07-01")
TEST_END = pd.Timestamp("2026-11-24")    # last date with a true label
COT_CUTOFF = pd.Timestamp("2026-09-01")  # ByKaranteli freeze; sub-window split

# ---------------- build the LIVE-COT panel ----------------
panel = pd.read_csv(os.path.join(ND, "panel_daily.csv"), parse_dates=["date"])
panel = panel[panel["date"] <= TEST_END].copy()  # drop 2026-11-25 fabricated-y row
assert panel["ret_next"].notna().all(), "ret_next NaN inside test range!"

bk = pd.read_csv(os.path.join(ND, "raw", "bykaranteli_cot-weekly.csv"),
                 parse_dates=["report_date"])
bk = bk[bk["market_code"] == 133741].sort_values("report_date")
cftc = pd.read_csv(os.path.join(OUT, "cftc_btc_tff_2026.csv"), parse_dates=["report_date"])
# Combined weekly series: ByKaranteli <= 2026-09-01, CFTC after (identical on overlap).
wk = pd.concat([bk[bk["report_date"] <= "2026-09-01"],
                cftc[cftc["report_date"] > "2026-09-01"]], ignore_index=True)
wk = wk.sort_values("report_date").reset_index(drop=True)
assert wk["report_date"].is_monotonic_increasing and len(wk) == 450, len(wk)  # 439 ByKaranteli (2018-04-24..2026-09-01) + 11 CFTC (2026-09-08..2026-11-17)
wk["hf_ratio"] = (wk["hedge_fund_long"] - wk["hedge_fund_short"]) / (
    wk["hedge_fund_long"] + wk["hedge_fund_short"])
wk["inst_ratio"] = (wk["institutional_long"] - wk["institutional_short"]) / (
    wk["institutional_long"] + wk["institutional_short"])
wk["oi_chg"] = wk["open_interest"] / wk["open_interest"].shift(1) - 1
cot_d = wk.set_index("report_date")[["hf_ratio", "inst_ratio", "oi_chg"]]
cot_d.index = cot_d.index + pd.Timedelta(days=7)  # publication lag, as Track C
all_days = pd.date_range("2024-09-01", TEST_END, freq="D")
cot_d = cot_d.reindex(all_days).ffill()
live = panel.drop(columns=["cot_hf", "cot_inst", "cot_oi_chg"]).merge(
    cot_d.rename(columns={"hf_ratio": "cot_hf", "inst_ratio": "cot_inst",
                          "oi_chg": "cot_oi_chg"}).reset_index().rename(columns={"index": "date"}),
    on="date", how="left")
# Sanity: live and stale COT must agree <= 2026-09-01+7d lag boundary and differ after.
chk = panel[["date", "cot_hf"]].merge(live[["date", "cot_hf"]], on="date", suffixes=("_stale", "_live"))
pre = chk[chk["date"] <= "2026-09-08"]
post = chk[chk["date"] >= "2026-09-09"]
print(f"COT agreement check: pre-Sep-09 rows {len(pre)}, max diff "
      f"{(pre.cot_hf_stale - pre.cot_hf_live).abs().max()}; "
      f"post rows {len(post)}, differing {(post.cot_hf_stale != post.cot_hf_live).sum()}")
print(f"Live COT values: last stale hf={panel[panel.date == TEST_END].cot_hf.iloc[0]:.4f} "
      f"vs live hf={live[live.date == TEST_END].cot_hf.iloc[0]:.4f}")
live.to_csv(os.path.join(OUT, "panel_live_cot.csv"), index=False)

# ---------------- frozen-model holdout ----------------
def dayblock_ci(oos, n=2000):
    y = oos["y"].values; p = oos["p"].values
    codes, uniq = pd.factorize(oos["date"])
    groups = [np.where(codes == k)[0] for k in range(len(uniq))]
    a = roc_auc_score(y, p)
    aucs = []
    for _ in range(n):
        idx = np.concatenate([groups[k] for k in rng.integers(0, len(groups), len(groups))])
        if len(np.unique(y[idx])) < 2: continue
        aucs.append(roc_auc_score(y[idx], p[idx]))
    return round(float(a), 4), [round(float(np.percentile(aucs, 2.5)), 4),
                                round(float(np.percentile(aucs, 97.5)), 4)]

def logreg_only():
    return [make_pipeline(StandardScaler(), LogisticRegression(C=0.5, max_iter=500, random_state=0))]

def strategy(oos, min_coins=4):
    """Daily +/-1 equal-weight, net 0.15%/day. Returns metrics + equity curve."""
    o = oos.copy()
    o["pos"] = np.where(o["p"] > 0.5, 1, -1)
    o["ret"] = o["pos"] * o["ret_next"] - 0.0015
    g = o.groupby("date").agg(port=("ret", "mean"), n=("ret", "size")).reset_index()
    g = g[g["n"] >= min_coins].sort_values("date")
    r = g["port"].values
    eq = (1 + g["port"]).cumprod()
    out = {"strategy_days": int(len(r)),
           "total_net_return_pct": round(float((eq.iloc[-1] - 1) * 100), 2),
           "equity_end": round(float(eq.iloc[-1]), 4)}
    if len(r) >= 30 and r.std(ddof=1) > 0:
        mu, sd = r.mean(), r.std(ddof=1)
        sr = mu / sd * math.sqrt(252)
        T = len(r)
        var = (1 - skew(r) * sr + (kurtosis(r) - 1) / 4 * sr ** 2) / (T - 1)
        out["net_sharpe_ann"] = round(float(sr), 3)
        out["net_mean_day_pct"] = round(float(mu * 100), 4)
        if var > 0:
            for N in (50, 200):
                gamma = 0.5772156649
                sr0 = math.sqrt(var) * ((1 - gamma) * norm.ppf(1 - 1 / N)
                                        + gamma * norm.ppf(1 - 1 / (N * math.e)))
                out[f"dsr_N{N}"] = round(float(norm.cdf((sr - sr0) / math.sqrt(var))), 4)
    g["equity"] = eq.values
    return out, g[["date", "port", "equity"]]

def run(df, feats, models_fn, tag):
    d = df.dropna(subset=feats + ["y"]).copy()
    tr = d[d["date"] <= TRAIN_END]
    te = d[(d["date"] >= TEST_START) & (d["date"] <= TEST_END)]
    p = fit_predict(models_fn(), tr[feats].values, tr["y"].values, te[feats].values)
    oos = te[["date", "coin", "y", "ret_next"]].copy(); oos["p"] = p
    auc, row_ci = boot_auc(oos["y"], oos["p"])
    _, db_ci = dayblock_ci(oos)
    acc = float((oos["p"] > 0.5).astype(int).eq(oos["y"].astype(int)).mean())
    base = float(max(oos["y"].mean(), 1 - oos["y"].mean()))
    per = {}
    for c, g in oos.groupby("coin"):
        if len(np.unique(g["y"])) == 2 and len(g) >= 50:
            per[c] = round(float(roc_auc_score(g["y"], g["p"])), 3)
    res = {"tag": tag, "train_rows": int(len(tr)), "train_end": str(TRAIN_END.date()),
           "test_rows": int(len(oos)), "test_days": int(oos["date"].nunique()),
           "test_range": [str(TEST_START.date()), str(TEST_END.date())],
           "auc": round(float(auc), 4), "row_ci95": [round(row_ci[0], 4), round(row_ci[1], 4)],
           "dayblock_ci95": db_ci, "acc": round(acc, 4), "majority_base": round(base, 4),
           "pos_rate": round(float(oos["y"].mean()), 4), "per_coin_auc": per}
    strat, eq = strategy(oos)
    res["strategy"] = strat
    eq.to_csv(os.path.join(OUT, f"equity_{tag}.csv"), index=False)
    oos.to_csv(os.path.join(OUT, f"oos_{tag}.csv"), index=False)
    # sub-windows
    for name, mask in (("A_live_cot_Jul01_Sep01",
                        (oos["date"] >= TEST_START) & (oos["date"] <= COT_CUTOFF)),
                       ("B_Sep02_Nov24",
                        (oos["date"] > COT_CUTOFF) & (oos["date"] <= TEST_END))):
        sub = oos[mask]
        if len(sub) < 50 or len(np.unique(sub["y"])) < 2: continue
        a2, rc2 = boot_auc(sub["y"], sub["p"])
        _, db2 = dayblock_ci(sub)
        s2, _ = strategy(sub)
        res[f"subwindow_{name}"] = {
            "n_rows": int(len(sub)), "n_days": int(sub["date"].nunique()),
            "auc": round(float(a2), 4), "row_ci95": [round(rc2[0], 4), round(rc2[1], 4)],
            "dayblock_ci95": db2,
            "acc": round(float((sub["p"] > 0.5).astype(int).eq(sub["y"].astype(int)).mean()), 4),
            "strategy": s2}
    print(tag, json.dumps(res, default=str), flush=True)
    return res

results = {}
# Train ONCE per feature set on the stale panel (train window is identical in
# both panels — COT overlap verified exact — so this is the same frozen model).
for panel_name, df in (("stale", panel), ("live", live)):
    for feat_name, feats, mfn, suffix in (
            ("V2_trio_ensemble", BASE + MKT, ensemble, "ens"),
            ("V2_trio_logreg_S2", BASE + MKT, logreg_only, "lr"),
            ("V0_base_ensemble", BASE, ensemble, "base")):
        tag = f"{panel_name}_{feat_name}"
        results[tag] = run(df, feats, mfn, tag)

with open(os.path.join(OUT, "cot_fresh_results.json"), "w") as f:
    json.dump({"protocol": {"train_end": "2026-06-29", "test": ["2026-07-01", "2026-11-24"],
               "embargo_days": 2, "fee_roundtrip_pct": 0.15,
               "cftc_source": "https://www.cftc.gov/files/dea/history/fut_fin_txt_2026.zip",
               "cftc_reports_through": "2026-11-17",
               "note_2026_11_25_dropped": "panel y for 2026-11-25 is fabricated 0 (no 2026-11-26 close); excluded"},
               "results": results}, f, indent=2, default=str)
print("DONE")
