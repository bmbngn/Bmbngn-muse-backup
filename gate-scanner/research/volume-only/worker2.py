"""Worker 2 — VOLUME-ONLY test: (c) effort-vs-result, (d) volume percentile.
Fixed definitions (see worker2-effort.md). Volume = QUOTE volume (USDT).
No lookahead: trailing-30d stats use strictly prior bars only, full window required.
"""
import zipfile, glob, json
import numpy as np
import pandas as pd

BASE = '/home/hatch/workspace/gate-scanner/research/data'
OUT = '/home/hatch/workspace/gate-scanner/research/volume-only'
COINS = ["btc","eth","bnb","pepe","sol","link","tao","render","fet","axs","sand","imx",
         "arb","op","strk","pendle","qnt","polyx","fil","ar","theta","uni","aave","inj"]
T0, T1 = 1725148800000, 1795737600000  # 2024-09-01 .. 2026-11-27 00:00 UTC (ms)
FEE = 0.0015
WIN = {'15m': 2880, '1h': 720}  # trailing 30 days in bars
RULES = ['c1_long_on_lowvol','c2_short_on_highvol','d_high_q','d_low_q','d_top_decile','d_bot_decile']

def load(coin, tf):
    suffix = {'15m': '15', '1h': '1h'}[tf]
    dfs = []
    for f in sorted(glob.glob(f'{BASE}/{coin}_klines{suffix}/*.zip')):
        with zipfile.ZipFile(f) as z:
            x = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0,1,2,3,4,7],
                            names=['ts','open','high','low','close','qvol'])
            x['ts'] = np.where(x['ts'] > 10**14, x['ts'] // 1000, x['ts'])
            dfs.append(x)
    df = pd.concat(dfs).sort_values('ts').drop_duplicates('ts')
    df = df[(df.ts >= T0) & (df.ts < T1)].reset_index(drop=True)
    df['range'] = df.high - df.low
    df['rpuv'] = df['range'] / df['qvol'].replace(0, np.nan)
    return df

def trail(df, col, q, w):
    return df[col].shift(1).rolling(w, min_periods=w).quantile(q).values

def pnl_vec(entry, direction, rng, high, low, close, idx):
    n = len(idx)
    H = np.stack([high[idx + k] for k in range(1, 5)], axis=1)
    L = np.stack([low[idx + k] for k in range(1, 5)], axis=1)
    tp_touch = (H - entry[:, None]) * direction[:, None] >= 3 * rng[:, None]
    sl_touch = (L - entry[:, None]) * direction[:, None] <= -1.5 * rng[:, None]
    exit_px = close[idx + 4].copy().astype(float)
    resolved = np.zeros(n, dtype=bool)
    for k in range(4):
        sl = sl_touch[:, k] & ~resolved
        tp = tp_touch[:, k] & ~resolved & ~sl   # same-bar both touched -> SL first (conservative)
        exit_px[sl] = entry[sl] - direction[sl] * 1.5 * rng[sl]
        exit_px[tp] = entry[tp] + direction[tp] * 3.0 * rng[tp]
        resolved |= sl | tp
    return direction * (exit_px - entry) / entry - FEE

def max_dd(rets_chron):
    eq = np.concatenate([[0.0], np.cumsum(rets_chron)])
    return float((eq - np.maximum.accumulate(eq)).min())

def summarise(ts, direction, ret4, ret1, pnl, base_up):
    """ts/direction/ret4/ret1/pnl are pooled arrays (pnl aligned to same order as others)."""
    n = len(ts)
    hit4 = ((np.sign(ret4) == direction) & (ret4 != 0))
    hit1 = ((np.sign(ret1) == direction) & (ret1 != 0))
    n_long = int((direction == 1).sum()); n_short = n - n_long
    chance = (n_long * base_up + n_short * (1 - base_up)) / n if n else None
    order = np.argsort(ts, kind='stable')
    return dict(n=n, n_long=n_long, n_short=n_short,
                hit_rate_4bar=float(hit4.mean()) if n >= 100 else None,
                hit_rate_1bar=float(hit1.mean()) if n >= 100 else None,
                chance_hit_rate=float(chance),
                hit_minus_chance=float(hit4.mean() - chance) if n >= 100 else None,
                mean_ret4=float(ret4.mean()), mean_abs_ret4=float(np.abs(ret4).mean()),
                pnl_n=int(len(pnl)), pnl_win_rate=float((pnl > 0).mean()) if len(pnl) >= 100 else None,
                pnl_per_trade=float(pnl.mean()) if len(pnl) else None,
                pnl_total=float(pnl.sum()) if len(pnl) else None,
                pnl_max_dd=float(max_dd(pnl[order])) if len(pnl) else None)

def split_stats(ts, direction, ret4, ret1, pnl, base_up):
    order = np.argsort(ts, kind='stable')
    cut = int(0.7 * len(order))
    first, last = order[:cut], order[cut:]
    return {'first70': summarise(ts[first], direction[first], ret4[first], ret1[first], pnl[first], base_up),
            'last30': summarise(ts[last], direction[last], ret4[last], ret1[last], pnl[last], base_up)}

final = {'volume_measure': 'quote_volume_usdt',
         'window': '2024-09-01 to 2026-11-26 (Binance klines, monthly zips + daily Nov 2026 zips)',
         'coins': COINS, 'rules': {}}
per_coin_out = {}

for tf in ['15m', '1h']:
    w = WIN[tf]
    pooled = {r: {'ts': [], 'dir': [], 'ret4': [], 'ret1': [], 'pnl': []} for r in RULES}
    coin_dd = {r: [] for r in RULES}  # per-coin sequential cumulative-sum drawdown (pp)
    base_up_list, base_abs_list = [], []
    per_coin_out[tf] = {}
    for coin in COINS:
        df = load(coin, tf)
        rq1, rq3 = trail(df, 'range', 0.25, w), trail(df, 'range', 0.75, w)
        vq1, vq3 = trail(df, 'qvol', 0.25, w), trail(df, 'qvol', 0.75, w)
        vp10, vp90 = trail(df, 'qvol', 0.10, w), trail(df, 'qvol', 0.90, w)
        rpuv_med = trail(df, 'rpuv', 0.50, w)
        elig = (~np.isnan(rq1)) & (np.arange(len(df)) + 4 < len(df))
        sig_dir = np.sign(df.close.values - df.open.values)
        r, qv = df['range'].values, df['qvol'].values
        close, high, low = df.close.values, df.high.values, df.low.values
        bi = np.where(elig)[0]
        base_up_list.append((close[bi + 4] > close[bi]))
        base_abs_list.append(np.abs(close[bi + 4] / close[bi] - 1))
        masks = {
            'c1_long_on_lowvol': (r >= rq3) & (qv <= vq1) & (sig_dir != 0),
            'c2_short_on_highvol': (r <= rq1) & (qv >= vq3) & (sig_dir != 0),
            'd_high_q': (qv >= vq3) & (sig_dir != 0),
            'd_low_q': (qv <= vq1) & (sig_dir != 0),
            'd_top_decile': (qv >= vp90) & (sig_dir != 0),
            'd_bot_decile': (qv <= vp10) & (sig_dir != 0),
        }
        dirs = {'c1_long_on_lowvol': -sig_dir, 'c2_short_on_highvol': sig_dir,
                'd_high_q': sig_dir, 'd_low_q': sig_dir,
                'd_top_decile': sig_dir, 'd_bot_decile': sig_dir}
        rpuv_ratio = df['rpuv'].values / rpuv_med
        per_coin_out[tf][coin] = {}
        for name, m in masks.items():
            m = m & elig
            idx = np.where(m)[0]
            d = dirs[name][idx]
            ret4 = close[idx + 4] / close[idx] - 1
            ret1 = close[idx + 1] / close[idx] - 1
            v = (r[idx] > 0)
            pnl = pnl_vec(close[idx][v], d[v], r[idx][v], high, low, close, idx[v])
            pnl_full = np.full(len(idx), np.nan); pnl_full[v] = pnl
            keep = ~np.isnan(pnl_full)
            rec = dict(ts=df.ts.values[idx][keep], dir=d[keep], ret4=ret4[keep],
                       ret1=ret1[keep], pnl=pnl_full[keep])
            if len(pnl) >= 20:
                coin_dd[name].append(max_dd(pnl))  # pnl already chronological (idx ascending)
            for k in pooled[name]:
                pooled[name][k].append(rec[k])
            n = len(idx)
            per_coin_out[tf][coin][name] = dict(
                n=n,
                hit_rate_4bar=float((((np.sign(ret4) == d) & (ret4 != 0)).mean())) if n >= 100 else None,
                rpuv_ratio_median=float(np.nanmedian(rpuv_ratio[idx])) if name.startswith('c') else None)
    base_up = float(np.concatenate(base_up_list).mean())
    base_n = int(sum(len(x) for x in base_up_list))
    base_abs = float(np.concatenate(base_abs_list).mean())
    print(f"{tf}: base P(up next 4 bars)={base_up:.4f} n={base_n:,} mean|ret4|={base_abs:.4%}")
    final['rules'][tf] = {'base_rate_up_4bar': base_up, 'base_n': base_n,
                          'base_mean_abs_ret4': base_abs, 'per_rule': {}}
    for name in RULES:
        p = {k: np.concatenate(v) for k, v in pooled[name].items()}
        s = summarise(p['ts'], p['dir'], p['ret4'], p['ret1'], p['pnl'], base_up)
        dd = np.array(coin_dd[name])
        s['pnl_max_dd_median_coin'] = float(np.median(dd)) if len(dd) else None
        s['pnl_max_dd_worst_coin'] = float(dd.min()) if len(dd) else None
        s['splits'] = split_stats(p['ts'], p['dir'], p['ret4'], p['ret1'], p['pnl'], base_up)
        final['rules'][tf]['per_rule'][name] = s
        print(f"  {tf} {name}: n={s['n']:,} hit4={s['hit_rate_4bar']:.4f} chance={s['chance_hit_rate']:.4f} "
              f"d={s['hit_minus_chance']:+.4f} pnl/trade={s['pnl_per_trade']:+.4%} total={s['pnl_total']:+.2f} win={s['pnl_win_rate']:.3f}")

final['per_coin'] = per_coin_out
with open(f'{OUT}/worker2-effort.json', 'w') as f:
    json.dump(final, f, indent=1)
print("wrote worker2-effort.json")
