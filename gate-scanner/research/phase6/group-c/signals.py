#!/usr/bin/env python3
"""Phase 6 group C — signals + simulation for N1, N2, N3, N5, N6.
(N4 is separate: n4.py — it needs scan_contract full_out per S1 signal.)

Paper trade only. Requires: precompute cache + models.py OOS files.
Run: ~/workspace/gate-scanner/venv/bin/python signals.py [--only n1,n2]
"""
import argparse, json, math, os, sys, time
from datetime import datetime, timedelta, timezone

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import groupc_common as C

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
UTC = timezone.utc


def log(*a):
    print(*a, flush=True)


# ------------------------------------------------------------------ lookups
class ProbLookup:
    def __init__(self, path):
        d = json.load(open(path))
        self.d = {}
        for coin, v in d["per_coin"].items():
            self.d[coin] = (np.array(v["times_ms"], dtype=np.int64),
                            np.array(v["p"], dtype=float))

    def at(self, coin, ts_ms):
        times, p = self.d[coin]
        j = int(np.searchsorted(times, ts_ms))
        if j < len(times) and int(times[j]) == int(ts_ms):
            return float(p[j])
        return None


def har_for_timestamp(har_by_coin, coin, ts_ms):
    """(sigma_t, trailing90 array, median30) for the UTC day of ts_ms.
    Returns (None, None, None) if <30 trailing forecasts exist."""
    dates_s, sigma = har_by_coin[coin]
    day = datetime.fromtimestamp(ts_ms / 1000, UTC).replace(
        hour=0, minute=0, second=0, microsecond=0)
    day_s = int(day.timestamp())
    sig = C.har_sigma_for_day(dates_s, sigma, day_s)
    if sig is None:
        return None, None, None
    trail, med30 = C.har_trailing_stats(dates_s, sigma, day_s)
    if trail is None:
        return None, None, None
    return sig, trail, med30


def load_all():
    H1 = {c: C.load_h1(c) for c in C.COINS}
    FEAT = {c: C.load_feat10(c) for c in C.COINS}
    VOL = {c: C.vol_ratio_series(H1[c]) for c in C.COINS}
    slots = C.load_slots()
    har = {c: C.load_har(c) for c in C.COINS}
    return H1, FEAT, VOL, slots, har


def base_sig(coin, i, side, kind, strength, entry_ts, exit_ts, entry_px,
             gross, reason, ei, **extra):
    s = {"coin": coin, "entry_ts": int(entry_ts), "exit_ts": int(exit_ts),
         "entry_px": float(entry_px), "side": side, "kind": kind,
         "reason": reason, "pnl_gross": float(gross),
         "strength": float(strength), "entry_idx": int(i), "exit_idx": int(ei)}
    s.update(extra)
    return s


def ladder_sig(H1, FEAT, VOL, slots, coin, i, side, slot_ms, strength, **extra):
    """S1-ladder signal at 1h bar i (slot entry). Returns signal dict."""
    d = H1[coin]
    mkt = C.market_ratio_at(slot_ms, VOL, H1)
    sl_dist, exp_move, tp1, tp2, tp3, ob_used, sl = C.sl_tp_slot(
        coin, i, side, d, FEAT[coin]["atr_pct"][i], VOL[coin][i], mkt)
    gross, reason, ei = C.exit_ladder(d, i, side, sl, tp1, tp2, tp3)
    return base_sig(coin, i, side, "ladder", strength,
                    int(d["t"][i]), int(d["t"][ei]), float(d["c"][i]),
                    gross, reason, ei, sl_dist=sl_dist, exp_move=exp_move,
                    ob_used=bool(ob_used), **extra)


def run_and_save(sid, signals, counts, H1):
    with open(os.path.join(OUT, f"signals_{sid}.json"), "w") as fh:
        json.dump({"counts": counts, "signals": signals}, fh)
    summ = C.run_strategy(sid, signals, H1)
    sub = [s for s in signals if s["coin"] in C.SIX]
    summ6 = C.run_strategy(sid + "_6coin", sub, H1)
    summ["counts"] = counts
    summ["subset6"] = summ6
    return summ


# ------------------------------------------------------------------ N1
def run_n1(H1, FEAT, VOL, slots, har, mtf_path=None, sid="n1_mtf_hgb_har"):
    mtf = ProbLookup(mtf_path or os.path.join(OUT, "oos_mtf.json"))
    sigs = []
    cnt = {"model_long": 0, "model_short": 0, "har_skip_bottom_q": 0,
           "no_har_hist": 0, "missing_prob": 0, "size_factor_mean": 0.0,
           "size_factor_min": 0.0, "size_factor_max": 0.0}
    sfs = []
    for slot in slots:
        slot_ms = slot["slot_ms"]
        for coin in C.COINS:
            i = slot["entry"][coin]
            d = H1[coin]
            if i + 24 >= len(d["c"]):
                continue
            bar_close_ms = int(d["t"][i]) + 3600000
            p = mtf.at(coin, bar_close_ms)
            if p is None:
                cnt["missing_prob"] += 1
                continue
            if p >= 0.60:
                side = "LONG"; cnt["model_long"] += 1
            elif p <= 0.40:
                side = "SHORT"; cnt["model_short"] += 1
            else:
                continue
            sig_t, trail, med30 = har_for_timestamp(har, coin, slot_ms)
            if sig_t is None:
                cnt["no_har_hist"] += 1
                continue
            q1 = float(np.percentile(trail, 25))
            if sig_t <= q1:
                cnt["har_skip_bottom_q"] += 1
                continue
            sf = float(np.clip(med30 / sig_t, 0.5, 2.0))
            sfs.append(sf)
            s = ladder_sig(H1, FEAT, VOL, slots, coin, i, side, slot_ms,
                           abs(p - 0.5), p_mtf=p, sigma=sig_t, size_factor=sf)
            s["size_frac"] = 0.10 * sf
            sigs.append(s)
    if sfs:
        cnt["size_factor_mean"] = float(np.mean(sfs))
        cnt["size_factor_min"] = float(np.min(sfs))
        cnt["size_factor_max"] = float(np.max(sfs))
    log(f"[n1] model signals={cnt['model_long']+cnt['model_short']} "
        f"(L{cnt['model_long']}/S{cnt['model_short']}) har_skip={cnt['har_skip_bottom_q']} "
        f"no_hist={cnt['no_har_hist']} missing_prob={cnt['missing_prob']} "
        f"traded_signals={len(sigs)}")
    return run_and_save(sid, sigs, cnt, H1)


# ------------------------------------------------------------------ N2
def run_n2(H1, FEAT, VOL, slots, har):
    mdpi = ProbLookup(os.path.join(OUT, "oos_mdpi.json"))
    sigs = []
    cnt = {"breakouts_in_window": 0, "mdpi_pass": 0, "mdpi_skip": 0,
           "missing_prob": 0, "zero_R": 0}
    last_ms = C.ms(C.LAST_ENTRY_UTC)
    for coin in C.COINS:
        d = H1[coin]
        bos, atr14 = C.load_s4(coin)
        for bo in bos:
            b = int(bo["bar"])
            bar_close_ms = int(d["t"][b]) + 3600000
            if not (C.ms(C.START) <= bar_close_ms <= last_ms):
                continue
            if b + 24 >= len(d["c"]):
                continue
            cnt["breakouts_in_window"] += 1
            fade = "SHORT" if int(bo["dir"]) == 1 else "LONG"
            p = mdpi.at(coin, bar_close_ms)
            if p is None:
                cnt["missing_prob"] += 1
                continue
            agree = (fade == "LONG" and p >= 0.55) or (fade == "SHORT" and p <= 0.45)
            if not agree:
                cnt["mdpi_skip"] += 1
                continue
            cnt["mdpi_pass"] += 1
            entry = float(d["c"][b])
            a = float(atr14[b])
            if fade == "SHORT":
                stop = float(d["h"][b]) + 0.5 * a
                R = (stop - entry) / entry
                tp = entry * (1 - 1.0 * R)
            else:
                stop = float(d["l"][b]) - 0.5 * a
                R = (entry - stop) / entry
                tp = entry * (1 + 1.0 * R)
            if R <= 0:
                cnt["zero_R"] += 1
                continue
            gross, reason, ei = C.exit_s4_race(d, b, fade, stop, tp)
            sigs.append(base_sig(coin, b, fade, "fade_tp1", abs(p - 0.5),
                                 int(d["t"][b]), int(d["t"][ei]), entry,
                                 gross, reason, ei, p_mdpi=p, R_pct=R * 100))
    log(f"[n2] breakouts={cnt['breakouts_in_window']} mdpi_pass={cnt['mdpi_pass']} "
        f"({cnt['mdpi_pass']/max(1, cnt['breakouts_in_window']):.1%}) "
        f"skip={cnt['mdpi_skip']} missing={cnt['missing_prob']} "
        f"traded={len(sigs)}")
    return run_and_save("n2_mdpi_s4fade", sigs, cnt, H1)


# ------------------------------------------------------------------ N3
def run_n3(H1, FEAT, VOL, slots, har):
    down = ProbLookup(os.path.join(OUT, "oos_down.json"))
    cutoffs = json.load(open(os.path.join(OUT, "down_cutoffs.json")))
    sigs = []
    cnt = {"top_decile": 0, "har_skip_bottom_half": 0, "no_har_hist": 0,
           "missing_prob": 0, "below_cutoff": 0}
    for slot in slots:
        slot_ms = slot["slot_ms"]
        for coin in ("BTC", "BNB"):
            i = slot["entry"][coin]
            d = H1[coin]
            if i + 24 >= len(d["c"]):
                continue
            bar_close_ms = int(d["t"][i]) + 3600000
            month = datetime.fromtimestamp(bar_close_ms / 1000, UTC).strftime("%Y-%m")
            p = down.at(coin, bar_close_ms)
            if p is None:
                cnt["missing_prob"] += 1
                continue
            cut = cutoffs[coin][month]
            if p < cut:
                cnt["below_cutoff"] += 1
                continue
            cnt["top_decile"] += 1
            sig_t, trail, _med = har_for_timestamp(har, coin, slot_ms)
            if sig_t is None:
                cnt["no_har_hist"] += 1
                continue
            if sig_t < float(np.median(trail)):
                cnt["har_skip_bottom_half"] += 1
                continue
            mkt = C.market_ratio_at(slot_ms, VOL, H1)
            sl_dist, _e, _t1, _t2, _t3, _ob, _sl = C.sl_tp_slot(
                coin, i, "SHORT", d, FEAT[coin]["atr_pct"][i], VOL[coin][i], mkt,
                apply_ob=False)
            gross, reason, ei = C.exit_close_with_stop(d, i, "SHORT", sl_dist)
            sigs.append(base_sig(coin, i, "SHORT", "close24_stop", p,
                                 int(d["t"][i]), int(d["t"][ei]), float(d["c"][i]),
                                 gross, reason, ei, p_down=p, cutoff=cut,
                                 sl_dist=sl_dist, sigma=sig_t))
    log(f"[n3] top_decile={cnt['top_decile']} har_skip={cnt['har_skip_bottom_half']} "
        f"no_hist={cnt['no_har_hist']} traded={len(sigs)}")
    summ = run_and_save("n3_downside_har", sigs, cnt, H1)
    return summ


# ------------------------------------------------------------------ N5
def run_n5(H1, FEAT, VOL, slots, har):
    ens = ProbLookup(os.path.join(OUT, "oos_ens.json"))
    mdpi = ProbLookup(os.path.join(OUT, "oos_mdpi.json"))
    sigs = []
    cnt = {"ens_only": 0, "mdpi_only": 0, "both": 0, "neither": 0,
           "agree_long": 0, "agree_short": 0, "missing_prob": 0}
    for slot in slots:
        slot_ms = slot["slot_ms"]
        for coin in C.COINS:
            i = slot["entry"][coin]
            d = H1[coin]
            if i + 24 >= len(d["c"]):
                continue
            bar_close_ms = int(d["t"][i]) + 3600000
            pe = ens.at(coin, bar_close_ms)
            pm = mdpi.at(coin, bar_close_ms)
            if pe is None or pm is None:
                cnt["missing_prob"] += 1
                continue
            e_sig = pe >= 0.60 or pe <= 0.40
            m_sig = pm >= 0.60 or pm <= 0.40
            if e_sig and m_sig:
                cnt["both"] += 1
            elif e_sig:
                cnt["ens_only"] += 1
            elif m_sig:
                cnt["mdpi_only"] += 1
            else:
                cnt["neither"] += 1
            if pe >= 0.60 and pm >= 0.60:
                side = "LONG"; cnt["agree_long"] += 1
            elif pe <= 0.40 and pm <= 0.40:
                side = "SHORT"; cnt["agree_short"] += 1
            else:
                continue
            s = ladder_sig(H1, FEAT, VOL, slots, coin, i, side, slot_ms,
                           min(abs(pe - 0.5), abs(pm - 0.5)), p_ens=pe, p_mdpi=pm)
            sigs.append(s)
    n_either = cnt["both"] + cnt["ens_only"] + cnt["mdpi_only"]
    cnt["agreement_rate"] = cnt["both"] / max(1, n_either)
    log(f"[n5] ens_only={cnt['ens_only']} mdpi_only={cnt['mdpi_only']} "
        f"both={cnt['both']} agree_rate={cnt['agreement_rate']:.1%} "
        f"traded={len(sigs)} (L{cnt['agree_long']}/S{cnt['agree_short']})")
    return run_and_save("n5_ens_mdpi", sigs, cnt, H1)


# ------------------------------------------------------------------ N6
def run_n6(H1, FEAT, VOL, slots, har):
    sigs = []
    cnt = {"breakouts_in_window": 0, "har_pass_top_q": 0, "har_skip": 0,
           "no_har_hist": 0}
    last_ms = C.ms(C.LAST_ENTRY_UTC)
    for coin in C.COINS:
        d = H1[coin]
        bos, atr14 = C.load_s4(coin)
        w80 = C.W80[coin]
        for bo in bos:
            b = int(bo["bar"])
            bar_close_ms = int(d["t"][b]) + 3600000
            if not (C.ms(C.START) <= bar_close_ms <= last_ms):
                continue
            if b + 24 >= len(d["c"]):
                continue
            cnt["breakouts_in_window"] += 1
            sig_t, trail, _med = har_for_timestamp(har, coin, bar_close_ms)
            if sig_t is None:
                cnt["no_har_hist"] += 1
                continue
            q3 = float(np.percentile(trail, 75))
            if sig_t < q3:
                cnt["har_skip"] += 1
                continue
            cnt["har_pass_top_q"] += 1
            fade = "SHORT" if int(bo["dir"]) == 1 else "LONG"
            entry = float(d["c"][b])
            direction = 1 if fade == "LONG" else -1
            stop_px = entry * (1 - direction * w80 / 100)
            tp_px = entry * (1 + direction * w80 / 100)
            gross, reason, ei = C.exit_s4_race(d, b, fade, stop_px, tp_px)
            sigs.append(base_sig(coin, b, fade, "fade_w80", 1.0,
                                 int(d["t"][b]), int(d["t"][ei]), entry,
                                 gross, reason, ei, sigma=sig_t, w80=w80))
    log(f"[n6] breakouts={cnt['breakouts_in_window']} har_pass={cnt['har_pass_top_q']} "
        f"({cnt['har_pass_top_q']/max(1, cnt['breakouts_in_window']):.1%}) "
        f"skip={cnt['har_skip']} traded={len(sigs)}")
    return run_and_save("n6_mag_fade_w80", sigs, cnt, H1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="n1,n2,n3,n5,n6")
    args = ap.parse_args()
    H1, FEAT, VOL, slots, har = load_all()
    log(f"slots: {len(slots)}; H1 loaded for {len(H1)} coins")
    res = {}
    for name in args.only.split(","):
        t0 = time.time()
        if name == "n1sens":
            res[name] = run_n1(H1, FEAT, VOL, slots, har,
                               mtf_path=os.path.join(OUT, "oos_mtf18.json"),
                               sid="n1_h1h4_sens")
            log(f"[{name}] done in {time.time()-t0:.0f}s")
            continue
        fn = {"n1": run_n1, "n2": run_n2, "n3": run_n3, "n5": run_n5,
              "n6": run_n6}[name]
        res[name] = fn(H1, FEAT, VOL, slots, har)
        log(f"[{name}] done in {time.time()-t0:.0f}s")
    if "n1sens" in res and len(res) == 1:
        with open(os.path.join(OUT, "summary_n1sens.json"), "w") as fh:
            json.dump(res, fh, indent=1, default=str)
        return
    with open(os.path.join(OUT, "summary_n1n2n3n5n6.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=str)


if __name__ == "__main__":
    main()
