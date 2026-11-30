# =====================================================================
# TRIGGER-BIGMOVE: P(big move >= threshold in the TRIGGER direction)
# User's idea: when a set of 3-4 conditions all align in ONE direction,
# does price have a higher chance of a BIG move in that direction over
# the next 1-2h or up to 24h? Different from combo-30 (direction-right
# and the +1.5%/-1% race) — this batch tests the conditional probability
# of a big move in the trigger's direction.
#
# DESIGN (fixed BEFORE testing):
# - Event grid: same aligned 15m bars as combo-30 (N bars, SPLIT 70/30).
# - Each trigger = conjunction of 3-4 conditions from AT[s], all aligned
#   in ONE direction (long triggers and short triggers separate).
# - Events deduped: after a trigger fires for a coin, the next 96 bars
#   (24h) are skipped for that coin+trigger, so outcome windows never
#   overlap. Raw fire count (no dedupe) is reported separately as the
#   scan-viability frequency.
# - OUTCOMES per event (from the trigger bar's close): directional return
#   r_dir = C[i+h]/C[i]-1 for LONG, -(C[i+h]/C[i]-1) for SHORT, at
#   horizons 1h (4 bars), 2h (8), 24h (96). P(r_dir >= thr) for
#   thr = 2%, 3%, 5%; mean and median r_dir. PRIMARY headline: 24h >=3%.
# - BASE RATES: same quantities unconditionally over all VALID bars, per
#   direction / horizon / threshold / period. A trigger "works" only if it
#   beats its own-direction base on the HOLDOUT.
# - n>=100 per period cell to headline a rate; smaller cells are shown
#   with n and flagged as insufficient.
# =====================================================================
OUT = '/home/hatch/workspace/gate-scanner/research/trigger-bigmove'
os.makedirs(OUT, exist_ok=True)

HORIZONS = {'1h': 4, '2h': 8, '24h': 96}
THRESHOLDS = [0.02, 0.03, 0.05]
N_MONTHS = (common[-1] - common[0]).days / 30.44  # ~26.3

FWD = {}
for s in COINS:
    c = C[s]
    FWD[s] = {}
    for name, k in HORIZONS.items():
        r = np.full(N, np.nan)
        r[:N - k] = c[k:] / c[:N - k] - 1.0
        FWD[s][name] = r

# --- base rates: P(directional move >= thr), per horizon/threshold/direction/period ---
PERIODS = {'disc': lambda i: i < SPLIT, 'hold': lambda i: i >= SPLIT, 'pool': lambda i: True}
BASE_BIG = {}
for hname in HORIZONS:
    for thr in THRESHOLDS:
        for dname, is_short in (('LONG', False), ('SHORT', True)):
            for pname, psel in PERIODS.items():
                vals = []
                for s in COINS:
                    r = FWD[s][hname]
                    m = VALID & np.array([psel(i) for i in range(N)])
                    rr = r[m]
                    rr = rr[~np.isnan(rr)]
                    vals.append((-rr if is_short else rr) >= thr)
                v = np.concatenate(vals)
                p = float(v.mean()); n = int(len(v))
                BASE_BIG[(hname, thr, dname, pname)] = dict(p=p, n=n, ci=list(wilson(p, n)))
        # either-direction base (magnitude)
        for pname, psel in PERIODS.items():
            vals = []
            for s in COINS:
                r = FWD[s][hname]
                m = VALID & np.array([psel(i) for i in range(N)])
                rr = r[m]
                rr = rr[~np.isnan(rr)]
                vals.append(np.abs(rr) >= thr)
            v = np.concatenate(vals)
            p = float(v.mean()); n = int(len(v))
            BASE_BIG[(hname, thr, 'EITHER', pname)] = dict(p=p, n=n, ci=list(wilson(p, n)))

print('BASE RATES (pooled, VALID bars):', flush=True)
for hname in HORIZONS:
    for thr in THRESHOLDS:
        print(f"  {hname} >={thr*100:.0f}%: LONG {BASE_BIG[(hname, thr, 'LONG', 'pool')]['p']*100:.1f}% | "
              f"SHORT {BASE_BIG[(hname, thr, 'SHORT', 'pool')]['p']*100:.1f}% | "
              f"EITHER {BASE_BIG[(hname, thr, 'EITHER', 'pool')]['p']*100:.1f}%", flush=True)

# =====================================================================
# THE 20 TRIGGERS (each 3-4 conditions, one direction)
# =====================================================================
# (mask_fn, is_short, label, prior-evidence justification)
TRIG = {
 # --- LONG ---
 'T01': (lambda a: a['FRESH'] & a['BIAS_U'] & a['PU'], False,
         'fresh anchor + bias LONG + bullish pattern',
         'scanner logic + fresh anchor (fresh 53.6% hit, bias alone 50.5%)'),
 'T02': (lambda a: a['SW12_U'] & a['HTF_U'] & a['VOLREG'], False,
         'sweep low + HTF swing low + hot vol',
         'sweep+HTF best single part 54.0% dir; hot vol = magnitude input'),
 'T03': (lambda a: a['MOMREV_U'] & a['RSI_U'] & a['VOLREG'], False,
         'mom-reversal (bottom-decile 24h) + RSI<30 + hot vol',
         'top-decile momentum reverses (44.8% up); RSI extremes mark vol'),
 'T04': (lambda a: a['PU'] & a['PCTB_U'] & a['VOLSPIKE'], False,
         'bullish pattern + %B<0.05 + volume-spike day',
         'pattern+%B+near-level was most robust combo (63.1% holdout dir)'),
 'T05': (lambda a: a['BRK_U'] & a['SW_U'] & a['RSI_U'], False,
         '4h structure break up + sweep low + RSI<30',
         'break + sweep-against fade structure; exhaustion on the dip'),
 'T06': (lambda a: a['DAY3_DN'] & a['VOLREG'] & a['PU'], False,
         'prior day <=-3% + hot vol + bullish pattern',
         'after -3% day next day up only 46.1% — fade needs the pattern'),
 'T07': (lambda a: a['SW_U'] & a['FRESH'] & a['VOLREG'], False,
         'sweep low + fresh anchor + hot vol',
         'combo-30 H29: 42.1% holdout race — sweep+fresh+hot'),
 'T08': (lambda a: a['FRESH'] & a['BIAS_U'] & a['RSI_U'], False,
         'fresh anchor + bias LONG + RSI<30',
         'fresh anchor + exhaustion in the bias direction'),
 'T09': (lambda a: a['NR7'] & a['PU'] & a['VOLREG'], False,
         'NR7 compression day + bullish pattern + hot vol',
         'NR7 alone marks quiet (14.2% big) — pattern+vol is the test'),
 'T10': (lambda a: a['PU'] & a['SMA_U'] & a['VOLREG'] & a['VOLREL'], False,
         'bullish pattern + above SMA200 + hot vol + climax volume (4)',
         'pattern+regime+hot market was H26, best holdout race 45.1%'),
 # --- SHORT ---
 'T11': (lambda a: a['FRESH'] & a['BIAS_B'] & a['PB'], True,
         'fresh anchor + bias SHORT + bearish pattern',
         'mirror of T01 — scanner logic + fresh anchor, short side'),
 'T12': (lambda a: a['SW12_B'] & a['HTF_B'] & a['VOLREG'], True,
         'sweep high + HTF swing high + hot vol',
         'mirror of T02 — sweep+HTF+hot vol'),
 'T13': (lambda a: a['MOMREV_B'] & a['RSI_B'] & a['VOLREG'], True,
         'mom-reversal (top-decile 24h) + RSI>70 + hot vol',
         'mirror of T03 — fade the extended move'),
 'T14': (lambda a: a['PB'] & a['PCTB_B'] & a['VOLSPIKE'], True,
         'bearish pattern + %B>0.95 + volume-spike day',
         'mirror of T04'),
 'T15': (lambda a: a['BRK_B'] & a['SW_B'] & a['RSI_B'], True,
         '4h structure break down + sweep high + RSI>70',
         'mirror of T05'),
 'T16': (lambda a: a['DAY3_UP'] & a['VOLREG'] & a['PB'], True,
         'prior day >=+3% + hot vol + bearish pattern',
         'after +3% day next day up 45.9% — fade needs the pattern'),
 'T17': (lambda a: a['SW_B'] & a['FRESH'] & a['VOLREG'], True,
         'sweep high + fresh anchor + hot vol',
         'mirror of T07'),
 'T18': (lambda a: a['FRESH'] & a['BIAS_B'] & a['RSI_B'], True,
         'fresh anchor + bias SHORT + RSI>70',
         'mirror of T08'),
 'T19': (lambda a: a['NR7'] & a['PB'] & a['VOLREG'], True,
         'NR7 compression day + bearish pattern + hot vol',
         'mirror of T09'),
 'T20': (lambda a: a['PB'] & a['SMA_B'] & a['VOLREG'] & a['VOLREL'], True,
         'bearish pattern + below SMA200 + hot vol + climax volume (4)',
         'mirror of T10'),
}


def collect_events(mask_fn, is_short):
    """Returns (deduped events [(coin, idx)], raw_fire_count_all_bars).
    Dedupe: 96-bar (24h) gap per coin after a taken event."""
    events = []
    raw = 0
    for s in COINS:
        m = mask_fn(AT[s])
        raw += int(m.sum())
        idxs = np.where(m & VALID)[0]
        last_taken = -10**9
        for i in idxs:
            if i - last_taken >= 96:
                events.append((s, int(i)))
                last_taken = int(i)
    return events, raw


def eval_trigger(events, is_short):
    """Per-period big-move stats for deduped events."""
    out = {}
    for pname, psel in PERIODS.items():
        ev = [(c, i) for (c, i) in events if psel(i)]
        n = len(ev)
        d = dict(n=n, n_short=int(is_short) * n, n_long=int(not is_short) * n)
        # distinct coin-days (dedupe gap >= 24h, so expect == n; verify)
        days = set()
        for c, i in ev:
            days.add((c, datetime.fromtimestamp(T[c][i], timezone.utc).date()))
        d['n_days'] = len(days)
        for hname in HORIZONS:
            for thr in THRESHOLDS:
                hits = 0
                for c, i in ev:
                    r = FWD[c][hname][i]
                    if np.isnan(r):
                        continue
                    rd = -r if is_short else r
                    hits += int(rd >= thr)
                p = hits / n if n else None
                d[f'p_{hname}_{int(thr*100)}'] = p
                d[f'ci_{hname}_{int(thr*100)}'] = list(wilson(p, n)) if p is not None else [None, None]
            # mean / median directional move at this horizon
            rs = []
            for c, i in ev:
                r = FWD[c][hname][i]
                if not np.isnan(r):
                    rs.append(-r if is_short else r)
            rs = np.array(rs)
            d[f'mean_{hname}'] = float(np.mean(rs)) if len(rs) else None
            d[f'median_{hname}'] = float(np.median(rs)) if len(rs) else None
        out[pname] = d
    return out


RESULTS = {}
EVENTS = {}
FREQ = {}
for tid, (mfn, is_short, label, why) in TRIG.items():
    events, raw = collect_events(mfn, is_short)
    RESULTS[tid] = eval_trigger(events, is_short)
    EVENTS[tid] = [[c, int(i)] for (c, i) in events]
    FREQ[tid] = dict(raw_bars=int(raw),
                     per_coin_per_month=float(raw) / len(COINS) / N_MONTHS,
                     dedup_events=len(events),
                     dedup_per_coin_per_month=float(len(events)) / len(COINS) / N_MONTHS)
    hh = RESULTS[tid]['hold']; dd = RESULTS[tid]['disc']; pp = RESULTS[tid]['pool']
    base24 = BASE_BIG[('24h', 0.03, 'SHORT' if is_short else 'LONG', 'hold')]
    lift = (hh['p_24h_3'] - base24['p']) * 100 if hh['p_24h_3'] is not None else float('nan')
    print(f"{tid} {'SHORT' if is_short else 'LONG '} {label}: "
          f"raw={raw} ({FREQ[tid]['per_coin_per_month']:.2f}/coin/mo) dedup={len(events)} | "
          f"24h>=3% disc={dd['p_24h_3']*100 if dd['p_24h_3'] is not None else float('nan'):.1f}% (n={dd['n']}) "
          f"hold={hh['p_24h_3']*100 if hh['p_24h_3'] is not None else float('nan'):.1f}% (n={hh['n']}) "
          f"pool={pp['p_24h_3']*100 if pp['p_24h_3'] is not None else float('nan'):.1f}% (n={pp['n']}) "
          f"| holdout lift vs base {base24['p']*100:.1f}%: {lift:+.1f}pp", flush=True)

json.dump(dict(base_big={f'{k[0]}|{k[1]}|{k[2]}|{k[3]}': v for k, v in BASE_BIG.items()},
               results=RESULTS, events=EVENTS, freq=FREQ,
               triggers={tid: dict(label=v[2], is_short=v[1], why=v[3]) for tid, v in TRIG.items()},
               split_idx=SPLIT, split_utc=common[SPLIT].isoformat(), n_bars=N,
               n_months=N_MONTHS),
          open(f'{OUT}/trigger_results.json', 'w'), indent=1)
print('saved trigger_results.json', flush=True)
