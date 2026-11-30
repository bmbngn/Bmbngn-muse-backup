#!/usr/bin/env python3
"""Elliott Wave mechanical backtest — FIXED DEFINITIONS (written before running).

Definitions (fixed in advance, no tuning to results):
D1. Swing: 2-bar fractal, exactly as the scanner's prior_daily_swing:
    swing high = high strictly above the highs of the 2 bars before AND after;
    swing low = mirror. A swing is confirmed at the close of the 2nd bar after
    it, so the impulse "completes" at the confirmation bar of its last swing.
D2. Alternation: swings are taken in time order; if two consecutive swings are
    the same type, keep only the more extreme (higher high / lower low).
D3. Bullish 5-wave impulse = 6 consecutive alternating swings L0,H1,L2,H3,L4,H5:
    - higher highs: H1>L0... precisely H3>H1, H5>H3; higher lows: L2>L0, L4>L2.
    - wave-2 rule: L2 > L0 (wave 2 must not retrace 100% of wave 1). Strict >,
      no tolerance, swing prices (not closes).
    - wave-3 rule: len3 >= min(len1, len5) where len = swing-to-swing price
      distance (wave 3 must not be the shortest of 1/3/5). No tolerance.
    - wave-4 rule: L4 > H1 (wave 4 must not overlap wave 1's territory).
      Strict >, no tolerance.
    Bearish = mirror. Each 6-swing window is one impulse, counted once at its
    completion (confirmation) bar. Windows overlap by construction.
D4. Fibonacci levels (from the THEORY, not fitted): retracements 0.382 / 0.50 /
    0.618 of a completed leg; wave-3 extension 1.618x wave 1 (reported only).
D5. Retracement "hold" test: leg = full impulse L0->H5 (bullish). A level is
    TESTED only if price reaches it within 24h of completion (low <= level*1.002
    for a bullish leg, mirror bearish). HOLD = after the touch bar, price rises
    >=1% from the level (high >= level*1.01) BEFORE falling a further 1% below
    it (low <= level*0.99), first event wins, within the same 24h window.
    Unresolved (neither threshold hit) is reported separately, not counted as hold.
    Base rate: identical test at RANDOM levels 0.25 / 0.45 / 0.75, plus one
    shuffled level per impulse ~ U(0.2, 0.8), seed 42.
D6. Correction test: after a completed impulse, direction over the next 24h
    (24 bars on 1h, 6 bars on 4h): bullish impulse predicts close down,
    bearish predicts close up. Base rate = same-direction rate over ALL bars.
D7. Split-sample: first 70% / last 30% of the sample period (chronological).
    n>=100 required before any rate is claimed; smaller n is reported as-is
    with the n shown and no claim made.

Sensitivity S1 (pre-declared, not tuned): same impulse rules but every wave leg
must be >=0.5% price move on 1h / >=1.0% on 4h (noise filter, as practitioners
do not count sub-noise wiggles as waves).
"""
import glob, json, math, os, zipfile
import numpy as np
import pandas as pd

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/elliott-wave")
COINS = ["btc", "eth", "bnb", "pepe", "sol", "link"]
SYM = {"btc": "BTCUSDT", "eth": "ETHUSDT", "bnb": "BNBUSDT",
       "pepe": "PEPEUSDT", "sol": "SOLUSDT", "link": "LINKUSDT"}
TFS = ["1h", "4h"]
FWD = {"1h": 24, "4h": 6}          # bars in 24h
MINLEG = {"1h": 0.005, "4h": 0.010}  # S1 noise filter
RNG = np.random.default_rng(42)

def load(coin, tf):
    d = os.path.join(DATA, f"{coin}_klines{tf}")
    files = sorted(glob.glob(os.path.join(d, "*.zip")))
    assert files, f"no zips in {d}"
    frames = []
    for f in files:
        with zipfile.ZipFile(f) as z:
            name = z.namelist()[0]
            df = pd.read_csv(z.open(name), header=None)
        ot = df[0].astype(np.int64).to_numpy()
        # normalize: microseconds (16 digits, >=1e14) -> /1e6, else ms -> /1e3
        sec = np.where(ot >= 10**14, ot / 1e6, ot / 1e3)
        frames.append(pd.DataFrame({
            "t": pd.to_datetime(sec, unit="s", utc=True),
            "o": df[1].astype(float), "h": df[2].astype(float),
            "l": df[3].astype(float), "c": df[4].astype(float),
            "v": df[5].astype(float)}))
    df = pd.concat(frames).drop_duplicates("t").sort_values("t").reset_index(drop=True)
    assert df[["o", "h", "l", "c"]].notna().all().all(), f"NaNs in {coin} {tf}"
    return df

def swings(h, l):
    """2-bar fractal swings. Returns list of (bar_idx, +1 high / -1 low, price)."""
    n = len(h)
    out = []
    for i in range(2, n - 2):
        if h[i] > h[i-2] and h[i] > h[i-1] and h[i] > h[i+1] and h[i] > h[i+2]:
            out.append((i, 1, h[i]))
        elif l[i] < l[i-2] and l[i] < l[i-1] and l[i] < l[i+1] and l[i] < l[i+2]:
            out.append((i, -1, l[i]))
    # enforce alternation, keep more extreme
    alt = []
    for s in out:
        if alt and alt[-1][1] == s[1]:
            if (s[1] == 1 and s[2] > alt[-1][2]) or (s[1] == -1 and s[2] < alt[-1][2]):
                alt[-1] = s
        else:
            alt.append(s)
    return alt

def find_impulses(sw, min_leg_pct=None):
    """Windows of 6 alternating swings. Returns list of dicts."""
    imps = []
    for j in range(len(sw) - 5):
        w = sw[j:j+6]
        types = [s[1] for s in w]
        if types == [-1, 1, -1, 1, -1, 1]:      # bullish
            d = 1
        elif types == [1, -1, 1, -1, 1, -1]:    # bearish
            d = -1
        else:
            continue
        p = [s[2] for s in w]
        if d == 1:
            L0, H1, L2, H3, L4, H5 = p
            if not (H3 > H1 and H5 > H3 and L2 > L0 and L4 > L2):
                continue
            if not (L2 > L0):        # wave-2 rule (implied by L2>L0 above; kept explicit)
                continue
            len1, len3, len5 = H1 - L0, H3 - L2, H5 - L4
            if len3 < min(len1, len5):   # wave-3 must not be shortest
                continue
            if not (L4 > H1):        # wave-4 no overlap
                continue
            leg = H5 - L0
        else:
            H0, L1, H2, L3, H4, L5 = p
            if not (L3 < L1 and L5 < L3 and H2 < H0 and H4 < H2):
                continue
            if not (H2 < H0):
                continue
            len1, len3, len5 = H0 - L1, H2 - L3, H4 - L5
            if len3 < min(len1, len5):
                continue
            if not (H4 < L1):
                continue
            leg = H0 - L5
        if min_leg_pct is not None:
            base = p[0]
            if min(len1, len3, len5) / base < min_leg_pct:
                continue
        # completion bar = confirmation bar of last swing (2 bars after it)
        comp_bar = w[-1][0] + 2
        imps.append(dict(dir=d, bars=[s[0] for s in w], prices=p,
                         len1=len1, len3=len3, len5=len5, leg=leg,
                         comp=comp_bar, w3share=len3 / (len1 + len3 + len5),
                         w3longest=len3 >= len1 and len3 >= len5,
                         ext1618=(len1 * 1.618)))
    return imps

def retracement_test(df, imps, tf, levels, shuffled=False):
    """Touch-and-bounce hold test. Returns (tested, holds, unresolved, reached)."""
    fwd = FWD[tf]
    hi, lo, cl = df["h"].to_numpy(), df["l"].to_numpy(), df["c"].to_numpy()
    n = len(df)
    tested = holds = unres = 0
    for k, im in enumerate(imps):
        comp = im["comp"]
        if comp + fwd >= n:
            continue
        d = im["dir"]
        p = im["prices"]
        start, end = (p[0], p[5]) if d == 1 else (p[0], p[5])
        # leg: bullish L0->H5, bearish H0->L5
        leg_lo, leg_hi = (p[0], p[5]) if d == 1 else (p[5], p[0])
        leg = leg_hi - leg_lo
        if leg <= 0:
            continue
        if shuffled:
            lv = float(RNG.uniform(0.2, 0.8))
            lvl_list = [lv]
        else:
            lvl_list = levels
        for r in lvl_list:
            lvl = leg_hi - r * leg if d == 1 else leg_lo + r * leg
            # touch within 24h?
            touch = None
            for b in range(comp, min(comp + fwd, n)):
                if (d == 1 and lo[b] <= lvl * 1.002) or (d == -1 and hi[b] >= lvl * 0.998):
                    touch = b
                    break
            if touch is None:
                continue
            tested += 1
            res = None
            for b in range(touch, min(comp + fwd, n)):
                if d == 1:
                    if hi[b] >= lvl * 1.01:
                        res = "hold"; break
                    if lo[b] <= lvl * 0.99:
                        res = "fail"; break
                else:
                    if lo[b] <= lvl * 0.99:
                        res = "hold"; break
                    if hi[b] >= lvl * 1.01:
                        res = "fail"; break
            if res == "hold":
                holds += 1
            elif res is None:
                unres += 1
    return tested, holds, unres

def main():
    log = open(os.path.join(OUT, "run.log"), "w")
    def say(s):
        print(s); log.write(s + "\n"); log.flush()
    summary = {"coins": {}, "pooled": {}}
    all_imps = {"1h": [], "4h": []}   # (coin, imp, df arrays) for pooled tests
    for coin in COINS:
        for tf in TFS:
            df = load(coin, tf)
            sw = swings(df["h"].to_numpy(), df["l"].to_numpy())
            imps = find_impulses(sw)
            imps_s1 = find_impulses(sw, MINLEG[tf])
            months = df["t"].dt.to_period("M").nunique()
            say(f"{coin} {tf}: bars={len(df)} range={df['t'].iloc[0].date()}..{df['t'].iloc[-1].date()} "
                f"swings={len(sw)} impulses={len(imps)} impulses_S1={len(imps_s1)} "
                f"months={months} per_month={len(imps)/months:.2f} per_month_S1={len(imps_s1)/months:.2f}")
            summary["coins"][f"{coin}_{tf}"] = dict(
                bars=len(df), start=str(df["t"].iloc[0].date()), end=str(df["t"].iloc[-1].date()),
                swings=len(sw), impulses=len(imps), impulses_s1=len(imps_s1), months=int(months))
            # store lightweight per-impulse records for pooled tests
            for im in imps:
                all_imps[tf].append((coin, im, df))
            del df
    # ---- Test 2: wave-3 longest (pooled per TF, and split-sample) ----
    for tf in TFS:
        recs = all_imps[tf]
        w3 = np.array([im["w3share"] for _, im, _ in recs])
        longest = np.mean([im["w3longest"] for _, im, _ in recs]) if recs else float("nan")
        say(f"T2 {tf}: n={len(recs)} w3_share mean={w3.mean():.3f} median={np.median(w3):.3f} "
            f"p10={np.percentile(w3,10):.3f} p90={np.percentile(w3,90):.3f} "
            f"w3_longest={longest:.3f} w3_shortest=0.000(by rule)")
        summary["pooled"][f"w3_{tf}"] = dict(n=len(recs), mean=float(w3.mean()),
            median=float(np.median(w3)), p10=float(np.percentile(w3, 10)),
            p90=float(np.percentile(w3, 90)), longest=float(longest))
        # split-sample by completion time
        times = np.array([df["t"].iloc[min(im["comp"], len(df)-1)] for _, im, df in recs])
        cut = pd.Timestamp(times.min()) + 0.7 * (pd.Timestamp(times.max()) - pd.Timestamp(times.min()))
        for name, mask in [("first70", times <= cut), ("last30", times > cut)]:
            sub = [r for r, m in zip(recs, mask) if m]
            if sub:
                s = np.array([im["w3share"] for _, im, _ in sub])
                say(f"T2 {tf} {name}: n={len(sub)} w3_share mean={s.mean():.3f} longest="
                    f"{np.mean([im['w3longest'] for _, im, _ in sub]):.3f}")
    # ---- Tests 3 & 4 pooled per TF (and split-sample) ----
    for tf in TFS:
        recs = all_imps[tf]
        # Test 3: fib vs random vs shuffled
        # need df per record; group by coin for efficiency is unnecessary at this size
        fib = retracement_test_multi(recs, tf, [0.382, 0.50, 0.618])
        rnd = retracement_test_multi(recs, tf, [0.25, 0.45, 0.75])
        shf = retracement_test_multi(recs, tf, None)
        for name, (t, h, u, pl) in [("fib", fib), ("random", rnd), ("shuffled", shf)]:
            say(f"T3 {tf} {name}: tested={t} holds={h} unresolved={u} "
                f"hold_rate={h/max(t-u,1):.3f} (of resolved) hold_of_tested={h/max(t,1):.3f}")
            for k in sorted(pl):
                tt, hh, uu = pl[k]
                say(f"T3 {tf} {name} level={k}: tested={tt} holds={hh} "
                    f"hold_rate={hh/max(tt-uu,1):.3f}")
        summary["pooled"][f"retrace_{tf}"] = dict(
            fib=dict(tested=fib[0], holds=fib[1], unres=fib[2],
                     per_level={str(k): v for k, v in fib[3].items()}),
            random=dict(tested=rnd[0], holds=rnd[1], unres=rnd[2],
                        per_level={str(k): v for k, v in rnd[3].items()}),
            shuffled=dict(tested=shf[0], holds=shf[1], unres=shf[2]))
        # Test 4: correction direction
        acc, base, n4, mean_ret, base_mean = correction_test(recs, tf)
        say(f"T4 {tf}: n={n4} correction_accuracy={acc:.3f} base_rate={base:.3f} "
            f"mean_24h_ret_after={mean_ret*100:.3f}% unconditional_mean_24h_ret={base_mean*100:.3f}%")
        summary["pooled"][f"correction_{tf}"] = dict(n=n4, acc=acc, base=base,
            mean_ret=mean_ret, base_mean=base_mean)
        # split-sample T4
        times = np.array([df["t"].iloc[min(im["comp"], len(df)-1)] for _, im, df in recs])
        cut = pd.Timestamp(times.min()) + 0.7 * (pd.Timestamp(times.max()) - pd.Timestamp(times.min()))
        for name, mask in [("first70", times <= cut), ("last30", times > cut)]:
            sub = [r for r, m in zip(recs, mask) if m]
            if sub:
                a, b, nn, mr, bm = correction_test(sub, tf)
                say(f"T4 {tf} {name}: n={nn} acc={a:.3f} base={b:.3f} mean_ret={mr*100:.3f}%")
    json.dump(summary, open(os.path.join(OUT, "summary.json"), "w"), indent=2)
    say("DONE")
    log.close()

def retracement_test_multi(recs, tf, levels):
    """Aggregate retracement test over records (coin, imp, df).
    Also returns per-level (tested, holds, unresolved) for depth diagnosis."""
    fwd = FWD[tf]
    tested = holds = unres = 0
    per_level = {}
    rng = np.random.default_rng(123)  # separate fixed seed for shuffled levels
    for coin, im, df in recs:
        hi, lo = df["h"].to_numpy(), df["l"].to_numpy()
        n = len(df)
        comp = im["comp"]
        if comp + fwd >= n:
            continue
        d = im["dir"]; p = im["prices"]
        leg_lo, leg_hi = (p[0], p[5]) if d == 1 else (p[5], p[0])
        leg = leg_hi - leg_lo
        if leg <= 0:
            continue
        lvl_list = [float(rng.uniform(0.2, 0.8))] if levels is None else levels
        for r in lvl_list:
            lvl = leg_hi - r * leg if d == 1 else leg_lo + r * leg
            touch = None
            for b in range(comp, min(comp + fwd, n)):
                if (d == 1 and lo[b] <= lvl * 1.002) or (d == -1 and hi[b] >= lvl * 0.998):
                    touch = b; break
            if touch is None:
                continue
            tested += 1
            key = round(r, 3)
            t2, h2, u2 = per_level.get(key, (0, 0, 0))
            res = None
            for b in range(touch, min(comp + fwd, n)):
                if d == 1:
                    if hi[b] >= lvl * 1.01: res = "hold"; break
                    if lo[b] <= lvl * 0.99: res = "fail"; break
                else:
                    if lo[b] <= lvl * 0.99: res = "hold"; break
                    if hi[b] >= lvl * 1.01: res = "fail"; break
            if res == "hold": holds += 1; h2 += 1
            elif res is None: unres += 1; u2 += 1
            per_level[key] = (t2 + 1, h2, u2)
    return tested, holds, unres, per_level

def correction_test(recs, tf):
    """Direction accuracy after completed impulse vs all-bar base rate."""
    fwd = FWD[tf]
    correct = n = 0
    rets = []
    # base rate per coin from its own df (computed once per coin)
    base_num = base_den = 0
    base_rets = []
    seen = {}
    for coin, im, df in recs:
        cl = df["c"].to_numpy()
        nn = len(df)
        if coin not in seen:
            r24 = cl[fwd:] / cl[:-fwd] - 1
            seen[coin] = (np.mean(r24 < 0), np.mean(r24 > 0), float(np.mean(r24)), len(r24))
        comp = im["comp"]
        if comp + fwd >= nn:
            continue
        ret = cl[comp + fwd] / cl[comp] - 1
        rets.append(ret)
        n += 1
        if (im["dir"] == 1 and ret < 0) or (im["dir"] == -1 and ret > 0):
            correct += 1
    # base rate weighted by impulse direction mix per coin
    tot = 0.0; wsum = 0
    for coin, im, df in recs:
        if im["comp"] + fwd >= len(df):
            continue
        dn, up, _, _ = seen[coin]
        tot += (dn if im["dir"] == 1 else up); wsum += 1
    base = tot / max(wsum, 1)
    bm = float(np.mean([seen[c][2] for c, _, _ in recs])) if recs else float("nan")
    return (correct / max(n, 1), base, n,
            float(np.mean(rets)) if rets else float("nan"), bm)

if __name__ == "__main__":
    main()
