"""Step 1 verification for pooled multi-timeframe ML.
Loads each coin's features CSV, checks: row counts, timestamp range,
the fixed 27 feature columns, nulls, duplicate timestamps, and the
target-label bug (last ts must be 2026-11-24 23:00 UTC; ending
2026-11-25 23:00 = fabricated-label bug, 24 affected rows).
Writes verification.json next to this script's output dir.
"""
import json, os
import pandas as pd
import numpy as np

BASE = "/home/hatch/workspace/gate-scanner/research/ml-multitimeframe"
OUT = os.path.join(BASE, "pooled")
os.makedirs(OUT, exist_ok=True)

COINS = ["pepe", "sol", "link", "btc", "eth", "bnb"]
TS_COL = {"pepe": "timestamp_utc", "sol": "timestamp", "link": "timestamp_utc",
          "btc": "close_time", "eth": "timestamp", "bnb": "timestamp_utc"}
FEATS9 = ["mom6", "mom24", "rsi14", "pctb", "atr_ratio", "dist_ma",
          "vol_ratio", "vol_regime", "ret1"]
FEATS27 = [f"{tf}_{f}" for tf in ("m15", "h1", "h4") for f in FEATS9]
TARGETS = ["dir24", "big_up", "big_down"]
EXPECTED_LAST = pd.Timestamp("2026-11-24 23:00:00", tz="UTC")
BUGGY_LAST = pd.Timestamp("2026-11-25 23:00:00", tz="UTC")

verif = {}
for coin in COINS:
    path = os.path.join(BASE, coin, f"features_{coin}.csv.gz")
    df = pd.read_csv(path, parse_dates=[TS_COL[coin]])
    ts = pd.to_datetime(df[TS_COL[coin]], utc=True)
    rec = {
        "file": path,
        "size_bytes": os.path.getsize(path),
        "n_rows": int(len(df)),
        "ts_col": TS_COL[coin],
        "first_ts": str(ts.min()),
        "last_ts": str(ts.max()),
        "n_unique_ts": int(ts.nunique()),
        "n_duplicate_ts": int(len(df) - ts.nunique()),
        "ts_sorted_ascending": bool(ts.is_monotonic_increasing),
        "ts_hourly_grid_ok": bool((ts.diff().dropna() == pd.Timedelta(hours=1)).all()),
        "feature_cols_present": [c for c in FEATS27 if c in df.columns],
        "feature_cols_missing": [c for c in FEATS27 if c not in df.columns],
        "extra_cols": [c for c in df.columns if c not in FEATS27 + TARGETS + ["ret24", TS_COL[coin]]],
        "nulls": {c: int(df[c].isna().sum()) for c in FEATS27 + TARGETS + ["ret24"]
                  if c in df.columns and df[c].isna().sum() > 0},
        "total_null_cells": int(df[FEATS27 + TARGETS + ["ret24"]].isna().sum().sum()),
        "inf_cells_features": int(np.isinf(df[FEATS27].to_numpy(dtype=float)).sum()),
        "class_balance": {
            "dir24_up_rate": float(df["dir24"].mean()),
            "big_up_rate": float(df["big_up"].mean()),
            "big_down_rate": float(df["big_down"].mean()),
        },
        "target_values_ok": {t: sorted(df[t].dropna().unique().tolist()) for t in TARGETS},
    }
    # --- target-label bug check ---
    last = ts.max()
    if last == EXPECTED_LAST:
        rec["label_bug"] = "CLEAN"
        rec["label_bug_rows_affected"] = 0
        rec["label_bug_note"] = "Ends 2026-11-24 23:00 UTC; last 24h dropped."
    elif last == BUGGY_LAST:
        # rows with NaN ret24 but a fabricated 0 label
        bad = df[df["ret24"].isna()] if "ret24" in df.columns else df.iloc[0:0]
        rec["label_bug"] = "BUGGY"
        rec["label_bug_rows_affected"] = int(len(bad))
        rec["label_bug_note"] = ("Ends 2026-11-25 23:00 UTC with fabricated labels: "
                                 f"{len(bad)} rows have NaN ret24 but dir24/big_up/big_down=0.")
    else:
        rec["label_bug"] = "UNEXPECTED_END"
        rec["label_bug_rows_affected"] = None
        rec["label_bug_note"] = f"Last timestamp {last} is neither expected clean nor buggy end."
    # extra evidence: ret24 NaN anywhere, and labels on the final 24 rows
    rec["ret24_nan_rows"] = int(df["ret24"].isna().sum()) if "ret24" in df.columns else None
    tail = df.tail(24)
    rec["tail24_ret24_nan"] = int(tail["ret24"].isna().sum()) if "ret24" in df.columns else None
    rec["tail24_dir24_sum"] = int(tail["dir24"].sum())
    verif[coin] = rec
    print(f"{coin}: n={len(df)} first={ts.min()} last={ts.max()} "
          f"bug={rec['label_bug']} nulls={rec['total_null_cells']} "
          f"dups={rec['n_duplicate_ts']} missing_feats={rec['feature_cols_missing']}")
    del df

# common window (inner join on timestamp) — computed from the timestamp sets only
ts_sets = {}
for coin in COINS:
    df = pd.read_csv(os.path.join(BASE, coin, f"features_{coin}.csv.gz"),
                     usecols=[TS_COL[coin]])
    ts_sets[coin] = set(pd.to_datetime(df[TS_COL[coin]], utc=True))
    del df
common = set.intersection(*ts_sets.values())
verif["_common_window"] = {
    "common_n": int(len(common)),
    "common_first": str(min(common)),
    "common_last": str(max(common)),
    "per_coin_n_minus_common": {c: int(len(ts_sets[c] - common)) for c in COINS},
}
print("COMMON n =", len(common), "first", min(common), "last", max(common))
for c in COINS:
    print(f"  {c}: rows outside common window: {len(ts_sets[c] - common)}")

with open(os.path.join(OUT, "verification.json"), "w") as f:
    json.dump(verif, f, indent=2)
print("wrote verification.json")
