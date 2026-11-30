import json

import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

F = pd.read_csv("features_eth.csv.gz")
n = len(F)
n70 = int(0.7 * n)
ret24 = F["ret24"].values


def mk(m):
    if m == "logreg":
        return make_pipeline(StandardScaler(),
                             LogisticRegression(C=1.0, max_iter=1000))
    return HistGradientBoostingClassifier(max_depth=3, max_iter=200,
                                          learning_rate=0.1)


out = {}
sets = [
    ("h1", [c for c in F.columns if c.startswith("h1_")]),
    ("h1_h4", [c for c in F.columns if c.startswith(("h1_", "h4_"))]),
    ("all", [c for c in F.columns if c.startswith(("m15_", "h1_", "h4_"))]),
]
for sname, cols in sets:
    X = F[cols].values
    y = F["dir24"].values.astype(int)
    for mname in ["hgb", "logreg"]:
        m = mk(mname)
        m.fit(X[:n70], y[:n70])
        pred = (m.predict_proba(X[n70:])[:, 1] >= 0.5).astype(int)
        r = ret24[n70:]
        up = pred == 1
        dn = pred == 0
        hu = float((r[up] >= 0.03).mean())
        hd = float((r[dn] <= -0.03).mean())
        out[sname + "|" + mname] = {
            "n_pred_up": int(up.sum()),
            "n_pred_down": int(dn.sum()),
            "hit_rate_pred_up_ge3pct": hu,
            "hit_rate_pred_down_le-3pct": hd,
            "hit_rate_pooled_weighted": float(
                (up.sum() * hu + dn.sum() * hd) / len(r)),
            "note": "chronological holdout: train first 70pct, test last 30pct, n_test=%d" % (n - n70),
        }
        print(sname, mname, "hit_up %.4f hit_dn %.4f pooled %.4f"
              % (hu, hd, out[sname + "|" + mname]["hit_rate_pooled_weighted"]))

d = json.load(open("diagnostics_eth.json"))
d["big_move_hit_rates_chrono_70_30"] = out
d["unconditional"] = {
    "P_ge_plus3": float((ret24 >= 0.03).mean()),
    "P_le_minus3": float((ret24 <= -0.03).mean()),
}
json.dump(d, open("diagnostics_eth.json", "w"), indent=2)
print("saved")
