"""Probe: is the BNB big_up HGB divergence (worker 0.488 vs recomputed 0.535)
just HistGradientBoosting early-stopping jitter? Re-run the cell with several
random_states (fixed + unset) on (a) the common window and (b) the worker's
exact window (train first 13,185 rows of the BNB file)."""
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score

BASE = "/home/hatch/workspace/gate-scanner/research/ml-multitimeframe"
FEATS9 = ["mom6", "mom24", "rsi14", "pctb", "atr_ratio", "dist_ma",
          "vol_ratio", "vol_regime", "ret1"]
TC = {"pepe": "timestamp_utc", "sol": "timestamp", "link": "timestamp_utc",
      "btc": "close_time", "eth": "timestamp", "bnb": "timestamp_utc"}


def load_ts(coin):
    df = pd.read_csv(f"{BASE}/{coin}/features_{coin}.csv.gz", usecols=[TC[coin]])
    return set(pd.to_datetime(df[TC[coin]], utc=True))


common = pd.DatetimeIndex(sorted(set.intersection(*[load_ts(c) for c in TC])))
print("common n:", len(common))

df = pd.read_csv(f"{BASE}/bnb/features_bnb.csv.gz", parse_dates=["timestamp_utc"])
df["ts"] = pd.to_datetime(df["timestamp_utc"], utc=True)

# (a) common window
d = df.set_index("ts").loc[common].sort_index()
for sname in ("h1", "m15"):
    X = d[[f"{sname}_{f}" for f in FEATS9]].to_numpy(dtype=np.float32)
    y = d["big_up"].to_numpy()
    cut = int(0.7 * len(d))
    print(f"(a) common-window BNB big_up {sname}|hgb:")
    for rs in [0, 1, 2, 3, 4, None, None, None]:
        m = HistGradientBoostingClassifier(max_depth=3, max_iter=200,
                                           learning_rate=0.1, random_state=rs)
        m.fit(X[:cut], y[:cut])
        auc = roc_auc_score(y[cut:], m.predict_proba(X[cut:])[:, 1])
        print(f"  rs={rs} AUC={auc:.4f} n_iter={getattr(m, 'n_iter_', None)}")

# (b) worker's exact window
X2 = df[[f"h1_{f}" for f in FEATS9]].to_numpy(dtype=np.float32)
y2 = df["big_up"].to_numpy()
print("(b) worker-window BNB big_up h1|hgb (train 13185, test 5651):")
for rs in [0, 1, None, None, None]:
    m = HistGradientBoostingClassifier(max_depth=3, max_iter=200,
                                       learning_rate=0.1, random_state=rs)
    m.fit(X2[:13185], y2[:13185])
    auc = roc_auc_score(y2[13185:], m.predict_proba(X2[13185:])[:, 1])
    print(f"  rs={rs} AUC={auc:.4f} n_iter={getattr(m, 'n_iter_', None)}")
