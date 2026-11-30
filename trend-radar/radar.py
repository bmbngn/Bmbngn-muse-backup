#!/usr/bin/env python3
"""Trend radar — paper-trade OLDER trending memes on BSC + Robinhood.

Why this exists: the launch scanner only watches pools 5-30 minutes old.
Older memes DO print (e.g. TEXEL +431% in 24h at 17 days old, JIMMY +413%
on Solana) but the scanner never looks at them. This radar watches
GeckoTerminal TRENDING pools instead — tokens already moving, hours to
days old — and paper-trades the ones still early in their move.

Paper only. Separate bankroll mirror from the launch scanner
(radar-state.json, starts $0.41) so the two systems are measured apart.
Never a real trade, never import a wallet.

Entry gates v1 (tunable, see README.md):
  age 30 min - 30 days, FDV $100k-$5M, 24h change +20%..+1000%,
  1h change > -2% (not dumping right now), 24h volume > $50k,
  24h buys > sells, reserve > $10k, GoPlus-lite pass
  (not honeypot, buy/sell tax <= 3%, top holder <= 15% when data present).
Exits: stop -30%, TP1 2x sell 50%, TP2 3x sell 25%, rest rides to
-50% from peak / liquidity < $5k / pair gone. Stall: no new high
for 120 min while below 1.2x entry -> close.
Sizing mirrors the launch scanner: 40% of equity below $1, $0.05 floor,
$0.05 gas spare, deployed <= 80%. Max 2 open positions.
Brakes: pause entries after 2 consecutive losses; killswitch (no new
entries) when equity < $0.10 — John decides any reset.
"""
import json, os, sys, time, urllib.request
from datetime import datetime, timezone, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(HERE, "radar-state.json")
LOG_FILE = os.path.join(HERE, "radar-trades.jsonl")
SNAP_FILE = os.path.join(HERE, "radar-snapshots.jsonl")

NETWORKS = ["bsc", "robinhood"]
CHAIN_ID = {"bsc": 56, "robinhood": 4663}
START_EQUITY = 0.41
MAX_OPEN = 2
COOLDOWN_SECS = 24 * 3600          # re-enter same pool only after 24h
MAX_AGE_DAYS = 30
MIN_FDV, MAX_FDV = 100_000, 5_000_000
MIN_VOL24 = 50_000
MIN_RESERVE = 10_000

def now_utc():
    return datetime.now(timezone.utc)

def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")

def fetch_json(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)

def log(event):
    event["ts_utc"] = iso(now_utc())
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(event) + "\n")
    return event

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE) as f:
            return json.load(f)
    return {"equity_paper_usd": START_EQUITY, "cash_paper_usd": START_EQUITY,
            "positions": {}, "seen": {}, "cooldown": {}, "consec_losses": 0,
            "killswitch": False, "trades_today": {}}

def save_state(st):
    with open(STATE_FILE, "w") as f:
        json.dump(st, f, indent=1)

def parse_pool(p, network):
    a = p.get("attributes", {}) or {}
    rel = p.get("relationships", {}) or {}
    base = (rel.get("base_token", {}) or {}).get("data", {}) or {}
    tok_id = base.get("id", "") or ""
    token = tok_id.split("_", 1)[1] if "_" in tok_id else tok_id
    created = a.get("pool_created_at")
    try:
        age_min = (now_utc() - datetime.strptime(created, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)).total_seconds() / 60
    except Exception:
        age_min = 999999
    tx = (a.get("transactions", {}) or {}).get("h24", {}) or {}
    chg = a.get("price_change_percentage", {}) or {}
    vol = a.get("volume_usd", {}) or {}
    try:
        price = float(a.get("base_token_price_usd") or 0)
    except Exception:
        price = 0.0
    return {"network": network, "pool": f"{network}_{a.get('address','')}",
            "pool_address": a.get("address", ""), "token": token.lower(),
            "name": a.get("name", "?"), "price": price,
            "fdv": float(a.get("fdv_usd") or 0), "reserve": float(a.get("reserve_in_usd") or a.get("reserve_usd") or 0),
            "vol24": float(vol.get("h24") or 0), "chg_h1": _f(chg.get("h1")),
            "chg_h6": _f(chg.get("h6")), "chg_h24": _f(chg.get("h24")),
            "buys24": int(tx.get("buys") or 0), "sells24": int(tx.get("sells") or 0),
            "age_min": age_min, "created": created}

def _f(v):
    try:
        return float(v)
    except Exception:
        return 0.0

def fetch_trending(network, pages=(1, 2)):
    out = []
    for pg in pages:
        try:
            d = fetch_json(f"https://api.geckoterminal.com/api/v2/networks/{network}/trending_pools?page={pg}")
            for p in d.get("data", []):
                out.append(parse_pool(p, network))
        except Exception as e:
            print(f"  ! trending {network} p{pg} failed: {e}")
    return out

def fetch_pool(network, pool_address):
    d = fetch_json(f"https://api.geckoterminal.com/api/v2/networks/{network}/pools/{pool_address}")
    return parse_pool(d.get("data", {}), network)

def goplus_lite(row):
    """Returns (ok, reasons). Fail-closed on BSC when no data; warn-only on Robinhood."""
    chain = CHAIN_ID[row["network"]]
    try:
        data = fetch_json(f"https://api.gopluslabs.io/api/v1/token_security/{chain}?contract_addresses={row['token']}", timeout=15)
    except Exception as e:
        return (False, [f"goplus_fetch_error"]) if row["network"] == "bsc" else (True, [f"goplus_error_warn:{e}"])
    res = (data.get("result") or {}).get(row["token"]) or (data.get("result") or {}).get(row["token"].lower())
    if not res:
        return (False, ["goplus_no_data"]) if row["network"] == "bsc" else (True, ["goplus_no_data_warn"])
    reasons = []
    if str(res.get("is_honeypot")) == "1":
        reasons.append("honeypot")
    for k in ("buy_tax", "sell_tax"):
        try:
            if float(res.get(k) or 0) > 0.03:
                reasons.append(f"{k}_{res.get(k)}")
        except Exception:
            pass
    holders = res.get("holders") or []
    if holders:
        try:
            top = max(float(h.get("percent") or 0) for h in holders if isinstance(h, dict))
            if top > 0.15:
                reasons.append(f"top_holder_{top:.2%}")
        except Exception:
            pass
    return (not reasons, reasons)

def entry_gates(row):
    reasons = []
    if row["age_min"] < 30:
        reasons.append("too_young_scanner_territory")
    if row["age_min"] > MAX_AGE_DAYS * 1440:
        reasons.append(f"too_old_{row['age_min']/1440:.1f}d")
    if not (MIN_FDV <= row["fdv"] <= MAX_FDV):
        reasons.append(f"fdv_{row['fdv']:,.0f}")
    if not (20 <= row["chg_h24"] <= 1000):
        reasons.append(f"chg24_{row['chg_h24']:.1f}%")
    if row["chg_h1"] <= -2:
        reasons.append(f"chg1h_{row['chg_h1']:.1f}%_dumping")
    if row["vol24"] < MIN_VOL24:
        reasons.append(f"vol24_{row['vol24']:,.0f}")
    if row["buys24"] <= row["sells24"]:
        reasons.append(f"buys{row['buys24']}<=sells{row['sells24']}")
    if row["reserve"] < MIN_RESERVE:
        reasons.append(f"reserve_{row['reserve']:,.0f}")
    if row["price"] <= 0:
        reasons.append("no_price")
    return reasons

def stake_size(st):
    eq = st["equity_paper_usd"]
    pct = 0.40 if eq < 1 else 0.25 if eq < 5 else 0.15 if eq < 20 else 0.10
    stake = max(0.05, eq * pct)
    avail = st["cash_paper_usd"] - 0.05  # gas spare
    return min(stake, max(0.0, avail))

def main():
    st = load_state()
    st.setdefault("seen", {}); st.setdefault("positions", {}); st.setdefault("cooldown", {})
    now = now_utc()
    print(f"== trend radar {iso(now)} | equity ${st['equity_paper_usd']:.4f} cash ${st['cash_paper_usd']:.4f} open {len(st['positions'])}")
    # 1. fetch trending per chain
    trending = []
    for net in NETWORKS:
        rows = fetch_trending(net)
        trending += rows
        print(f"  {net}: {len(rows)} trending pools")
    # snapshot for later learning (which trending tokens printed vs died)
    with open(SNAP_FILE, "a") as f:
        for r in trending:
            f.write(json.dumps({"ts": iso(now), **{k: r[k] for k in ("network","pool","name","price","fdv","reserve","vol24","chg_h1","chg_h6","chg_h24","buys24","sells24","age_min")}}) + "\n")
    # 2. update open positions by direct pool fetch
    for key, pos in list(st["positions"].items()):
        try:
            cur = fetch_pool(pos["network"], pos["pool_address"])
        except Exception as e:
            print(f"  ! position {pos['name']} fetch failed: {e}")
            continue
        if cur["price"] <= 0:
            print(f"  ! {pos['name']} pair gone/price 0")
            close(st, key, pos, cur["price"], "pair_gone")
            continue
        mult = cur["price"] / pos["entry_price"] if pos["entry_price"] else 0
        pos["peak_mult"] = max(pos.get("peak_mult", mult), mult)
        pos["last_price"] = cur["price"]
        # exits
        if mult <= 0.70:
            close(st, key, pos, cur["price"], f"stop_-30%_x{mult:.2f}")
        elif mult <= pos.get("peak_mult", mult) * 0.5 and pos.get("peak_mult", 0) >= 2:
            close(st, key, pos, cur["price"], f"top_fall_-50%_from_peak_x{pos['peak_mult']:.2f}")
        elif cur["reserve"] < 5000:
            close(st, key, pos, cur["price"], "liquidity_collapse")
        else:
            # tier sells
            if mult >= 3 and not pos.get("tp2_done"):
                sell_part(st, key, pos, cur["price"], 0.25, "TP2_3x")
            elif mult >= 2 and not pos.get("tp1_done"):
                sell_part(st, key, pos, cur["price"], 0.50, "TP1_2x")
            elif mult < 1.2 and (now - datetime.strptime(pos["last_high_ts"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)).total_seconds() > 120*60:
                close(st, key, pos, cur["price"], "stall_120m_no_new_high")
            if mult > pos.get("last_high_mult", 0):
                pos["last_high_mult"] = mult
                pos["last_high_ts"] = iso(now)
            print(f"  HOLD {pos['name']} x{mult:.2f} peak x{pos['peak_mult']:.2f} fdv ${cur['fdv']:,.0f}")
    # 3. entries
    entries_paused = st["equity_paper_usd"] < 0.10 or st.get("consec_losses", 0) >= 2
    if entries_paused:
        print(f"  entries paused: equity ${st['equity_paper_usd']:.4f} consec_losses {st.get('consec_losses',0)}")
    new_names = []
    for r in sorted(trending, key=lambda x: -x["chg_h24"]):
        key = r["pool"]
        first = st["seen"].get(key)
        if not first:
            st["seen"][key] = iso(now)
            new_names.append(r["name"])
        if key in st["positions"]:
            continue
        if key in st["cooldown"]:
            cd = st["cooldown"].get(key)
            if cd and (now - datetime.strptime(cd, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)).total_seconds() < COOLDOWN_SECS:
                continue
            st["cooldown"].pop(key, None)
        if len(st["positions"]) >= MAX_OPEN or entries_paused:
            continue
        fails = entry_gates(r)
        if fails:
            continue
        ok, gp = goplus_lite(r)
        if not ok:
            log({"type": "RADAR_BLOCKED_GOPLUS", "pool": key, "name": r["name"], "network": r["network"], "reasons": gp})
            print(f"  BLOCK {r['name']} goplus {gp}")
            continue
        stake = stake_size(st)
        if stake < 0.05:
            print("  ! stake below floor, no cash")
            break
        st["cash_paper_usd"] -= stake
        st["positions"][key] = {"network": r["network"], "pool_address": r["pool_address"],
            "name": r["name"], "token": r["token"], "entry_price": r["price"],
            "entry_fdv": r["fdv"], "stake_usd": round(stake, 4), "remaining": round(stake, 4),
            "entry_ts": iso(now), "peak_mult": 1.0, "last_high_mult": 1.0,
            "last_high_ts": iso(now), "last_price": r["price"], "tp1_done": False, "tp2_done": False}
        log({"type": "RADAR_ENTRY", "pool": key, "name": r["name"], "network": r["network"],
             "entry_price": r["price"], "entry_fdv": r["fdv"], "stake_usd": round(stake, 4),
             "chg_h24": r["chg_h24"], "chg_h1": r["chg_h1"], "age_min": round(r["age_min"], 1),
             "goplus_notes": gp})
        print(f"  ENTRY {r['name']} {r['network']} fdv ${r['fdv']:,.0f} 24h {r['chg_h24']:.0f}% 1h {r['chg_h1']:.1f}% age {r['age_min']/60:.1f}h stake ${stake:.4f} @ ${r['price']}")
    if new_names:
        print(f"  new on trending since last run: {', '.join(new_names[:10])}")
    st["equity_paper_usd"] = round(st["cash_paper_usd"] + sum(p["remaining"] * (p.get("last_price", p["entry_price"]) / p["entry_price"]) for p in st["positions"].values()), 4)
    save_state(st)
    print(f"== done equity ${st['equity_paper_usd']:.4f} open {len(st['positions'])}")

def sell_part(st, key, pos, price, frac, why):
    proceeds = pos["remaining"] * frac * (price / pos["entry_price"])
    pos["remaining"] = round(pos["remaining"] * (1 - frac), 4)
    st["cash_paper_usd"] = round(st["cash_paper_usd"] + proceeds, 4)
    if why.startswith("TP1"):
        pos["tp1_done"] = True
    if why.startswith("TP2"):
        pos["tp2_done"] = True
    log({"type": "RADAR_SELL", "pool": key, "name": pos["name"], "reason": why,
         "price": price, "proceeds_usd": round(proceeds, 4), "remaining_usd": pos["remaining"]})
    print(f"  SELL {pos['name']} {why} +${proceeds:.4f} remaining ${pos['remaining']:.4f}")

def close(st, key, pos, price, why):
    entry = pos["entry_price"]
    proceeds = pos["remaining"] * (price / entry) if price and entry else 0
    pnl = proceeds - pos["stake_usd"]
    st["cash_paper_usd"] = round(st["cash_paper_usd"] + proceeds, 4)
    st["positions"].pop(key, None)
    st["cooldown"][key] = iso(now_utc())
    if pnl < 0:
        st["consec_losses"] = st.get("consec_losses", 0) + 1
    else:
        st["consec_losses"] = 0
    log({"type": "RADAR_CLOSE", "pool": key, "name": pos["name"], "reason": why,
         "pnl_usd": round(pnl, 4), "entry_price": entry, "exit_price": price,
         "stake_usd": pos["stake_usd"]})
    print(f"  CLOSE {pos['name']} {why} pnl ${pnl:+.4f}")

if __name__ == "__main__":
    main()
