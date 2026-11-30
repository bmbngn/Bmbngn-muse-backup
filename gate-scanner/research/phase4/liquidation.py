"""Phase 4 shared liquidation math — Binance USD-M isolated margin.

Exact formula (not the linear approximation), from Binance's FAQ
"How to Calculate Liquidation Price of USD-M Futures Contracts"
(Binance Support; formula as published there, quoted in full below):

    LP = (WB - TMM1 + UPNL1 + cum - side * Q * EP) / (Q * MMR - side * Q)

    WB   = wallet balance (isolated mode: the position's own margin)
    TMM1, UPNL1 = maintenance margin / unrealised PnL of OTHER contracts
                   (both 0 in isolated mode)
    cum  = maintenance amount of the position's tier (0 in tier 1)
    side = +1 long, -1 short; Q = size; EP = entry price
    MMR  = maintenance margin rate of the position's tier

Maintenance margin itself:  MM = Notional * MMR - maintenance amount
(Binance "Leverage & Margin" trading-rules page).

Isolated, no added margin, tier 1 (cum = 0), WB = Q*EP/L:

    long:  LP = EP * (1 - 1/L) / (1 - MMR)
    short: LP = EP * (1 + 1/L) / (1 + MMR)

Adverse-move distance from entry (fraction of entry price):

    long:  d = (1/L - MMR) / (1 - MMR)
    short: d = (1/L - MMR) / (1 + MMR)

The two sides differ slightly (denominator 1-MMR vs 1+MMR): at 20x /
0.4% the long liquidates 4.6185% below entry, the short 4.5817% above.
The often-quoted 1/L - MMR (4.60% at 20x / 0.4%) is the LINEAR
approximation: it charges maintenance margin on the ENTRY value instead
of the liquidation value, and understates the long distance by 0.0185pp.

NO taker-fee term: Binance's documented liquidation-price formula
contains no fee term. The liquidation clearance fee (e.g. 1.25% of
notional on BTCUSDT) is charged at liquidation, after the fact — it does
not move the liquidation price. Fees/funding change realised PnL, not LP.

Tier-1 scope: every Phase 4 position is tiny (10% of ~$1 equity at 20x
= ~$2 notional, far below the smallest tier-1 cap of $5,000), so tier 1
applies throughout and cum = 0 for every coin. Positions above a tier-1
cap would need the full formula with that tier's cum.

Sources (fetched 2026-11-27):
- Formula: Binance Support FAQ "Binance Futures Liquidation Protocols"
  (binance.com/en/support/faq/detail/360033525271 — trigger condition
  "Collateral < Maintenance Margin", mark-price trigger, MM definition)
  plus the FAQ's formula as quoted by two independent sources citing it.
  Verified against Binance's own worked example: $10,000 BTC long at
  20x from $75,000, MMR 0.400% -> LP $71,536.14 (4.62% below entry);
  the same short -> $78,436.25 (4.58% above). Both reproduce exactly.
- Tier-1 MMR per coin: Binance leverage-bracket data as collected
  2026-11-27 11:12 UTC (dexgc per-symbol Binance pages, which mirror
  Binance's public bracket API). fapi.binance.com is 451 geo-blocked
  from this VM (verified) and Binance's own Leverage & Margin page is
  JS-gated ("No Data" in a text fetch), so the live Binance API could
  not be read directly. Cross-checks against Binance's own announcements
  agree where available: BTC/ETH 0.40%, SOL 0.50%, 1000PEPE 0.65%,
  BNB 0.50%. One supersession caught by the fresh snapshot: AXS tier 1
  was 0.70% per Binance's 2025-03-11 announcement but is 1.00% in the
  2026-11-27 snapshot — the snapshot value is used.
- Gate cross-check (appendix only, NOT used for the math): Gate's public
  GET /futures/usdt/contracts, fetched 2026-11-27, gives a single
  maintenance_rate per contract (BTC/ETH 0.30%, POLYX 4.0%, etc.).
  Gate is the funding venue of record; Binance MMR is used for
  liquidation because the Phase 4 order specifies it. Strategy workers:
  if you ever switch liquidation to Gate's schedule, use GATE_MMR below
  and note Gate's rates differ materially (e.g. POLYX 4.0% vs 1.5%).

Usage:
    from liquidation import liq_distance, liq_price, sl_cap, MMR
    d = liq_distance(20, MMR["BTC"])          # 0.0461847... (long)
    lp = liq_price(75000, "long", 20, MMR["BTC"])  # 71536.14...
    cap = sl_cap(d)                            # 0.0369478 (3.69%)
"""

# Binance USD-M tier-1 (smallest notional bracket) maintenance margin
# rates, as fractions. Collected 2026-11-27 11:12 UTC; tier-1 notional cap
# and max leverage in TIER1_CAP_USD / TIER1_MAX_LEV.
MMR = {
    "BTC": 0.0040, "ETH": 0.0040, "BNB": 0.0050, "PEPE": 0.0065,
    "SOL": 0.0050, "LINK": 0.0050, "TAO": 0.0100, "RENDER": 0.0100,
    "FET": 0.0100, "AXS": 0.0100, "SAND": 0.0100, "IMX": 0.0100,
    "ARB": 0.0060, "OP": 0.0060, "STRK": 0.0100, "PENDLE": 0.0100,
    "QNT": 0.0100, "POLYX": 0.0150, "FIL": 0.0100, "AR": 0.0100,
    "THETA": 0.0100, "UNI": 0.0060, "AAVE": 0.0100, "INJ": 0.0100,
}
# Binance symbol per coin (PEPE trades as 1000PEPEUSDT on Binance).
BINANCE_SYMBOL = {
    "BTC": "BTCUSDT", "ETH": "ETHUSDT", "BNB": "BNBUSDT",
    "PEPE": "1000PEPEUSDT", "SOL": "SOLUSDT", "LINK": "LINKUSDT",
    "TAO": "TAOUSDT", "RENDER": "RENDERUSDT", "FET": "FETUSDT",
    "AXS": "AXSUSDT", "SAND": "SANDUSDT", "IMX": "IMXUSDT",
    "ARB": "ARBUSDT", "OP": "OPUSDT", "STRK": "STRKUSDT",
    "PENDLE": "PENDLEUSDT", "QNT": "QNTUSDT", "POLYX": "POLYXUSDT",
    "FIL": "FILUSDT", "AR": "ARUSDT", "THETA": "THETAUSDT",
    "UNI": "UNIUSDT", "AAVE": "AAVEUSDT", "INJ": "INJUSDT",
}
TIER1_CAP_USD = {
    "BTC": 300_000, "ETH": 300_000, "BNB": 10_000, "PEPE": 20_000,
    "SOL": 50_000, "LINK": 10_000, "TAO": 10_000, "RENDER": 5_000,
    "FET": 5_000, "AXS": 5_000, "SAND": 5_000, "IMX": 5_000,
    "ARB": 5_000, "OP": 10_000, "STRK": 5_000, "PENDLE": 5_000,
    "QNT": 5_000, "POLYX": 5_000, "FIL": 20_000, "AR": 5_000,
    "THETA": 5_000, "UNI": 10_000, "AAVE": 50_000, "INJ": 10_000,
}
TIER1_MAX_LEV = {
    "BTC": 150, "ETH": 150, "BNB": 75, "PEPE": 75,
    "SOL": 100, "LINK": 75, "TAO": 75, "RENDER": 75,
    "FET": 75, "AXS": 75, "SAND": 75, "IMX": 75,
    "ARB": 75, "OP": 75, "STRK": 75, "PENDLE": 75,
    "QNT": 75, "POLYX": 50, "FIL": 75, "AR": 75,
    "THETA": 75, "UNI": 75, "AAVE": 75, "INJ": 75,
}

# Gate.io base maintenance_rate per contract (public /contracts endpoint,
# fetched 2026-11-27). Reference only — NOT used by the functions below.
# Note Gate's PEPE contract is PEPE_USDT (not 1000PEPE_USDT), and Gate
# settles funding every 4h (not 8h) on TAO, RENDER, IMX, STRK, POLYX.
GATE_MMR = {
    "BTC": 0.003, "ETH": 0.003, "BNB": 0.0066, "PEPE": 0.0065,
    "SOL": 0.005, "LINK": 0.0065, "TAO": 0.01, "RENDER": 0.01,
    "FET": 0.01, "AXS": 0.01, "SAND": 0.005, "IMX": 0.01,
    "ARB": 0.01, "OP": 0.01, "STRK": 0.008333, "PENDLE": 0.008333,
    "QNT": 0.025, "POLYX": 0.04, "FIL": 0.01, "AR": 0.01,
    "THETA": 0.01, "UNI": 0.007, "AAVE": 0.0066, "INJ": 0.01,
}
GATE_FUNDING_INTERVAL_S = {
    "BTC": 28800, "ETH": 28800, "BNB": 28800, "PEPE": 28800,
    "SOL": 28800, "LINK": 28800, "TAO": 14400, "RENDER": 14400,
    "FET": 28800, "AXS": 28800, "SAND": 28800, "IMX": 14400,
    "ARB": 28800, "OP": 28800, "STRK": 14400, "PENDLE": 28800,
    "QNT": 28800, "POLYX": 14400, "FIL": 28800, "AR": 28800,
    "THETA": 28800, "UNI": 28800, "AAVE": 28800, "INJ": 28800,
}


def liq_distance(leverage, maint_margin_rate, side="long"):
    """Adverse-move fraction from entry to liquidation, isolated margin.

    leverage: e.g. 20. maint_margin_rate: fraction, e.g. 0.004.
    side: "long" (default) or "short". Exact Binance formula, tier 1
    (maintenance amount 0), no added margin, no fee term (there is none
    in Binance's documented formula).
    """
    if leverage <= 0:
        raise ValueError("leverage must be positive")
    if not 0 <= maint_margin_rate < 1:
        raise ValueError("maint_margin_rate must be in [0, 1)")
    if leverage * maint_margin_rate >= 1:
        raise ValueError("leverage * maint_margin_rate must be < 1")
    inv = 1.0 / leverage
    if side == "long":
        return (inv - maint_margin_rate) / (1.0 - maint_margin_rate)
    if side == "short":
        return (inv - maint_margin_rate) / (1.0 + maint_margin_rate)
    raise ValueError('side must be "long" or "short"')


def liq_price(entry, side, leverage, maint_margin_rate):
    """Liquidation price for an isolated position.

    entry: entry price (> 0). side: "long" or "short".
    Exact Binance formula, tier 1 (maintenance amount 0), no added
    margin. Triggered on the mark price, not the last price.
    """
    if entry <= 0:
        raise ValueError("entry must be positive")
    if side == "long":
        return entry * (1.0 - 1.0 / leverage) / (1.0 - maint_margin_rate)
    if side == "short":
        return entry * (1.0 + 1.0 / leverage) / (1.0 + maint_margin_rate)
    raise ValueError('side must be "long" or "short"')


def sl_cap(liq_dist):
    """Phase 4 stop-loss cap: 0.8 * liquidation distance.

    Takes a liquidation distance (fraction) as returned by
    liq_distance(); stops must sit strictly inside this cap.
    """
    return 0.8 * liq_dist


def liq_distance_20x(coin, side="long"):
    """Liquidation distance at fixed 20x for one of the 24 coins."""
    return liq_distance(20, MMR[coin], side)


# Precomputed 20x distances / caps (fractions) for the 24 coins.
LIQ_DISTANCE_20X = {c: liq_distance_20x(c) for c in MMR}
SL_CAP_20X = {c: sl_cap(d) for c, d in LIQ_DISTANCE_20X.items()}


def _self_test():
    # 1. Task's headline check: 20x, 0.4% -> 0.0461847... (exact), NOT
    #    the 0.046 linear approximation; cap 0.8x -> 0.0369478...
    d = liq_distance(20, 0.004)
    assert abs(d - 0.04618473895582329) < 1e-12, d
    assert abs(d - 0.046) > 1e-4, "must differ from the linear approx"
    assert abs(sl_cap(d) - 0.03694779116465863) < 1e-12
    # 2. Binance's own worked example: $10,000 BTC long at 20x from
    #    $75,000, MMR 0.400% -> LP $71,536.14; short -> $78,436.25.
    assert abs(liq_price(75000, "long", 20, 0.004) - 71536.14) < 0.01
    assert abs(liq_price(75000, "short", 20, 0.004) - 78436.25) < 0.01
    # 3. Short distance differs from long (denominator 1+m vs 1-m).
    ds = liq_distance(20, 0.004, "short")
    assert abs(ds - 0.04581673306772908) < 1e-12, ds
    assert ds < d
    # 4. Price/distance consistency on every coin, both sides.
    for coin, m in MMR.items():
        for side in ("long", "short"):
            dd = liq_distance(20, m, side)
            lp = liq_price(100.0, side, 20, m)
            if side == "long":
                assert abs((100.0 - lp) / 100.0 - dd) < 1e-12
            else:
                assert abs((lp - 100.0) / 100.0 - dd) < 1e-12
            assert 0 < dd < 1.0 / 20, (coin, side, dd)
            assert 0 < sl_cap(dd) < dd
    # 5. Sanity at other leverages (10x / 0.4% long = 9.6399...%).
    assert abs(liq_distance(10, 0.004) - 0.0963855421686747) < 1e-12
    assert abs(liq_price(60000, "long", 10, 0.004) - 54216.87) < 0.01
    print("liquidation.py self-test: all checks passed")


if __name__ == "__main__":
    _self_test()
