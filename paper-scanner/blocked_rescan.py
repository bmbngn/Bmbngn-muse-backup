#!/usr/bin/env python3
"""Rescan ALL stage-2-blocked paper-trading pools and count false positives.

For every unique pool in PAPER_BLOCKED_STAGE2 events (all dates), fetch live
GeckoTerminal pool state + hourly OHLCV and compute the peak multiple since
the block hour.

Classification (explicit, per task):
  FALSE_POSITIVE: still >=1x block MC now AND peaked >=2x, OR still >=3x now
  CORRECT:        dead/rugged now (now_vs_block < 0.1) AND never peaked >=2x
  UNCLEAR:        peaked >=2x then died (pumped but unholdable), or alive now
                  >=1x but never peaked >=2x (alive, no run)
  UNKNOWN:        no usable live data at all

Measurement limits (honest): peak is measured from the OPEN of the hour
containing the block, not the block price, so it OVERSTATES the post-block
move; hourly wicks may not have been catchable at our 60s poll; "alive now"
is not "safe forever".
"""
import argparse, json, time, urllib.request
from datetime import datetime, timezone
from collections import Counter

BASE = "/home/hatch/workspace/paper-scanner"
LOG = f"{BASE}/paper-trades.jsonl"
OUT = f"{BASE}/blocked-rescan-2026-11-23.json"
CHECKPOINT = f"{BASE}/blocked-rescan-checkpoint.jsonl"

ap = argparse.ArgumentParser()
ap.add_argument("--start", type=int, default=0)
ap.add_argument("--end", type=int, default=None)
ap.add_argument("--finalize", action="store_true")
ARGS = ap.parse_args()

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Muse-blocked-rescan/1.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.load(r)

def fnum(v):
    try:
        return float(v)
    except Exception:
        return None

rows = [json.loads(l) for l in open(LOG)]
blocked = {}
for r in rows:
    if r.get("type") != "PAPER_BLOCKED_STAGE2":
        continue
    p = r["pool"]
    if p not in blocked:
        blocked[p] = r

def load_checkpoint():
    done = {}
    try:
        with open(CHECKPOINT) as f:
            for line in f:
                rec = json.loads(line)
                done[rec["pool"]] = rec
    except FileNotFoundError:
        pass
    return done

def cls_of(reason):
    return reason.split("_")[0] + "_" + reason.split("_")[1] if "_" in reason else reason

def finalize():
    done = load_checkpoint()
    results = list(done.values())
    json.dump({"checked_utc": datetime.now(timezone.utc).isoformat(),
               "definitions": {
                   "FALSE_POSITIVE": "now>=1x block MC and peak>=2x, OR now>=3x",
                   "CORRECT": "now<0.1x block MC and peak<2x",
                   "UNCLEAR_PUMPED_THEN_DIED": "peaked>=2x then fell below 1x (or dead)",
                   "UNCLEAR_ALIVE_NO_RUN": "alive >=1x now but peak<2x",
                   "UNKNOWN": "no usable live data"},
               "limits": "peak measured from open of block hour, not block price (overstates post-block move); hourly wicks may not have been catchable at 60s poll; alive now is not safe forever",
               "results": results},
              open(OUT, "w"), indent=1)
    print("\n=== SUMMARY ===")
    print("total unique pools:", len(results))
    print("class counts:", Counter(r["class"] for r in results))
    fp = [r for r in results if r["class"] == "FALSE_POSITIVE"]
    print(f"false positives: {len(fp)} / {len(results)} = {len(fp)/len(results)*100:.1f}%")
    for net in ("bsc", "robinhood"):
        sub = [r for r in results if r["network"] == net]
        fpn = sum(1 for r in sub if r["class"] == "FALSE_POSITIVE")
        print(f"  {net}: {len(sub)} pools, FP {fpn} ({fpn/len(sub)*100:.1f}%), "
              f"CORRECT {sum(1 for r in sub if r['class']=='CORRECT')}, "
              f"UNCLEAR {sum(1 for r in sub if r['class'].startswith('UNCLEAR'))}, "
              f"UNKNOWN {sum(1 for r in sub if r['class']=='UNKNOWN')}")
    for c in sorted(set(cls_of(r["reason"]) for r in results)):
        sub = [r for r in results if cls_of(r["reason"]) == c]
        fpn = sum(1 for r in sub if r["class"] == "FALSE_POSITIVE")
        print(f"  reason {c}: n={len(sub)} FP={fpn} ({fpn/len(sub)*100:.1f}%) "
              f"CORRECT={sum(1 for r in sub if r['class']=='CORRECT')} "
              f"UNCLEAR={sum(1 for r in sub if r['class'].startswith('UNCLEAR'))} "
              f"UNKNOWN={sum(1 for r in sub if r['class']=='UNKNOWN')}")
    print("top false positives (by now_vs_block):")
    for r in sorted(fp, key=lambda x: -(x.get("now_vs_block") or 0))[:5]:
        print(f"  {r['name']} ({r['network']}) {r['reason']} peak={r.get('peak_x')} now_vs_block={r.get('now_vs_block')} fdv_now={r.get('fdv_now')}")
    print("top peaks overall:")
    for r in sorted([x for x in results if x.get("peak_x")], key=lambda x: -x["peak_x"])[:5]:
        print(f"  {r['peak_x']:.1f}x {r['name']} ({r['network']}) {r['reason']} class={r['class']} now_vs_block={r.get('now_vs_block')}")
    print("top UNCLEAR pumped-then-died (missed T1 bankers):")
    for r in sorted([x for x in results if x["class"] == "UNCLEAR_PUMPED_THEN_DIED" and x.get("peak_x")], key=lambda x: -x["peak_x"])[:5]:
        print(f"  {r['peak_x']:.1f}x {r['name']} ({r['network']}) {r['reason']} now_vs_block={r.get('now_vs_block')}")

if ARGS.finalize:
    finalize()
    raise SystemExit(0)

print(f"{len(blocked)} unique blocked pools")
done = load_checkpoint()
print(f"already checkpointed: {len(done)}")
results = []
ordered = sorted(blocked.items(), key=lambda kv: kv[1]["ts_utc"])
end = ARGS.end if ARGS.end is not None else len(ordered)
for i, (pool, r) in enumerate(ordered[ARGS.start:end], start=ARGS.start):
    if pool in done:
        print(f"[{i+1}/{len(ordered)}] {r.get('name')} SKIP (checkpointed)")
        continue
    net, addr = pool.split("_", 1)
    block_ts = datetime.fromisoformat(r["ts_utc"].replace("Z", "+00:00")).timestamp()
    entry_mc = fnum(r.get("entry_mc"))
    rec = {"pool": pool, "name": r.get("name"), "network": net,
           "reason": (r.get("reasons") or ["?"])[0],
           "blocked_utc": r["ts_utc"], "entry_mc": entry_mc}
    try:
        d = get(f"https://api.geckoterminal.com/api/v2/networks/{net}/pools/{addr}")
        a = d["data"]["attributes"]
        fdv = fnum(a.get("fdv_usd"))
        rec["fdv_now"] = fdv
        rec["reserve_now"] = fnum(a.get("reserve_in_usd"))
        rec["h24_pct"] = fnum((a.get("price_change_percentage") or {}).get("h24"))
        rec["now_vs_block"] = (fdv / entry_mc) if (fdv is not None and entry_mc) else None
    except Exception as e:
        rec["pool_error"] = str(e)[:200]
    time.sleep(2.2)
    try:
        o = get(f"https://api.geckoterminal.com/api/v2/networks/{net}/pools/{addr}/ohlcv/hour?aggregate=1&limit=72&currency=USD")
        candles = o["data"]["attributes"]["ohlcv_list"]
        base = None
        for c in candles:
            if c[0] <= block_ts:
                base = c
        if base is None and candles:
            base = candles[0]
        if base:
            base_open = fnum(base[1])
            peak = max(fnum(c[2]) for c in candles if c[0] >= base[0])
            rec["peak_x"] = (peak / base_open) if (peak and base_open) else None
            rec["peak_price"] = peak
            rec["base_price"] = base_open
    except Exception as e:
        rec["ohlcv_error"] = str(e)[:200]
    time.sleep(2.2)
    # classify
    nowv, peak = rec.get("now_vs_block"), rec.get("peak_x")
    if nowv is None and peak is None:
        rec["class"] = "UNKNOWN"
    elif (nowv is not None and nowv >= 3.0) or (nowv is not None and nowv >= 1.0 and peak is not None and peak >= 2.0):
        rec["class"] = "FALSE_POSITIVE"
    elif nowv is not None and nowv < 0.1 and (peak is None or peak < 2.0):
        rec["class"] = "CORRECT"
    elif nowv is not None and nowv < 0.1 and peak is not None and peak >= 2.0:
        rec["class"] = "UNCLEAR_PUMPED_THEN_DIED"
    elif nowv is not None and 0.1 <= nowv < 1.0 and peak is not None and peak >= 2.0:
        rec["class"] = "UNCLEAR_PUMPED_THEN_DIED"
    elif nowv is not None and nowv >= 1.0:
        rec["class"] = "UNCLEAR_ALIVE_NO_RUN"
    elif nowv is not None and nowv < 0.1:
        rec["class"] = "CORRECT"
    else:
        rec["class"] = "UNCLEAR"
    results.append(rec)
    with open(CHECKPOINT, "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(f"[{i+1}/{len(blocked)}] {r.get('name')} ({net}) {rec['reason'][:45]} class={rec['class']} peak={rec.get('peak_x')} now={rec.get('now_vs_block')}", flush=True)

print(f"chunk done: {len(results)} new, checkpoint total now {len(done) + len(results)} / {len(blocked)}")
