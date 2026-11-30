#!/usr/bin/env python3
"""Extract + dedupe live historical actionable setups (Track A).

Reads scan-*.json from both books, keeps actionable records, dedupes
carried positions: same book+coin+side with consecutive reports <24h
apart is ONE setup (the scanner re-reports a carried position at
every scan). Also reports the cross-book deduped count (same coin+side,
first-seen within 24h across books = one setup).
"""
import copy
import glob
import json
import os
from datetime import datetime, timezone

BOOKS = {
    "gate": "/home/hatch/workspace/goals/gate-io-futures-scanner-twice-daily/hidden_files",
    "binance": "/home/hatch/workspace/goals/binance-futures-scanner/hidden_files",
}
OUT = "/home/hatch/workspace/gate-scanner/research/exit-fixes/live_setups.json"


def norm_coin(c):
    return c.replace("_USDT", "").replace("USDT", "")


def main():
    recs = []
    for book, d in BOOKS.items():
        for f in sorted(glob.glob(os.path.join(d, "scan-*.json"))):
            try:
                j = json.load(open(f))
            except Exception as e:
                print(f, "ERR", e)
                continue
            scan_utc = j.get("scan_utc")
            for r in j.get("results", []) or []:
                if not isinstance(r, dict) or not r.get("actionable"):
                    continue
                ts = r.get("entered_utc") or scan_utc
                recs.append({
                    "book": book, "file": os.path.basename(f),
                    "scan_utc": scan_utc, "ts": ts,
                    "coin": norm_coin(r.get("contract") or r.get("coin") or r.get("symbol") or "?"),
                    "side": r.get("side"), "tier": r.get("tier"),
                    "confidence": r.get("confidence"),
                    "price": r.get("price"), "sl": r.get("sl"),
                    "tp1": r.get("tp1"), "tp2": r.get("tp2"),
                    "tp3": r.get("tp3"), "tp3_source": r.get("tp3_source"),
                    "sl_dist_pct": r.get("sl_dist_pct"),
                    "exp_move_pct": r.get("expected_24h_move_pct"),
                })
    print(f"actionable records: {len(recs)}")
    # drop records missing levels needed to simulate
    usable = [r for r in recs if r["price"] and r["sl"] and r["tp1"]
              and r["tp2"] and r["tp3"] and r["sl_dist_pct"] is not None]
    print(f"with complete levels: {len(usable)} "
          f"(dropped {len(recs)-len(usable)})")
    for r in recs:
        if r not in usable:
            print("  dropped:", r["book"], r["file"], r["coin"], r["side"],
                  "price", r["price"], "sl", r["sl"], "tp3", r["tp3"],
                  "sl_dist", r["sl_dist_pct"])

    def dedupe(rows, keyfn):
        rows = sorted(rows, key=lambda r: (keyfn(r), r["ts"]))
        out = []
        for r in rows:
            if out and keyfn(out[-1]) == keyfn(r):
                t0 = datetime.fromisoformat(out[-1]["ts"])
                t1 = datetime.fromisoformat(r["ts"])
                if (t1 - t0).total_seconds() < 24 * 3600:
                    out[-1]["re_reports"] = out[-1].get("re_reports", 0) + 1
                    out[-1]["last_seen_utc"] = r["ts"]
                    continue
            r["re_reports"] = 0
            r["last_seen_utc"] = r["ts"]
            out.append(r)
        return out

    by_book = dedupe(usable, lambda r: (r["book"], r["coin"], r["side"]))
    print(f"unique setups within-book: {len(by_book)}")
    cross = dedupe(copy.deepcopy(by_book),
                   lambda r: (r["coin"], r["side"]))
    print(f"unique setups cross-book: {len(cross)}")
    for r in by_book:
        print(f"  {r['book']:7s} {r['coin']:8s} {r['side']:5s} tier {r['tier']} "
              f"first {r['ts'][:16]} conf {r['confidence']} "
              f"price {r['price']} sl_dist {r['sl_dist_pct']}% "
              f"re-reports {r['re_reports']}")
    with open(OUT, "w") as fh:
        json.dump({"n_records": len(recs), "n_usable": len(usable),
                   "n_unique_within_book": len(by_book),
                   "n_unique_cross_book": len(cross),
                   "setups_within_book": by_book,
                   "setups_cross_book": cross}, fh, indent=1)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
