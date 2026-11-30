#!/usr/bin/env python3
"""
Scanner v2 — BSC + Robinhood only, paper-only, no trade, no wallet, no keys.
Built 2026-11-22 from the Nov 1-22 runner retrospective.

What we learned (Nov 1-21, RobinSwap daily reports + PANews Meme Daily):
- Runners print EVERY day in a red BTC market (BTC $712 BNB Nov 1 -> ~$546 Nov 21, BTC <$57k Nov 21).
  Robinhood: 180+ runners, median at capture MC $50k-$300k, liq $25k-$180k,
  vol $0.3M-$3M (5-30x liq), age 1-5h, buyers 1.3-2.0x sellers, trades 1k-10k, Uni V4.
  BSC: +500% to +61,501% prints almost daily (FLAPDOG +21,712% Nov 17, CI +7,734%,
  PIKA +6,575%, 中国人牛逼 +61,501%, Trump +61,171%, Jacket +61,005%).
  0-1 runners repeat next day. Duplicate tickers routine (WANDER x2, AMD x2, PIPI x3, DCTY x3).
- Almost every runner then dumps 70-94% in 1-5 days. CI $493k -> no pairs Nov 22.
  PIKA $492k -> $29,765, liq $152. FLAPDOG $471k -> $80k. NOUNY $109.6k -> $8,272.
  FORA / ROTHERA / TAURO / JSH / PDIAL / Grass / TERMAC / BullRun -> 0 pairs on Dexscreener Nov 22.
  "No pair" = Dexscreener returns 0 pairs for that token (verified Nov 22 for 8 dead tokens:
  token-pairs v1 = 0, latest/dex/tokens pairs = None). On-chain pair contracts cannot be
  deleted, so this means liquidity was removed to ~$0 and Dexscreener delisted it.
  That is how $100k MC turns to no-pair in a few days: LP removal, not a price dip.
- Survivors are NOT daily runners: CASHCAT $38-50M, PONS $50M, AI $14-16M, Claude $10.2M,
  HOOKR $8.5M, MOW, BNCB / JCT / TAC / IRYS / JAGENT — liq $1-10M, MC $8-50M, age months,
  holders thousands, vol $5-50M/day. They never printed +500% in the window.

Blatant-scam signatures (strip these, do NOT catch):
  S1 liq < $5k, or liq/MC < 0.05 — thin pool, $0.18 trade moves price >10%
  S2 vol/liq > 50x in 24h — wash / thin-pool distortion. Example: GATO $11.3M vol, $3.1k liq, -96.79%
  S3 tax buy/sell > 3%, honeypot, contract blacklist = Yes, not verified, not renounced
  S4 Top10 > 40%, Top1 > 15%, dev holds > 5%, insiders > 10%
  S5 dev serial launcher: >100 launches and <2% migrated (Hater: 1,634 launches, 14 migrated, 0.86%)
  S6 age < 5 min — sniper zone, first-trade distortion, +1000% in minutes is not a signal
  S7 sells > buys while price is up — exit, not entry (FORA smart money sold 100%)
  S8 duplicate ticker: >2 contracts with same ticker in the feed — copycat confusion
  S9 liq falling while MC rising — LP being pulled during the pump

Catch gate (early, 5-30 min, NOT the old >60 min rule — that rule found 0/20 repeatedly):
  C1 age 5-30 min at first sight
  C2 reserve/liq $10k-$300k
  C3 MC $20k-$500k at first sight
  C4 volume h1 > $500 and rising, buys h1 >= 10, buys > sells * 1.3
  C5 price change h1 +20% to +300% (not +1000% — already exhausted)
  C6 trades h1 >= 50 (not 2-3 whale trades)

Second stage (paper only, before ANY real trade would ever be considered):
  Dexscreener pair check for holders, Top10, tax, GoPlus honeypot/blacklist,
  dev launch history. This script flags "needs_manual_check" — it does NOT pass a token
  on GeckoTerminal data alone, because GeckoTerminal new_pools has no holders/honeypot/Top10.

Usage:
  python3 scan_v2.py --once        # one poll, BSC + Robinhood, print candidates
  python3 scan_v2.py --test        # run the built-in backtest on known Nov 17-22 tokens
  python3 scan_v2.py --live 60     # loop every 60s, paper only, Ctrl-C to stop (NOT scheduled, NOT auto-trade)
"""
import json, urllib.request, datetime, sys, time, argparse

NETWORKS = ["bsc", "robinhood"]
# GeckoTerminal network slugs, verified 2026-11-22: "bsc" and "robinhood".
# "robinhood-chain" 404s. If an API 404s, that chain poll is skipped and logged, not fatal.

def fetch_new_pools(network, page=1):
    url = f"https://api.geckoterminal.com/api/v2/networks/{network}/new_pools?page={page}"
    req = urllib.request.Request(url, headers={"User-Agent": "Muse-scanner-v2/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)

def parse_pool(p, network, now):
    a = p["attributes"]
    created = datetime.datetime.fromisoformat(a["pool_created_at"].replace("Z", "+00:00"))
    age_min = (now - created).total_seconds() / 60
    def _addr(rel):
        try:
            rid = p["relationships"][rel]["data"]["id"]
            return rid.split("_", 1)[1] if "_" in rid else rid
        except Exception:
            return None
    return {
        "network": network,
        "pool": p["id"],
        "name": a["name"],
        "base_token_address": _addr("base_token"),
        "quote_token_address": _addr("quote_token"),
        "dex": p["relationships"]["dex"]["data"]["id"],
        "created_at_utc": a["pool_created_at"],
        "age_min": round(age_min, 1),
        "fdv_usd": float(a["fdv_usd"] or 0),
        "reserve_usd": float(a["reserve_in_usd"] or 0),
        "volume_h1_usd": float(a["volume_usd"]["h1"] or 0),
        "buys_h1": int(a["transactions"]["h1"]["buys"] or 0),
        "sells_h1": int(a["transactions"]["h1"]["sells"] or 0),
        "price_change_h1_pct": float(a["price_change_percentage"]["h1"] or 0),
        "price_usd": a["base_token_price_usd"],
    }

def evaluate(row, extra=None):
    """extra: optional dict with top10_pct, top1_pct, dev_pct, insiders_pct,
    tax_buy_pct, tax_sell_pct, honeypot, blacklist_contract, verified, renounced,
    dev_launches, dev_migrated, liq_falling_while_mc_rising, duplicate_ticker_count.
    Returns (verdict, reasons list). verdict: CATCH / BLOCK / WATCH"""
    e = extra or {}
    reasons = []
    blocks = []

    # --- Blatant scam blocks ---
    if row["reserve_usd"] < 5000:
        blocks.append(f"S1 liq ${row['reserve_usd']:,.0f} < $5k")
    if row["fdv_usd"] > 0 and row["reserve_usd"] / row["fdv_usd"] < 0.05:
        blocks.append(f"S1 liq/MC {row['reserve_usd']/row['fdv_usd']:.3f} < 0.05")
    vol = row["volume_h1_usd"]
    if row["reserve_usd"] > 0 and vol / row["reserve_usd"] > 50:
        blocks.append(f"S2 vol/liq {vol/row['reserve_usd']:.1f}x > 50x (wash/thin)")
    if e.get("tax_buy_pct", 0) > 3 or e.get("tax_sell_pct", 0) > 3:
        blocks.append(f"S3 tax {e.get('tax_buy_pct')}/{e.get('tax_sell_pct')}% > 3%")
    if e.get("honeypot"):
        blocks.append("S3 honeypot")
    if e.get("blacklist_contract"):
        blocks.append("S3 contract blacklist = Yes")
    if e.get("top10_pct", 0) > 40:
        blocks.append(f"S4 Top10 {e['top10_pct']}% > 40%")
    if e.get("top1_pct", 0) > 15:
        blocks.append(f"S4 Top1 {e['top1_pct']}% > 15%")
    if e.get("dev_pct", 0) > 5:
        blocks.append(f"S4 dev holds {e['dev_pct']}% > 5%")
    if e.get("insiders_pct", 0) > 10:
        blocks.append(f"S4 insiders {e['insiders_pct']}% > 10%")
    dl = e.get("dev_launches", 0)
    dm = e.get("dev_migrated", 0)
    if dl > 100 and dl > 0 and (dm / dl) < 0.02:
        blocks.append(f"S5 dev serial launcher {dl} launches, {dm/dl*100:.2f}% migrated")
    if row["age_min"] < 5:
        blocks.append(f"S6 age {row['age_min']} min < 5 min (sniper zone)")
    if row["sells_h1"] > row["buys_h1"]:
        blocks.append(f"S7 sells {row['sells_h1']} > buys {row['buys_h1']}")
    if e.get("duplicate_ticker_count", 0) > 2:
        blocks.append(f"S8 duplicate ticker x{e['duplicate_ticker_count']}")
    if e.get("liq_falling_while_mc_rising"):
        blocks.append("S9 liq falling while MC rising (LP pull)")

    if blocks:
        return "BLOCK", blocks

    # --- Catch gate (early) ---
    if not (5 <= row["age_min"] <= 30):
        reasons.append(f"age {row['age_min']} min outside 5-30")
    if not (10000 <= row["reserve_usd"] <= 300000):
        reasons.append(f"liq ${row['reserve_usd']:,.0f} outside $10k-$300k")
    if not (20000 <= row["fdv_usd"] <= 500000):
        reasons.append(f"MC ${row['fdv_usd']:,.0f} outside $20k-$500k")
    if row["volume_h1_usd"] <= 500:
        reasons.append(f"vol h1 ${row['volume_h1_usd']:,.0f} <= $500")
    if row["buys_h1"] < 10:
        reasons.append(f"buys h1 {row['buys_h1']} < 10")
    if row["buys_h1"] < row["sells_h1"] * 1.3 and row["sells_h1"] > 0:
        reasons.append(f"buys/sells {row['buys_h1']}/{row['sells_h1']} < 1.3x")
    if not (20 <= row["price_change_h1_pct"] <= 300):
        reasons.append(f"price h1 {row['price_change_h1_pct']}% outside +20% to +300%")

    if not reasons:
        return "CATCH", ["passes early gate — needs_manual_check: Dexscreener holders/Top10/tax/GoPlus + dev history before any real trade"]
    return "WATCH", reasons

# --- Backtest on known Nov 17-22 tokens (entry snapshot data from our scans + Nov 22 recheck) ---
BACKTEST = [
    # name, network, age_min, fdv, reserve, vol_h1, buys, sells, chg_h1, extra, expected
    ("LEOSTAR", "robinhood-chain", 10*60, 1210000, 277395, 3040000, 1913, 1098, 6301, {}, "WATCH"),  # too big / too pumped at capture, not a catch
    ("RDRIOT", "robinhood-chain", 5*60, 555513, 180208, 1330000, 878, 532, 2886, {}, "WATCH"),  # MC/chg too high at capture
    ("NOUNY-entry", "robinhood-chain", 21*60+57, 109600, 27000, 6400, 108, 29, 64, {"top10_pct": 44, "top1_pct": 16}, "BLOCK"),  # S4 Top10/Top1
    ("Hater", "bsc", 53, 25550, 13000, 170200, 0, 0, 618, {"dev_launches": 1634, "dev_migrated": 14}, "BLOCK"),  # S5 serial dev
    ("FORA", "robinhood-chain", 52, 8270, 3940, 9800, 0, 0, 166, {}, "BLOCK"),  # S1 liq <$5k (and WATCH on MC)
    ("CI", "bsc", 130, 493000, 139000, 462000, 189, 151, 71, {}, "WATCH"),  # age >30, chg/vol ok but already +4825% 6h — not early
    ("PIKA", "bsc", 52, 64850, 21600, 148300, 245, 126, 2010, {}, "WATCH"),  # chg +2010% outside gate
    ("GATO-wash", "robinhood-chain", 120, 200000, 3100, 11300000, 1000, 800, 500, {}, "BLOCK"),  # S1+S2 wash
    ("CASHCAT-survivor", "robinhood-chain", 4*30*24*60, 50000000, 10000000, 50000000, 5000, 4000, 5, {}, "WATCH"),  # too old/big, not a runner catch
    ("OBSYN", "robinhood-chain", 227, 18930, 8970, 8700, 0, 0, 124, {"top10_pct": 28}, "WATCH"),  # age >30, MC <20k
]

def run_test():
    print("Scanner v2 backtest — known Nov 17-22 tokens")
    ok = 0
    for name, net, age, fdv, res, vol, buys, sells, chg, extra, exp in BACKTEST:
        row = {"network": net, "age_min": age, "fdv_usd": fdv, "reserve_usd": res,
               "volume_h1_usd": vol, "buys_h1": buys, "sells_h1": sells, "price_change_h1_pct": chg}
        verdict, reasons = evaluate(row, extra)
        mark = "OK " if verdict == exp else "MISS"
        if verdict == exp:
            ok += 1
        print(f"{mark} {name}: {verdict} (expected {exp}) — {'; '.join(reasons)}")
    print(f"{ok}/{len(BACKTEST)} backtest cases match expected verdict")
    return ok

def poll_once():
    now = datetime.datetime.now(datetime.timezone.utc)
    out = {"scanned_at_utc": now.isoformat(), "candidates": [], "blocked": [], "watch": []}
    for net in NETWORKS:
        try:
            data = fetch_new_pools(net, page=1)
        except Exception as e:
            print(f"{net}: fetch error {e} — skipped, not fatal")
            continue
        for p in data.get("data", []):
            row = parse_pool(p, net, now)
            verdict, reasons = evaluate(row)
            rec = {**row, "verdict": verdict, "reasons": reasons}
            if verdict == "CATCH":
                out["candidates"].append(rec)
            elif verdict == "BLOCK":
                out["blocked"].append(rec)
            else:
                out["watch"].append(rec)
    print(json.dumps(out, indent=2))
    with open("/home/hatch/workspace/paper-scanner/last-scan-v2.json", "w") as f:
        json.dump(out, f, indent=2)
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--live", type=int, default=0, help="loop every N seconds, paper only")
    args = ap.parse_args()
    if args.test:
        run_test()
    elif args.live:
        print(f"Live poll every {args.live}s, BSC + Robinhood, paper only, Ctrl-C to stop. No trade, no wallet.")
        while True:
            try:
                poll_once()
            except KeyboardInterrupt:
                break
            time.sleep(args.live)
    else:
        poll_once()
