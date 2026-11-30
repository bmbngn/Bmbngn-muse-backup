#!/usr/bin/env python3
"""Birth test: would the current paper-trading stage-2 have blocked the top-30
Robinhood survivors at age 5-30 min?

Reconstruction (all live):
- Pool creation: Dexscreener pairCreatedAt (earliest robinhood pair).
- Birth distribution: Blockscout Etherscan-compatible tokentx with
  contractaddress + startblock/endblock + sort=asc over the first 30 min
  after creation; net balances in that window = birth holders.
- Creator + honeypot/tax: GoPlus NOW (flagged as a current proxy, not birth).
- Copycat: Dexscreener search now (flagged: older pair must predate creation;
  its FDV is current, a proxy).
- Catch gate: GeckoTerminal hourly OHLCV around creation (partial only).

Writes birth-test-top30.json incrementally (checkpoint per token) and prints
a summary. Rate limits: ~0.4s between Blockscout calls, ~2s GeckoTerminal.
"""
import sys, json, time, urllib.request, urllib.parse, os
from collections import defaultdict
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import url_with_surrogate_query_param, read_json_response

BASE = "/home/hatch/workspace/paper-scanner"
OUT = f"{BASE}/birth-test-top30.json"
TOP30 = json.load(open(f"{BASE}/detective-2026-11-23/top30/top30_by_fdv.json"))
BLOCKED = json.load(open(f"{BASE}/blocked-devs.json"))
POOL_MANAGER = "0x8366a39cc670b4001a1121b8f6a443a643e40951"
DEAD = "0x000000000000000000000000000000000000dead"
UA = {"User-Agent": "Muse-birth-test/1.0"}

def get_json(url, headers=None, timeout=25):
    req = urllib.request.Request(url, headers=headers or UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)

def bs_fetch(url):
    url = url_with_surrogate_query_param(url, "custom.blockscout", allowed_hosts=["api.blockscout.com"])
    req = urllib.request.Request(url, headers={"User-Agent": "Muse-birth-test/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return read_json_response(r)
    except urllib.error.HTTPError as e:
        return {"http_error": e.code, "body": e.read().decode(errors="ignore")[:200]}

def bs_sleep(): time.sleep(0.45)

def getblocknobytime(ts):
    d = bs_fetch(f"https://api.blockscout.com/v2/api?chain_id=4663&module=block&action=getblocknobytime&timestamp={ts}&closest=before")
    bs_sleep()
    r = d.get("result")
    if isinstance(r, dict):
        return int(r.get("blockNumber", 0))
    return int(r) if str(r).isdigit() else None

def first_transfer(token):
    """First-ever transfer of the token (ascending, page 1). Returns
    (timestamp, blockNumber) or (None, None)."""
    p = {"chain_id": 4663, "module": "account", "action": "tokentx",
         "contractaddress": token, "page": 1, "offset": 1, "sort": "asc"}
    d = bs_fetch("https://api.blockscout.com/v2/api?" + urllib.parse.urlencode(p))
    bs_sleep()
    res = d.get("result")
    if isinstance(res, list) and res:
        return int(res[0].get("timeStamp", 0)), int(res[0].get("blockNumber", 0))
    return None, None

def token_holdings_at(token, from_block, end_ts, max_pages=10):
    """Net balances from the token's inception up to end_ts (pool creation +
    30 min). This is the distribution the scanner would have faced: the mint
    and pre-pool distribution happen BEFORE the pool exists, so a window
    starting at pool creation misses them (MOW bug in v1: 1 transfer, top1
    0.0%). Ascending pages, stop once timestamps pass end_ts."""
    out = []
    page = 1
    while page <= max_pages:
        p = {"chain_id": 4663, "module": "account", "action": "tokentx",
             "contractaddress": token, "startblock": from_block,
             "endblock": from_block + 300000, "page": page, "offset": 100, "sort": "asc"}
        d = bs_fetch("https://api.blockscout.com/v2/api?" + urllib.parse.urlencode(p))
        bs_sleep()
        res = d.get("result")
        if not isinstance(res, list) or not res:
            break
        out.extend(res)
        if int(res[-1].get("timeStamp", 0)) > end_ts:
            break
        if len(res) < 100:
            break
        page += 1
    kept = [t for t in out if int(t.get("timeStamp", 0)) <= end_ts]
    truncated = len(out) >= max_pages * 100 and int(out[-1].get("timeStamp", 0)) <= end_ts
    return kept, truncated

def main():
    results = []
    if os.path.exists(OUT):
        try:
            results = json.load(open(OUT)).get("results", [])
        except Exception:
            results = []
    done = {r["address"].lower() for r in results}
    for i, (addr, info) in enumerate(TOP30.items(), 1):
        if addr.lower() in done:
            print(f"[{i}/30] {info['name']} — already done, skipping")
            continue
        name = info["name"].split(" / ")[0]
        rec = {"rank": i, "name": name, "address": addr, "fdv_now": info.get("fdv"),
               "pool": info.get("pool")}
        try:
            # 1. creation time (earliest robinhood pair)
            dex = get_json(f"https://api.dexscreener.com/latest/dex/tokens/{addr}")
            pairs = [p for p in dex.get("pairs", []) if p.get("chainId") == "robinhood"
                     and p.get("pairCreatedAt")]
            if not pairs:
                rec["error"] = "no robinhood pairs with creation time on dexscreener"
                results.append(rec); json.dump({"results": results}, open(OUT, "w"), indent=1); continue
            pairs.sort(key=lambda p: p.get("pairCreatedAt", 0))
            first = pairs[0]
            created_ms = first.get("pairCreatedAt")
            created = created_ms // 1000
            rec["pool_created_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(created))
            rec["pair_address"] = first.get("pairAddress")
            rec["dex"] = first.get("dexId")
            rec["symbol"] = first.get("baseToken", {}).get("symbol")
            time.sleep(1)
            # 2. holdings at pool creation + 30 min, from token inception.
            # The mint/pre-pool distribution predates the pool, so the window
            # must start at the token's first transfer, not at pool creation.
            first_ts, first_block = first_transfer(addr)
            rec["token_first_transfer_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(first_ts)) if first_ts else None
            rec["birth_block"] = first_block
            txs, truncated = token_holdings_at(addr, first_block, created + 1800)
            rec["birth_transfers_to_30min"] = len(txs)
            rec["transfers_truncated"] = truncated
            # total supply (current, proxy) + holders now (for is_contract lookup)
            tok = bs_fetch(f"https://api.blockscout.com/4663/api/v2/tokens/{addr}")
            bs_sleep()
            supply = int(tok.get("total_supply", 0) or 0)
            rec["total_supply"] = supply
            # net balances in window
            bal = defaultdict(int)
            for t in txs:
                v = int(t.get("value") or 0)
                bal[t["from"].lower()] -= v
                bal[t["to"].lower()] += v
            pos = {a: v for a, v in bal.items() if v > 0}
            rec["birth_holder_count"] = len(pos)
            if not pos:
                rec["verdict"] = "UNKNOWN"
                rec["verdict_reason"] = "no transfers in first 30 min window"
                rec["confidence"] = "low"
            else:
                denom = supply if supply else sum(pos.values())
                top = sorted(pos.items(), key=lambda x: -x[1])
                top_addr, top_val = top[0]
                top1 = top_val / denom * 100 if denom else 0
                rec["birth_top1_pct"] = round(top1, 2)
                rec["birth_top1_address"] = top_addr
                rec["birth_top1_is_pool"] = top_addr == (rec["pair_address"] or "").lower()
                rec["birth_top1_is_poolmanager"] = top_addr == POOL_MANAGER
                rec["birth_top1_is_burn"] = top_addr == DEAD
                rec["birth_top5"] = [{"address": a, "pct": round(v / denom * 100, 2)} for a, v in top[:5]]
                # is_contract of top holder (current holders list lookup)
                holders = bs_fetch(f"https://api.blockscout.com/4663/api/v2/tokens/{addr}/holders?page_size=100")
                bs_sleep()
                ic = None
                for it in holders.get("items", []) or []:
                    if (it.get("address", {}).get("hash", "").lower() == top_addr):
                        ic = bool(it["address"].get("is_contract"))
                rec["birth_top1_is_contract_now"] = ic
                # 3. GoPlus now (proxy) + creator
                gp = get_json(f"https://api.gopluslabs.io/api/v1/token_security/4663?contract_addresses={addr}")
                g = (gp.get("result") or {}).get(addr.lower()) or (gp.get("result") or {}).get(addr) or {}
                rec["goplus_now"] = {"creator": g.get("creator_address"),
                                     "creator_percent": g.get("creator_percent"),
                                     "honeypot": g.get("is_honeypot"),
                                     "blacklisted": g.get("is_blacklisted"),
                                     "buy_tax": g.get("buy_tax"), "sell_tax": g.get("sell_tax"),
                                     "honeypot_with_same_creator": g.get("honeypot_with_same_creator")}
                creator = (g.get("creator_address") or "").lower()
                rec["creator_blocked_list_hit"] = creator in BLOCKED if creator else False
                # creator share at birth (net balance of creator in window)
                if creator and creator in pos:
                    rec["birth_creator_share_pct"] = round(pos[creator] / denom * 100, 2) if denom else 0
                else:
                    rec["birth_creator_share_pct"] = 0.0
                time.sleep(1)
                # 4. copycat: older bigger same-ticker on robinhood?
                sym = rec["symbol"]
                copycat = None
                if sym:
                    s = get_json(f"https://api.dexscreener.com/latest/dex/search?q={urllib.parse.quote(sym)}")
                    for p in s.get("pairs", []) or []:
                        if p.get("chainId") != "robinhood":
                            continue
                        if (p.get("baseToken", {}).get("symbol", "").lower() != sym.lower()):
                            continue
                        if p.get("baseToken", {}).get("address", "").lower() == addr.lower():
                            continue
                        if (p.get("pairCreatedAt") or 0) < created_ms:
                            fdv_old = float(p.get("fdv") or 0)
                            if fdv_old > (info.get("fdv") or 0):
                                copycat = {"older_token": p.get("baseToken", {}).get("address"),
                                           "older_fdv_now": fdv_old,
                                           "older_created": p.get("pairCreatedAt")}
                                break
                    time.sleep(1)
                rec["copycat_older_bigger_at_birth"] = copycat
                # 5. catch gate (partial): first-hour OHLCV; MC ~= close price x supply
                try:
                    dec = int(tok.get("decimals", 18) or 18)
                    o = get_json(f"https://api.geckoterminal.com/api/v2/networks/robinhood/pools/{rec['pair_address']}/ohlcv/hour?aggregate=1&limit=5&currency=USD&before_timestamp={created + 3600}")
                    candles = o["data"]["attributes"]["ohlcv_list"]
                    c0 = [c for c in candles if c[0] <= created + 3600]
                    rec["first_hour_ohlcv"] = c0[:2] if c0 else None
                    if c0 and supply:
                        rec["mc_first_hour_close_usd"] = round(c0[-1][4] * supply / (10 ** dec), 2)
                        rec["first_hour_volume_usd"] = round(sum(c[5] if len(c) > 5 else 0 for c in c0), 2)
                except Exception as e:
                    rec["ohlcv_error"] = str(e)
                time.sleep(2)
                # 6. apply CURRENT stage-2 to birth state
                reasons = []
                g = rec["goplus_now"]
                if str(g.get("honeypot")) == "1":
                    reasons.append("T1_honeypot")
                if str(g.get("blacklisted")) == "1":
                    reasons.append("T1_blacklisted")
                for k in ("buy_tax", "sell_tax"):
                    try:
                        if float(g.get(k) or 0) > 3:
                            reasons.append(f"T1_tax_{k}")
                    except Exception:
                        pass
                if rec["birth_holder_count"] < 3:
                    reasons.append(f"T2_holder_count_{rec['birth_holder_count']}_<3")
                if rec["birth_top1_pct"] > 50:
                    reasons.append(f"T2_blockscout_Top1_{rec['birth_top1_pct']:.1f}%_>50%")
                if ic is False and rec["birth_top1_pct"] > 15:
                    reasons.append(f"T2_Top1_{rec['birth_top1_pct']:.1f}%_>15%_EOA")
                if rec["birth_creator_share_pct"] > 5:
                    reasons.append(f"T3_creator_holds_{rec['birth_creator_share_pct']:.1f}%_>5%")
                if str(g.get("honeypot_with_same_creator")) == "1":
                    reasons.append("T3_honeypot_with_same_creator")
                if copycat:
                    reasons.append("T4_duplicate_ticker_copycat")
                if reasons:
                    rec["verdict"] = "BLOCK"
                    rec["verdict_reason"] = reasons[0]
                    rec["all_block_reasons"] = reasons
                else:
                    rec["verdict"] = "PASS"
                    rec["verdict_reason"] = None
                rec["confidence"] = "high" if not truncated and rec["birth_transfers_to_30min"] < 1000 else ("medium" if not truncated else "low")
            results.append(rec)
            print(f"[{i}/30] {name}: {rec.get('verdict')} {rec.get('verdict_reason')} top1={rec.get('birth_top1_pct')}% holders={rec.get('birth_holder_count')} conf={rec.get('confidence')}")
        except Exception as e:
            rec["error"] = str(e)
            rec["verdict"] = "UNKNOWN"
            results.append(rec)
            print(f"[{i}/30] {name}: ERROR {e}")
        json.dump({"results": results}, open(OUT, "w"), indent=1)

    print("\n=== SUMMARY ===")
    vs = [r.get("verdict") for r in results]
    print(f"PASS: {vs.count('PASS')}  BLOCK: {vs.count('BLOCK')}  UNKNOWN: {vs.count('UNKNOWN')}")
    from collections import Counter
    print("block reasons:", Counter(r.get("verdict_reason") for r in results if r.get("verdict") == "BLOCK"))
    print("birth Top1% distribution:", sorted([r.get("birth_top1_pct") for r in results if r.get("birth_top1_pct") is not None]))

if __name__ == "__main__":
    main()
