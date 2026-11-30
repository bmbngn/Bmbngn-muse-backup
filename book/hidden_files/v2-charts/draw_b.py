#!/usr/bin/env python3
"""Draw B01-B21 charts from scan_b.json: schematics + real winner/loser charts.
Verifies every real occurrence with v2lib before drawing and before manifest."""
import sys, os, json
sys.path.insert(0, "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-results")
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
from datetime import datetime, timezone
import v2lib

BASE = "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-charts"
SCAN = json.load(open(os.path.join(BASE, "scan_b.json")))
CHECK = {e["id"]: e for e in json.load(open(
    "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-conditions-checklist.json"))}
PIDS = [f"B{i:02d}" for i in range(1, 22)]
STEP = v2lib.TF_STEPS

def fmt_price(p):
    if p >= 1000: return f"${p:,.2f}"
    if p >= 10: return f"${p:,.3f}"
    if p >= 0.1: return f"${p:.4f}"
    return f"${p:.6f}"

def dt_str(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M")

# ---------------------------------------------------------------- schematics
# Each entry: (trend, [ (O,C,L,H,label), ... pattern candles ])
# Lead-in candles are added automatically (3 declining for reversal, 3 rising for continuation).
SCHEM = {
 "B01": ("down", [(100, 94, 93, 101, "long black"), (93, 103, 92, 104, "long white\n(engulfs)")]),
 "B02": ("down", [(96, 97, 88, 97.5, "hammer\nsmall body,\nlong lower shadow")]),
 "B03": ("down", [(100, 92, 91, 101, "long black"), (92, 93, 91, 94, "small star"), (93, 101, 92, 102, "long white\n(above midpoint\nof 1st body)")]),
 "B04": ("down", [(100, 90, 89, 101, "long black"), (90, 97, 89, 98, "white\n(pierces above\nmidpoint)")]),
 "B05": ("down", [(100, 90, 89, 101, "long black"), (92, 95, 91, 96, "small white\n(inside 1st body)")]),
 "B06": ("down", [(90, 96, 89, 97, "long white 1"), (96, 102, 95, 103, "long white 2"), (102, 108, 101, 109, "long white 3")]),
 "B07": ("down", [(96, 97, 95.5, 106, "inverted hammer\nsmall body,\nlong upper shadow")]),
 "B08": ("down", [(95, 95.2, 86, 95.5, "dragonfly doji\nlong lower shadow,\nno upper shadow")]),
 "B09": ("down", [(100, 90, 89, 101, "long black"), (88, 88.2, 87, 89, "doji\n(below 1st)"), (89, 99, 88, 100, "long white")]),
 "B10": ("down", [(100, 90, 89, 101, "long black"), (91, 96, 90, 97, "white\n(inside 1st body)"), (96, 102, 95, 103, "long white\n(above 1st open)")]),
 "B11": ("down", [(100, 94, 93, 101, "black"), (93, 103, 92, 104, "long white\n(engulfs 1st)"), (103, 107, 102, 108, "long white\n(higher close)")]),
 "B12": ("down", [(100, 90, 90, 100, "long black\nmarubozu"), (90, 102, 90, 102, "long white\nmarubozu")]),
 "B13": ("down", [(100, 94, 90, 101, "black"), (91, 97, 90, 98, "white\n(same low)")]),
 "B14": ("up",   [(90, 100, 89, 101, "long white"), (99, 97, 96, 99.5, "black 1"), (97, 96, 95, 97.5, "black 2"), (96, 95, 94, 96.5, "black 3"), (95, 103, 94, 104, "long white\n(> 1st high)")]),
 "B15": ("down", [(110, 100, 99, 111, "long black 1"), (100, 92, 91, 101, "long black 2"), (92, 90, 88, 93, "small black\n(new low)"), (93, 86, 85, 94, "long black\n(engulfs 3rd)")]),
 "B16": ("up",   [(90, 100, 89, 101, "long white"), (99, 98, 97, 99.5, "black 1"), (98, 96, 95, 98.5, "black 2"), (96, 94, 93, 96.5, "black 3"), (94, 103, 93, 104, "long white\n(> 1st high)")]),
 "B17": ("up",   [(100, 94, 93, 101, "black"), (94, 104, 93, 105, "long white\n(same open)")]),
 "B18": ("down", [(90, 100, 90, 101, "long white\nbelt hold\n(open = low)")]),
 "B19": ("up",   [(90, 96, 89, 97, "white 1"), (96, 102, 95, 103, "white 2"), (102, 108, 101, 109, "white 3"), (108, 88, 87, 109, "black strike\n(< 1st open)")]),
 "B20": ("down", [(110, 102, 101, 111, "black 1"), (102, 96, 95, 103, "black 2"), (96, 90, 89, 97, "black 3"), (90, 91, 89, 92, "small"), (91, 101, 90, 102, "long white")]),
 "B21": ("down", [(100, 90, 89, 101, "long black"), (80, 91, 79, 92, "long white\n(close \u2248 1st close)")]),
}

def draw_schematic(pid, path):
    name = v2lib.PNAME[pid]
    trend, pat = SCHEM[pid]
    n_lead = 3
    po = pat[0][0]  # first pattern candle's open: lead-in ends exactly there
    if trend == "down":
        lead = [(po + 8, po + 5, po + 4, po + 9, ""), (po + 5, po + 2, po + 1, po + 6, ""),
                (po + 2, po, po - 1, po + 3, "")]
    else:
        lead = [(po - 8, po - 5, po - 9, po - 4, ""), (po - 5, po - 2, po - 6, po - 1, ""),
                (po - 2, po, po - 3, po + 1, "")]
    candles = lead + pat
    n = len(candles)
    xs = np.arange(n)
    fig, ax = plt.subplots(figsize=(12, 7.5), dpi=150)
    fig.patch.set_facecolor("white"); ax.set_facecolor("white")
    ax.axvspan(n_lead - 0.5, n - 0.5, color="#FFF3B0", alpha=0.85, zorder=0)
    up_c, dn_c = "#0E7A3E", "#C81E1E"
    lo_all = min(c[2] for c in candles); hi_all = max(c[3] for c in candles)
    for k, (o, c, lo, hi, lab) in enumerate(candles):
        col = up_c if c >= o else dn_c
        is_pat = k >= n_lead
        lw = 2.6 if is_pat else 1.4
        ax.plot([k, k], [lo, hi], color=col, linewidth=lw, solid_capstyle="round")
        blo, bhi = min(o, c), max(o, c)
        bh = max(bhi - blo, (hi - lo) * 0.02)
        ax.add_patch(Rectangle((k - 0.32, blo), 0.64, bh, facecolor=col,
                               edgecolor="#B8860B" if is_pat else col,
                               linewidth=2.2 if is_pat else 0.8))
        if is_pat and lab:
            ax.text(k, lo_all - (hi_all - lo_all) * 0.07, lab, ha="center", va="top",
                    fontsize=13 if n <= 6 else 11, fontweight="bold", color="#333333")
    # trend arrow over lead-in; label pinned to the top-left of the axes
    arrow_txt = "downtrend before the pattern" if trend == "down" else "uptrend before the pattern"
    ax.annotate("", xy=(n_lead - 0.7, lead[-1][1]), xytext=(0.3, lead[0][0]),
                arrowprops=dict(arrowstyle="->", color="#1F4E79", lw=2.5))
    ax.text(0.01, 0.97, arrow_txt, transform=ax.transAxes, fontsize=14,
            color="#1F4E79", fontweight="bold", va="top", ha="left")
    ax.set_title(f"{name} ({pid}) — ideal shape (drawn, not a real chart)\n"
                 f"Pattern says price rises. Gold band = the pattern candles.",
                 fontsize=19, fontweight="bold", pad=12, loc="left")
    ax.set_xlim(-0.6, n - 0.4)
    ax.set_ylim(lo_all - (hi_all - lo_all) * 0.30, hi_all * 1.02 + (hi_all - lo_all) * 0.06)
    ax.set_xticks([])
    ax.tick_params(axis="y", labelsize=13)
    ax.set_ylabel("Price (illustrative units)", fontsize=14)
    ax.grid(True, axis="y", color="#DDDDDD", linewidth=0.8)
    fig.text(0.01, 0.01, "Schematic drawn from phase9/definitions.md. "
             "Labels describe each pattern candle.",
             fontsize=12, color="#333333", ha="left", va="bottom")
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    fig.savefig(path); plt.close(fig)
    return path

# ---------------------------------------------------------------- real charts
def verify_and_load(pid, coin, tf, idx):
    """Reload series, re-run detector + with_mask at idx; return dict or None."""
    step = STEP[tf]
    t, O, H, L, C, V = v2lib.load_coin(coin, tf)
    if idx + 4 >= len(C):
        return None
    shapes = v2lib.detect_all(O, H, L, C, V, t=t, step_ms=step)
    ctx = v2lib.prep(t, O, H, L, C, V, step)
    full, gates = v2lib.with_mask(pid, O, H, L, C, V, t=t, step_ms=step,
                                  shape=shapes[pid], ctx=ctx)
    if not bool(shapes[pid][idx]):
        return None
    if not (t[idx] - t[idx - 20] == 20 * step and t[idx + 4] - t[idx] == 4 * step):
        return None
    ret4 = float((C[idx + 4] - C[idx]) / C[idx])
    ret1 = float((C[idx + 1] - C[idx]) / C[idx])
    # per-condition status at idx
    status = {}
    for layer in v2lib.LAYERS[pid]:
        status[layer] = bool(v2lib._LAYER_FN[layer](ctx, pid)[idx])
    for spec in CHECK[pid]["with_specific"]:
        if not spec["implementable"]:
            continue
        fn = v2lib.SPECIFIC_FN.get(spec["code"])
        if fn is not None:
            status[spec["code"]] = bool(fn(ctx)[idx])
    return {"t": t, "O": O, "H": H, "L": L, "C": C, "V": V, "idx": idx,
            "shape": True, "with_full": bool(full[idx]), "ret4": ret4, "ret1": ret1,
            "status": status}

def draw_real(pid, coin, tf, ver, kind, path):
    """kind: 'winner' (WITH-FULL, ret>0) or 'loser' (shape, not WITH-FULL, ret<0)."""
    name = v2lib.PNAME[pid]
    span = v2lib.SPAN[pid]
    t, O, H, L, C = ver["t"], ver["O"], ver["H"], ver["L"], ver["C"]
    i = ver["idx"]
    lo, hi = i - 25, i + 4
    xs = np.arange(lo, hi + 1)
    fig, ax = plt.subplots(figsize=(12, 7.5), dpi=150)
    fig.patch.set_facecolor("white"); ax.set_facecolor("white")
    ax.axvspan(i - span + 1 - 0.5, i + 0.5, color="#FFF3B0", alpha=0.85, zorder=0)
    ax.axvspan(i + 0.5, i + 4.5, color="#DCEEFF", alpha=0.55, zorder=0)
    up_c, dn_c = "#0E7A3E", "#C81E1E"
    for k in xs:
        col = up_c if C[k] >= O[k] else dn_c
        lw = 2.6 if (i - span + 1 <= k <= i) else 1.6
        ax.plot([k, k], [L[k], H[k]], color=col, linewidth=lw, solid_capstyle="round")
        blo, bhi = min(O[k], C[k]), max(O[k], C[k])
        bh = max(bhi - blo, (H[k] - L[k]) * 0.02)
        edge = "#B8860B" if (i - span + 1 <= k <= i) else col
        ax.add_patch(Rectangle((k - 0.32, blo), 0.64, bh, facecolor=col, edgecolor=edge,
                               linewidth=2.2 if (i - span + 1 <= k <= i) else 0.8))
    entry = C[i]
    ax.axhline(entry, color="#1F4E79", linestyle="--", linewidth=2)
    ax.text(lo + 0.3, entry, f"  ENTRY (close) {fmt_price(entry)}",
            color="#1F4E79", fontsize=15, fontweight="bold",
            va="bottom" if entry < np.median(C[lo:hi + 1]) else "top")
    ax.annotate("PATTERN", xy=(i - span + 1, H[i - span + 1:i + 1].max()),
                xytext=(i - span + 1, H[lo:hi + 1].max()),
                fontsize=15, fontweight="bold", color="#7A5A00", ha="center")
    win = ver["ret4"] > 0  # all B patterns are direction up
    outcome = "WIN  \u25b2 up" if win else "LOSS \u25bc down"
    ax.text(0.98, 0.02,
            f"Next 4 bars: {ver['ret4']*100:+.2f}%  ({outcome})   |   Next 1 bar: {ver['ret1']*100:+.2f}%",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=16, fontweight="bold",
            color="#0E7A3E" if win else "#C81E1E",
            bbox=dict(boxstyle="round,pad=0.45", facecolor="white",
                      edgecolor="#0E7A3E" if win else "#C81E1E", linewidth=2))
    ticks = list(range(lo, hi + 1, 5)) + [i]
    ax.set_xticks(ticks)
    ax.set_xticklabels([datetime.fromtimestamp(t[k] / 1000, timezone.utc).strftime("%d %b %H:%M")
                        for k in ticks], fontsize=13)
    ax.tick_params(axis="y", labelsize=14)
    ax.ticklabel_format(axis="y", useOffset=False, style="plain")
    ax.set_ylabel("Price (USDT)", fontsize=15)
    comp = dt_str(int(t[i]))
    if kind == "winner":
        met = [k for k, v in ver["status"].items() if v]
        tag = "WITH-FULL \u2713"
        cond_line = f"Conditions met: {', '.join(met)}"
    else:
        failed = [k for k, v in ver["status"].items() if not v]
        tag = "WITHOUT"
        cond_line = (f"Conditions failed: {', '.join(failed)}"
                     if failed else "No checklist condition violated at this index")
    title = (f"{name} ({pid}) — {coin} ({tf})\n"
             f"Real chart \u00b7 completion {comp} UTC \u00b7 {tag}")
    ax.set_title(title, fontsize=18, fontweight="bold", pad=12, loc="left")
    ax.grid(True, axis="y", color="#DDDDDD", linewidth=0.8)
    ax.set_xlim(lo - 0.6, hi + 0.6)
    caption = (f"Gold band = pattern candles ({span}); blue band = next 4 bars after entry.\n"
               f"{cond_line}. Outcome over 4 bars: {ver['ret4']*100:+.2f}%. "
               f"One real case proves nothing \u2014 see the chapter table.")
    fig.text(0.01, 0.01, caption, fontsize=12, color="#333333", ha="left", va="bottom")
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    fig.savefig(path); plt.close(fig)
    return path

def conditions_met(pid):
    c = CHECK[pid]
    return list(c["with_layers"]) + [s["code"] for s in c["with_specific"] if s["implementable"]]

def select(pid):
    """Pick winner1, winner2, loser from scan candidates (verified later)."""
    r = SCAN[pid]
    # flatten winners: list of (score, tf, cand)
    wall = []
    for tf, lst in r["win"].items():
        for cand in lst:
            wall.append((cand["score"], tf, cand))
    wall.sort(key=lambda x: x[0])
    winners = []
    for score, tf, cand in wall:
        if len(winners) >= 2:
            break
        if winners and winners[0][0] == tf:
            continue  # different TF for winner2 if possible
        if winners and winners[0][1]["coin"] == cand["coin"] and len(wall) > 2:
            # prefer a different coin; allow same coin only if nothing else
            continue
        winners.append((tf, cand))
    if len(winners) < 2:
        # relax: allow same TF / same coin
        for score, tf, cand in wall:
            if len(winners) >= 2:
                break
            if any(c["idx"] == cand["idx"] and t2 == tf for t2, c in winners):
                continue
            winners.append((tf, cand))
    lall = []
    for tf, lst in r["lose"].items():
        for cand in lst:
            lall.append((cand["score"], tf, cand))
    lall.sort(key=lambda x: x[0])
    loser = None
    for score, tf, cand in lall:
        # prefer TF different from winners
        if any(t2 == tf for t2, _ in winners):
            continue
        loser = (tf, cand)
        break
    if loser is None and lall:
        loser = (lall[0][1], lall[0][2])
    return winners, loser

def main():
    manifest = []
    for pid in PIDS:
        name = v2lib.PNAME[pid]
        pdir = os.path.join(BASE, pid)
        os.makedirs(pdir, exist_ok=True)
        draw_schematic(pid, os.path.join(pdir, "schematic.png"))
        print(f"{pid} schematic done", flush=True)
        winners, loser = select(pid)
        entry = {"id": pid, "name": name,
                 "schematic": f"v2-charts/{pid}/schematic.png",
                 "winner1": None, "winner2": None, "loser": None, "shortfall": None}
        shortfalls = []
        # winners
        for slot, (tf, cand) in zip(["winner1", "winner2"], winners):
            ver = verify_and_load(pid, cand["coin"], tf, cand["idx"])
            if ver is None or not ver["with_full"] or ver["ret4"] <= 0:
                print(f"  {pid} {slot} VERIFY FAIL {cand}", flush=True)
                shortfalls.append(f"{slot} candidate failed verification")
                continue
            fname = f"{slot}.png"
            draw_real(pid, cand["coin"], tf, ver, "winner", os.path.join(pdir, fname))
            entry[slot] = {"file": f"v2-charts/{pid}/{fname}", "coin": cand["coin"], "tf": tf,
                           "date_utc": dt_str(int(ver["t"][ver["idx"]])),
                           "outcome_4bar_pct": round(ver["ret4"] * 100, 4),
                           "conditions_met": conditions_met(pid)}
            print(f"  {pid} {slot}: {cand['coin']} {tf} {entry[slot]['date_utc']} "
                  f"{ver['ret4']*100:+.2f}%", flush=True)
        if len(winners) < 2:
            n = SCAN[pid]["n_with_full_win"]
            shortfalls.append(f"only {len(winners)} WITH-FULL winner(s) found in the whole "
                              f"dataset (WITH-FULL winning occurrences: {n}; "
                              f"WITH-FULL total: {SCAN[pid]['n_with_full']})")
        # loser
        if loser is not None:
            tf, cand = loser
            ver = verify_and_load(pid, cand["coin"], tf, cand["idx"])
            if ver is None or ver["with_full"] or ver["ret4"] >= 0:
                print(f"  {pid} loser VERIFY FAIL {cand}", flush=True)
                shortfalls.append("loser candidate failed verification")
            else:
                failed = [k for k, v in ver["status"].items() if not v]
                if not failed:
                    shortfalls.append("loser: shape occurrence with negative outcome found, "
                                      "but no checklist condition was violated at that index "
                                      "(no WITHOUT-condition loser available)")
                draw_real(pid, cand["coin"], tf, ver, "loser", os.path.join(pdir, "loser.png"))
                entry["loser"] = {"file": f"v2-charts/{pid}/loser.png", "coin": cand["coin"],
                                  "tf": tf,
                                  "date_utc": dt_str(int(ver["t"][ver["idx"]])),
                                  "outcome_4bar_pct": round(ver["ret4"] * 100, 4),
                                  "conditions_failed": failed}
                print(f"  {pid} loser: {cand['coin']} {tf} {entry['loser']['date_utc']} "
                      f"{ver['ret4']*100:+.2f}% failed={failed}", flush=True)
        else:
            shortfalls.append("no shape occurrence with a negative outcome and a checklist "
                              "violation found in the whole dataset")
        entry["shortfall"] = "; ".join(shortfalls) if shortfalls else None
        manifest.append(entry)
    with open(os.path.join(BASE, "manifest-b.json"), "w") as f:
        json.dump(manifest, f, indent=1)
    print("MANIFEST WRITTEN", flush=True)
    for e in manifest:
        print(e["id"], "w1" if e["winner1"] else "-", "w2" if e["winner2"] else "-",
              "L" if e["loser"] else "-", "| shortfall:", e["shortfall"], flush=True)

if __name__ == "__main__":
    main()
