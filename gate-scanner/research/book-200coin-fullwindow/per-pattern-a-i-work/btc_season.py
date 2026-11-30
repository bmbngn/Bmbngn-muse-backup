"""BTC daily bars Mar 2024 - 27 Nov 2026 from Binance monthly/daily 1d zips
(read-only, ~/workspace/gate-scanner/research/data/btc_klines1d/).
Computes ATHs, drawdowns, recoveries for the season-coverage paragraph.
"""
import zipfile, glob, os
from datetime import datetime, timezone

d = "/home/hatch/workspace/gate-scanner/research/data/btc_klines1d"
rows = []
for zf in sorted(glob.glob(os.path.join(d, "BTCUSDT-1d-*.zip"))):
    z = zipfile.ZipFile(zf)
    for name in z.namelist():
        for line in z.open(name).read().decode().strip().splitlines():
            f = line.split(",")
            ts = int(f[0]) // 1000
            dt = datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d")
            rows.append((dt, float(f[1]), float(f[2]), float(f[3]), float(f[4]), float(f[5])))
rows.sort()
# dedupe by date (daily zips overlap monthly? no - Nov daily zips are separate days; check)
seen = {}
for r in rows:
    seen[r[0]] = r
rows = [seen[k] for k in sorted(seen)]
print("bars:", len(rows), "first:", rows[0], "last:", rows[-1])
print("date range:", rows[0][0], "->", rows[-1][0])
# ATH (max high) and its date; window low (min low) and date
ath = max(rows, key=lambda r: r[2])
atl = min(rows, key=lambda r: r[3])
print(f"ATH high ${ath[2]:,.0f} on {ath[0]} (close ${ath[4]:,.0f})")
print(f"window low ${atl[3]:,.0f} on {atl[0]} (close ${atl[4]:,.0f})")
print(f"first close ${rows[0][4]:,.0f} ({rows[0][0]}), last close ${rows[-1][4]:,.0f} ({rows[-1][0]})")
# running peak / max drawdown from peak (on closes), and peak-to-trough on closes
peak = rows[0][4]; peak_date = rows[0][0]; maxdd = 0; maxdd_info = None
for dt, o, h, l, c, v in rows:
    if c > peak:
        peak, peak_date = c, dt
    dd = (c - peak) / peak
    if dd < maxdd:
        maxdd = dd; maxdd_info = (peak_date, peak, dt, c)
print(f"max drawdown from running peak (closes): {maxdd*100:.1f}% peak ${maxdd_info[1]:,.0f} {maxdd_info[0]} -> trough ${maxdd_info[3]:,.0f} {maxdd_info[2]}")
# monthly closes
from collections import OrderedDict
monthly = OrderedDict()
for r in rows:
    monthly[r[0][:7]] = r[4]
print("month-end closes:")
for k, v in monthly.items():
    print(f"  {k}: ${v:,.0f}")
# drawdowns: Mar 2024 ATH (~73.7k) to Aug 2024 low; 2025 ATHs; Oct 2025 ATH to Nov 2026
# find local milestones: max close before 2024-08-01, min close 2024-08-01..2024-09-30, max close 2024, max close 2025, min close after Oct 2025 ATH
def seg(a, b):
    return [r for r in rows if a <= r[0] <= b]
for label, a, b, mode in [
    ("Mar 2024 ATH (max close to 2024-03-31)", "2024-03-01", "2024-03-31", "max"),
    ("Aug 2024 trough (min close Aug-Sep 2024)", "2024-08-01", "2024-09-30", "min"),
    ("Dec 2024-Jan 2025 ATH (max close)", "2024-12-01", "2025-01-31", "max"),
    ("Apr 2025 trough (min close Mar-Apr 2025)", "2025-03-01", "2025-04-30", "min"),
    ("Oct 2025 ATH (max close to 2025-10-31)", "2025-01-01", "2025-10-31", "max"),
    ("Nov 2026 low (min close Nov 2026)", "2026-11-01", "2026-11-27", "min"),
    ("2026 low (min close 2026)", "2026-01-01", "2026-11-27", "min"),
]:
    s = seg(a, b)
    r = max(s, key=lambda x: x[4]) if mode == "max" else min(s, key=lambda x: x[4])
    print(f"{label}: ${r[4]:,.0f} close on {r[0]} (high ${r[2]:,.0f} / low ${r[3]:,.0f})")
# % moves between milestones
import json
stats = {
    "n_bars": len(rows), "first_date": rows[0][0], "last_date": rows[-1][0],
    "first_close": rows[0][4], "last_close": rows[-1][4],
    "ath_high": ath[2], "ath_date": ath[0], "ath_close": ath[4],
    "window_low": atl[3], "window_low_date": atl[0], "window_low_close": atl[4],
    "max_drawdown_pct": round(maxdd*100, 1),
    "max_dd_peak": maxdd_info[1], "max_dd_peak_date": maxdd_info[0],
    "max_dd_trough": maxdd_info[3], "max_dd_trough_date": maxdd_info[2],
    "month_end_closes": {k: round(v) for k, v in monthly.items()},
}
json.dump(stats, open(os.path.join(os.path.dirname(__file__), "btc_season_stats.json"), "w"), indent=1)
print(json.dumps(stats, indent=1))
