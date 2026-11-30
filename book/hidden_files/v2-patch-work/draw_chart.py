#!/usr/bin/env python3
"""Redraw one real-candle chart in the v2 book style (30 bars, gold pattern
band, blue next-4 band, ENTRY line at completion close, outcome box, footer).
Reconstructed to match the original A-chart worker output."""
import sys, os, textwrap
from datetime import datetime, timezone
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

sys.path.insert(0, "/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-results")
import v2lib

GREEN = "#0f7a3d"
RED = "#c1272d"
NAVY = "#1f4e79"
GOLD_BAND = "#ffef9e"
GOLD_EDGE = "#b8860b"
GOLD_TEXT = "#8a6d00"
BLUE_BAND = "#dbeafe"

def _price_str(p):
    if p < 10:
        return f"${p:.4f}"
    if p < 1000:
        return f"${p:.3f}"
    return f"${p:.2f}"

def save_chart(pid, coin, tf, datestr, out_path, outcome_kind, with_line):
    """Draw the chart for the pattern completion at datestr (UTC, '%Y-%m-%d %H:%M').
    outcome_kind: 'win' | 'loss' | 'neut_win' | 'neut_loss'.
    with_line: footer middle sentence, e.g. 'WITH checklist met: L1, A07-S2.'.
    Returns {'outcome_pct': float}."""
    t, O, H, L, C, V = v2lib.load_coin(coin, tf)
    dt = datetime.strptime(datestr, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
    idx = int(np.where(t == int(dt.timestamp() * 1000))[0][0])
    assert idx + 4 < len(C), (pid, coin, tf, datestr)
    span = v2lib.SPAN[pid]
    start, end = idx - 25, idx + 4  # 30 bars, completion at position 25
    o, h, l, c = O[start:end + 1], H[start:end + 1], L[start:end + 1], C[start:end + 1]
    tt = t[start:end + 1]
    out_pct = float((C[idx + 4] - C[idx]) / C[idx] * 100)
    name = v2lib._CHECKLIST[pid]["name"]
    direction = v2lib._CHECKLIST[pid]["direction"]
    verb = {"up": "rises", "down": "falls", "none": "goes nowhere"}[direction]

    fig, ax = plt.subplots(figsize=(12, 7.5), dpi=150)
    fig.subplots_adjust(left=0.07, right=0.99, top=0.88, bottom=0.14)
    # bands: gold over pattern span, blue over next 4 bars (positions 25..29)
    ax.axvspan(25 - span + 1 - 0.5, 25 + 0.5, color=GOLD_BAND, zorder=0)
    ax.axvspan(25 + 0.5, 29 + 0.5, color=BLUE_BAND, zorder=0)
    ax.text(25 - (span - 1) / 2, 0.97, "PATTERN", transform=ax.get_xaxis_transform(),
            ha="center", va="top", color=GOLD_TEXT, fontweight="bold", fontsize=13)
    # candles
    for j in range(30):
        col = GREEN if c[j] >= o[j] else RED
        ax.plot([j, j], [l[j], h[j]], color=col, linewidth=1, zorder=3)
        body_h = abs(c[j] - o[j])
        edge = GOLD_EDGE if (25 - span + 1 <= j <= 25) else col
        lw = 2 if (25 - span + 1 <= j <= 25) else 1
        ax.add_patch(Rectangle((j - 0.3, min(o[j], c[j])), 0.6, body_h if body_h > 0 else 0,
                               facecolor=col, edgecolor=edge, linewidth=lw, zorder=4))
    # ENTRY line at completion close
    entry = float(C[idx])
    ax.axhline(entry, color=NAVY, linestyle="--", linewidth=1.2, zorder=5)
    ax.text(0.3, entry, f"ENTRY (close) {_price_str(entry)}", color=NAVY,
            fontweight="bold", fontsize=12, va="bottom", zorder=6)
    # outcome box (bottom-right)
    if outcome_kind in ("win", "loss"):
        arrow = "▲ up" if out_pct > 0 else "▼ down"
        tag = "WIN" if outcome_kind == "win" else "LOSS"
        box = f"Next 4 bars: {out_pct:+.2f}%  ({tag} {arrow})"
        col = GREEN if outcome_kind == "win" else RED
    elif outcome_kind == "neut_win":
        box = f"INDECISIVE  |4-bar move| {abs(out_pct):.2f}%"
        col = GREEN
    else:  # neut_loss: strong move, indecision did not hold
        box = f"STRONG MOVE  |4-bar move| {abs(out_pct):.2f}%"
        col = RED
    ax.text(0.98, 0.02, box, transform=ax.transAxes, ha="right", va="bottom",
            color=col, fontweight="bold", fontsize=13,
            bbox=dict(boxstyle="round,pad=0.4", facecolor="white", edgecolor=col, linewidth=1.5),
            zorder=7)
    ax.set_title(f"{name} ({pid}) — {coin} ({tf})\nCompletes {datestr} UTC — pattern says price {verb}",
                 loc="left", fontsize=15, fontweight="bold")
    ax.set_ylabel("Price (USDT)", fontsize=12)
    ax.grid(axis="y", color="#e5e5e5", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set_xlim(-0.5, 29.5)
    # x ticks every 5 bars
    ticks = list(range(0, 30, 5))
    ax.set_xticks(ticks)
    ax.set_xticklabels([datetime.fromtimestamp(int(tt[j]) / 1000, tz=timezone.utc).strftime("%d %b %H:%M")
                        for j in ticks])
    footer = (f"Real {coin} {tf} candles, 2024-03-01..2026-11-27 window. "
              f"Gold = pattern candles, blue = next 4 bars. {with_line} "
              f"One example proves nothing — that is the point of the book.")
    fig.text(0.01, 0.005, "\n".join(textwrap.wrap(footer, 140)), fontsize=10, ha="left", va="bottom")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    fig.savefig(out_path)
    plt.close(fig)
    return {"outcome_pct": out_pct}

if __name__ == "__main__":
    # validation: redraw A04 winner1, compare outcome with manifest
    info = save_chart("A04", "SEI", "15m", "2025-01-09 14:45",
                      "/tmp/a04_winner1_redraw.png", "win",
                      "WITH checklist met: yearly location (pattern in the yearly-low or yearly-high third), C < EMA50.")
    print(info)
    from PIL import Image
    a = Image.open("/home/hatch/workspace/goals/sellable-crypto-trading-book/hidden_files/v2-charts/A04/winner1.png")
    b = Image.open("/tmp/a04_winner1_redraw.png")
    print("orig", a.size, "redraw", b.size)
