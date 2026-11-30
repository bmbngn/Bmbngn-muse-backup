#!/usr/bin/env python3
"""Recompute birth-test verdicts under the CURRENT live rules.

Two corrections vs birth_test.py v2:
1. Top1 EXCLUSIONS (applied live 2026-11-23 21:07 WIB, John approved):
   _blockscout_top1 now picks the top holder AFTER excluding the burn/dead
   addresses, the Uniswap V4 PoolManager, and the token's own pool contract.
   The 50% line is unchanged — measurement correction, not loosening.
   v2 verdicts used the raw top holder, so several BLOCKs may flip.
2. Denominator: Top1% and creator share are now computed vs MINTED supply
   (sum of mint transfers from 0x0 up to pool creation + 30 min), not vs
   CURRENT total supply (which is distorted by later burns, e.g. PONS 33%
   burned, VOLT 70% burned, and later mints, e.g. FABLES mintable).

Reads birth-test-top30.json, re-fetches each token's transfer window
(stored first_block -> pool creation + 1800s), rewrites verdict fields.
"""
import sys, json, time
from collections import defaultdict
sys.path.insert(0, "/home/hatch/workspace/paper-scanner")
from birth_test import token_holdings_at, bs_fetch, bs_sleep
from datetime import datetime, timezone

BASE = "/home/hatch/workspace/paper-scanner"
OUT = f"{BASE}/birth-test-top30.json"
POOL_MANAGER = "0x8366a39cc670b4001a1121b8f6a443a643e40951"
DEAD = "0x000000000000000000000000000000000000dead"
ZERO = "0x0000000000000000000000000000000000000000"

def parse_utc(s):
    return int(datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp())

def main():
    data = json.load(open(OUT))
    results = data["results"]
    for rec in results:
        addr = rec["address"]
        name = rec["name"]
        if rec.get("verdict") == "UNKNOWN" and not rec.get("birth_block"):
            print(f"{name}: skip, no birth block")
            continue
        try:
            created = parse_utc(rec["pool_created_utc"])
            first_block = rec["birth_block"]
            txs, truncated = token_holdings_at(addr, first_block, created + 1800)
            minted = sum(int(t.get("value") or 0) for t in txs
                         if t.get("from", "").lower() == ZERO)
            bal = defaultdict(int)
            for t in txs:
                v = int(t.get("value") or 0)
                bal[t["from"].lower()] -= v
                bal[t["to"].lower()] += v
            pos = {a: v for a, v in bal.items() if v > 0}
            rec["birth_transfers_to_30min"] = len(txs)
            rec["transfers_truncated"] = truncated
            rec["minted_to_30min"] = minted
            rec["birth_holder_count"] = len(pos)
            denom = minted if minted else sum(pos.values())
            rec["top1_denominator"] = "minted_to_30min" if minted else "sum_positive_nets"
            # exclusions: burn/dead, PoolManager, own pool contract
            pair = (rec.get("pair_address") or "").lower()
            excluded = {DEAD, ZERO, POOL_MANAGER}
            if pair:
                excluded.add(pair)
            rec["top1_excluded_addresses"] = sorted(excluded)
            cand = [(a, v) for a, v in pos.items() if a not in excluded]
            # is_contract map from current holders list (proxy for birth)
            holders = bs_fetch(f"https://api.blockscout.com/4663/api/v2/tokens/{addr}/holders?page_size=100")
            bs_sleep()
            ic_map = {}
            for it in holders.get("items", []) or []:
                h = (it.get("address", {}).get("hash") or "").lower()
                ic_map[h] = bool(it["address"].get("is_contract"))
            if not cand:
                rec["birth_top1_pct"] = 0.0
                rec["birth_top1_pct_minted"] = 0.0
                rec["birth_top1_address"] = None
                rec["birth_top1_is_contract_now"] = None
                rec["birth_top1_excluded_reason"] = "all holders excluded (pool/burn/poolmanager only)"
            else:
                top_addr, top_val = max(cand, key=lambda x: x[1])
                rec["birth_top1_address"] = top_addr
                rec["birth_top1_pct_minted"] = round(top_val / denom * 100, 2) if denom else 0.0
                rec["birth_top1_pct"] = rec["birth_top1_pct_minted"]  # canonical: vs minted
                rec["birth_top1_is_contract_now"] = ic_map.get(top_addr)
                rec["birth_top1_is_pool"] = top_addr == pair
                rec["birth_top1_is_poolmanager"] = top_addr == POOL_MANAGER
                rec["birth_top1_is_burn"] = top_addr in (DEAD, ZERO)
                top5 = sorted(cand, key=lambda x: -x[1])[:5]
                rec["birth_top5"] = [{"address": a, "pct": round(v / denom * 100, 2),
                                      "excluded": False} for a, v in top5]
            # raw (unexcluded) top1 for comparison
            if pos:
                ra, rv = max(pos.items(), key=lambda x: x[1])
                rec["birth_top1_raw_pct"] = round(rv / denom * 100, 2) if denom else 0.0
                rec["birth_top1_raw_address"] = ra
            # creator share vs minted
            g = rec.get("goplus_now", {})
            creator = (g.get("creator") or "").lower()
            rec["birth_creator_share_pct"] = round(pos.get(creator, 0) / denom * 100, 2) if denom and creator else 0.0
            # re-derive verdict under CURRENT rules (same order as stage2_check)
            reasons = []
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
            if rec.get("birth_top1_pct") is not None and rec["birth_top1_pct"] > 50:
                reasons.append(f"T2_blockscout_Top1_{rec['birth_top1_pct']:.1f}%_>50%_excl")
            ic = rec.get("birth_top1_is_contract_now")
            if ic is False and (rec.get("birth_top1_pct") or 0) > 15:
                reasons.append(f"T2_Top1_{rec['birth_top1_pct']:.1f}%_>15%_EOA")
            if rec["birth_creator_share_pct"] > 5:
                reasons.append(f"T3_creator_holds_{rec['birth_creator_share_pct']:.1f}%_>5%")
            if str(g.get("honeypot_with_same_creator")) == "1":
                reasons.append("T3_honeypot_with_same_creator")
            if rec.get("copycat_older_bigger_at_birth"):
                reasons.append("T4_duplicate_ticker_copycat")
            old_verdict, old_reason = rec.get("verdict"), rec.get("verdict_reason")
            if not pos:
                rec["verdict"] = "UNKNOWN"
                rec["verdict_reason"] = "no transfers in first 30 min window"
            elif reasons:
                rec["verdict"] = "BLOCK"
                rec["verdict_reason"] = reasons[0]
                rec["all_block_reasons"] = reasons
            else:
                rec["verdict"] = "PASS"
                rec["verdict_reason"] = None
                rec.pop("all_block_reasons", None)
            rec["verdict_v2_raw_top1"] = f"{old_verdict} {old_reason}"
            rec["confidence"] = "high" if not truncated else "medium"
            print(f"{name}: {rec['verdict']} {rec.get('verdict_reason')} "
                  f"top1excl={rec.get('birth_top1_pct')}% raw={rec.get('birth_top1_raw_pct')}% "
                  f"holders={rec['birth_holder_count']} (was {old_verdict} {old_reason})")
        except Exception as e:
            rec["recompute_error"] = str(e)
            print(f"{name}: RECOMPUTE ERROR {e}")
        json.dump({"results": results}, open(OUT, "w"), indent=1)

    vs = [r.get("verdict") for r in results]
    print(f"\nPASS: {vs.count('PASS')}  BLOCK: {vs.count('BLOCK')}  UNKNOWN: {vs.count('UNKNOWN')}")
    from collections import Counter
    print("block reasons:", Counter(r.get("verdict_reason") for r in results if r.get("verdict") == "BLOCK"))
    flipped = [r for r in results if r.get("verdict_v2_raw_top1", "").split(" ")[0] != r.get("verdict")]
    print("flipped vs v2:", [(r["name"], r.get("verdict_v2_raw_top1"), "->", r["verdict"]) for r in flipped])

if __name__ == "__main__":
    main()
