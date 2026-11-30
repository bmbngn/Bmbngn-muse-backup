#!/usr/bin/env python3
"""Draw S01-S17 charts: schematics (ideal shape, drawn in code) + real
WITH-FULL winners / WITHOUT losers from candidates-s.json, verify each
real occurrence with v2lib at that index, write manifest-s.json.
"""
import sys, os, json
sys.path.insert(0, "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-results")
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
from datetime import datetime, timezone
import v2lib as V

BASE = "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-charts"
CAND = json.load(open(os.path.join(BASE, "candidates-s.json")))
PIDS = [f"S{i:02d}" for i in range(1, 18)]
TF_ORDER = ["15m", "1h", "4h", "12h", "1d", "3d"]
SPAN = V.SPAN
NAMES = V.PNAME
CLASS = V.PCLASS

UP_C, DN_C = "#0E7A3E", "#C81E1E"

def fmt_price(p):
    if p >= 1000: return f"${p:,.2f}"
    if p >= 10: return f"${p:,.3f}"
    if p >= 0.1: return f"${p:.4f}"
    return f"${p:.6f}"

def draw_candles(ax, xs, O, H, L, C, gold_idx, lw_pat=2.6):
    for k in xs:
        col = UP_C if C[k] >= O[k] else DN_C
        gold = k in gold_idx
        lw = lw_pat if gold else 1.6
        ax.plot([k, k], [L[k], H[k]], color=col, linewidth=lw, solid_capstyle="round")
        blo, bhi = min(O[k], C[k]), max(O[k], C[k])
        bh = max(bhi - blo, (H[k] - L[k]) * 0.02)
        edge = "#B8860B" if gold else col
        ax.add_patch(Rectangle((k - 0.32, blo), 0.64, bh, facecolor=col,
                               edgecolor=edge, linewidth=2.2 if gold else 0.8))

# ---------------------------------------------------------------- schematics
# (o,h,l,c) in arbitrary units; labels under each candle; trend before pattern.
SCHEM = {
 "S01": ("up", [(10,12,9.5,11.8),(12,12.3,9.2,9.5)],
         ["long white","long black\nengulfing"]),
 "S02": ("up", [(12,12,9.2,9.4)], ["long black\nopen = high"]),
 "S03": ("up", [(12,12.2,10.5,10.8),(10.9,11,9.5,9.7),(9.8,9.9,8.4,8.6)],
         ["long black","long black","long black"]),
 "S04": ("down", [(12,12.1,10.6,10.8),(10.8,10.9,9.6,9.8),(9.8,9.9,8.6,8.8),
                  (8.8,11.5,8.7,11.2)],
         ["long black","long black","long black","long white\nstrike"]),
 "S05": ("up", [(11.8,12,9.5,11.6)], ["small body\nlong lower shadow"]),
 "S06": ("up", [(10,12,9.8,11.8),(12.2,12.6,11.6,11.9),(11.9,12.1,10.6,10.9)],
         ["long white","small black","black closes\nlower"]),
 "S07": ("up", [(10,12,9.8,11.8),(12.3,12.7,11.9,12.1),(12.1,12.2,9.6,9.9)],
         ["long white","small star","long black\nbelow midpoint"]),
 "S08": ("up", [(10.2,12.5,10,10.4)], ["small body\nlong upper shadow"]),
 "S09": ("up", [(10,12,9.8,11.8),(11.5,11.7,10.6,10.9)],
         ["long white","small black\ninside"]),
 "S10": ("up", [(10,12,9.8,11.8),(12.3,12.5,12.1,12.3)], ["long white","doji"]),
 "S11": ("up", [(10,12,9.8,11.8),(12.4,12.6,12.2,12.4),(12.2,12.3,9.6,9.9)],
         ["long white","doji","long black"]),
 "S12": ("up", [(10,12,9.8,11.8),(11.8,12,10.2,10.6)],
         ["long white","black —\nsame high"]),
 "S13": ("up", [(10,12,9.8,11.8),(11.8,12,9.6,9.9)], ["long white","long black"]),
 "S14": ("up", [(10,12,9.8,11.8),(11.4,11.6,10.6,10.9),(10.9,11,9.4,9.6)],
         ["long white","small black\ninside","black below\nfirst open"]),
 "S15": ("up", [(10.5,11.5,10,11.2),(11.4,11.6,9.6,9.9),(9.9,10,8.6,8.8)],
         ["white","black\nengulfing","black lower\nclose"]),
 "S16": ("down", [(12,12.1,10.4,10.6),(10.8,11.2,10.6,11.1),(11.1,11.4,10.9,11.3),
                  (11.3,11.5,11.1,11.4),(11.4,11.5,8.8,9.0)],
         ["long black","small white","small white","small white","long black\nbelow first low"]),
 "S17": ("up", [(10,12,9.8,11.8),(12.2,12.3,10.4,10.7)],
         ["long white","black below\nmidpoint"]),
}

def draw_schematic(pid):
    trend, candles, labels = SCHEM[pid]
    n = len(candles)
    O = np.array([c[0] for c in candles], float)
    H = np.array([c[1] for c in candles], float)
    L = np.array([c[2] for c in candles], float)
    C = np.array([c[3] for c in candles], float)
    # pad with 3 lead-in trend candles for the arrow context
    fig, ax = plt.subplots(figsize=(12, 7.5), dpi=150)
    fig.patch.set_facecolor("white"); ax.set_facecolor("white")
    xs = np.arange(n)
    ax.axvspan(-0.5, n - 0.5, color="#FFF3B0", alpha=0.85, zorder=0)
    draw_candles(ax, xs, O, H, L, C, set(xs))
    # trend arrow to the left, above/below
    lo, hi = L.min(), H.max()
    # arrow must slope the trend's way: uptrend rises left->right, downtrend falls
    y0 = hi - (hi - lo) * 0.05 if trend == "up" else hi + (hi - lo) * 0.35
    y1 = hi + (hi - lo) * 0.35 if trend == "up" else hi - (hi - lo) * 0.05
    ax.annotate("", xy=(-0.7, y1), xytext=(-3.2, y0),
                arrowprops=dict(arrowstyle="->", color="#1F4E79", lw=3))
    ax.text(-3.2, y0 + (0.25 if trend == "up" else -0.25), "uptrend" if trend == "up" else "downtrend",
            color="#1F4E79", fontsize=16, fontweight="bold",
            ha="center", va="bottom" if trend == "up" else "top")
    # outcome arrow: price falls after the pattern
    ax.annotate("", xy=(n - 0.2, lo - (hi - lo) * 0.28), xytext=(n - 1.4, lo - (hi - lo) * 0.05),
                arrowprops=dict(arrowstyle="->", color=DN_C, lw=3))
    ax.text(n - 0.8, lo - (hi - lo) * 0.38, "pattern says:\nprice falls",
            color=DN_C, fontsize=15, fontweight="bold", ha="center", va="top")
    for k, lab in enumerate(labels):
        ax.text(k, lo - (hi - lo) * 0.10, lab, ha="center", va="top",
                fontsize=14, color="#333333")
    ax.set_xlim(-3.8, n - 0.2)
    ax.set_ylim(lo - (hi - lo) * 0.55, hi + (hi - lo) * 0.55)
    ax.set_xticks([])
    ax.tick_params(axis="y", labelsize=13)
    ax.set_ylabel("Price (idealised)", fontsize=14)
    ax.set_title(f"{pid} — {NAMES[pid]}  (ideal shape)\nBearish pattern: it says price falls",
                 fontsize=20, fontweight="bold", pad=12, loc="left")
    ax.grid(True, axis="y", color="#DDDDDD", linewidth=0.8)
    fig.tight_layout()
    out = os.path.join(BASE, pid, "schematic.png")
    fig.savefig(out); plt.close(fig)
    return out

# ---------------------------------------------------------------- real charts
def verify(pid, tf, coin, idx):
    """Reload + re-run detector and with_mask at idx. Returns dict."""
    step = V.TF_STEPS[tf]
    t, O, H, L, C, Vv = V.load_coin(coin, tf)
    shapes = V.detect_all(O, H, L, C, Vv, t=t, step_ms=step)
    ctx = V.prep(t, O, H, L, C, Vv, step)
    full, _ = V.with_mask(pid, O, H, L, C, Vv, t=t, step_ms=step,
                          shape=shapes[pid], ctx=ctx)
    ret4 = (C[idx + 4] - C[idx]) / C[idx]
    # per-condition values at idx
    conds = {}
    for layer in V.LAYERS[pid]:
        conds[layer] = bool(V._LAYER_FN[layer](ctx, pid)[idx])
    for spec in V._CHECKLIST[pid]["with_specific"]:
        if not spec["implementable"]:
            continue
        fn = V.SPECIFIC_FN.get(spec["code"])
        if fn is not None:
            conds[spec["code"]] = bool(fn(ctx)[idx])
    return {"shape": bool(shapes[pid][idx]), "with_full": bool(full[idx]),
            "ret4": float(ret4), "conds": conds,
            "t": t, "O": O, "H": H, "L": L, "C": C,
            "ts_ms": int(t[idx])}

def draw_real(pid, tf, coin, idx, kind, fname, conds_note):
    """kind: 'winner' (WITH-FULL, ret4<0) or 'loser' (shape, not WITH, ret4>0)."""
    ver = verify(pid, tf, coin, idx)
    assert ver["shape"], f"{pid} {coin} {tf} idx {idx}: shape did not fire on re-check"
    if kind == "winner":
        assert ver["with_full"], f"{pid} {coin} {tf} idx {idx}: not WITH-FULL on re-check"
        assert ver["ret4"] < 0, f"{pid} winner ret4 {ver['ret4']} not negative"
    else:
        assert not ver["with_full"], f"{pid} {coin} {tf} idx {idx}: loser is WITH-FULL on re-check"
        assert ver["ret4"] > 0, f"{pid} loser ret4 {ver['ret4']} not positive"
    t, O, H, L, C = ver["t"], ver["O"], ver["H"], ver["L"], ver["C"]
    span = SPAN[pid]
    lo, hi = idx - 25, idx + 4
    xs = np.arange(lo, hi + 1)
    fig, ax = plt.subplots(figsize=(12, 7.5), dpi=150)
    fig.patch.set_facecolor("white"); ax.set_facecolor("white")
    ax.axvspan(idx - span + 1 - 0.5, idx + 0.5, color="#FFF3B0", alpha=0.85, zorder=0)
    ax.axvspan(idx + 0.5, idx + 4.5, color="#DCEEFF", alpha=0.55, zorder=0)
    draw_candles(ax, xs, O, H, L, C, set(range(idx - span + 1, idx + 1)))
    entry = C[idx]
    ax.axhline(entry, color="#1F4E79", linestyle="--", linewidth=2)
    ax.text(lo + 0.3, entry, f"  ENTRY (close) {fmt_price(entry)}",
            color="#1F4E79", fontsize=15, fontweight="bold",
            va="bottom" if entry < np.median(C[lo:hi + 1]) else "top")
    ax.annotate("PATTERN", xy=(idx - span + 1, H[idx - span + 1:idx + 1].max()),
                fontsize=15, fontweight="bold", color="#7A5A00", ha="center")
    win = ver["ret4"] < 0
    outcome = "WIN  ▼ down" if win else "LOSS ▲ up"
    ret1 = (C[idx + 1] - C[idx]) / C[idx]
    ax.text(0.98, 0.02,
            f"Next 4 bars: {ver['ret4']*100:+.2f}%  ({outcome})   |   Next 1 bar: {ret1*100:+.2f}%",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=16,
            fontweight="bold", color="#0E7A3E" if win else "#C81E1E",
            bbox=dict(boxstyle="round,pad=0.45", facecolor="white",
                      edgecolor="#0E7A3E" if win else "#C81E1E", linewidth=2))
    ticks = list(range(lo, hi + 1, 5)) + [idx]
    ax.set_xticks(ticks)
    ax.set_xticklabels([datetime.fromtimestamp(t[k] / 1000, timezone.utc).strftime("%d %b %H:%M")
                        for k in ticks], fontsize=13)
    ax.tick_params(axis="y", labelsize=14)
    ax.ticklabel_format(axis="y", useOffset=False, style="plain")
    ax.set_ylabel("Price (USDT)", fontsize=15)
    comp_dt = datetime.fromtimestamp(ver["ts_ms"] / 1000, timezone.utc)
    tag = "WITH-FULL ✓" if kind == "winner" else "WITHOUT ✗"
    ax.set_title(f"{NAMES[pid]} — {coin} ({tf})  [{tag}]\nPattern says price falls. Did it?",
                 fontsize=20, fontweight="bold", pad=12, loc="left")
    ax.grid(True, axis="y", color="#DDDDDD", linewidth=0.8)
    ax.set_xlim(lo - 0.6, hi + 0.6)
    fig.text(0.01, 0.01, conds_note, fontsize=13, color="#333333", ha="left", va="bottom", wrap=True)
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    out = os.path.join(BASE, pid, fname)
    fig.savefig(out); plt.close(fig)
    return out, ver

def choose(pid):
    """Pick winner1, winner2 (different TFs, different coins), loser
    (different TF from winners where possible). Returns dict of candidates."""
    wins, loses = [], []
    for tf in TF_ORDER:
        for d in CAND[pid][tf]["win"]:
            wins.append((tf, d))
        for d in CAND[pid][tf]["lose"]:
            loses.append((tf, d))
    w1 = wins[0] if wins else None
    w2 = None
    if w1:
        for tf, d in wins:
            if tf != w1[0] and d["coin"] != w1[1]["coin"]:
                w2 = (tf, d); break
        if w2 is None:
            for tf, d in wins:
                if tf != w1[0]:
                    w2 = (tf, d); break
    used_tfs = {w1[0]} if w1 else set()
    if w2: used_tfs.add(w2[0])
    loser = None
    for tf, d in loses:
        if tf not in used_tfs:
            loser = (tf, d); break
    if loser is None and loses:
        loser = loses[0]
    return w1, w2, loser

def main():
    manifest = []
    counts = {"schematic": 0, "winner": 0, "loser": 0}
    for pid in PIDS:
        os.makedirs(os.path.join(BASE, pid), exist_ok=True)
        draw_schematic(pid); counts["schematic"] += 1
        w1, w2, loser = choose(pid)
        entry = {"id": pid, "name": NAMES[pid],
                 "schematic": f"v2-charts/{pid}/schematic.png",
                 "winner1": None, "winner2": None, "loser": None, "shortfall": None}
        shortfalls = []
        for slot, pick in (("winner1", w1), ("winner2", w2)):
            if pick is None:
                shortfalls.append(f"no WITH-FULL winner available for {slot}")
                continue
            tf, d = pick
            ver = verify(pid, tf, d["coin"], d["idx"])
            met = [k for k, v in ver["conds"].items() if v]
            conds_note = (f"WITH-FULL: all checklist conditions met — {', '.join(met)}. "
                          f"Completion {datetime.fromtimestamp(ver['ts_ms']/1000, timezone.utc):%Y-%m-%d %H:%M} UTC. "
                          f"Outcome over next 4 bars: {ver['ret4']*100:+.2f}%.")
            fname = f"{slot}.png"
            try:
                draw_real(pid, tf, d["coin"], d["idx"], "winner", fname, conds_note)
            except AssertionError as e:
                print(f"  !! {pid} {slot} verification failed: {e}", flush=True)
                shortfalls.append(f"{slot} candidate failed re-verification ({e})")
                continue
            counts["winner"] += 1
            entry[slot] = {"file": f"v2-charts/{pid}/{fname}", "coin": d["coin"], "tf": tf,
                           "date_utc": datetime.fromtimestamp(ver["ts_ms"]/1000, timezone.utc).strftime("%Y-%m-%d %H:%M"),
                           "outcome_4bar_pct": round(ver["ret4"] * 100, 4),
                           "conditions_met": met}
        if loser is None:
            shortfalls.append("no WITHOUT-condition loser available")
        else:
            tf, d = loser
            ver = verify(pid, tf, d["coin"], d["idx"])
            failed = [k for k, v in ver["conds"].items() if not v]
            if not failed:
                shortfalls.append("loser candidate had no checklist violation on re-check; used as shape-only loser")
                failed = []
            conds_note = (f"WITHOUT: checklist condition(s) failed — {', '.join(failed) if failed else 'none recorded'}. "
                          f"Completion {datetime.fromtimestamp(ver['ts_ms']/1000, timezone.utc):%Y-%m-%d %H:%M} UTC. "
                          f"Outcome over next 4 bars: {ver['ret4']*100:+.2f}% (pattern failed).")
            try:
                draw_real(pid, tf, d["coin"], d["idx"], "loser", "loser.png", conds_note)
            except AssertionError as e:
                print(f"  !! {pid} loser verification failed: {e}", flush=True)
                shortfalls.append(f"loser candidate failed re-verification ({e})")
            else:
                counts["loser"] += 1
                entry["loser"] = {"file": f"v2-charts/{pid}/loser.png", "coin": d["coin"], "tf": tf,
                                  "date_utc": datetime.fromtimestamp(ver["ts_ms"]/1000, timezone.utc).strftime("%Y-%m-%d %H:%M"),
                                  "outcome_4bar_pct": round(ver["ret4"] * 100, 4),
                                  "conditions_failed": failed}
        entry["shortfall"] = "; ".join(shortfalls) if shortfalls else None
        manifest.append(entry)
        print(f"  {pid}: w1={entry['winner1'] is not None} w2={entry['winner2'] is not None} "
              f"loser={entry['loser'] is not None} shortfall={entry['shortfall']}", flush=True)
    with open(os.path.join(BASE, "manifest-s.json"), "w") as f:
        json.dump(manifest, f, indent=1)
    print("COUNTS:", counts)
    print("DONE ->", os.path.join(BASE, "manifest-s.json"))

if __name__ == "__main__":
    main()
