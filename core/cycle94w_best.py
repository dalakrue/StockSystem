# December install (2026-12-04, user order 2026-12-04 19:11 MMT):
# the 19:30 MMT sub-cycle of the combined December main cycle94v.
# Design = u39_c11, the best system of the dedicated 19:30 MMT
# precheck programme (rounds5_1930, round 39): DISC 88.24% /
# +2,579.5, UNSEEN 46.03% / +231.0, fixed TP 90 / SL 30.
#
# DESIGN (precheck score system, December only, Twelve Data basis):
#   * ONE check per December weekday: 19:30 MMT = 13:00 UTC --
#     this sub-cycle works ONLY at its own check time (one cycle =
#     one check time); its memory and trade design are its own.
#   * State as of check -15 min: features come from M15 bars
#     completed by the state bar (the M15 bar starting T-1800).
#   * Score = table win probability: hierarchical shrinkage (K=3)
#     over [side -> symbol+side -> symbol+side+POS-quintile+
#     month-phase], fitted on DISC Dec 2020-2022 only at this
#     slot. POS = close position in the last-32-M15-bar range,
#     side-adjusted before the quintile; month-phase = day-of-
#     month third (<=10 -> 0, <=20 -> 1, else 2). The fitted
#     tables + quantile edges are the cycle's memory and ship in
#     core/cycle94w_tables.json (extracted from the programme's
#     own fitted arrays -- bit-exact, see the install record
#     install_94v_20261204/).
#   * Trade design: fixed TP 90 / SL 30 (RR 1:3), entry = close of
#     the M15 bar [T-900, T), SL-first on ties, 48h cap close-out,
#     cost 2.5 pips. One pick per slot (argmax). A symbol carrying
#     this sub-cycle's own still-open trade is skipped (open-trade
#     lock, released at the trade's exit or the 48h cap) -- the
#     lock is THIS sub-cycle's alone; the other sub-cycles of
#     cycle94v neither see it nor are bound by it.
#   * REPLAY PROOF (verify-by-replay): the app-form walk over
#     Dec 2020-2025 on the Twelve basis reproduces the programme
#     walk of u39_c11 pick-for-pick, 131/131 (DISC 68 + UNSEEN
#     63), every field equal -- install_94v_20261204/REPLAY_PROOF.md.
"""Cycle u39_c11 -- December 19:30 precheck score system (Twelve)."""

from __future__ import annotations

import datetime as _dt
import json
import os

import numpy as np
import pandas as pd

SYSTEM_NAME = "cycle94w"
CYCLE94W_CHECK_HOURS = (13,)
CHECK_HOUR_UTC = 13
MAX_HOLD = 48
MAXHOLD_BARS = 192  # 48h on M15
COST_PIPS = 2.5
TP_FRAC = 3.0  # RR 1:3 LAW: TP = 3 x SL
FIXED_SL = 30.0
FIXED_TP = TP_FRAC * FIXED_SL
K_TAB = 3.0

SYMBOLS = ["AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD",
           "CADCHF", "CADJPY", "CHFJPY", "EURAUD", "EURCAD",
           "EURCHF", "EURGBP", "EURJPY", "EURNZD", "EURUSD",
           "GBPAUD", "GBPCAD", "GBPCHF", "GBPJPY", "GBPNZD",
           "GBPUSD", "NZDCAD", "NZDCHF", "NZDJPY", "NZDUSD",
           "USDCAD", "USDCHF", "USDJPY"]
SYM_IDX = {s: i for i, s in enumerate(SYMBOLS)}

_TABLES = None


def _tables():
    global _TABLES
    if _TABLES is None:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "cycle94w_tables.json")
        with open(path) as fh:
            _TABLES = json.load(fh)
    return _TABLES


def _pip_of(sym):
    return 0.01 if "JPY" in sym else 0.0001


def _pos32(h, l, c, idx):
    """Close position in the last-32-M15-bar range [0, 1]
    (verbatim the December module's own _pos32)."""
    if idx < 31:
        return None
    hh = float(np.max(h[idx - 31:idx + 1]))
    ll = float(np.min(l[idx - 31:idx + 1]))
    if hh <= ll:
        return None
    return (float(c[idx]) - ll) / (hh - ll)


def _state_path():
    from core.new8_candidate import default_state_path
    return default_state_path(SYSTEM_NAME)


def _bars_from_frame(df):
    """App frame (DataFrame with a time column and OHLC) ->
    (ts, o, h, l, c) numpy arrays sorted by time."""
    if df is None or not len(df):
        return None
    try:
        tcol = next(c for c in df.columns
                    if c.lower() in ("datetime", "time", "timestamp"))
        ts = (pd.to_datetime(df[tcol], utc=True)
              .astype("int64") // 10 ** 9).to_numpy(np.int64)
        o = df["Open"].to_numpy(np.float64)
        h = df["High"].to_numpy(np.float64)
        l = df["Low"].to_numpy(np.float64)
        c = df["Close"].to_numpy(np.float64)
    except Exception:
        return None
    order = np.argsort(ts, kind="stable")
    return (ts[order], o[order], h[order], l[order], c[order])


def _trade_outcome(bars, sym, entry_s, side, dist_pips=FIXED_SL):
    """(exit_epoch, net) under the module outcome law at the fixed
    TP90/SL30 geometry (SL-first, 48h cap, cost 2.5); (None, None)
    while unresolved in the available bars."""
    ts, _o, h, l, c = bars
    idx = int(np.searchsorted(ts, entry_s - 900))
    if idx >= len(ts) or ts[idx] != entry_s - 900:
        return None, None
    ph = h[idx + 1:idx + 1 + MAXHOLD_BARS]
    pl = l[idx + 1:idx + 1 + MAXHOLD_BARS]
    fwd = ts[idx + 1:idx + 1 + MAXHOLD_BARS]
    entry = float(c[idx])
    pip = _pip_of(sym)
    dist_price = dist_pips * pip
    if side > 0:
        sl_hit = pl <= entry - dist_price
        tp_hit = ph >= entry + TP_FRAC * dist_price
    else:
        sl_hit = ph >= entry + dist_price
        tp_hit = pl <= entry - TP_FRAC * dist_price
    isl = int(np.argmax(sl_hit)) if sl_hit.any() else 10 ** 9
    itp = int(np.argmax(tp_hit)) if tp_hit.any() else 10 ** 9
    if isl == 10 ** 9 and itp == 10 ** 9:
        if len(ph) >= MAXHOLD_BARS:
            gross = side * (float(c[idx + MAXHOLD_BARS]) - entry) / pip
            return entry_s + MAX_HOLD * 3600, gross - COST_PIPS
        return None, None
    if isl <= itp:
        return int(fwd[isl]) + 900, -dist_pips - COST_PIPS
    return int(fwd[itp]) + 900, TP_FRAC * dist_pips - COST_PIPS


_FAR_FUTURE = 2 ** 40  # lock sentinel for an unresolved pick


def _group(tab, name, key):
    return tab["groups"][name].get(",".join(str(x) for x in key),
                                   (0, 0.0))


def _shrink(tab, levels, K):
    """Hierarchical shrinkage for one row: levels is a list of
    (group_name, key) from coarsest to finest."""
    pw = float(tab["pw0"])
    for name, key in levels:
        n, w = _group(tab, name, key)
        pw = (float(w) + K * pw) / (float(n) + K)
    return pw


def _phase_of(T):
    """Month-phase of the slot: day-of-month third of the check
    date (the programme builder's phase feature, verbatim)."""
    dom = _dt.datetime.utcfromtimestamp(T).day
    return 0 if dom <= 10 else (1 if dom <= 20 else 2)


def _slot_rows(m15_bars, T):
    """Candidate rows for slot T (epoch, floored check hour):
    per symbol present in m15_bars with a usable -15 state and an
    entry bar: {sym, symi, pos, entry_px}. Order = SYMBOLS order."""
    rows = {}
    for sym in SYMBOLS:
        bars = m15_bars.get(sym)
        if bars is None:
            continue
        ts, _o, h, l, c = bars
        ip = int(np.searchsorted(ts, T - 1800))
        if ip >= len(ts) or ts[ip] != T - 1800:
            continue
        pos = _pos32(h, l, c, ip)
        if pos is None:
            continue
        ie = int(np.searchsorted(ts, T - 900))
        if ie >= len(ts) or ts[ie] != T - 900:
            continue
        rows[sym] = {"sym": sym, "symi": SYM_IDX[sym],
                     "pos": round(float(pos), 4),
                     "entry_px": float(c[ie])}
    return rows


def slot_scores(m15_bars, T, locked=()):
    """Scored candidate rows for slot T: list of dicts in walk
    order (symbol order, BUY before SELL per symbol) with the
    table win probability as the score; symbols in `locked` are
    excluded (open-trade lock / account-open symbols)."""
    tab = _tables()
    rows = _slot_rows(m15_bars, T)
    phase = _phase_of(T)
    cands = []
    for sym in SYMBOLS:
        if sym not in rows or sym in locked:
            continue
        r = rows[sym]
        for side in (1, -1):
            side01 = (side + 1) // 2
            adj = r["pos"] if side > 0 else 1.0 - r["pos"]
            posq = int(np.digitize(adj, tab["posq_edges"]))
            pw = _shrink(tab, [("side", (side01,)),
                               ("ss", (r["symi"], side01)),
                               ("ss_posq_phase",
                                (r["symi"], side01, posq, phase))],
                         K_TAB)
            cands.append({"sym": sym, "symi": r["symi"], "side": side,
                          "entry_px": r["entry_px"], "pos": r["pos"],
                          "pw": pw, "score": float(pw)})
    return cands


class _Form:
    """The walked slot stream for cycle94w. Persisted: the
    open-trade lock state, the delivered ledger and the processed
    checks (stamps + floored epochs, so a re-step under any stamp
    format for the same slot returns the recorded pick instead of
    delivering twice)."""

    def __init__(self, path=None):
        self.path = path or _state_path()
        self.open_until = {}
        self.delivered = []
        self.processed = []
        self.processed_T = []
        self._load()

    def _load(self):
        if not self.path or not os.path.exists(self.path):
            return
        try:
            with open(self.path) as fh:
                d = json.load(fh)
        except Exception:
            return
        fill = d.get("fill", {})
        self.open_until = {k: int(v)
                           for k, v in fill.get("open_until",
                                                {}).items()}
        self.processed = d.get("processed", [])
        self.processed_T = [int(x) for x in fill.get("processed_T", [])]
        out = []
        for r in d.get("delivered", []):
            r = dict(r)
            for k in ("check", "entry_time", "exit_time",
                      "entry_candle"):
                if r.get(k) is not None:
                    r[k] = pd.Timestamp(r[k])
            out.append(r)
        self.delivered = out

    def save(self):
        if not self.path:
            return
        os.makedirs(os.path.dirname(os.path.abspath(self.path)),
                    exist_ok=True)

        def ser(rows):
            out = []
            for r in rows:
                dd = dict(r)
                for k in ("check", "entry_time", "exit_time",
                          "entry_candle"):
                    if dd.get(k) is not None:
                        dd[k] = pd.Timestamp(dd[k]).isoformat()
                out.append(dd)
            return out
        with open(self.path, "w") as fh:
            json.dump({"system": SYSTEM_NAME,
                       "fill": {"open_until": self.open_until,
                                "processed_T": self.processed_T},
                       "delivered": ser(self.delivered),
                       "processed": self.processed}, fh)

    def _settle(self, m15_bars):
        """Settle delivered picks whose outcome is determined by
        the bars in hand, then rebuild the open-trade lock from
        each symbol's latest pick: its true exit epoch once
        settled, else the far-future sentinel (still locked).

        The walk's lock is epoch-based on the trade's TRUE exit:
        the forward path is bar-index based (192 M15 bars), so
        over data gaps (weekends, Christmas) a TP/SL exit epoch
        can land well past entry + 48h of clock time -- the lock
        must therefore hold until the outcome is actually
        determined from bars, never merely until entry + 48h."""
        for r in self.delivered:
            if r.get("net_pips") is not None:
                continue
            bars = m15_bars.get(r["symbol"])
            if bars is None:
                continue
            entry_s = int(pd.Timestamp(r["entry_time"]).timestamp())
            side = 1 if r["direction"] == "BUY" else -1
            ex, net = _trade_outcome(bars, r["symbol"], entry_s,
                                      side)
            if ex is None:
                continue
            r["net_pips"] = float(net)
            r["exit_time"] = pd.Timestamp(
                _dt.datetime.utcfromtimestamp(ex))
        latest = {}
        for r in self.delivered:
            if r.get("net_pips") is not None:
                latest[r["symbol"]] = int(
                    pd.Timestamp(r["exit_time"]).timestamp())
            else:
                latest[r["symbol"]] = _FAR_FUTURE
        self.open_until = latest

    def step(self, frames, check_time_utc, m15_frames,
             open_symbols=(), m5_frames=None):
        chk = pd.Timestamp(check_time_utc)
        T = int(chk.timestamp())
        T -= T % 3600  # entries fire at H:00 UTC
        if T in self.processed_T or str(chk) in self.processed:
            return [r for r in self.delivered
                    if int(pd.Timestamp(r["entry_time"])
                           .timestamp()) == T]
        if m15_frames is None:
            m15_frames = fetch_cycle94w_m15_frames()
        m15_bars = {}
        for sym in SYMBOLS:
            b = _bars_from_frame(
                m15_frames.get(sym) if m15_frames else None)
            if b is not None:
                m15_bars[sym] = b
        self._settle(m15_bars)
        locked = {s for s, ex in self.open_until.items() if ex > T}
        locked |= set(open_symbols or ())
        cands = slot_scores(m15_bars, T, locked=locked)
        out = []
        if cands:
            best = cands[int(np.argmax([c["score"] for c in cands]))]
            entry_candle = pd.Timestamp(
                _dt.datetime.utcfromtimestamp(T))
            dd = {"check": chk, "symbol": best["sym"],
                  "direction": "BUY" if best["side"] > 0 else "SELL",
                  "entry_candle": entry_candle,
                  "entry_time": entry_candle,
                  "entry_px": float(best["entry_px"]),
                  "tp_pips": float(FIXED_TP),
                  "sl_pips": float(FIXED_SL),
                  "exit_time": entry_candle
                  + pd.Timedelta(hours=MAX_HOLD),
                  "dist": float(FIXED_SL),
                  "layer": "score_tab_ssp_phase",
                  "system": SYSTEM_NAME,
                  "score": float(best["score"]),
                  "net_pips": None}
            self.delivered.append(dd)
            self.open_until[best["sym"]] = T + MAX_HOLD * 3600
            out.append(dd)
        self.processed.append(str(chk))
        self.processed_T.append(T)
        self.save()
        return out


_STATE = None


def _state():
    global _STATE
    if _STATE is None:
        _STATE = _Form()
    return _STATE


def load_state_form(path=None):
    if path is not None:
        return _Form(path=path)
    return _state()


def is_cycle94w_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLE94W_CHECK_HOURS and t.minute == 0


def panel_entries(frames: dict, check_time_utc,
                  m15_frames: dict | None = None,
                  open_symbols=(),
                  m5_frames: dict | None = None
                  ) -> pd.DataFrame:
    form = _state()
    out = form.step(frames, check_time_utc, m15_frames,
                    open_symbols, m5_frames)
    if isinstance(out, pd.DataFrame):
        return out
    if not out:
        return pd.DataFrame()
    return pd.DataFrame(out)


def walk_ledger():
    """The delivered cycle94w stream."""
    return [dict(r) for r in _state().delivered]


def fetch_cycle94w_m15_frames(state=None):
    # Fetch THIS system's own SYMBOLS through the shared route
    # (same repair pattern as cycle94t: the legacy subset fetch
    # silently starved most symbols of M15 bars).
    from core.cycle78_best import fetch_cycle78_m15_frames
    return fetch_cycle78_m15_frames(state=state, symbols=SYMBOLS)


def evaluate_cycle94w_signals(frames: dict,
                              check_time_utc,
                              m15_frames: dict | None = None):
    return panel_entries(frames, check_time_utc, m15_frames)


def select_cycle94w_entries(signals: pd.DataFrame,
                            open_symbols=()) -> pd.DataFrame:
    if signals is None or not len(signals):
        return signals
    return signals
