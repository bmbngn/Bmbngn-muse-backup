#!/usr/bin/env python3
"""TradingView data client for the Binance futures scanner.

TradingView is the back door to Binance data: Binance's own API is
geo-blocked from this VM (US IP, HTTP 451 on fapi/api), but TV's
scanner and chart websocket answer fine.

Two pieces:
1. Scanner (REST): POST https://scanner.tradingview.com/crypto/scan
   returns the Binance universe in a few paged calls. The `volume`
   column is BASE volume — rank by close*volume (quote volume).
   funding_rate / open_interest / turnover return null on the free
   scanner: funding, OI, LSR and depth are UNAVAILABLE from TV.
2. Candles (websocket): wss://data.tradingview.com/socket.io/websocket,
   anonymous token. Protocol (verified live 2026-11-25; the tvdatafeed
   library is dead upstream — gone from PyPI and GitHub — so this is a
   raw client):
     set_auth_token ["unauthorized_user_token"]
     chart_create_session [cs_id, ""]
     resolve_symbol [cs_id, "sds_sym_1", "BINANCE:SYMBOL"]
     create_series [cs_id, "sds_1", "s1", "sds_sym_1", INTERVAL, n_bars]
   Gotchas learned the hard way:
   - INTERVAL MUST be a string ("60","240","1D","1W","1M","1"). An int
     interval gets `critical_error: invalid parameters`.
   - Candles arrive in timescale_update under p[1]["sds_1"]["s"], each
     {"i":..,"v":[t,o,h,l,c,v]} — NOT under p[1]["s"].
   - Heartbeats arrive framed as ~m~4~m~~h~N and must be echoed back,
     or the server drops the connection on long scans.
   - Series ends on series_completed. 1000x1h bars in one request
     takes ~0.7s. Prices match Gate (XRP $0.9186 both, 2026-11-25).
"""
import json
import re
import time
import urllib.request
import uuid

import websocket

TV_WS = "wss://data.tradingview.com/socket.io/websocket"
TV_SCAN = "https://scanner.tradingview.com/crypto/scan"

FRAME_RE = re.compile(r"~m~(\d+)~m~")


def _frame(payload: str) -> str:
    return f"~m~{len(payload)}~m~{payload}"


def _iter_frames(raw: str):
    """Yield (payload, is_heartbeat) for each ~m~ frame in one ws message."""
    for m in FRAME_RE.finditer(raw):
        ln = int(m.group(1))
        start = m.end()
        payload = raw[start:start + ln]
        yield payload, payload.startswith("~h~")


class TVClient:
    """One websocket connection, reused for the whole scan. A fresh chart
    session is created per candle request."""

    def __init__(self, timeout=30):
        self.timeout = timeout
        self.ws = None
        self._n = 0

    def _connect(self):
        if self.ws is None:
            self.ws = websocket.create_connection(TV_WS, timeout=self.timeout)

    def close(self):
        if self.ws is not None:
            try:
                self.ws.close()
            except Exception:
                pass
            self.ws = None

    def _send(self, method, params):
        self.ws.send(_frame(json.dumps({"m": method, "p": params})))

    def get_candles(self, tv_symbol, interval, n_bars):
        """Candles in Gate's dict format: {"t": int unix s, "o","h","l","c","v": float}.
        interval is a STRING: "1","60","240","1D","1W","1M". Retries once
        on a dead connection."""
        last_err = None
        for attempt in range(2):
            try:
                return self._get_candles_once(tv_symbol, str(interval), n_bars)
            except Exception as e:
                last_err = e
                self.close()
                time.sleep(1.0)
        raise RuntimeError(f"TV candles {tv_symbol} {interval} failed: {last_err}")

    def _get_candles_once(self, tv_symbol, interval, n_bars):
        self._connect()
        self._n += 1
        cs = "cs_" + uuid.uuid4().hex[:12]
        sym_id = f"sds_sym_{self._n}"
        series_id = f"sds_{self._n}"
        self._send("set_auth_token", ["unauthorized_user_token"])
        self._send("chart_create_session", [cs, ""])
        self._send("resolve_symbol", [cs, sym_id, tv_symbol])
        self._send("create_series", [cs, series_id, "s1", sym_id, interval, n_bars])
        t0 = time.time()
        candles = []
        while time.time() - t0 < self.timeout:
            try:
                raw = self.ws.recv()
            except Exception:
                break
            for payload, is_hb in _iter_frames(raw):
                if is_hb:
                    try:
                        self.ws.send(_frame(payload))
                    except Exception:
                        pass
                    continue
                try:
                    msg = json.loads(payload)
                except Exception:
                    continue
                m = msg.get("m")
                if m == "timescale_update":
                    s = msg.get("p", [None, {}])[1].get(series_id, {}).get("s", [])
                    for c in s:
                        v = c["v"]
                        candles.append({"t": int(v[0]), "o": float(v[1]),
                                        "h": float(v[2]), "l": float(v[3]),
                                        "c": float(v[4]), "v": float(v[5])})
                elif m == "series_completed":
                    candles.sort(key=lambda x: x["t"])
                    return candles
                elif m in ("series_error", "symbol_error", "critical_error"):
                    raise RuntimeError(f"TV {m}: {str(msg)[:200]}")
        raise RuntimeError(f"TV timeout waiting for series {tv_symbol} {interval}")


def _rows_to_perps(rows):
    """Scanner rows -> USDT perps sorted by 24h QUOTE volume desc.
    Pure function (no network) so the ranking is unit-testable. The
    scanner's volume column is BASE volume, so quote = close*volume:
    BTC (38k base x $59k) must rank above 1000SATS (37.5B base x $0.000007),
    which a naive base-volume sort gets backwards."""
    perps = []
    seen = set()
    for r in rows:
        s = r.get("s", "")
        if not (s.startswith("BINANCE:") and s.endswith(".P")):
            continue
        name = s[len("BINANCE:"):-2]
        if not name.endswith("USDT") or name in seen:
            continue
        dvals = r.get("d", [])
        if len(dvals) < 3:
            continue
        close, vol = dvals[1], dvals[2]
        if close is None or vol is None:
            continue
        bid = dvals[3] if len(dvals) > 3 else None
        ask = dvals[4] if len(dvals) > 4 else None
        seen.add(name)
        perps.append({"contract": name, "tv_symbol": s,
                      "close": float(close), "volume24h_base": float(vol),
                      "quote24h": float(close) * float(vol),
                      "bid": float(bid) if bid is not None else None,
                      "ask": float(ask) if ask is not None else None})
    perps.sort(key=lambda x: x["quote24h"], reverse=True)
    return perps


def fetch_universe(timeout=30):
    """All Binance USDT perps via the TV scanner, paged. Returns a list of
    dicts sorted by 24h QUOTE volume desc: contract (e.g. XRPUSDT),
    tv_symbol (BINANCE:XRPUSDT.P), close, volume24h_base, quote24h, bid, ask.
    Spot symbols (no .P suffix) and non-USDT perps are dropped."""
    rows = []
    start = 0
    total = None
    while total is None or start < total:
        payload = {"symbols": {"query": {"types": []}},
                   "columns": ["name", "close", "volume", "bid", "ask"],
                   "filter": [{"left": "exchange", "operation": "equal", "right": "BINANCE"}],
                   "sort": {"sortBy": "volume", "sortOrder": "desc"},
                   "range": [start, start + 1000]}
        req = urllib.request.Request(
            TV_SCAN, data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            d = json.load(r)
        batch = d.get("data", [])
        if total is None:
            total = d.get("totalCount", 0)
        if not batch:
            break
        rows.extend(batch)
        start += len(batch)
    return _rows_to_perps(rows)
