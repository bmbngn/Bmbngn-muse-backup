#!/usr/bin/env python3
"""Phase 6 group D — patch: the Jul-1 04:15 WIB slot (2025-06-30 21:15 UTC)
falls before the UTC month grid, so stage A never scored it (p_long NaN,
1 row/coin). Refit the June-gate model + July ensemble + July downside
LogReg exactly as stage A did and fill that single row per coin.
"""
import os, sys
from datetime import datetime, timedelta, timezone
import numpy as np
import pandas as pd

sys.path.insert(0, "/home/hatch/workspace/gate-scanner/research/strategy-bakeoff")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bakeoff as B  # noqa: E402
import group_d_stage_a as A  # noqa: E402

UTC = timezone.utc
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "cache")
R0 = int(datetime(2025, 6, 30, 21, 15, tzinfo=UTC).timestamp() * 1000)


def main():
    for coin in B.COINS:
        path = os.path.join(CACHE, f"{coin}.npz")
        z = np.load(path)
        C = {k: z[k] for k in z.files}
        r0 = int(np.where(C["slot_utc"] == R0)[0][0])
        assert np.isnan(C["p_long"][r0]), coin
        ei = C["entry_idx"]
        F = B.hourly_features(coin).iloc[ei].reset_index(drop=True)
        Xall = F[A.FEATS10].to_numpy(dtype=float)
        slot_dt = pd.to_datetime(C["slot_utc"], unit="ms", utc=True)

        def y_next(j):
            i = int(ei[j])
            return 1 if B.H1[coin]["c"][i + 24] > B.H1[coin]["c"][i] else 0

        def big_down(j):
            i = int(ei[j])
            return 1 if B.H1[coin]["c"][i + 24] / B.H1[coin]["c"][i] - 1 <= -0.03 else 0

        jun = [j for j in range(len(ei))
               if datetime(2025, 6, 1, tzinfo=UTC) <= slot_dt[j]
               < datetime(2025, 7, 1, tzinfo=UTC)]
        wtr = [j for j in range(len(ei))
               if slot_dt[j] < datetime(2025, 6, 1, tzinfo=UTC)
               and not np.isnan(Xall[j]).any()]
        _, prev_fitted = A.ens_fit_predict(A.make_models(), Xall[wtr],
            np.array([y_next(j) for j in wtr]), Xall[jun])
        pp = A.ens_predict(prev_fitted, Xall[jun])
        yp = np.array([y_next(j) for j in jun])
        ml_ok = float(np.mean((pp > 0.5).astype(int) == yp)) >= 0.50
        mstart = datetime(2025, 7, 1, tzinfo=UTC)
        tr = [j for j in range(len(ei))
              if slot_dt[j] < mstart - timedelta(days=2)
              and not np.isnan(Xall[j]).any()]
        _, fitted = A.ens_fit_predict(A.make_models(), Xall[tr],
            np.array([y_next(j) for j in tr]), Xall[[r0]])
        C["p_long"][r0] = float(A.ens_predict(fitted, Xall[[r0]])[0])
        C["ml_ok"][r0] = bool(ml_ok)
        from sklearn.linear_model import LogisticRegression
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        mdl = make_pipeline(StandardScaler(),
                            LogisticRegression(max_iter=500, C=1.0))
        mdl.fit(Xall[tr], np.array([big_down(j) for j in tr]))
        ptr = mdl.predict_proba(Xall[tr])[:, 1]
        C["down_lo"][r0] = float(np.percentile(ptr, 10))
        C["down_hi"][r0] = float(np.percentile(ptr, 90))
        C["p_down"][r0] = float(mdl.predict_proba(Xall[[r0]])[0, 1])
        tmp = path + ".tmp.npz"
        np.savez_compressed(tmp, **C)
        os.replace(tmp, path)
        print(f"[{coin}] patched row {r0}: p_long={C['p_long'][r0]:.3f} "
              f"ml_ok={bool(ml_ok)} p_down={C['p_down'][r0]:.3f}", flush=True)


if __name__ == "__main__":
    main()
