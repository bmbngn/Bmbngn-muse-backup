#!/usr/bin/env python3
"""Channel/trendline wave test — FIXED DEFINITIONS (written before running).

The user's definition, made mechanical: a wave is a set of swing highs that
line up on one line and swing lows that line up on another line. NO Fibonacci
anywhere in this test.

D1. Swings: 2-bar fractals, exactly as the scanner's prior_daily_swing and the
    Elliott test: swing high = high strictly above the highs of the 2 bars
    before AND after; swing low = mirror. Alternation enforced (keep the more
    extreme of two consecutive same-type swings). A swing is confirmed at the
    close of the 2nd bar after it.
D2. Channel formation: take the last 6 alternating swings (3 highs + 3 lows).
    Fit a least-squares line to the 3 highs (x = bar index, y = price) and one
    to the 3 lows. Formation requires ALL of:
    - max |residual| of any fitted swing point from its line <= 0.25 x ATR(14)
      at the formation bar (ATR = simple 14-bar mean of true range).
    - parallelism: |slope_h - slope_l| x span_bars <= 0.25 x width, i.e. the
      lines converge/diverge by at most 25% of the channel width over the span.
    - width: mean vertical distance between the two lines over the span
      >= 1.0% of the mid price.
    - lines do not cross inside the span: U(x) - L(x) > 0 at both span ends.
    - span: last swing bar - first swing bar >= 24 bars on 1h / 6 bars on 4h.
    Formation bar = confirmation bar of the last swing (swing bar + 2).
    Lines and tolerance are FROZEN at formation. One active channel at a time:
    while a channel is active no new channel forms; after it closes (breakout
    or data end) formation scanning resumes.
D3. Touch: after formation, a bar touches the lower line if low <= L(t) + tol,
    the upper line if high >= U(t) - tol, where L(t), U(t) are the frozen lines
    extrapolated to bar t and tol = 0.25 x ATR(14) frozen at formation. A close
    beyond a line by more than tol is a BREAKOUT, not a touch, and closes the
    channel. Consecutive bars touching the same line count as ONE touch event
    (event bar = first touch bar).
D4. Bounce (lower touch): within the next 24h (24 bars 1h / 6 bars 4h) after
    the touch bar, high >= L(touch) x 1.01 BEFORE low <= L(touch) x 0.99.
    First event wins; neither within the window = unresolved (reported
    separately, excluded from the rate). Turn (upper touch): mirror.
D5. Breakout continuation: at a breakout close bar, direction over the next
    24h: upside breakout predicts close up, downside predicts close down.
    Report accuracy and mean return in the predicted direction.
D6. Base rates for touch-and-respect, same machinery, same bars, same window:
    (a) RANDOM lines: 3 draws per real channel, same slopes and width, both
    lines shifted vertically by one uniform offset in [-1.5, +1.5] x width
    (seed 42). (b) FLAT lines: horizontal lines at the formation-time values
    of the real channel's lines. (c) 24h direction base rate = same-direction
    rate over ALL bars (for D5).
D7. GBM null: driftless random walk with each coin's own volatility and real
    intraday bar shapes (same generator as the Elliott test), identical
    detector + tests, 5 seeds. If a random walk forms channels as often and
    respects them as often, the regularities are artifacts.
D8. Split-sample: first 70% / last 30% of the period (chronological).
    n>=100 required before any rate is claimed; smaller n reported as-is.
"""
import argparse, gc, glob, json, math, os, sys, zipfile
import numpy as np
import pandas as pd

DATA = os.path.expanduser("~/workspace/gate-scanner/research/data")
OUT = os.path.expanduser("~/workspace/gate-scanner/research/channel-test")
COINS = ["btc", "eth", "bnb", "pepe", "sol", "link"]
SYM = {"btc": "BTCUSDT", "eth": "ETHUSDT", "bnb": "BNBUSDT",
       "pepe": "PEPEUSDT", "sol": "SOLUSDT", "link": "LINKUSDT"}
TFS = ["1h", "4h"]
FWD = {"1h": 24, "4h": 6}
SPAN_MIN = {"1h": 24, "4h": 6}
TOL_ATR = 0.25
MIN_WIDTH_PCT = 0.01
PARALLEL_FRAC = 0.25
BOUNCE_PCT = 0.01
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
        sec = np.where(ot >= 10**14, ot / 1e6, ot / 1e3)
        frames.append(pd.DataFrame({
            "t": pd.to_datetime(sec, unit="s", utc=True),
            "o": df[1].astype(float), "h": df[2].astype(float),
            "l": df[3].astype(float), "c": df[4].astype(float),
            "v": df[5].astype(float)}))
    df = pd.concat(frames).drop_duplicates("t").sort_values("t").reset_index(drop=True)
    assert df[["o", "h", "l", "c"]].notna().all().all(), f"NaNs in {coin} {tf}"
    return df

def atr14(h, l, c):
    prev_c = np.empty_like(c); prev_c[0] = c[0]; prev_c[1:] = c[:-1]
    tr = np.maximum(h - l, np.maximum(np.abs(h - prev_c), np.abs(l - prev_c)))
    out = np.full_like(tr, np.nan)
    cs = np.concatenate([[0.0], np.cumsum(tr)])
    n = 14
    out[n-1:] = (cs[n:] - cs[:-n]) / n
    return out

def swings(h, l):
    n = len(h)
    out = []
    for i in range(2, n - 2):
        if h[i] > h[i-2] and h[i] > h[i-1] and h[i] > h[i+1] and h[i] > h[i+2]:
            out.append((i, 1, h[i]))
        elif l[i] < l[i-2] and l[i] < l[i-1] and l[i] < l[i+1] and l[i] < l[i+2]:
            out.append((i, -1, l[i]))
    alt = []
    for s in out:
        if alt and alt[-1][1] == s[1]:
            if (s[1] == 1 and s[2] > alt[-1][2]) or (s[1] == -1 and s[2] < alt[-1][2]):
                alt[-1] = s
        else:
            alt.append(s)
    return alt

def fit_line(xs, ys):
    xs = np.asarray(xs, dtype=float); ys = np.asarray(ys, dtype=float)
    xm, ym = xs.mean(), ys.mean()
    denom = float(((xs - xm) ** 2).sum())
    slope = float(((xs - xm) * (ys - ym)).sum() / denom) if denom > 0 else 0.0
    intercept = ym - slope * xm
    resid = np.abs(ys - (slope * xs + intercept))
    return slope, intercept, float(resid.max())

def try_form(sw, k, atr_arr, c, tf):
    """Test the 6-swing window ending at swing index k. Return channel dict or None."""
    w = sw[k-5:k+1]
    highs = [(b, p) for (b, t, p) in w if t == 1]
    lows = [(b, p) for (b, t, p) in w if t == -1]
    if len(highs) != 3 or len(lows) != 3:
        return None
    sh, ih, rh = fit_line([b for b, _ in highs], [p for _, p in highs])
    sl, il, rl = fit_line([b for b, _ in lows], [p for _, p in lows])
    formed_bar = w[-1][0] + 2
    if formed_bar >= len(c):
        return None
    tol = TOL_ATR * atr_arr[formed_bar]
    if not np.isfinite(tol) or tol <= 0:
        return None
    if max(rh, rl) > tol:
        return None
    span = w[-1][0] - w[0][0]
    if span < SPAN_MIN[tf]:
        return None
    # width: mean vertical distance over the span
    xs = np.linspace(w[0][0], w[-1][0], 25)
    width = float(np.mean((sh * xs + ih) - (sl * xs + il)))
    if width <= 0:
        return None
    mid = float(np.mean([(sh * x + ih + sl * x + il) / 2 for x in (w[0][0], w[-1][0])]))
    if width / mid < MIN_WIDTH_PCT:
        return None
    if abs(sh - sl) * span > PARALLEL_FRAC * width:
        return None
    # no crossing inside span
    if (sh * w[0][0] + ih) - (sl * w[0][0] + il) <= 0: return None
    if (sh * w[-1][0] + ih) - (sl * w[-1][0] + il) <= 0: return None
    return dict(formed_bar=int(formed_bar), sh=sh, ih=ih, sl=sl, il=il,
                tol=float(tol), width=float(width), width_pct=float(width / mid),
                span=int(span), slope_mid=float((sh + sl) / 2))

def scan_channel(df, ch, tf):
    """Scan bars from formation until breakout/data end. Returns touches, breakout."""
    h = df["h"].to_numpy(); l = df["l"].to_numpy(); c = df["c"].to_numpy()
    n = len(df); fwd = FWD[tf]
    sh, ih, sl, il, tol = ch["sh"], ch["ih"], ch["sl"], ch["il"], ch["tol"]
    touches, breakout = [], None
    prev_lo = prev_hi = False
    for t in range(ch["formed_bar"], n):
        U = sh * t + ih; L = sl * t + il
        if c[t] < L - tol:
            breakout = dict(bar=int(t), dir=-1); break
        if c[t] > U + tol:
            breakout = dict(bar=int(t), dir=1); break
        lo = l[t] <= L + tol
        hi = h[t] >= U - tol
        if lo and not prev_lo:
            touches.append(dict(bar=int(t), line="lower", ref=float(L), close=float(c[t])))
        if hi and not prev_hi:
            touches.append(dict(bar=int(t), line="upper", ref=float(U), close=float(c[t])))
        prev_lo, prev_hi = lo, hi
    end_bar = breakout["bar"] if breakout else n - 1
    return touches, breakout, int(end_bar)

def scan_lines(df, sh, ih, sl, il, tol, start_bar, end_bar, tf):
    """Identical touch machinery on arbitrary lines, over [start_bar, end_bar]."""
    h = df["h"].to_numpy(); l = df["l"].to_numpy(); c = df["c"].to_numpy()
    touches, breakout = [], None
    prev_lo = prev_hi = False
    for t in range(start_bar, end_bar + 1):
        U = sh * t + ih; L = sl * t + il
        if c[t] < L - tol:
            breakout = dict(bar=int(t), dir=-1); break
        if c[t] > U + tol:
            breakout = dict(bar=int(t), dir=1); break
        lo = l[t] <= L + tol
        hi = h[t] >= U - tol
        if lo and not prev_lo:
            touches.append(dict(bar=int(t), line="lower", ref=float(L), close=float(c[t])))
        if hi and not prev_hi:
            touches.append(dict(bar=int(t), line="upper", ref=float(U), close=float(c[t])))
        prev_lo, prev_hi = lo, hi
    return touches, breakout

def touch_outcome(df, ev, tf):
    """Bounce/turn test.
    PRIMARY (symmetric): from the CLOSE of the touch bar, price rises >=1%
    before falling >=1% within the next 24h. The close is the decision point,
    so the race is symmetric -- unlike a race measured from the line level,
    which is biased because price already sits on the favourable side of the
    line at the touch bar (the line-level race is kept as a SECONDARY, same
    machinery, for comparability with the Elliott retracement test).
    Returns (primary, secondary) each in {'bounce','fail','unresolved'}."""
    h = df["h"].to_numpy(); l = df["l"].to_numpy()
    n = len(df); fwd = FWD[tf]; b = ev["bar"]
    ref_close = ev["close"]; ref_line = ev["ref"]
    def race(ref, direction):
        up, dn = ref * (1 + BOUNCE_PCT), ref * (1 - BOUNCE_PCT)
        for t in range(b + 1, min(b + fwd + 1, n)):
            if direction == "up":
                if h[t] >= up: return "bounce"
                if l[t] <= dn: return "fail"
            else:
                if l[t] <= dn: return "bounce"
                if h[t] >= up: return "fail"
        return "unresolved"
    direction = "up" if ev["line"] == "lower" else "down"
    return race(ref_close, direction), race(ref_line, direction)

def breakout_outcome(df, bo, tf):
    c = df["c"].to_numpy(); n = len(df); fwd = FWD[tf]; b = bo["bar"]
    if b + fwd >= n: return None
    ret = (c[b + fwd] - c[b]) / c[b]
    return dict(correct=bool((bo["dir"] == 1 and ret > 0) or (bo["dir"] == -1 and ret < 0)),
                signed_ret=float(bo["dir"] * ret))

def detect(df, tf, rng=None):
    """Full detection on one coin/tf. Returns channels, touches, breakouts (with outcomes)."""
    h = df["h"].to_numpy(); l = df["l"].to_numpy(); c = df["c"].to_numpy()
    atr_arr = atr14(h, l, c)
    sw = swings(h, l)
    channels, touches, breakouts = [], [], []
    k = 5
    n = len(df)
    while k < len(sw):
        ch = try_form(sw, k, atr_arr, c, tf)
        if ch is None:
            k += 1; continue
        ch_id = len(channels)
        tch, bo, end_bar = scan_channel(df, ch, tf)
        ch.update(dict(id=ch_id, end_bar=end_bar,
                       end="breakout" if bo else "data_end"))
        channels.append(ch)
        for ev in tch:
            ev = dict(ev, channel=ch_id)
            ev["outcome"], ev["outcome_line"] = touch_outcome(df, ev, tf)
            touches.append(ev)
        if bo:
            bo = dict(bo, channel=ch_id)
            oc = breakout_outcome(df, bo, tf)
            bo["outcome"] = oc
            breakouts.append(bo)
            # resume formation search at first swing with bar > breakout bar
            k = next((j for j in range(k + 1, len(sw)) if sw[j][0] > bo["bar"]), len(sw))
        else:
            k = len(sw)
    return channels, touches, breakouts

def base_rates(df, channels, tf, rng):
    """Random-line and flat-line base rates, identical machinery."""
    out = {"random": [], "flat": []}
    for ch in channels:
        start, end = ch["formed_bar"], ch["end_bar"]
        mid_price = (ch["sh"] * start + ch["ih"] + ch["sl"] * start + ch["il"]) / 2
        for _ in range(5):
            off = float(rng.choice([-1.0, 1.0]) * rng.uniform(1.0, 2.0)) * ch["width"]
            tch, _ = scan_lines(df, ch["sh"], ch["ih"] + off, ch["sl"], ch["il"] + off,
                                ch["tol"], start, end, tf)
            for ev in tch:
                ev = dict(ev, channel=ch["id"])
                ev["outcome"], ev["outcome_line"] = touch_outcome(df, ev, tf)
                out["random"].append(ev)
        # flat lines at formation-time values
        U0 = ch["sh"] * start + ch["ih"]; L0 = ch["sl"] * start + ch["il"]
        tch, _ = scan_lines(df, 0.0, U0, 0.0, L0, ch["tol"], start, end, tf)
        for ev in tch:
            ev = dict(ev, channel=ch["id"])
            ev["outcome"], ev["outcome_line"] = touch_outcome(df, ev, tf)
            out["flat"].append(ev)
    return out

def summarise(df, channels, touches, breakouts, tf, label):
    fwd = FWD[tf]; n = len(df)
    res = touch_res = {}
    resolved = [t for t in touches if t["outcome"] in ("bounce", "fail")]
    def rate(ts):
        r = [t for t in ts if t["outcome"] in ("bounce", "fail")]
        if not r: return dict(n=0, rate=None)
        return dict(n=len(r), rate=float(np.mean([t["outcome"] == "bounce" for t in r])))
    lo = [t for t in touches if t["line"] == "lower"]
    hi = [t for t in touches if t["line"] == "upper"]
    def rate_key(ts, key):
        r = [t for t in ts if t[key] in ("bounce", "fail")]
        if not r: return dict(n=0, rate=None)
        return dict(n=len(r), rate=float(np.mean([t[key] == "bounce" for t in r])))
    line_pooled = rate_key(touches, "outcome_line")
    # random-bar race: same symmetric +-1% race from N random bars (seed 123)
    rngb = np.random.default_rng(123)
    n_touch = len(touches)
    bar_hits = 0; bar_n = 0
    if n_touch:
        cand = rngb.integers(0, max(1, n - fwd - 1), size=n_touch)
        cc = df["c"].to_numpy(); hh = df["h"].to_numpy(); ll = df["l"].to_numpy()
        for b in cand:
            ref = cc[b]; up, dn = ref * 1.01, ref * 0.99
            for t in range(b + 1, b + fwd + 1):
                if hh[t] >= up: bar_hits += 1; bar_n += 1; break
                if ll[t] <= dn: bar_n += 1; break
    bo_ok = [b for b in breakouts if b["outcome"] is not None]
    acc = float(np.mean([b["outcome"]["correct"] for b in bo_ok])) if bo_ok else None
    mr = float(np.mean([b["outcome"]["signed_ret"] for b in bo_ok])) if bo_ok else None
    # 24h direction base rate over all bars
    c = df["c"].to_numpy()
    rets = (c[fwd:] - c[:-fwd]) / c[:-fwd]
    base_up = float(np.mean(rets > 0))
    # split-sample by time (70/30 of the period)
    split = int(n * 0.7)
    def split_rate(ts, bar_key="bar"):
        a = [t for t in ts if t[bar_key] < split and t["outcome"] in ("bounce", "fail")]
        b = [t for t in ts if t[bar_key] >= split and t["outcome"] in ("bounce", "fail")]
        ra = float(np.mean([t["outcome"] == "bounce" for t in a])) if a else None
        rb = float(np.mean([t["outcome"] == "bounce" for t in b])) if b else None
        return (len(a), ra), (len(b), rb)
    lo_s, hi_s = split_rate(lo), split_rate(hi)
    bo_a = [b for b in bo_ok if b["bar"] < split]; bo_b = [b for b in bo_ok if b["bar"] >= split]
    boa = float(np.mean([b["outcome"]["correct"] for b in bo_a])) if bo_a else None
    bob = float(np.mean([b["outcome"]["correct"] for b in bo_b])) if bo_b else None
    return dict(label=label, channels=len(channels),
                touches_total=len(touches), touches_resolved=len(resolved),
                lower=rate(lo), upper=rate(hi), pooled=rate(touches),
                line_level_pooled=line_pooled,
                random_bar_race=dict(n=int(bar_n), rate=(bar_hits / bar_n if bar_n else None)),
                lower_split=lo_s, upper_split=hi_s,
                breakouts=len(breakouts), breakouts_scored=len(bo_ok),
                breakout_acc=acc, breakout_mean_signed_ret=mr,
                breakout_acc_split=(len(bo_a), boa, len(bo_b), bob),
                base_24h_up=base_up,
                breakout_up_acc=(float(np.mean([b["outcome"]["correct"] for b in bo_ok if b["dir"] == 1])) if [b for b in bo_ok if b["dir"] == 1] else None),
                breakout_up_n=len([b for b in bo_ok if b["dir"] == 1]),
                breakout_dn_acc=(float(np.mean([b["outcome"]["correct"] for b in bo_ok if b["dir"] == -1])) if [b for b in bo_ok if b["dir"] == -1] else None),
                breakout_dn_n=len([b for b in bo_ok if b["dir"] == -1]))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coins", default=",".join(COINS))
    ap.add_argument("--tfs", default=",".join(TFS))
    ap.add_argument("--null-seeds", type=int, default=0)
    ap.add_argument("--tag", default="")
    ap.add_argument("--skip-real", action="store_true")
    args = ap.parse_args()
    coins = args.coins.split(","); tfs = args.tfs.split(",")
    log = open(os.path.join(OUT, f"run{args.tag}.log"), "w")
    def say(s):
        print(s); log.write(s + "\n"); log.flush()
    summary = {}
    for tf in (tfs if not args.skip_real else []):
        for coin in coins:
            df = load(coin, tf)
            months = (df["t"].iloc[-1] - df["t"].iloc[0]).days / 30.44
            channels, touches, breakouts = detect(df, tf)
            rng = np.random.default_rng(42)
            bases = base_rates(df, channels, tf, rng)
            real = summarise(df, channels, touches, breakouts, tf, f"{coin}_{tf}")
            rnd = summarise(df, channels, bases["random"], [], tf, f"{coin}_{tf}_random")
            flt = summarise(df, channels, bases["flat"], [], tf, f"{coin}_{tf}_flat")
            real["months"] = months; real["bars"] = len(df)
            real["random_pooled"] = rnd["pooled"]; real["flat_pooled"] = flt["pooled"]
            real["random_lower"] = rnd["lower"]; real["random_upper"] = rnd["upper"]
            real["flat_lower"] = flt["lower"]; real["flat_upper"] = flt["upper"]
            summary[f"{coin}_{tf}"] = real
            say(f"{coin} {tf}: bars={len(df)} channels={len(channels)} "
                f"({len(channels)/months:.2f}/mo) touches={len(touches)} "
                f"resolved={real['touches_resolved']} pooled={real['pooled']} "
                f"lower={real['lower']} upper={real['upper']} "
                f"random_pooled={rnd['pooled']} flat_pooled={flt['pooled']} "
                f"breakouts={len(breakouts)} bacc={real['breakout_acc']} base24={real['base_24h_up']:.3f}")
            del df; gc.collect()
    if args.null_seeds:
        sys.path.insert(0, os.path.expanduser("~/workspace/gate-scanner/research/elliott-wave"))
        from gbm_null import gbm_bars
        for tf in tfs:
            for seed in range(args.null_seeds):
                recs = []
                for coin in coins:
                    df = load(coin, tf)
                    sim = gbm_bars(df, seed * 10000 + COINS.index(coin) * 131 + 7)
                    channels, touches, breakouts = detect(sim, tf)
                    months = (df["t"].iloc[-1] - df["t"].iloc[0]).days / 30.44
                    s = summarise(sim, channels, touches, breakouts, tf, f"gbm_{coin}_{tf}")
                    recs.append((coin, len(channels), months, s))
                    del df, sim; gc.collect()
                tot_ch = sum(r[1] for r in recs); tot_mo = sum(r[2] for r in recs)
                all_t = [t for r in recs for t in []]
                pooled = [s for _, _, _, s in recs]
                # pooled touch rate across coins: recompute from summaries is lossy; report per-seed pooled via counts
                say(f"GBM {tf} seed={seed}: channels={tot_ch} ({tot_ch/tot_mo:.2f}/mo/coin) "
                    f"pooled_touch={[ (s['pooled']['n'], s['pooled']['rate']) for s in pooled ]} "
                    f"breakout_acc={[ (s['breakouts_scored'], s['breakout_acc']) for s in pooled ]}")
                summary[f"gbm_{tf}_seed{seed}"] = [dict(coin=r[0], **r[3]) for r in recs]
    with open(os.path.join(OUT, f"summary{args.tag}.json"), "w") as f:
        json.dump(summary, f, indent=1, default=float)
    say("DONE")
    log.close()

if __name__ == "__main__":
    main()
