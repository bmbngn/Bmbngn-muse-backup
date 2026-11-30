#!/usr/bin/env python3
"""
Paper trade engine — BSC + Robinhood only, PAPER ONLY, no wallet, no keys, no real trade.
Built 2026-11-22. Final vision (John, 2026-11-22): fully automated scan -> trade ->
tiered exit -> repeat, no manual permission. THIS PHASE IS PAPER ONLY.
Real auto-trade is NOT enabled here, and must not be enabled by editing this file alone —
it needs John's explicit go-ahead in chat, after the paper phase proves itself.

Paper rules — REVISED 2026-11-22 07:22 WIB (John):
  Bankroll (paper, mirrors real scratch wallet): starts $0.41 total.
  Cash accounting is real: cash -= stake on entry, cash += realised on every sell.
  After the 太岁 rug (-$0.18) cash = $0.10 free, equity = $0.23 (ATLAS $0.13 still open).
  A rug does NOT wipe the day — the BSC slot reopens as soon as cash allows.
  NO daily trade cap (the old max 2/day was counterproductive: capital recycles
  after an exit, so a closed slot should reopen immediately).
  Brake instead: pause entries after 2 consecutive losing trades, or 3 losing
  trades in one WIB day — that stops a rug streak, not a winning recycle.
  Daily decay (John 2026-11-23, option B): consecutive_losses also clears at
  the start of a new WIB day — the old rule only cleared on a winning close,
  so with no open positions the brake could never lift (stuck Nov 23 after
  CUMROCKET + Grokbot, equity $0.1476).
  Stake sizing scales DOWN as capital grows, so we trade MORE coins, smaller:
    equity <$1:    40% per trade, max 2 concurrent, max 1 per chain
    equity $1-$5:  25% per trade, max 4 concurrent, max 2 per chain
    equity $5-$20: 15% per trade, max 5 concurrent, max 3 per chain
    equity >=$20:  10% per trade, max 6 concurrent, max 3 per chain
  Stake = pct * equity, floor $0.05, never more than cash - $0.05 gas spare,
  total deployed <= 80% of equity. At $0.41 that was $0.18 BSC / $0.13 RH (full-on,
  because capital was tiny); at $10 that is $1.00 spread over up to 6 coins.
  Entry: scanner v2 CATCH only (age 5-30 min, liq $10-300k, MC $20-500k,
  vol h1 >$500, buys >=10 and >1.3x sells, price h1 +20% to +300%, no scam blocks)
  + GoPlus stage-2 (see stage2_check).

Tiered exit — cascading, as John described, ADAPTIVE to how late the entry is
(John, 2026-11-22 08:36 WIB): the fixed 2.0x/3.5x assumed the run starts at
entry, but entry is already +20% to +300% in the last hour, so a 2x from entry
can be 4-5x from the pre-pump origin — close to the typical 3-5x top, and a
coin can top out before we ever touch break-even. So tiers are set from the
entry h1 pump (price_change_h1_pct, stored on the position at open):
  origin multiple at entry = 1 + h1/100; expected top ~4x from origin, so the
  remaining run from entry is ~4 / (1 + h1/100).
  EARLY  h1 < 75%:  T1 2.0x sell 50%, T2 3.5x sell 25%, rest 25% T3.
     (origin <1.75x, remaining top >2.3x — the classic tiers still fit.)
  MID    h1 75-150%: T1.5 1.5x sell 25%, T1 2.0x sell 25%, T2 2.5x sell 25%,
     rest 25% T3. (origin 1.75-2.5x, remaining top 1.6-2.3x.)
  LATE   h1 >= 150%: T1.5 1.3x sell 35%, T1 1.6x sell 30%, T2 2.0x sell 15%,
     rest 20% T3. (origin 2.5-4x, remaining top only 1.0-1.6x — bank early.)
  Recovery check: early 50%*2x = 100% of stake; mid 25%*1.5 + 25%*2x = 87.5%
  by T1, 150% if T2 also hits; late 35%*1.3 + 30%*1.6 = 93.5% by T1.
  ATLAS (peak 2.75x, T2 3.5x never hit, total +$0.001) would have banked
  T1.5+T1+T2 in the mid band: $0.195 on $0.13, +$0.065, instead of $0.131.
  T3 CONFIRMED TOP / DOWNROUTE ONLY:
     AVERAGE COIN: sell 100% of what remains (25%) when the top is confirmed:
     price falls -40% from peak AND buys < sells in the latest poll,
     OR price falls -50% from peak (either condition).
     "100% sure top" is operationalised as this rule — no signal is literally 100%.
     BIG-MEME DNA COIN (John, 2026-11-22): do NOT sell 100% at T3.
     Sell 15%, keep 10% as a moonbag for the next ATH.
     Moonbag exits only on: fall -70% from peak, or stop -40% from entry,
     or liquidity collapse (<$5k) / no-pair.
  DNA = next-big-meme signals, from Nov 1-21 survivors (CASHCAT $38-50M, PONS $50M,
  AI $14-16M, Claude $10.2M, HOOKR $8.5M, BNCB/JAGENT): peak MC >=$1M, liq >=$200k,
  vol h1 >=$500k, age >=120 min at peak, buyers still >1.5x sellers after the peak,
  peak >=5x. Score >=3 = DNA in code. Holders/Top10/social are NOT in GeckoTerminal,
  so a stage-2 Dexscreener/manual check can override the code score.
  STOP: -40% from entry MC, sell all remaining (moonbag included).
  STALL: no new high for 30 min AND price < 1.2x entry, sell all remaining (not moonbag).

State: ~/workspace/paper-scanner/paper-state.json (positions, trades today, seen pools)
Log:   ~/workspace/paper-scanner/paper-trades.jsonl (one JSON event per line)
Last poll: ~/workspace/paper-scanner/last-scan-v2.json (from scan_v2.poll_once)

Usage:
  python3 paper_trade.py --poll-once   # one 60s-cycle poll, open/track/exit paper positions
  python3 paper_trade.py --test       # simulated price path, checks T1/T2/T3/stop
  python3 paper_trade.py --live 60    # loop, paper only
"""
import json, os, datetime, time, argparse, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scan_v2 import fetch_new_pools, parse_pool, evaluate, NETWORKS

BASE = os.path.dirname(os.path.abspath(__file__))
STATE_PATH = os.path.join(BASE, "paper-state.json")
LOG_PATH = os.path.join(BASE, "paper-trades.jsonl")

GAS_SPARE = 0.05
# Gas model, John 2026-11-26: every buy/sell deducts that minute's gas, so
# paper P&L is closer to real trading. Units from the 2026-11-24 real swap
# test: BSC PancakeSwap V2 swap 111,356 gas, approve 46,218 (both from
# receipts); Robinhood V4 swap 143,284-149,648 gas. The Robinhood approve
# pair (token approve + Permit2) is an estimate at 100,000 gas — the public
# RPC 403s eth_getTransactionReceipt, so no receipt to measure it from.
# Gas price is fetched live (eth_gasPrice) at trade time; native price from
# CoinGecko, cached per run. Both fall back to measured values and never
# block a trade on a fetch failure.
GAS_SWAP_UNITS = {"bsc": 120000, "robinhood": 150000}
GAS_APPROVE_UNITS = {"bsc": 50000, "robinhood": 100000}
RPC_URL = {"bsc": "https://bsc-dataseed.binance.org/",
           "robinhood": "https://rpc.mainnet.chain.robinhood.com"}
NATIVE_COINGECKO_ID = {"bsc": "binancecoin", "robinhood": "ethereum"}
GAS_PRICE_FALLBACK_GWEI = {"bsc": 0.05, "robinhood": 0.02}  # 2026-11-24 test
NATIVE_PRICE_FALLBACK_USD = {"bsc": 559.0, "robinhood": 1700.0}  # 2026-11-26 CoinGecko
_gas_cache = {}
# Delayed entry recheck + kill-switch, John 2026-11-22 09:28 WIB ("do as you deem best").
# Paper was down 66% ($0.41 -> $0.1387) with 2 of 3 closed trades rugged to $0:
# exits cannot save a rug (it collapses between 60s polls), only the pre-entry
# check can — and GoPlus data is missing at 5 min old on Robinhood, where every
# entry happened. So a CATCH no longer buys at once: it goes PENDING for 10 min,
# then stage-2 is re-run on FRESH GoPlus data (which fills in over time — ATLAS
# proved it). Kill-switch: entries pause if equity < $0.10, until it recovers.
RECHECK_DELAY_MIN = 10
RECHECK_EXPIRE_MIN = 30
RECHECK_MAX_MC_X = 2.5   # ran >2.5x from catch while waiting: too late, skip
RECHECK_MIN_MC_X = 0.6   # dumped >40% from catch while waiting: dead/dying, skip
KILLSWITCH_EQUITY_FLOOR = 0.10

def entries_paused(state, day):
    """Entry brake: loss-based (existing) + kill-switch equity floor (new).
    Returns (paused, reason). Open positions keep tracking either way."""
    if state.get("consecutive_losses", 0) >= 2:
        return True, "brake_2_consecutive_losses"
    if state.get("losses_today", {}).get(day, 0) >= 3:
        return True, "brake_3_losses_today"
    if state.get("equity_paper_usd", 0.41) < KILLSWITCH_EQUITY_FLOOR:
        return True, f"killswitch_equity_${state.get('equity_paper_usd', 0):.4f}_<_${KILLSWITCH_EQUITY_FLOOR}"
    return False, ""

def apply_daily_decay(state, day):
    """Daily decay for the consecutive-loss brake (John 2026-11-23, option B):
    the 2-loss brake only cleared on a winning close, so with no open
    positions and entries paused it could never lift — the Nov 23 stuck state
    (CUMROCKET + Grokbot, equity $0.1476, brake on, nothing to win with).
    Now consecutive_losses also clears at the start of a new WIB day,
    matching the 3-losses-a-day brake. Returns True if it cleared a
    non-zero streak."""
    if state.get("consec_day") != day:
        cleared = state.get("consecutive_losses", 0) > 0
        state["consecutive_losses"] = 0
        state["consec_day"] = day
        return cleared
    return False

def recheck_decision(catch_mc, fresh_mc, fresh_reserve):
    """Pure decision for a pending entry at recheck time, no API calls."""
    if fresh_reserve < 5000:
        return "no_liq"
    if fresh_mc < RECHECK_MIN_MC_X * catch_mc:
        return "dead_dumped"
    if fresh_mc > RECHECK_MAX_MC_X * catch_mc:
        return "ran_away"
    return "enter"

def stake_tier(equity):
    if equity >= 20:
        return 0.10, 6, 3
    if equity >= 5:
        return 0.15, 5, 3
    if equity >= 1:
        return 0.25, 4, 2
    return 0.40, 2, 1

def stake_for(state):
    equity = state.get("equity_paper_usd", state.get("bankroll_paper_usd", 0.41))
    pct, _, _ = stake_tier(equity)
    stake = max(0.05, pct * equity)
    stake = min(stake, state.get("cash_paper_usd", 0.41) - GAS_SPARE)
    return round(stake, 4) if stake >= 0.05 else 0.0

def equity_of(state):
    cash = state.get("cash_paper_usd", 0.41)
    total = cash
    for pos in state.get("positions", {}).values():
        x = pos.get("peak_x", 1.0)
        # use last known price multiple if stored, else peak is an overestimate — use entry value
        total += pos["stake_usd"] * pos["remaining_pct"] / 100.0
    return round(total, 4)

def now_utc():
    return datetime.datetime.now(datetime.timezone.utc)

def wib_day(dt):
    return (dt + datetime.timedelta(hours=7)).strftime("%Y-%m-%d")

def load_state():
    if os.path.exists(STATE_PATH):
        with open(STATE_PATH) as f:
            s = json.load(f)
        # migrate old positions keyed by network -> keyed by pool id
        if s.get("positions") and all(k in ("bsc", "robinhood") for k in s["positions"].keys()):
            s["positions"] = {v["pool"]: v for v in s["positions"].values()}
        s.setdefault("cash_paper_usd", 0.41)
        s.setdefault("equity_paper_usd", s.get("bankroll_paper_usd", 0.41))
        s.setdefault("consecutive_losses", 0)
        s.setdefault("consec_day", None)
        s.setdefault("losses_today", {})
        s.setdefault("blocked_pools", {})
        s.setdefault("pending_entries", {})
        return s
    return {"bankroll_paper_usd": 0.41, "cash_paper_usd": 0.41, "equity_paper_usd": 0.41,
            "positions": {}, "trades_today": {}, "losses_today": {}, "consecutive_losses": 0,
            "seen_pools": {}, "events": [], "blocked_pools": {}, "pending_entries": {}}

BLOCKED_COOLDOWN_SECS = 1800  # 30 min: a blocked pool is not re-checked (no GoPlus
# call, no log spam) until the cooldown expires. Holder/LP facts barely move in
# minutes, and a CATCH that stays a CATCH would otherwise re-run stage-2 every
# 60s poll — 2026-11-22 07:38-07:45 WIB the same pool was blocked 8 times in
# 8 minutes, 8 GoPlus calls + 8 log events for one verdict.

# Permanent blocked-dev list, John 2026-11-22 11:26 WIB ("build the permanent
# dev list"). A 30-min pool cache stops re-checking the same token, but a rug
# dev just launches the next token — the list blocks the DEV, permanently, on
# any future token. Scoped to HARD rug reasons only (see DEV_HARD_PREFIXES):
# honeypot/blacklist/tax, Top1/LP/holder-count, creator-holds, serial nonce.
# NOT recorded for soft/timing reasons: no-data fail-closed, duplicate ticker,
# no-pair/liq, fetch errors. File is human-readable so a bad entry can be
# removed by hand. Seeded with the three proven rug devs: 太岁 creator
# (Top1 100%), STONKS creator (100% LP unlocked), Hater dev (1,634 launches,
# 0.86% migrated). Limit, honest: the creator comes from GoPlus, so if GoPlus
# returns no data at all the dev is unknown and the list cannot help — it
# closes the case where GoPlus returns a creator but no holders/LP (the ATLAS
# pattern), not the case where it returns nothing.
BLOCKED_DEVS_PATH = os.path.join(BASE, "blocked-devs.json")
DEV_HARD_PREFIXES = ("T1_honeypot", "T1_blacklisted", "T1_tax_", "T2_Top1_",
                     "T2_holder_count_", "T2_LP_>90%", "T3_honeypot_with_same_creator",
                     "T3_creator_holds_", "T3b_nonce_")
_LAST_STAGE2_CREATOR = None  # creator seen by the most recent stage2_check call

def load_blocked_devs():
    try:
        with open(BLOCKED_DEVS_PATH) as f:
            return json.load(f)
    except Exception:
        return {}

def save_blocked_devs(devs):
    with open(BLOCKED_DEVS_PATH, "w") as f:
        json.dump(devs, f, indent=2)

def is_hard_dev_reason(reason):
    return any((reason or "").startswith(p) for p in DEV_HARD_PREFIXES)

def _structural_pardon(result, row):
    """Pardon a listed dev's token ONLY if its structure disables the rug:
    LP locked or top LP holder <50%, Top1 <10%, >=50 holders, no honeypot /
    blacklist, tax <=3%, and on BSC creator <5%. Missing data = no pardon.
    Returns (pardoned, list of checks passed)."""
    lp = result.get("lp_holders") or []
    if not lp:
        return False, []
    top_lp = lp[0]
    try:
        lp_pct = float(top_lp.get("percent") or 0)
    except Exception:
        return False, []
    if not (top_lp.get("is_locked") or lp_pct < 0.50):
        return False, []
    checks = ["lp_locked_or_<50%"]
    holders = result.get("holders") or []
    if not holders:
        return False, []
    try:
        top1 = float(holders[0].get("percent") or 0) * 100
    except Exception:
        return False, []
    if top1 >= 10:
        return False, []
    checks.append(f"top1_{top1:.1f}%_<10%")
    hc = result.get("holder_count")
    if hc is None or int(hc) < 50:
        return False, []
    checks.append(f"holders_{hc}>=50")
    if str(result.get("is_honeypot")) == "1" or str(result.get("is_blacklisted")) == "1":
        return False, []
    for k in ("buy_tax", "sell_tax"):
        try:
            if float(result.get(k) or 0) > 3:
                return False, []
        except Exception:
            return False, []
    checks.append("no_honeypot_no_blacklist_tax<=3%")
    if row.get("network") == "bsc":
        try:
            cp = float(result.get("creator_percent") or 0)
        except Exception:
            return False, []
        if cp >= 0.05:
            return False, []
        checks.append(f"creator_{cp * 100:.1f}%_<5%")
    return True, checks

def record_blocked_dev(creator, reason, token=None, network=None):
    """Add a dev to the permanent list, hard rug reasons only. Returns True if added."""
    if not creator or not is_hard_dev_reason(reason):
        return False
    devs = load_blocked_devs()
    key = creator.lower()
    now = now_utc().isoformat()
    entry = devs.get(key, {"reason": reason, "first_blocked_utc": now,
                           "tokens": [], "networks": [], "count": 0})
    entry["last_seen_utc"] = now
    entry["count"] = entry.get("count", 0) + 1
    if token and token.lower() not in [t.lower() for t in entry.get("tokens", [])]:
        entry.setdefault("tokens", []).append(token)
    if network and network not in entry.get("networks", []):
        entry.setdefault("networks", []).append(network)
    devs[key] = entry
    save_blocked_devs(devs)
    return True

def blocked_recently(state, pool, now):
    """True if pool was stage-2-blocked within the cooldown; also prunes stale entries."""
    blocked = state.setdefault("blocked_pools", {})
    for p in list(blocked.keys()):
        try:
            age = (now - datetime.datetime.fromisoformat(blocked[p]["blocked_at_utc"])).total_seconds()
        except Exception:
            age = BLOCKED_COOLDOWN_SECS + 1
        if age >= BLOCKED_COOLDOWN_SECS:
            del blocked[p]
    entry = blocked.get(pool)
    if not entry:
        return False
    try:
        age = (now - datetime.datetime.fromisoformat(entry["blocked_at_utc"])).total_seconds()
    except Exception:
        return False
    return age < BLOCKED_COOLDOWN_SECS

def save_state(s):
    with open(STATE_PATH, "w") as f:
        json.dump(s, f, indent=2)

def log_event(ev):
    ev["ts_utc"] = now_utc().isoformat()
    with open(LOG_PATH, "a") as f:
        f.write(json.dumps(ev) + "\n")
    return ev

CHAIN_ID = {"bsc": 56, "robinhood": 4663}

def _fetch_json(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "Muse-scanner-v2/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)

def _rpc_call(url, method, params, timeout=10):
    payload = json.dumps({"jsonrpc": "2.0", "method": method, "params": params, "id": 1}).encode()
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)["result"]

def fetch_gas_price_gwei(network):
    """Live gas price for the chain, gwei. Never raises — fallback on failure."""
    try:
        return int(_rpc_call(RPC_URL[network], "eth_gasPrice", []), 16) / 1e9
    except Exception:
        return GAS_PRICE_FALLBACK_GWEI[network]

def fetch_native_price_usd(network):
    """Native token USD price, cached per process run. Never raises."""
    if network in _gas_cache:
        return _gas_cache[network]
    try:
        cid = NATIVE_COINGECKO_ID[network]
        data = _fetch_json(f"https://api.coingecko.com/api/v3/simple/price?ids={cid}&vs_currencies=usd", timeout=10)
        price = float(data[cid]["usd"])
    except Exception:
        price = NATIVE_PRICE_FALLBACK_USD[network]
    _gas_cache[network] = price
    return price

def gas_cost_usd(network, units):
    """Cost of one tx of `units` gas on `network`, at this minute's gas price."""
    return units * fetch_gas_price_gwei(network) * 1e-9 * fetch_native_price_usd(network)

# Top1 exclusions (John 2026-11-23): the AMM, the burn and the pool itself
# are not real holders. The PoolManager is Top1 of 13/30 top Robinhood memes
# (FOBO 70.1%, BANDAR 89.6%) and the burn address is VOLT Top1 (70.2%) —
# counting them false-blocks. Excluding them is a measurement correction,
# not a loosening of the 50% line.
_TOP1_EXCLUDE = {
    "0x0000000000000000000000000000000000000000",  # burn / zero
    "0x000000000000000000000000000000000000dead",  # dead
    "0x8366a39cc670b4001a1121b8f6a443a643e40951",  # Uniswap V4 PoolManager (Robinhood)
}

def _pick_top1(items, exclude):
    """Largest holder not in exclude. Returns (value, is_contract) or
    (None, None) when nothing remains. Pure function, unit-tested."""
    best = None
    for i in items or []:
        addr = ((i.get("address") or {}).get("hash") or "").lower()
        if addr in exclude:
            continue
        try:
            v = int(i.get("value") or 0)
        except Exception:
            continue
        if best is None or v > best[0]:
            best = (v, bool((i.get("address") or {}).get("is_contract")))
    return best if best else (None, None)

def _blockscout_top1(token, pool_addr=None):
    """Top holder share (%) for a token on Robinhood, straight from the chain
    via the Blockscout helper. Returns (top1_pct, holder_count,
    top1_is_contract) or (None, None, None) when Blockscout returns nothing
    usable. Share is top balance / total_supply from the token endpoint, so
    it is exact even when holders span pages; falls back to the sum of the
    returned page only when there is no next page (all holders seen).
    The top holder is picked AFTER excluding the burn/dead addresses, the
    V4 PoolManager and the token's own pool contract (see _TOP1_EXCLUDE).
    Kept as a module-level seam so run_test can monkeypatch it — no live
    call in tests."""
    try:
        import subprocess
        helper = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "..", "custom-connectors", "custom.blockscout",
                              "bin", "blockscout_v2.py")
        helper = os.path.normpath(helper)
        if not os.path.exists(helper):
            return None, None, None
        out = subprocess.run([sys.executable, helper, "holders", "--chainid", "4663",
                              "--address", token, "--page-size", "100"],
                             capture_output=True, text=True, timeout=30)
        data = json.loads(out.stdout) if out.stdout.strip() else {}
        items = data.get("items") or []
        if not items:
            return None, None, None
        exclude = set(_TOP1_EXCLUDE)
        if pool_addr:
            exclude.add(pool_addr.lower())
        top_val, top_is_contract = _pick_top1(items, exclude)
        if top_val is None:
            return None, None, None
        total = None
        try:
            out2 = subprocess.run([sys.executable, helper, "token", "--chainid", "4663",
                                   "--address", token],
                                  capture_output=True, text=True, timeout=30)
            tdata = json.loads(out2.stdout) if out2.stdout.strip() else {}
            if tdata.get("total_supply"):
                total = int(tdata["total_supply"])
        except Exception:
            pass
        if not total:
            if data.get("next_page_params"):
                return None, None, None  # more holders than one page: cannot share safely
            total = sum(int(i.get("value") or 0) for i in items)
        if not total:
            return None, None, None
        return (top_val / total * 100.0, len(items), top_is_contract)
    except Exception:
        return None, None, None

def stage2_check(row):
    """TIERED stage-2 check, called ONLY on a v2 CATCH. John 2026-11-22 07:31 WIB:
    cheap checks first, expensive checks only if the cheap ones pass, short-circuit
    on the first blocking tier — no wasted API calls on a token already dead.
    Returns (pass_bool, reasons list). Reasons are prefixed with the tier that
    produced them, e.g. T1_honeypot, T2_Top1_100%, T4_dexscreener_no_liq.
      T0 GeckoTerminal v2 Catch (0 extra calls, done in evaluate() before this):
         age 5-30 min, MC $20-500k, liq $10-300k, vol h1 >$500, buys>=10 & >1.3x sells.
      T1 GoPlus scalar contract (1 call, cheap parse): honeypot, blacklist, tax >3%.
      T2 GoPlus holders/LP (same 1 call, list parse — no extra call): Top1 >15%,
         holder_count <3, LP top holder >90% unlocked, no holders/LP data on BSC.
         Robinhood T2 ALSO runs Blockscout holders (chain data, no GoPlus lag):
         Top1 >50% blocks no matter what kind of address holds it — approved
         by John 2026-11-22, implemented 2026-11-23; see the Robinhood branch.
      T3 Creator/dev (same GoPlus payload, no extra call): creator still holds >5%,
         creator made another honeypot before (honeypot_with_same_creator).
         S5 launch-count (>100 launches, <2% migrated, e.g. Hater 1,634 / 0.86%)
         is NOT in GoPlus — it lives in T4, and only if a BscScan key is set.
      T4 Heavy external (extra calls, ONLY if T1-T3 all pass):
         Dexscreener token pairs — pair must exist and max liq >=$5k.
         Etherscan V2 dev history — only if ETHERSCAN_API_KEY env is set;
         otherwise skipped with a warning (fail-open, T1-T3 already passed).
         If set, it counts distinct tokens the creator has moved; >20 distinct
         tokens is a serial-launcher warning, not a hard block (no launch/migrate
         data). CAVEAT: free Etherscan keys do NOT cover BSC/Base/Robinhood —
         all three are "Paid Plan required", proved live 2026-11-22.
    WHY THIS EXISTS: 太岁/BSC 2026-11-22 passed T0 (MC $307k, vol $30k, buys
    69/sells 38, age 5.1 min) and rugged to $1.51 / reserve $0.05 in ~5 min.
    GoPlus AFTER the rug showed: Top1 = creator 100%, is_locked 0; LP top
    holder 99.999% unlocked, is_locked 0; holder_count 1; honeypot 0, tax 0.
    BSC GoPlus data is full. Robinhood GoPlus was INCOMPLETE on ATLAS 2026-11-22
    (no holders/lp_holders, is_in_dex 0, buy_tax empty, creator_percent
    spuriously 1.0), so Robinhood T2/T3 were made warning-only — and that is
    exactly why STONKS passed and rugged: on STONKS the Robinhood data WAS
    complete (lp_holders present, creator 100% of LP, is_locked 0) but the
    blanket warning-only rule ignored it. Fix 2026-11-22: on Robinhood apply
    the same T2 hard blocks WHEN the data is present, warning-only only when
    it is absent. Creator_percent stays warning-only on Robinhood (spurious
    1.0 on ATLAS, real 1.0 on STONKS — it cannot tell them apart).
    """
    token = row.get("base_token_address")
    if not token:
        return False, ["T1_no_token_address"]
    chain = CHAIN_ID.get(row["network"])
    try:
        data = _fetch_json(f"https://api.gopluslabs.io/api/v1/token_security/{chain}?contract_addresses={token}")
    except Exception as e:
        return False, [f"T1_fetch_error_{e}"]
    result = (data.get("result") or {}).get(token.lower()) or (data.get("result") or {}).get(token)
    if not result:
        if row["network"] == "bsc":
            return False, ["T1_no_data_bsc"]
        return True, ["T1_no_data_robinhood_warning"]
    global _LAST_STAGE2_CREATOR
    _LAST_STAGE2_CREATOR = result.get("creator_address")
    warns = []
    # T0 — permanent blocked-dev list, with a STRUCTURAL PARDON (John 2026-11-22
    # 11:32 WIB): a serial rugger might, 1 in 1,000 coins, launch one that goes
    # ballistic, so a listed dev's token is pardoned for that ONE token only if
    # the token's structure disables the rug mechanisms — LP locked or top LP
    # holder <50%, Top1 <10%, holder_count >=50, no honeypot/blacklist, tax
    # <=3%, and on BSC creator holds <5% (Robinhood creator_percent is
    # unreliable, so it is skipped there). "Really strong buy" by price action
    # does NOT pardon: every catch already looks strong, STONKS and 太岁 surged
    # too, and price cannot tell the 1 ballistic coin from the 999 rugs.
    # A pardoned token still runs T1-T4 normally and still does the 10-min
    # recheck; the pardon is recorded as a warning, not a free pass.
    if _LAST_STAGE2_CREATOR:
        devs = load_blocked_devs()
        hit = devs.get(_LAST_STAGE2_CREATOR.lower())
        if hit:
            ok_pardon, pardon_checks = _structural_pardon(result, row)
            if ok_pardon:
                warns.append(f"T0_pardoned_blocked_dev_{hit.get('reason', '')}_clean={','.join(pardon_checks)}")
            else:
                return False, [f"T0_blocked_dev_permanent_{hit.get('reason', '')}"]
    # T1 — scalar contract, cheapest parse, fail fast
    if str(result.get("is_honeypot")) == "1":
        return False, ["T1_honeypot"]
    if str(result.get("is_blacklisted")) == "1":
        return False, ["T1_blacklisted"]
    for k in ("buy_tax", "sell_tax"):
        try:
            if float(result.get(k) or 0) > 3:
                return False, [f"T1_tax_{k}={result.get(k)}%>3%"]
        except Exception:
            pass
    if str(result.get("is_mintable")) == "1":
        warns.append("T1_mintable_warning")
    # T2 — holders / LP, same payload, no extra call
    if row["network"] == "bsc":
        holders = result.get("holders") or []
        if holders:
            try:
                top1 = float(holders[0].get("percent") or 0) * 100
                if top1 > 15:
                    return False, [f"T2_Top1_{top1:.1f}%_>15%"]
            except Exception:
                pass
        hc = result.get("holder_count")
        if hc is not None and int(hc) < 3:
            return False, [f"T2_holder_count_{hc}_<3"]
        lp = result.get("lp_holders") or []
        if lp:
            try:
                top_lp = lp[0]
                if float(top_lp.get("percent") or 0) > 0.90 and not top_lp.get("is_locked"):
                    return False, ["T2_LP_>90%_unlocked_not_locked"]
            except Exception:
                pass
        if not lp and not holders:
            return False, ["T2_no_holders_or_lp_data_bsc"]
    else:
        # Robinhood: hard-block when the data IS present, warning-only when absent.
        # STONKS 2026-11-22: lp_holders present, creator 100% LP, is_locked 0 —
        # that is the rug, and the old blanket warning-only let it through.
        # ATLAS 2026-11-22: no holders/lp_holders at entry — still warning-only.
        # BUT the raw >15% / >90% rules are too blunt here: GoPlus data fills in
        # over time, and on ATLAS (checked hours later) Top1 is 20.2% held by a
        # CONTRACT and the LP top holder is a contract that is NOT the creator —
        # a locker/router, not a rug. So on Robinhood only block when the holder
        # is a person (is_contract 0), or is the creator himself:
        #   Top1: block only if top holder is an EOA and >15%.
        #   LP: block only if top LP holder is the creator, or an EOA, >90%
        #       and not locked. STONKS: LP holder == creator, EOA, 100% -> block.
        #       ATLAS: LP holder is a contract, not the creator -> warning only.
        creator_rh = (result.get("creator_address") or "").lower()
        holders_rh = result.get("holders") or []
        if holders_rh:
            try:
                top1_h = holders_rh[0]
                top1 = float(top1_h.get("percent") or 0) * 100
                if top1 > 15 and not top1_h.get("is_contract"):
                    return False, [f"T2_Top1_{top1:.1f}%_>15%_EOA"]
            except Exception:
                pass
        else:
            warns.append("T2_robinhood_no_holders_data_warning")
        hc = result.get("holder_count")
        if hc is not None and int(hc) < 3:
            return False, [f"T2_holder_count_{hc}_<3"]
        lp_rh = result.get("lp_holders") or []
        if lp_rh:
            try:
                top_lp = lp_rh[0]
                lp_addr = (top_lp.get("address") or "").lower()
                if (float(top_lp.get("percent") or 0) > 0.90 and not top_lp.get("is_locked")
                        and (lp_addr == creator_rh or not top_lp.get("is_contract"))):
                    return False, ["T2_LP_>90%_unlocked_not_locked"]
            except Exception:
                pass
        elif not holders_rh:
            warns.append("T2_robinhood_no_lp_data_warning")
        # Robinhood T2 via Blockscout holders — John approved 2026-11-22 19:46 WIB.
        # GoPlus on Robinhood is blank at entry age, and even filled in it cannot
        # catch a contract-held majority: CUMROCKET Top1 59.6% is a contract
        # (0xF69c...), LP top holder the same locker contract as ATLAS — every
        # GoPlus rule passed and it rugged 4 min after entry (-$0.164). Blockscout
        # holders come straight from the chain (proved live 2026-11-23: CUMROCKET
        # 59.6%, ATLAS 20.2%, both matching GoPlus exactly). Block Top1 >50% no
        # matter what kind of address holds it; ATLAS at 20.2% still passes.
        # Top1 is picked AFTER excluding the burn/dead addresses, the V4
        # PoolManager and the token's own pool contract (_TOP1_EXCLUDE, John
        # 2026-11-23): the PoolManager is Top1 of 13/30 top memes (FOBO 70.1%,
        # BANDAR 89.6%), the burn is VOLT Top1 (70.2%) — counting them
        # false-blocks. Fail-OPEN when Blockscout has no data: the fail-closed
        # alternative was NOT approved. Runs at first pass and at the 10-min
        # recheck (both call stage2_check). 2 extra subprocess calls per
        # Robinhood survivor only.
        pool_addr = (row.get("pool") or "").split("_", 1)[-1] or None
        top1_bs, _hc_bs, _is_contract_bs = _blockscout_top1(token, pool_addr)
        if top1_bs is not None:
            if top1_bs > 50:
                return False, [f"T2_blockscout_Top1_{top1_bs:.1f}%_>50%"]
            warns.append(f"T2_blockscout_Top1_{top1_bs:.1f}%_ok")
        else:
            warns.append("T2_blockscout_no_holders_data_warning")
    # T3 — creator / dev signals, same payload, no extra call
    if row["network"] == "bsc":
        if str(result.get("honeypot_with_same_creator")) == "1":
            return False, ["T3_honeypot_with_same_creator"]
        try:
            cp = float(result.get("creator_percent") or 0)
            if cp > 0.05:
                return False, [f"T3_creator_holds_{cp*100:.1f}%_>5%"]
        except Exception:
            pass
    else:
        # Robinhood creator_percent was spuriously 1.0 on ATLAS — warning only
        if str(result.get("honeypot_with_same_creator")) == "1":
            warns.append("T3_honeypot_with_same_creator_warning")
    # T3b — MIDDLE GROUND dev-activity proxy, BSC only, 1 free RPC call, no key.
    # John 2026-11-22 08:05 WIB: "find middle ground" between no BSC dev history
    # (Etherscan free is paid-only for BSC, Blockscout does not serve BSC) and a
    # paid full launch history. Full launch-count needs an indexer; a cheap proxy
    # is the creator's nonce (eth_getTransactionCount) on the public BSC RPC:
    #   Hater dev (1,634 launches, 0.86% migrated): nonce 14,533
    #   太岁 creator (1 launch, rugged anyway, caught by T2): nonce 22
    #   Scratch wallet (0 launches): nonce 0
    # Nonce is NOT launch count — a busy trader also has a high nonce, and a fresh
    # rug wallet has a low nonce — so it is warning-only at >500 and a hard block
    # only at >5,000. It catches serial launchers, it does not catch fresh rugs;
    # T2 (Top1 / LP) is what catches those. RPC failure = warning, never a block.
    if row["network"] == "bsc":
        creator = result.get("creator_address")
        if creator:
            try:
                payload = json.dumps({"jsonrpc": "2.0", "method": "eth_getTransactionCount",
                                      "params": [creator, "latest"], "id": 1}).encode()
                req = urllib.request.Request("https://bsc-dataseed.binance.org/", data=payload,
                                             headers={"Content-Type": "application/json",
                                                      "User-Agent": "Muse-scanner-v2/1.0"})
                with urllib.request.urlopen(req, timeout=15) as r:
                    nonce_data = json.load(r)
                nonce = int(nonce_data.get("result", "0x0"), 16)
                if nonce >= 5000:
                    return False, [f"T3b_nonce_{nonce}_serial_activity_>5000"]
                if nonce >= 500:
                    warns.append(f"T3b_nonce_{nonce}_high_activity_warning")
            except Exception as e:
                warns.append(f"T3b_nonce_fetch_warning_{e}")
    # T4 — heavy external, only survivors reach here
    try:
        dex = _fetch_json(f"https://api.dexscreener.com/latest/dex/tokens/{token}", timeout=20)
        pairs = dex.get("pairs") or []
        if not pairs:
            return False, ["T4_dexscreener_no_pair"]
        max_liq = max((p.get("liquidity") or {}).get("usd") or 0 for p in pairs)
        if max_liq < 5000:
            return False, [f"T4_dexscreener_liq_${max_liq:.0f}_<$5k"]
    except Exception as e:
        warns.append(f"T4_dexscreener_fetch_warning_{e}")
    # T4 duplicate-ticker copycat — John 2026-11-22 09:17 WIB: STONKS passed the
    # gate even though the name alone is a copy of an already-big Robinhood meme.
    # Dexscreener search (free, no key) for the same symbol on the same chain:
    # if an OLDER pair with the same ticker exists with bigger liquidity/FDV,
    # this token is a copycat of it — block. STONKS 2026-11-22: Robinhood already
    # had STONKS 0xbBd7a88c... FDV $8.59M / liq $4.3M and 0xCe83F3e1... FDV
    # $1.72M, both older than our $67k copy. Only survivors reach T4, so this
    # costs 1 extra call per real candidate, not per poll.
    try:
        symbol = (row.get("name") or "").split(" / ")[0].strip()
        if symbol:
            import datetime as _dt
            created_ms = 0
            try:
                created_ms = int(_dt.datetime.fromisoformat(
                    (row.get("created_at_utc") or "").replace("Z", "+00:00")).timestamp() * 1000)
            except Exception:
                created_ms = 0
            srch = _fetch_json(f"https://api.dexscreener.com/latest/dex/search?q={symbol}", timeout=20)
            for p in (srch.get("pairs") or []):
                if p.get("chainId") != row["network"]:
                    continue
                if (p.get("baseToken") or {}).get("address", "").lower() == token.lower():
                    continue
                if (p.get("baseToken") or {}).get("symbol", "").upper() != symbol.upper():
                    continue
                if created_ms and (p.get("pairCreatedAt") or 0) >= created_ms:
                    continue  # only OLDER copies count — we are the copy, not the original
                p_liq = (p.get("liquidity") or {}).get("usd") or 0
                p_fdv = p.get("fdv") or 0
                if p_liq > row.get("reserve_usd", 0) or p_fdv > row.get("fdv_usd", 0):
                    return False, [f"T4_duplicate_ticker_copycat_{symbol}_older_bigger_fdv${p_fdv:,.0f}"]
    except Exception as e:
        warns.append(f"T4_duplicate_ticker_fetch_warning_{e}")
    # T4 dev history — Etherscan V2 unified API, NOT the old BscScan V1 endpoint.
    # V1 was deprecated 2025-08-15. V2: https://api.etherscan.io/v2/api?chainid=56
    # with ONE Etherscan.io key. CAVEAT, proved live 2026-11-22 with John's free
    # "Muse scanner" key: the key is valid (ETH chainid=1 balance => status 1 OK),
    # but BSC (56), Base (8453) and Robinhood (4663) all return
    # "Free API access is not supported for this chain. Please upgrade your api plan"
    # — chainlist marks all three "Paid Plan required". Free-tier only covers
    # Ethereum (1), Polygon (137), Arbitrum (42161), Linea, etc. So a free key
    # does NOT unlock BSC dev history. Treat that response as skip/warning, never
    # a block, or every BSC token would false-block. Env var: ETHERSCAN_API_KEY.
    eth_key = os.environ.get("ETHERSCAN_API_KEY", "")
    creator = result.get("creator_address")
    if row["network"] == "bsc" and creator and eth_key:
        try:
            bsc = _fetch_json(
                "https://api.etherscan.io/v2/api?chainid=56&module=account&action=tokentx"
                f"&address={creator}&page=1&offset=100&sort=desc&apikey={eth_key}", timeout=20)
            res = bsc.get("result")
            if isinstance(res, str):
                if "Free API access is not supported" in res:
                    warns.append("T4_etherscan_free_not_supported_BSC_paid_required")
                else:
                    warns.append(f"T4_etherscan_result_{res[:60]}")
            else:
                txs = res or []
                distinct = {t.get("contractAddress") for t in txs if t.get("contractAddress")}
                if len(distinct) > 20:
                    warns.append(f"T4_dev_serial_launcher_warning_{len(distinct)}_tokens")
        except Exception as e:
            warns.append(f"T4_etherscan_fetch_warning_{e}")
    elif row["network"] == "bsc":
        warns.append("T4_dev_history_skipped_no_etherscan_key")
    # T4 dev history, Robinhood — Blockscout PRO (stored custom.blockscout key).
    # Proved live 2026-11-22: Blockscout free tier covers Robinhood 4663 (tokentx
    # works, empty list for a fresh address), but NOT BSC 56 (404 "Network not
    # supported") and NOT Polygon 137 / Base 8453 (402 "Featured chain requires
    # Builder/Business plan"). So Robinhood dev history is now live; BSC stays
    # on the Etherscan path above. Runs via the connector helper (surrogate key),
    # never with a key in this file. Warning-only, never a block.
    if row["network"] == "robinhood" and creator:
        try:
            import subprocess
            helper = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                  "..", "custom-connectors", "custom.blockscout",
                                  "bin", "blockscout_v2.py")
            helper = os.path.normpath(helper)
            if os.path.exists(helper):
                out = subprocess.run([sys.executable, helper, "tokentx", "--chainid", "4663",
                                      "--address", creator, "--page", "1", "--offset", "100"],
                                     capture_output=True, text=True, timeout=30)
                bsc_data = json.loads(out.stdout) if out.stdout.strip() else {}
                res = bsc_data.get("result")
                if isinstance(res, list):
                    distinct = {t.get("contractAddress") for t in res if t.get("contractAddress")}
                    if len(distinct) > 20:
                        warns.append(f"T4_blockscout_dev_serial_launcher_warning_{len(distinct)}_tokens")
                    else:
                        warns.append(f"T4_blockscout_dev_tokens_{len(distinct)}")
                elif isinstance(res, str):
                    warns.append(f"T4_blockscout_result_{res[:60]}")
                else:
                    warns.append("T4_blockscout_no_result")
            else:
                warns.append("T4_blockscout_helper_missing")
        except Exception as e:
            warns.append(f"T4_blockscout_fetch_warning_{e}")
    return True, warns

def adaptive_tiers(h1_pct):
    """Exit tiers (x-from-entry, % of original) by how pumped the entry already is.
    h1_pct is price_change_h1_pct at entry, +20 to +300 on a v2 CATCH.
    Missing h1 (old rows / tests) defaults to the early band."""
    h1 = h1_pct or 0
    if h1 < 75:
        return [("T1", 2.0, 50.0), ("T2", 3.5, 25.0)]
    if h1 < 150:
        return [("T1.5", 1.5, 25.0), ("T1", 2.0, 25.0), ("T2", 2.5, 25.0)]
    return [("T1.5", 1.3, 35.0), ("T1", 1.6, 30.0), ("T2", 2.0, 15.0)]

def open_position(state, row):
    net = row["network"]
    stake = stake_for(state)
    if stake <= 0:
        return None
    h1 = row.get("price_change_h1_pct") or 0
    tiers = [{"label": lab, "x": x, "pct": pct, "done": False}
             for lab, x, pct in adaptive_tiers(h1)]
    pos = {
        "pool": row["pool"], "name": row["name"], "network": net,
        "entry_mc": row["fdv_usd"], "entry_price_usd": row["price_usd"],
        "entry_h1_pct": h1, "tiers": tiers,
        "stake_usd": stake, "remaining_pct": 100.0,
        "peak_mc": row["fdv_usd"], "peak_x": 1.0,
        "t1_done": False, "t2_done": False,
        "opened_at_utc": now_utc().isoformat(), "last_high_at_utc": now_utc().isoformat(),
        "realised_usd": 0.0,
        # Gas for the buy leg, at this minute's gas price (John 2026-11-26).
        "gas_paid_usd": round(gas_cost_usd(net, GAS_SWAP_UNITS[net]), 4),
    }
    state["cash_paper_usd"] = round(state.get("cash_paper_usd", 0.41) - stake - pos["gas_paid_usd"], 4)
    state["positions"][row["pool"]] = pos
    day = wib_day(now_utc())
    state["trades_today"][day] = state["trades_today"].get(day, 0) + 1
    log_event({"type": "PAPER_ENTRY", **pos})
    return pos

def sell(state, pos, pct_of_original, price_mc, reason):
    """pct_of_original: % of original stake being sold. Returns USD realised,
    NET of gas: one swap per sell leg, plus the token approval once per
    position on its first sell (token->native needs an approve; later sells
    reuse the allowance)."""
    x = price_mc / pos["entry_mc"] if pos["entry_mc"] else 0
    usd = pos["stake_usd"] * (pct_of_original / 100.0) * x
    gas = gas_cost_usd(pos["network"], GAS_SWAP_UNITS[pos["network"]])
    if not pos.get("approve_paid"):
        gas += gas_cost_usd(pos["network"], GAS_APPROVE_UNITS[pos["network"]])
        pos["approve_paid"] = True
    usd_net = usd - gas
    pos["remaining_pct"] -= pct_of_original
    pos["realised_usd"] += usd_net
    pos["gas_paid_usd"] = round(pos.get("gas_paid_usd", 0.0) + gas, 4)
    state["cash_paper_usd"] = round(state.get("cash_paper_usd", 0.0) + usd_net, 4)
    ev = {"type": "PAPER_SELL", "pool": pos["pool"], "name": pos["name"], "network": pos["network"],
          "reason": reason, "pct_of_original": pct_of_original, "exit_x": round(x, 3),
          "exit_mc": price_mc, "realised_usd": round(usd_net, 4), "gas_usd": round(gas, 4),
          "remaining_pct": pos["remaining_pct"], "total_realised_usd": round(pos["realised_usd"], 4)}
    log_event(ev)
    return ev

def score_dna(row, pos):
    """Big-meme DNA score, 0-6, from live pool fields only. >=3 = DNA."""
    reasons = []
    if pos["peak_mc"] >= 1_000_000:
        reasons.append("peak_MC>=$1M")
    if row.get("reserve_usd", 0) >= 200_000:
        reasons.append("liq>=$200k")
    if row.get("volume_h1_usd", 0) >= 500_000:
        reasons.append("vol_h1>=$500k")
    if row.get("age_min", 0) >= 120:
        reasons.append("age>=120min")
    if row.get("buys_h1", 0) > row.get("sells_h1", 0) * 1.5:
        reasons.append("buys>1.5x_sells_after_peak")
    if pos["peak_x"] >= 5:
        reasons.append("peak>=5x")
    return len(reasons) >= 3, reasons

def update_position(state, row, net=None):
    pos = state["positions"].get(row["pool"])
    if not pos:
        return None
    net = pos["network"]
    mc = row["fdv_usd"]
    x = mc / pos["entry_mc"] if pos["entry_mc"] else 0
    events = []
    if mc > pos["peak_mc"]:
        pos["peak_mc"] = mc
        pos["peak_x"] = x
        pos["last_high_at_utc"] = now_utc().isoformat()
    # Adaptive tiers (T1.5 / T1 / T2), set at open from entry h1 pump.
    # Old positions without a tiers list fall back to the classic 2.0x/3.5x.
    tiers = pos.get("tiers") or [
        {"label": "T1", "x": 2.0, "pct": 50.0, "done": False},
        {"label": "T2", "x": 3.5, "pct": 25.0, "done": False},
    ]
    for t in tiers:
        if not t.get("done") and x >= t["x"] and pos["remaining_pct"] > 0:
            t["done"] = True
            if t["label"] == "T1":
                pos["t1_done"] = True
            if t["label"] == "T2":
                pos["t2_done"] = True
            events.append(sell(state, pos, t["pct"], mc,
                               f"{t['label']}_ADAPTIVE_{t['x']}x_entry_h1_{pos.get('entry_h1_pct', 0):.0f}%"))
    # T3 confirmed top — average coin: exit 100% of remaining. DNA coin: keep 10% moonbag.
    if pos["remaining_pct"] > 0 and not pos.get("moonbag"):
        fall_from_peak = 1 - (mc / pos["peak_mc"]) if pos["peak_mc"] else 0
        confirmed = (fall_from_peak >= 0.40 and row["sells_h1"] > row["buys_h1"]) or fall_from_peak >= 0.50
        if confirmed and pos["peak_x"] >= 1.5:
            is_dna, dna_reasons = score_dna(row, pos)
            # >=20 not >=25: the late adaptive band leaves only 20% for T3.
            if is_dna and pos["remaining_pct"] >= 20:
                pos["moonbag"] = True
                pos["dna_reasons"] = dna_reasons
                events.append(sell(state, pos, pos["remaining_pct"] - 10.0, mc, f"T3_DNA_KEEP_MOONBAG_10%_fall_{fall_from_peak:.0%}_dna={','.join(dna_reasons)}"))
            else:
                events.append(sell(state, pos, pos["remaining_pct"], mc, f"T3_AVERAGE_EXIT_100%_fall_{fall_from_peak:.0%}_from_peak_{pos['peak_x']:.2f}x"))
    # Moonbag exit: only on deep collapse, not on a normal -40/-50% dip
    if pos.get("moonbag") and pos["remaining_pct"] > 0:
        fall_from_peak = 1 - (mc / pos["peak_mc"]) if pos["peak_mc"] else 0
        if fall_from_peak >= 0.70 or row.get("reserve_usd", 0) < 5000:
            events.append(sell(state, pos, pos["remaining_pct"], mc, f"MOONBAG_EXIT_fall_{fall_from_peak:.0%}_from_peak"))
    # Stop
    if pos["remaining_pct"] > 0 and x <= 0.60:
        events.append(sell(state, pos, pos["remaining_pct"], mc, "STOP_-40%_from_entry"))
    # Stall
    if pos["remaining_pct"] > 0:
        last_high = datetime.datetime.fromisoformat(pos["last_high_at_utc"])
        if (now_utc() - last_high).total_seconds() > 30 * 60 and x < 1.2:
            events.append(sell(state, pos, pos["remaining_pct"], mc, "STALL_no_new_high_30min"))
    if pos["remaining_pct"] <= 0:
        # realised_usd is already net of sell gas; subtract the buy gas too.
        pnl = round(pos["realised_usd"] - pos["stake_usd"] - pos.get("gas_paid_usd", 0.0), 4)
        ev = {"type": "PAPER_POSITION_CLOSED", "pool": pos["pool"], "name": pos["name"],
              "network": net, "total_realised_usd": round(pos["realised_usd"], 4),
              "stake_usd": pos["stake_usd"], "pnl_usd": pnl,
              "gas_paid_usd": round(pos.get("gas_paid_usd", 0.0), 4),
              "peak_x": round(pos["peak_x"], 2)}
        log_event(ev)
        events.append(ev)
        day = wib_day(now_utc())
        if pnl < 0:
            state["consecutive_losses"] = state.get("consecutive_losses", 0) + 1
            state["losses_today"][day] = state["losses_today"].get(day, 0) + 1
        else:
            state["consecutive_losses"] = 0
        state["equity_paper_usd"] = equity_of(state)
        del state["positions"][row["pool"]]
    return events

def fetch_pool_direct(network, pool_id):
    """Fetch one pool by address, so open positions keep tracking after they
    drop off new_pools page 1 (page 1 is only the newest 20 pools)."""
    address = pool_id.split("_", 1)[1] if "_" in pool_id else pool_id
    url = f"https://api.geckoterminal.com/api/v2/networks/{network}/pools/{address}"
    req = urllib.request.Request(url, headers={"User-Agent": "Muse-scanner-v2/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        data = json.load(r)
    return data["data"]

def poll_once():
    state = load_state()
    now = now_utc()
    new_events = []
    # 1) Track open positions DIRECTLY by pool address — not via new_pools page 1,
    #    otherwise a position stops updating once ~20 newer pools push it off page 1
    #    and T1/T2/T3/stop would never fire. This was a bug, fixed 2026-11-22.
    for pool_id in list(state["positions"].keys()):
        pos = state["positions"][pool_id]
        net = pos["network"]
        try:
            p = fetch_pool_direct(net, pos["pool"])
            row = parse_pool(p, net, now)
            evs = update_position(state, row)
            if evs:
                new_events.extend(evs)
        except Exception as e:
            print(f"{net} position {pos['name']}: direct fetch error {e} — kept open, will retry next poll")
    # 1b) Process PENDING entries due for recheck (caught >=10 min ago).
    #     A CATCH no longer buys at once — GoPlus data is missing at 5 min old
    #     on Robinhood, and it fills in over time. Re-fetch the pool directly,
    #     re-run stage-2 on fresh data, enter only if it still passes AND the
    #     coin neither dumped nor ran away while we waited.
    day = wib_day(now)
    if apply_daily_decay(state, day):
        ev = {"type": "PAPER_DECAY", "reason": "consecutive_losses cleared at new WIB day", "day": day}
        log_event(ev)
        new_events.append(ev)
    paused, pause_reason = entries_paused(state, day)
    if paused and pause_reason.startswith("killswitch"):
        ks_key = f"killswitch_{day}"
        if not state.get(ks_key):
            state[ks_key] = now.isoformat()
            ev = {"type": "PAPER_KILLSWITCH", "reason": pause_reason,
                  "equity_paper_usd": state.get("equity_paper_usd")}
            log_event(ev)
            new_events.append(ev)
    _, max_concurrent, max_per_chain = stake_tier(state.get("equity_paper_usd", 0.41))
    for pool_id in list(state.get("pending_entries", {}).keys()):
        pend = state["pending_entries"][pool_id]
        caught_at = datetime.datetime.fromisoformat(pend["caught_at_utc"])
        age_min = (now - caught_at).total_seconds() / 60
        if age_min < RECHECK_DELAY_MIN:
            continue
        if age_min > RECHECK_EXPIRE_MIN or paused:
            ev = {"type": "PAPER_PENDING_EXPIRED", "pool": pool_id, "name": pend["name"],
                  "network": pend["network"],
                  "reason": "expired" if age_min > RECHECK_EXPIRE_MIN else f"entries_paused_{pause_reason}"}
            log_event(ev)
            new_events.append(ev)
            del state["pending_entries"][pool_id]
            continue
        per_chain = sum(1 for v in state["positions"].values() if v["network"] == pend["network"])
        if per_chain >= max_per_chain or len(state["positions"]) >= max_concurrent or stake_for(state) <= 0:
            continue  # slot full right now; retry next poll until it expires
        try:
            p = fetch_pool_direct(pend["network"], pool_id)
            row = parse_pool(p, pend["network"], now)
        except Exception as e:
            print(f"pending {pend['name']}: direct fetch error {e} — retry next poll")
            continue
        dec = recheck_decision(pend["catch_mc"], row["fdv_usd"], row["reserve_usd"])
        if dec != "enter":
            ev = {"type": "PAPER_PENDING_EXPIRED", "pool": pool_id, "name": pend["name"],
                  "network": pend["network"], "reason": f"recheck_{dec}",
                  "catch_mc": pend["catch_mc"], "recheck_mc": row["fdv_usd"]}
            log_event(ev)
            new_events.append(ev)
            del state["pending_entries"][pool_id]
            continue
        ok, s2 = stage2_check(row)
        if not ok:
            record_blocked_dev(_LAST_STAGE2_CREATOR, s2[0] if s2 else "",
                               row.get("base_token_address"), pend["network"])
            state.setdefault("blocked_pools", {})[pool_id] = {"reasons": s2, "blocked_at_utc": now.isoformat()}
            ev = {"type": "PAPER_BLOCKED_STAGE2", "pool": pool_id, "name": pend["name"],
                  "network": pend["network"], "entry_mc": row["fdv_usd"], "reasons": s2,
                  "recheck": True}
            log_event(ev)
            new_events.append(ev)
            del state["pending_entries"][pool_id]
            continue
        pos = open_position(state, row)
        if pos:
            new_events.append({"type": "PAPER_ENTRY", "name": row["name"], "network": pend["network"],
                               "entry_mc": row["fdv_usd"], "stake_usd": pos["stake_usd"],
                               "stage2_warnings": s2, "recheck": True,
                               "catch_mc": pend["catch_mc"]})
            del state["pending_entries"][pool_id]
    # 2) Scan new pools for entries — NO daily cap. A closed slot reopens immediately.
    #    Brake is loss-based, not count-based: 2 consecutive losses, or 3 losses today,
    #    plus the kill-switch equity floor (see entries_paused). A CATCH that passes
    #    the first stage-2 goes PENDING, it does NOT open a position yet.
    loss_paused = paused
    for net in NETWORKS:
        try:
            data = fetch_new_pools(net, page=1)
        except Exception as e:
            print(f"{net}: fetch error {e}")
            continue
        for p in data.get("data", []):
            row = parse_pool(p, net, now)
            state["seen_pools"][row["pool"]] = row["created_at_utc"]
            if row["pool"] in state["positions"]:
                continue
            if loss_paused:
                continue
            per_chain = sum(1 for v in state["positions"].values() if v["network"] == net)
            if per_chain >= max_per_chain or len(state["positions"]) >= max_concurrent:
                continue
            if stake_for(state) <= 0:
                continue
            verdict, reasons = evaluate(row)
            if verdict == "CATCH":
                if blocked_recently(state, row["pool"], now):
                    continue  # already blocked <30 min ago: no GoPlus call, no log spam
                if row["pool"] in state.get("pending_entries", {}):
                    continue  # already waiting for its 10-min recheck
                ok, s2 = stage2_check(row)
                if not ok:
                    record_blocked_dev(_LAST_STAGE2_CREATOR, s2[0] if s2 else "",
                                       row.get("base_token_address"), net)
                    state.setdefault("blocked_pools", {})[row["pool"]] = {
                        "reasons": s2, "blocked_at_utc": now.isoformat()}
                    ev = {"type": "PAPER_BLOCKED_STAGE2", "pool": row["pool"], "name": row["name"],
                          "network": net, "entry_mc": row["fdv_usd"], "reasons": s2}
                    log_event(ev)
                    new_events.append(ev)
                    continue
                # First pass passed — go PENDING, do NOT buy yet. The 10-min
                # recheck (step 1b) re-runs stage-2 on fresh GoPlus data.
                state.setdefault("pending_entries", {})[row["pool"]] = {
                    "pool": row["pool"], "name": row["name"], "network": net,
                    "catch_mc": row["fdv_usd"], "caught_at_utc": now.isoformat(),
                    "stage2_warnings_first_pass": s2}
                ev = {"type": "PAPER_PENDING", "pool": row["pool"], "name": row["name"],
                      "network": net, "catch_mc": row["fdv_usd"],
                      "recheck_at_utc": (now + datetime.timedelta(minutes=RECHECK_DELAY_MIN)).isoformat(),
                      "stage2_warnings": s2}
                log_event(ev)
                new_events.append(ev)
    state["equity_paper_usd"] = equity_of(state)
    save_state(state)
    print(json.dumps({"scanned_at_utc": now.isoformat(), "open_positions": state["positions"],
                      "cash_paper_usd": state.get("cash_paper_usd"),
                      "equity_paper_usd": state.get("equity_paper_usd"),
                      "trades_today_wib": state["trades_today"], "new_events": new_events}, indent=2))
    return new_events

def run_test():
    print("Paper trade test — simulated path: entry 100k -> 200k -> 350k -> peak 400k -> fall to 240k")
    state = {"bankroll_paper_usd": 0.41, "cash_paper_usd": 0.45, "equity_paper_usd": 0.45, "positions": {}, "trades_today": {}, "losses_today": {}, "consecutive_losses": 0, "seen_pools": {}, "events": []}
    # monkey-patch log_event to in-memory for test
    global log_event, gas_cost_usd
    orig_log = log_event
    orig_gas = gas_cost_usd
    gas_cost_usd = lambda network, units: 0.0  # legacy paths: gas-free totals
    captured = []
    def fake_log(ev):
        captured.append(ev)
        return ev
    log_event = fake_log
    row0 = {"pool": "test_pool", "name": "TEST / WBNB", "network": "bsc", "fdv_usd": 100000, "price_usd": "0.001"}
    pos = open_position(state, row0)
    assert pos["stake_usd"] == 0.18
    # rise to 2x
    for mc, buys, sells in [(200000, 100, 50), (350000, 120, 60), (400000, 130, 70), (240000, 40, 90)]:
        row = {"pool": "test_pool", "name": "TEST / WBNB", "network": "bsc", "fdv_usd": mc,
               "price_usd": "0.001", "buys_h1": buys, "sells_h1": sells}
        update_position(state, row)
    log_event = orig_log
    sells = [e for e in captured if e.get("type") == "PAPER_SELL"]
    for s in sells:
        print(f"  {s['reason']}: sold {s['pct_of_original']}% at {s['exit_x']}x, realised ${s['realised_usd']}")
    closed = [e for e in captured if e.get("type") == "PAPER_POSITION_CLOSED"]
    print("  closed:", closed)
    # expected: T1 50% at 2x = $0.18, T2 25% at 3.5x = $0.1575, T3 25% at 2.4x = $0.108, total $0.4455, pnl +$0.2655
    total = sum(s["realised_usd"] for s in sells)
    print(f"  total realised ${total:.4f} on $0.18 stake, pnl ${total-0.18:+.4f}")
    assert len(sells) == 3, f"expected 3 sells, got {len(sells)}"
    assert abs(total - 0.4455) < 0.001, f"total {total} != 0.4455"
    # adaptive mid-band test (ATLAS-like): entry h1 +120%, peak 2.75x, then -40% fall.
    # Old fixed T2 3.5x would have missed; mid tiers 1.5/2.0/2.5 should all fire.
    state_mid = {"bankroll_paper_usd": 0.41, "cash_paper_usd": 0.45, "equity_paper_usd": 0.45, "positions": {}, "trades_today": {}, "losses_today": {}, "consecutive_losses": 0, "seen_pools": {}, "events": []}
    log_event = fake_log
    captured.clear()
    pos_mid = open_position(state_mid, {"pool": "mid_pool", "name": "MID / WETH", "network": "robinhood",
                                        "fdv_usd": 100000, "price_usd": "0.001", "price_change_h1_pct": 120.0})
    assert pos_mid["tiers"] == [{"label": "T1.5", "x": 1.5, "pct": 25.0, "done": False},
                                {"label": "T1", "x": 2.0, "pct": 25.0, "done": False},
                                {"label": "T2", "x": 2.5, "pct": 25.0, "done": False}], pos_mid["tiers"]
    for mc, buys, sells in [(150000, 100, 50), (200000, 120, 60), (250000, 130, 70),
                            (275000, 140, 80), (165000, 40, 90)]:
        update_position(state_mid, {"pool": "mid_pool", "name": "MID", "network": "robinhood",
                                    "fdv_usd": mc, "price_usd": "0.001", "buys_h1": buys, "sells_h1": sells})
    log_event = orig_log
    mid_sells = [e for e in captured if e.get("type") == "PAPER_SELL"]
    print("  adaptive mid-band sells:", [(s["reason"][:30], s["pct_of_original"], s["exit_x"]) for s in mid_sells])
    mid_total = sum(s["realised_usd"] for s in mid_sells)
    print(f"  adaptive mid total realised ${mid_total:.4f} on $0.18 stake, pnl ${mid_total-0.18:+.4f}")
    assert len(mid_sells) == 4, f"expected 4 sells (T1.5+T1+T2+T3), got {len(mid_sells)}"
    assert abs(mid_total - 0.34425) < 0.001, f"mid total {mid_total} != 0.34425"
    assert adaptive_tiers(30) == [("T1", 2.0, 50.0), ("T2", 3.5, 25.0)]
    assert adaptive_tiers(200) == [("T1.5", 1.3, 35.0), ("T1", 1.6, 30.0), ("T2", 2.0, 15.0)]
    # permanent blocked-dev list (pure logic + monkeypatched fetch, no live API)
    import tempfile
    global BLOCKED_DEVS_PATH
    _orig_devs_path = BLOCKED_DEVS_PATH
    with tempfile.TemporaryDirectory() as td:
        BLOCKED_DEVS_PATH = os.path.join(td, "blocked-devs.json")
        assert load_blocked_devs() == {}
        assert is_hard_dev_reason("T2_LP_>90%_unlocked_not_locked") is True
        assert is_hard_dev_reason("T4_duplicate_ticker_copycat_X") is False
        assert is_hard_dev_reason("T1_no_data_bsc") is False
        assert record_blocked_dev("0xABC", "T2_Top1_100.0%_>15%", "0xTOKEN", "bsc") is True
        assert record_blocked_dev("0xABC", "T4_duplicate_ticker_copycat_X", "0xTOKEN", "bsc") is False
        devs = load_blocked_devs()
        assert devs["0xabc"]["count"] == 1 and devs["0xabc"]["tokens"] == ["0xTOKEN"]
        # T0 check: a token whose creator is on the list blocks before T1-T4,
        # with _fetch_json stubbed so no live call is made.
        global _fetch_json
        _orig_fetch = _fetch_json
        def _fake_fetch(url, timeout=20):
            return {"result": {"0xtoken": {"creator_address": "0xABC", "is_honeypot": "0",
                                           "is_blacklisted": "0", "buy_tax": "0", "sell_tax": "0"}}}
        _fetch_json = _fake_fetch
        ok0, r0 = stage2_check({"network": "bsc", "name": "X / WBNB",
                                "base_token_address": "0xTOKEN", "fdv_usd": 100000,
                                "reserve_usd": 50000, "created_at_utc": "2026-11-22T00:00:00Z"})
        assert ok0 is False and r0[0].startswith("T0_blocked_dev_permanent_"), r0
        # Structural pardon: same listed dev, but this token is clean — LP
        # locked, Top1 5%, 60 holders, creator 1% — pardoned, passes T0 and
        # then T1-T4 (stubbed Dexscreener: pair exists, no older copycat).
        def _fake_fetch2(url, timeout=20):
            if "gopluslabs" in url:
                return {"result": {"0xtoken": {
                    "creator_address": "0xABC", "creator_percent": "0.01",
                    "is_honeypot": "0", "is_blacklisted": "0", "is_mintable": "0",
                    "buy_tax": "0", "sell_tax": "0", "holder_count": 60,
                    "holders": [{"address": "0xH1", "percent": "0.05", "is_contract": 0}],
                    "lp_holders": [{"address": "0xLOCK", "percent": "0.40",
                                    "is_locked": 1, "is_contract": 1}],
                    "honeypot_with_same_creator": "0"}}}
            if "search" in url:
                return {"pairs": []}
            return {"pairs": [{"liquidity": {"usd": 50000}, "baseToken": {"address": "0xTOKEN"},
                               "pairCreatedAt": 1700000000000}]}
        _fetch_json = _fake_fetch2
        ok1, r1 = stage2_check({"network": "bsc", "name": "CLEAN / WBNB",
                                "base_token_address": "0xTOKEN", "fdv_usd": 100000,
                                "reserve_usd": 50000, "created_at_utc": "2026-11-22T00:00:00Z"})
        assert ok1 is True and any(w.startswith("T0_pardoned_blocked_dev_") for w in r1), r1
        # Same token but LP unlocked 100% -> no pardon, T0 blocks.
        def _fake_fetch3(url, timeout=20):
            d = _fake_fetch2(url, timeout)
            if "gopluslabs" in url:
                d["result"]["0xtoken"]["lp_holders"] = [
                    {"address": "0xABC", "percent": "1.0", "is_locked": 0, "is_contract": 0}]
            return d
        _fetch_json = _fake_fetch3
        ok2, r2 = stage2_check({"network": "bsc", "name": "DIRTY / WBNB",
                                "base_token_address": "0xTOKEN", "fdv_usd": 100000,
                                "reserve_usd": 50000, "created_at_utc": "2026-11-22T00:00:00Z"})
        assert ok2 is False and r2[0].startswith("T0_blocked_dev_permanent_"), r2
        _fetch_json = _orig_fetch
    BLOCKED_DEVS_PATH = _orig_devs_path
    print("  permanent blocked-dev list + structural pardon tests PASS")
    # Robinhood T2 via Blockscout holders — approved 2026-11-22, implemented
    # 2026-11-23. CUMROCKET-like (GoPlus clean: Top1 59.6% but a contract, so
    # the EOA-only rule passes it) must BLOCK on Blockscout Top1 >50%;
    # ATLAS-like (20.2%) must PASS; Blockscout down must warn, not block.
    import subprocess as _sp
    global _blockscout_top1
    _orig_bs = _blockscout_top1
    _orig_fetch2 = _fetch_json
    _orig_run = _sp.run
    class _FakeRun:
        def __init__(self, stdout):
            self.stdout = stdout
    def _fake_run(*a, **k):
        return _FakeRun('{"result": []}')  # T4 dev-history tokentx: no serial launcher
    def _rh_fetch(top_pct, hc):
        def _f(url, timeout=20):
            if "gopluslabs" in url:
                return {"result": {"0xtoken": {
                    "creator_address": "0xCREATOR", "creator_percent": "0.0",
                    "is_honeypot": "0", "is_blacklisted": "0", "is_mintable": "0",
                    "buy_tax": "0", "sell_tax": "0", "holder_count": hc,
                    "holders": [{"address": "0xTOP", "percent": str(top_pct),
                                 "is_contract": 1}],
                    "lp_holders": [{"address": "0xLOCK", "percent": "0.20",
                                    "is_locked": 1, "is_contract": 1}],
                    "honeypot_with_same_creator": "0"}}}
            if "search" in url:
                return {"pairs": []}
            return {"pairs": [{"liquidity": {"usd": 50000}, "baseToken": {"address": "0xTOKEN"},
                               "pairCreatedAt": 1700000000000}]}
        return _f
    try:
        _sp.run = _fake_run
        row_rh = {"network": "robinhood", "name": "RH / WETH",
                  "base_token_address": "0xTOKEN", "fdv_usd": 100000,
                  "reserve_usd": 50000, "created_at_utc": "2026-11-22T00:00:00Z"}
        _fetch_json = _rh_fetch(0.596, 14)
        _blockscout_top1 = lambda token, *a: (59.6, 14, True)
        ok_bs, r_bs = stage2_check(row_rh)
        assert ok_bs is False and r_bs[0] == "T2_blockscout_Top1_59.6%_>50%", r_bs
        _fetch_json = _rh_fetch(0.202, 13)
        _blockscout_top1 = lambda token, *a: (20.2, 13, True)
        ok_at, r_at = stage2_check(row_rh)
        assert ok_at is True and any(w == "T2_blockscout_Top1_20.2%_ok" for w in r_at), r_at
        _blockscout_top1 = lambda token, *a: (None, None, None)
        ok_dn, r_dn = stage2_check(row_rh)
        assert ok_dn is True and "T2_blockscout_no_holders_data_warning" in r_dn, r_dn
    finally:
        _fetch_json = _orig_fetch2
        _blockscout_top1 = _orig_bs
        _sp.run = _orig_run
    print("  Robinhood Blockscout T2 tests PASS: CUMROCKET-like blocks at 59.6%, ATLAS-like passes at 20.2%, Blockscout-down warns only")
    # delayed recheck + kill-switch decisions (pure logic, no API calls)
    assert recheck_decision(100000, 120000, 50000) == "enter"
    assert recheck_decision(100000, 50000, 50000) == "dead_dumped"
    assert recheck_decision(100000, 300000, 50000) == "ran_away"
    assert recheck_decision(100000, 120000, 4000) == "no_liq"
    assert entries_paused({"equity_paper_usd": 0.1387, "consecutive_losses": 1, "losses_today": {"2026-11-22": 2}}, "2026-11-22") == (False, "")
    assert entries_paused({"equity_paper_usd": 0.0832, "consecutive_losses": 1, "losses_today": {"2026-11-22": 2}}, "2026-11-22")[0] is True  # kill-switch floor $0.10
    assert entries_paused({"equity_paper_usd": 0.41, "consecutive_losses": 2, "losses_today": {}}, "2026-11-22")[0] is True  # existing brake
    # daily decay (John 2026-11-23, option B): a streak from yesterday clears
    # on a new WIB day, so the brake cannot stick forever with no positions
    st = {"consecutive_losses": 2, "consec_day": "2026-11-22"}
    assert apply_daily_decay(st, "2026-11-23") is True and st["consecutive_losses"] == 0 and st["consec_day"] == "2026-11-23"
    assert apply_daily_decay(st, "2026-11-23") is False
    assert entries_paused({"equity_paper_usd": 0.41, "consecutive_losses": 0, "losses_today": {}}, "2026-11-23") == (False, "")
    print("  daily decay tests PASS")
    # Top1 exclusions (John 2026-11-23): burn / PoolManager / pool contract
    # do not count as holders — FOBO (PoolManager 70.1%) and VOLT (burn
    # 70.2%) must not false-block
    _items = [
        {"address": {"hash": "0x0000000000000000000000000000000000000000", "is_contract": False}, "value": "700"},
        {"address": {"hash": "0x8366A39cc670b4001a1121b8f6a443a643e40951", "is_contract": True}, "value": "200"},
        {"address": {"hash": "0xPool", "is_contract": True}, "value": "50"},
        {"address": {"hash": "0xReal", "is_contract": False}, "value": "40"},
    ]
    _ex = {"0x0000000000000000000000000000000000000000",
           "0x8366a39cc670b4001a1121b8f6a443a643e40951", "0xpool"}
    assert _pick_top1(_items, _ex) == (40, False)
    assert _pick_top1(_items, set()) == (700, False)
    assert _pick_top1(_items, {"0x0000000000000000000000000000000000000000",
                                "0x8366a39cc670b4001a1121b8f6a443a643e40951",
                                "0xpool", "0xreal"}) == (None, None)
    print("  Top1 exclusion tests PASS")
    print("  delayed-recheck + kill-switch decision tests PASS")
    # stop test
    state2 = {"bankroll_paper_usd": 0.41, "cash_paper_usd": 0.41, "equity_paper_usd": 0.41, "positions": {}, "trades_today": {}, "losses_today": {}, "consecutive_losses": 0, "seen_pools": {}, "events": []}
    log_event = fake_log
    captured.clear()
    pos2 = open_position(state2, row0)
    update_position(state2, {"pool": "test_pool", "name": "TEST", "network": "bsc", "fdv_usd": 55000, "price_usd": "0.001", "buys_h1": 10, "sells_h1": 20})
    log_event = orig_log
    print("  stop test sells:", [e.get("reason") for e in captured if e.get("type") == "PAPER_SELL"])
    assert any("STOP" in e.get("reason", "") for e in captured if e.get("type") == "PAPER_SELL")
    # DNA test: entry 200k, peak $1.2M (6x), liq $250k, vol $800k, age 180 min, buys still strong
    state3 = {"bankroll_paper_usd": 0.41, "cash_paper_usd": 0.41, "equity_paper_usd": 0.41, "positions": {}, "trades_today": {}, "losses_today": {}, "consecutive_losses": 0, "seen_pools": {}, "events": []}
    log_event = fake_log
    captured.clear()
    pos3 = open_position(state3, {"pool": "dna_pool", "name": "DNA / WBNB", "network": "bsc", "fdv_usd": 200000, "price_usd": "0.001"})
    for mc, buys, sells, res, vol, age in [
        (400000, 200, 100, 250000, 800000, 60),
        (700000, 250, 120, 300000, 900000, 90),
        (1200000, 300, 150, 350000, 1000000, 180),
        (720000, 40, 90, 300000, 600000, 200),  # -40% from peak, sells>buys = confirmed top
    ]:
        update_position(state3, {"pool": "dna_pool", "name": "DNA", "network": "bsc",
            "fdv_usd": mc, "price_usd": "0.001", "buys_h1": buys, "sells_h1": sells,
            "reserve_usd": res, "volume_h1_usd": vol, "age_min": age})
    log_event = orig_log
    dna_sells = [e for e in captured if e.get("type") == "PAPER_SELL"]
    print("  DNA test sells:", [(s["reason"][:40], s["pct_of_original"], s["remaining_pct"]) for s in dna_sells])
    assert any("MOONBAG" in s.get("reason", "") for s in dna_sells), "DNA T3 should keep a moonbag"
    assert "dna_pool" in state3["positions"] and state3["positions"]["dna_pool"]["remaining_pct"] == 10.0, "moonbag should be 10% remaining"
    # moonbag exit on -70% from peak
    log_event = fake_log
    update_position(state3, {"pool": "dna_pool", "name": "DNA", "network": "bsc",
        "fdv_usd": 360000, "price_usd": "0.001", "buys_h1": 20, "sells_h1": 80,
        "reserve_usd": 200000, "volume_h1_usd": 200000, "age_min": 220})
    log_event = orig_log
    assert "dna_pool" not in state3["positions"], "moonbag should exit at -70% from peak"
    print("  DNA moonbag test PASS: kept 10%, exited at -70% from peak")
    # Gas test (John 2026-11-26): priced stub — BSC at 0.05 gwei, BNB $600.
    # Swap 120,000 gas = $0.0036; approve 50,000 gas = $0.0015.
    gas_cost_usd = lambda network, units: units * 0.05e-9 * 600
    log_event = fake_log
    captured.clear()
    state4 = {"bankroll_paper_usd": 0.41, "cash_paper_usd": 0.45, "equity_paper_usd": 0.45, "positions": {}, "trades_today": {}, "losses_today": {}, "consecutive_losses": 0, "seen_pools": {}, "events": []}
    pos4 = open_position(state4, {"pool": "gas_pool", "name": "GAS / WBNB", "network": "bsc", "fdv_usd": 100000, "price_usd": "0.001"})
    assert pos4["stake_usd"] == 0.18
    assert abs(state4["cash_paper_usd"] - (0.45 - 0.18 - 0.0036)) < 0.0001, f"buy gas not deducted: cash {state4['cash_paper_usd']}"
    update_position(state4, {"pool": "gas_pool", "name": "GAS", "network": "bsc", "fdv_usd": 200000, "price_usd": "0.001", "buys_h1": 100, "sells_h1": 50})
    log_event = orig_log
    gas_sells = [e for e in captured if e.get("type") == "PAPER_SELL"]
    assert len(gas_sells) == 1 and abs(gas_sells[0]["gas_usd"] - 0.0051) < 0.0001, f"first sell should pay swap+approve gas $0.0051, got {gas_sells}"
    assert abs(gas_sells[0]["realised_usd"] - (0.18 - 0.0051)) < 0.0001, f"T1 net should be $0.1749, got {gas_sells[0]['realised_usd']}"
    assert abs(state4["positions"]["gas_pool"]["gas_paid_usd"] - 0.0087) < 0.0001
    print("  Gas test PASS: buy $0.0036 + first sell $0.0051 deducted, T1 net $0.1749")
    gas_cost_usd = orig_gas
    print("Paper test PASS: T1/T2/T3 average + DNA moonbag + stop all work as designed")
    return True

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--poll-once", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--live", type=int, default=0)
    args = ap.parse_args()
    if args.test:
        run_test()
    elif args.live:
        while True:
            try:
                poll_once()
            except KeyboardInterrupt:
                break
            time.sleep(args.live)
    else:
        poll_once()
