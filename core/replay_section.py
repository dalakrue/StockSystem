"""Replay — past check calculator (user order 2026-11-25;
Twelve Data route, user order 2026-11-27).

A dashboard section at the bottom, immediately before History.
Pick a date, pick one of that date's check times, press
Calculate: the app loads that slot's M5 candles (28 symbols)
FROM THE TWELVE DATA API and derives M15 (3 x M5) and H1
(12 x M5) from them in the calculating step — the window ending at
that slot, fetched at click time — and runs a RAW, STATELESS
calculation on those candles: the month cycle's own equations
on a fresh, empty form. No walked memory and no local candle
store are used for the calculation, so the section works for
dates whose candles were never loaded into the app.

ONLY AFTER the calculation does the section look at the past:
the slot's recorded result (the walk ledger's delivered /
processed lists, read-only) is shown next to the fresh result
with a MATCH / DIFFERENT verdict. The recorded result never
feeds the calculation.

Two results per slot (the user picks which to run — CHECK,
PRECHECK, or BOTH — with a radio in the section, default
CHECK; only the chosen side is calculated):
- CHECK: the full signal (symbol, side, entry, TP, SL) the
  equations produce for that slot, plus the runner-up /
  closest near-miss from the same read.
- PRECHECK (check - 15 min): the same raw calculation on the
  data as it stood 15 minutes before the check — H1/M15/M5
  all loaded from Twelve ending at the cutoff, the 32-bar
  M15 window ending at the entry bar, the same 28/28 gate,
  the same stateless panel evaluation, and the same
  second-best / near-miss ranking as CHECK. A precheck never
  waits for the entry candle (user rule 2026-11-26): it is
  judged on the H1 sig bar (completed by check - 30) and the
  history before it, with the entry candle synthesized flat
  at the last completed M15 close — the same method as the
  proven true-precheck walk.
Every displayed pick, second-best and near-miss carries TP
and SL (price + pips): dealt picks use their own tp/sl pips;
second-best / near-miss use the cycle's FIXED_SL (default
30) with TP = 3 x SL (90 pips).

State safety: the evaluation runs on a temporary form file;
the real walk ledgers are never stepped or written, and the
GitHub save-back is disabled for the duration. The comparison
lookup reads the ledger only.
Gate: 28/28 or DATA ERROR, both sides — never a guessed
signal. Data basis is labelled "assembled-from-M5 data":
only M5 (5-min) OHLC is loaded from Twelve (user order
2026-11-30, to cut time and API use); M15 (3 x M5) and H1
(12 x M5) are derived from the loaded M5 bars in the
calculating step, never fetched separately.
"""
from __future__ import annotations

import datetime as _dt
import importlib
import json
import os
import tempfile
import time

import pandas as pd


# ------------------------------------------------------------------
# Registry / cycle resolution — read fresh, never hardcoded
# ------------------------------------------------------------------

def _month_module(month: int):
    from core.signal_mode import MONTH_SYSTEMS
    system = MONTH_SYSTEMS[int(month)]
    mod = importlib.import_module(f"core.{system}_best")
    return system, mod


def _check_hours(mod, system: str):
    name = f"CYCLE{system[5:].upper()}_CHECK_HOURS"
    hours = getattr(mod, name, None)
    if hours is None:
        for attr in dir(mod):
            if attr.endswith("_CHECK_HOURS"):
                hours = getattr(mod, attr)
                break
    return tuple(int(h) for h in (hours or ()))


def slots_for_date(d: _dt.date):
    """[(slot_ts_utc, label)] for one date; [] on weekends /
    months without check hours. The label carries the user's
    MMT check label (slot stamp + 6h, the feed's convention)
    and the UTC stamp."""
    if d.weekday() >= 5:
        return []
    try:
        _system, mod = _month_module(d.month)
    except Exception:
        return []
    hours = _check_hours(mod, _system)
    out = []
    for h in hours:
        ts = pd.Timestamp(_dt.datetime(d.year, d.month, d.day, h, 30))
        label = (f"{(ts + pd.Timedelta(hours=6)):%H:%M} MMT check "
                 f"· {ts:%H:%M} UTC")
        out.append((ts, label))
    return out


# ------------------------------------------------------------------
# Twelve Data window loader (user order 2026-11-27;
# M5-only load, user order 2026-11-30)
#
# On Calculate, ONLY the slot's M5 (5-min) candles are
# fetched from the Twelve Data API — one M5 request per
# symbol, for the exact window the calculation consumes.
# M15 (3 x M5) and H1 (12 x M5) are DERIVED from those M5
# bars in the calculating step (see _derive_frames below),
# never fetched separately: this cuts the Twelve calls to
# one third and the wait to one load. Keys come from the
# app's own key pool (session state / Streamlit secrets /
# vault), rotated per request under the pool's per-minute
# limits. Frames are normalized to exactly the shapes the
# evaluators already consume. Results are cached per
# (symbol, timeframe, window end) for the life of the app
# process, so re-clicking a slot costs no credits.
# ------------------------------------------------------------------

_TWELVE_URL = "https://api.twelvedata.com/time_series"
_TWELVE_TF = {"H1": ("1h", 450, 60), "M15": ("15min", 400, 15),
              "M5": ("5min", 400, 5)}
_TWELVE_CACHE: dict = {}
_TWELVE_WAIT_LIMIT_S = 150.0


def _twelve_symbol(sym: str) -> str:
    try:
        from core.connectors.data_parts.utils import (
            _twelve_symbol as _fmt)
        return _fmt(sym)
    except Exception:
        s = str(sym).strip().upper()
        if len(s) == 6 and s.isalpha():
            return f"{s[:3]}/{s[3:]}"
        return s


def _twelve_pool(state):
    from core.twelve_data_key_pool import TwelveDataKeyPool
    return TwelveDataKeyPool.from_state(
        state if state is not None else {})


def _twelve_fetch_values(pool, sym, interval, bars, end_ts,
                         step_minutes=60):
    """One Twelve time_series window request. Returns
    (values_list, "") or (None, error_note). Waits (bounded)
    when every configured key is at its per-minute limit."""
    import requests
    waited = 0.0
    last_note = "Twelve Data request did not run"
    while True:
        lease = None
        try:
            lease = pool.reserve_key(symbol=sym,
                                     timeframe=interval)
        except Exception as exc:
            return None, f"Twelve Data key pool error: {exc}"
        if lease is None:
            try:
                n_keys = len(pool.keys())
            except Exception:
                n_keys = 0
            if n_keys == 0:
                return None, ("Twelve Data API key is not "
                              "configured")
            if waited >= _TWELVE_WAIT_LIMIT_S:
                return None, ("Twelve Data keys are at their "
                              "per-minute limit")
            time.sleep(5.0)
            waited += 5.0
            continue
        params = {
            "symbol": _twelve_symbol(sym),
            "interval": interval,
            "outputsize": int(bars),
            "apikey": lease.api_key,
            "format": "JSON",
            "timezone": "UTC",
            # One bar past the window end, so the bar AT the
            # end is included whichever way the API bounds it;
            # the caller truncates exactly.
            "end_date": (end_ts + pd.Timedelta(
                minutes=step_minutes)).strftime(
                "%Y-%m-%d %H:%M:%S"),
        }
        try:
            resp = requests.get(_TWELVE_URL, params=params,
                                timeout=20)
            data = resp.json()
        except Exception as exc:
            last_note = f"Twelve Data network error: {exc}"
            time.sleep(2.0)
            waited += 2.0
            if waited >= _TWELVE_WAIT_LIMIT_S:
                return None, last_note
            continue
        if isinstance(data, dict) and data.get("values"):
            return data["values"], ""
        msg = ""
        if isinstance(data, dict):
            msg = str(data.get("message") or data.get("status")
                      or "")[:160]
        if resp.status_code in (401, 403) or "invalid api key" in msg.lower():
            # Dead key (e.g. keys 1 and 7, 401 on 2026-11-30): retire it in
            # the pool and retry the same window with the next key.
            try:
                pool.mark_401(lease.alias, reason=msg or "HTTP_401_INVALID_KEY")
            except Exception:
                pass
            time.sleep(1.0)
            waited += 1.0
            if waited >= _TWELVE_WAIT_LIMIT_S:
                return None, "Twelve Data: invalid API key (401)"
            continue
        last_note = f"Twelve Data: {msg or 'no candle rows'}"
        if "limit" in last_note.lower() or resp.status_code == 429:
            time.sleep(5.0)
            waited += 5.0
            if waited >= _TWELVE_WAIT_LIMIT_S:
                return None, last_note
            continue
        return None, last_note


def _twelve_frame(pool, sym, tf, end_ts, errors):
    """Normalized Twelve frame for one symbol/timeframe,
    truncated to bars starting at or before end_ts. M15/M5
    frames also carry the Datetime column the month modules
    read, mirroring the runtime's own M15/M5 returns."""
    from core.check_candle_runtime import normalize_ohlc
    interval, bars, step_minutes = _TWELVE_TF[tf]
    key = (sym, tf, str(end_ts))
    if key in _TWELVE_CACHE:
        return _TWELVE_CACHE[key]
    values, note = _twelve_fetch_values(pool, sym, interval,
                                        bars, end_ts,
                                        step_minutes=step_minutes)
    frame = None
    if values:
        raw = pd.DataFrame(values)
        # FIX Dec 1 (Twelve +11h stamp shift): Twelve wire stamps
        # run 11 h ahead of true UTC (verified Dec 1: latest bar
        # stamped Dec 2 00:05, fetched 13:05 UTC). Corrected
        # once at ingest here -- the single Twelve ingest point
        # shared by the check, precheck and replay routes.
        frame = normalize_ohlc(raw, 1, twelve_stamps=True)
        if frame is not None:
            frame = frame.loc[:end_ts]
            if frame.empty:
                frame = None
    if frame is None and note and len(errors) < 8:
        errors.append(f"{sym} {tf}: {note}")
    if frame is not None and tf in ("M15", "M5"):
        frame = frame.assign(Datetime=frame.index)
        frame.attrs["data_basis"] = "twelve"
    _TWELVE_CACHE[key] = frame
    return frame


def _twelve_frames(pool, symbols, tf, end_ts, errors,
                   progress_cb=None):
    """progress_cb — FIX Dec 1 (freeze): optional per-symbol
    progress callback (phase, done, total, symbol)."""
    out = {}
    for _pi, sym in enumerate(symbols):
        f = _twelve_frame(pool, sym, tf, end_ts, errors)
        if f is not None:
            out[sym] = f
        if progress_cb is not None:
            try:
                progress_cb(f"twelve-{tf}", _pi + 1,
                            len(symbols), sym)
            except Exception:
                pass
    # Store the loaded OHLC (user order 2026-11-28): bars
    # loaded from Twelve are persisted into the app's candle
    # store (INSERT OR IGNORE — existing bars always win),
    # so loaded data accumulates locally and later reads hit
    # the store instead of re-fetching. Background-thread
    # write; never raises, never slows the calculation.
    try:
        from core.data.store_loaded_ohlc import (
            store_loaded_ohlc_async)
        store_loaded_ohlc_async(out, tf,
                                source_status="LOADED_TWELVE",
                                run_id="replay_twelve_load")
    except Exception:
        pass
    return out


def _assemble_m15_from_twelve_m5(m15_frame, m5_frame, slot):
    """Fill ONLY the missing bars of the consumed 32-bar M15
    window (ending at the entry bar, slot - 15m) from Twelve
    M5 bars: open=first, high=max, low=min, close=last. Real
    M15 bars always win. Returns (frame, n_assembled)."""
    entry_bar = slot - pd.Timedelta(minutes=15)
    window = pd.date_range(end=entry_bar, periods=32,
                           freq="15min")
    have = set(m15_frame.index) if m15_frame is not None else set()
    missing = [t for t in window if t not in have]
    if not missing or m5_frame is None:
        return m15_frame, 0
    rows = {}
    for t in missing:
        parts = [t + pd.Timedelta(minutes=5 * k) for k in range(3)]
        if all(p in m5_frame.index for p in parts):
            seg = m5_frame.loc[parts]
            rows[t] = {"Open": float(seg["Open"].iloc[0]),
                       "High": float(seg["High"].max()),
                       "Low": float(seg["Low"].min()),
                       "Close": float(seg["Close"].iloc[-1]),
                       "Volume": float(seg["Volume"].sum())
                       if "Volume" in seg else 0.0}
    if not rows:
        return m15_frame, 0
    add = pd.DataFrame.from_dict(rows, orient="index")
    add.index = pd.DatetimeIndex(add.index)
    if m15_frame is None:
        out = add.sort_index()
    else:
        base = m15_frame.drop(columns=["Datetime"],
                              errors="ignore")
        out = pd.concat([base, add]).sort_index()
        out = out.loc[~out.index.duplicated(keep="first")]
    out = out.assign(Datetime=out.index)
    out.attrs["data_basis"] = "assembled"
    return out, len(rows)


# ------------------------------------------------------------------
# Raw stateless evaluation helpers
# ------------------------------------------------------------------

def _pip_of(sym: str) -> float:
    return 0.01 if sym.endswith("JPY") else 0.0001


def _basis_label(basis: str) -> str:
    return {"fallback": "fallback data",
            "assembled": "assembled-from-M5 data",
            "twelve": "Twelve Data"}.get(basis, "")


def _moved_text_rp(symbol, direction, entry):
    """Moved-since-entry text for a displayed Replay pick
    (user order 2026-11-28): against the latest price in the
    app's local candle store (the shared core.data.moved_pips
    helper — local read only, no fetch). "moved: —" when no
    later price exists. Never raises."""
    try:
        from core.data.moved_pips import moved_text as _mt
        return _mt(symbol, direction, entry)
    except Exception:
        return "moved: \u2014"


def _stateless_entries(mod, month, frames, slot, m15_frames=None,
                       m5_frames=None):
    """Evaluate ONE slot on a fresh, empty form (raw
    calculation). The real ledger is never touched: the
    module's state handle is pointed at a temp file for the
    call and restored afterwards, and the save-back hook is
    disabled for the duration."""
    import core.signal_mode as sm
    fd, tmp = tempfile.mkstemp(prefix="replay_state_",
                               suffix=".json")
    os.close(fd)
    os.remove(tmp)  # absent file = empty state
    prev_form = getattr(mod, "_STATE", None)
    prev_saveback = sm._saveback_ledgers
    try:
        sm._saveback_ledgers = lambda: None
        mod._STATE = mod.load_state_form(path=tmp)
        if m15_frames is None:
            entries, _src = sm.evaluate_combined_entries(
                int(month), frames, slot, open_symbols=())
        else:
            entries = mod.panel_entries(
                frames, slot, m15_frames=m15_frames,
                open_symbols=(), m5_frames=m5_frames)
    finally:
        sm._saveback_ledgers = prev_saveback
        mod._STATE = prev_form
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except Exception:
            pass
    if entries is None or not isinstance(entries, pd.DataFrame):
        return []
    return [dict(r) for _, r in entries.iterrows()]


def _m15_bars(mod, m15_frames):
    bars = {}
    for sym, frame in (m15_frames or {}).items():
        b = mod._bars_from_frame(frame)
        if b is not None:
            bars[sym] = b
    return bars


def _window_ok(bars, slot):
    """The builders' own consumed M15 input: the entry bar
    (slot - 15m) with the full 32-bar window ending at it."""
    import numpy as np
    T = int(pd.Timestamp(slot).timestamp())
    ok, missing = [], []
    for sym, b in bars.items():
        ts = b[0]
        idx = int(np.searchsorted(ts, T - 900))
        good = (idx < len(ts) and ts[idx] == T - 900
                and idx >= 31 and all(
                    ts[idx - k] == T - 900 - 900 * k
                    for k in range(32)))
        (ok if good else missing).append(sym)
    return ok, missing


def _candidate_rows(mod, frames, bars, slot):
    """Candidate rows from the same read (both books), in the
    chain capture's ranking order (-sMC, -score)."""
    # Capability guard (fix 2026-11-26): only November (93aj) and
    # December (94t) carry the panel-context helper this reader
    # needs. The other ten months have no panel read to rank --
    # return empty honestly instead of letting the swallowed
    # AttributeError below masquerade as "no second best exists".
    if not hasattr(mod, "_set_panel_ctx"):
        return []
    rows = []
    try:
        mod._set_panel_ctx(frames, None)
        T = int(pd.Timestamp(slot).timestamp())
        for book, fn in (("PW", getattr(mod, "_slot_rows", None)),
                         ("LVD", getattr(mod, "_slot_rows_lvd",
                                         None))):
            if fn is None:
                continue
            for r in fn(T, bars):
                rows.append((book, r))
        rows.sort(key=lambda p: (-float(p[1]["sMC"]),
                                 -float(p[1]["score"])))
    except Exception:
        return []
    return rows


def _near_miss(mod, bars, slot, dealt_keys):
    """Closest near-miss from the same read: the symbol/side
    whose band position came nearest to entering the band,
    computed with the module's own _pos32. Returns None when
    every symbol with a valid entry bar was dealt or in-band."""
    # Capability guard (fix 2026-11-26): January (60k), March
    # (86o), August (67w) and October (92l) have no _pos32 helper.
    # The unguarded call below raised AttributeError AFTER the
    # check result was already computed, collapsing the whole read
    # into a fake "DATA ERROR -- calculation failed". A month
    # without _pos32 simply has no near-miss line.
    if not hasattr(mod, "_pos32"):
        return None
    import numpy as np
    T = int(pd.Timestamp(slot).timestamp())
    lo = float(getattr(mod, "BAND_LO", 0.4))
    hi = float(getattr(mod, "BAND_HI", 0.6))
    best = None
    for sym, b in bars.items():
        ts, _o, h, l, c = b
        idx = int(np.searchsorted(ts, T - 900))
        if idx >= len(ts) or ts[idx] != T - 900 or idx < 31:
            continue
        pos = mod._pos32(h, l, c, idx)
        if pos is None:
            continue
        for side in (1, -1):
            adj = float(pos) if side > 0 else 1.0 - float(pos)
            if lo < adj < hi:
                dist = 0.0
            elif adj <= lo:
                dist = lo - adj
            else:
                dist = adj - hi
            if dist <= 0:
                continue
            if (sym, "BUY" if side > 0 else "SELL") in dealt_keys:
                continue
            if best is None or dist < best["dist"]:
                best = {"symbol": sym,
                        "direction": "BUY" if side > 0 else "SELL",
                        "entry_px": float(c[idx]),
                        "pos_adj": adj, "dist": dist,
                        "band": (lo, hi)}
    return best


def _pick_view(r):
    sym = r["symbol"]
    pip = _pip_of(sym)
    sgn = 1 if r["direction"] == "BUY" else -1
    entry = float(r["entry_px"])
    tp = entry + sgn * float(r["tp_pips"]) * pip
    sl = entry - sgn * float(r["sl_pips"]) * pip
    return {"symbol": sym, "direction": r["direction"],
            "entry_px": entry, "tp_pips": float(r["tp_pips"]),
            "sl_pips": float(r["sl_pips"]), "tp_px": tp,
            "sl_px": sl,
            "entry_line": (f"ENTRY: {sym}-{r['direction'][0]}-"
                           f"T{tp:.5f},S{sl:.5f}")}


def _fixed_sl_pips(mod) -> float:
    """The cycle's FIXED_SL (default 30 pips); TP is 3 x SL."""
    try:
        return float(getattr(mod, "FIXED_SL", 30))
    except Exception:
        return 30.0


def _tp_sl_px(sym: str, direction: str, entry: float, mod):
    """(tp_px, sl_px, tp_pips, sl_pips) for a row that carries
    no tp/sl of its own: FIXED_SL with TP = 3 x SL."""
    pip = _pip_of(sym)
    sgn = 1 if direction == "BUY" else -1
    sl_pips = _fixed_sl_pips(mod)
    tp_pips = 3.0 * sl_pips
    return (float(entry) + sgn * tp_pips * pip,
            float(entry) - sgn * sl_pips * pip,
            tp_pips, sl_pips)


def _second_best_view(r, mod, book: str) -> dict:
    """TP/SL view of a runner-up candidate row (same fields
    as _pick_view, plus the ranking book). Second-best rows
    carry no tp/sl pips, so FIXED_SL / TP = 3 x SL applies."""
    direction = "BUY" if r["side"] > 0 else "SELL"
    entry = float(r["entry_px"])
    tp, sl, tp_pips, sl_pips = _tp_sl_px(
        r["sym"], direction, entry, mod)
    return {"symbol": r["sym"], "direction": direction,
            "entry_px": entry, "book": book,
            "sMC": float(r["sMC"]), "score": float(r["score"]),
            "pos_adj": float(r["pos_adj"]),
            "tp_pips": tp_pips, "sl_pips": sl_pips,
            "tp_px": tp, "sl_px": sl,
            "status": "met the entry condition in this "
                      "read; not dealt (runner-up)",
            "tp_sl_line": (f"TP {tp:.5f} ({tp_pips:.0f} pips) "
                           f"· SL {sl:.5f} ({sl_pips:.0f} pips)")}


def _near_miss_view(nm: dict, mod) -> dict:
    """TP/SL view of a near-miss (same FIXED_SL rule)."""
    entry = float(nm["entry_px"])
    tp, sl, tp_pips, sl_pips = _tp_sl_px(
        nm["symbol"], nm["direction"], entry, mod)
    return {"symbol": nm["symbol"],
            "direction": nm["direction"], "entry_px": entry,
            "tp_pips": tp_pips, "sl_pips": sl_pips,
            "tp_px": tp, "sl_px": sl,
            "status": (f"nearly met it — band position "
                       f"{nm['pos_adj']:.3f}, "
                       f"{nm['dist']:.3f} outside the band "
                       f"[{nm['band'][0]}, {nm['band'][1]}]"),
            "tp_sl_line": (f"TP {tp:.5f} ({tp_pips:.0f} pips) "
                           f"· SL {sl:.5f} ({sl_pips:.0f} pips)")}


def _finish_side(mod, month, frames, bars, slot, dealt):
    """Picks + second-best + near-miss for one side, from a
    stateless evaluation already run on that side's frames.
    Shared by CHECK and PRECHECK so both sides rank and
    display identically."""
    picks = [_pick_view(r) for r in dealt]
    dealt_keys = {(p["symbol"], p["direction"]) for p in picks}
    second = None
    for book, r in _candidate_rows(mod, frames, bars, slot):
        key = (r["sym"], "BUY" if r["side"] > 0 else "SELL")
        if key in dealt_keys:
            continue
        second = _second_best_view(r, mod, book)
        break
    near = None
    if second is None:
        nm = _near_miss(mod, bars, slot, dealt_keys)
        if nm is not None:
            near = _near_miss_view(nm, mod)
    return {"status": "OK" if picks else "NO SIGNAL",
            "picks": picks, "second_best": second,
            "near_miss": near}


def _synthesise_entry_bar(m15_frame, slot):
    """The proven true-precheck synthesis: the entry bar
    (slot - 15 min) flat at the last completed M15 close.
    Returns (frame, True) with the synthesized bar appended,
    or (frame, False) when there is no completed bar to
    synthesize from. The synthesized bar is never a real
    candle — it only lets the evaluation index the entry
    bar, exactly as the true-precheck walk does."""
    if m15_frame is None or not len(m15_frame):
        return m15_frame, False
    entry_bar = pd.Timestamp(slot) - pd.Timedelta(minutes=15)
    if entry_bar in m15_frame.index:
        return m15_frame, True
    row = m15_frame.iloc[[-1]].copy()
    last_close = float(row["Close"].iloc[0])
    row.index = pd.DatetimeIndex([entry_bar])
    for col in ("Open", "High", "Low", "Close"):
        if col in row.columns:
            row[col] = last_close
    if "Datetime" in row.columns:
        row["Datetime"] = entry_bar
    out = pd.concat([m15_frame, row]).sort_index(kind="stable")
    return out, True


def _derive_tf_from_m5(m5_frame, minutes: int):
    """Aggregate one symbol's M5 bars into a coarser
    timeframe (M15 = 3 x M5, H1 = 12 x M5): open = first
    open, high = max, low = min, close = last close,
    volume = sum, grouped by the period start. A group is
    kept only when it is complete (all M5 bars present),
    except the most recent group, which may be the
    in-progress bar — exactly what Twelve returns for the
    latest bar. Returns a frame in the evaluators' shape
    (OHLC + Datetime, index = bar start), or None."""
    if m5_frame is None or not len(m5_frame):
        return None
    expected = minutes // 5
    work = m5_frame.copy()
    work["_grp"] = pd.DatetimeIndex(work.index).floor(
        f"{minutes}min")
    grouped = work.groupby("_grp").agg(
        Open=("Open", "first"), High=("High", "max"),
        Low=("Low", "min"), Close=("Close", "last"),
        _n=("Open", "size"),
        **({"Volume": ("Volume", "sum")}
           if "Volume" in work.columns else {}))
    if grouped.empty:
        return None
    last_grp = grouped.index.max()
    keep = (grouped["_n"] == expected) | (
        grouped.index == last_grp)
    grouped = grouped[keep].drop(columns=["_n"])
    grouped.index = pd.DatetimeIndex(grouped.index)
    grouped = grouped.assign(Datetime=grouped.index)
    return grouped.sort_index()


def _derive_frames(m5_frames, h1_end, m15_end,
                   h1_close_by=None):
    """Derive H1 and M15 frames for every symbol from the
    loaded M5 frames, in the calculating step (user order
    2026-11-30: M5-only load). H1 bars start at or before
    h1_end (and, when h1_close_by is given, only bars that
    CLOSE by it — the precheck rule); M15 bars start at or
    before m15_end. Returns (h1_frames, m15_frames); a
    symbol with no derivable bars is absent from both."""
    h1_frames, m15_frames = {}, {}
    for sym, m5 in (m5_frames or {}).items():
        h1 = _derive_tf_from_m5(m5, 60)
        if h1 is not None:
            h1 = h1.loc[:h1_end]
            if h1_close_by is not None:
                keep = h1.index + pd.Timedelta(
                    minutes=60) <= pd.Timestamp(h1_close_by)
                h1 = h1[keep]
            if len(h1):
                h1_frames[sym] = h1
        m15 = _derive_tf_from_m5(m5, 15)
        if m15 is not None:
            m15 = m15.loc[:m15_end]
            if len(m15):
                m15_frames[sym] = m15
    return h1_frames, m15_frames


# ------------------------------------------------------------------
# CHECK side — raw calculation on Twelve Data candles for the slot
# ------------------------------------------------------------------

def replay_check(month: int, slot, state=None,
                 progress_cb=None) -> dict:
    """progress_cb — FIX Dec 1 (freeze): optional, threaded to the
    M5 load below (also read from the state dict when this runs
    on a background job thread)."""
    system, mod = _month_module(month)
    symbols = list(mod.SYMBOLS)
    slot = pd.Timestamp(slot)
    sig = slot - pd.Timedelta(hours=1, minutes=30)
    ent = slot - pd.Timedelta(minutes=30)
    entry_bar = slot - pd.Timedelta(minutes=15)
    try:
        pool = _twelve_pool(state)
    except Exception as exc:
        return {"status": "DATA ERROR",
                "missing": f"Twelve Data key pool unavailable: "
                           f"{exc}",
                "basis": "assembled"}
    errors: list = []
    # M5-ONLY load (user order 2026-11-30): one M5 request
    # per symbol, ending at the entry bar. H1 and M15 are
    # derived from those M5 bars in the calculating step
    # below — H1 and M15 are never fetched separately.
    _cb = progress_cb
    if _cb is None:
        try:
            _cb = (state or {}).get(
                "_check_async_progress_cb_20261201")
        except Exception:
            _cb = None
    m5_frames = _twelve_frames(pool, symbols, "M5", entry_bar,
                               errors, progress_cb=_cb)
    frames, m15_frames = _derive_frames(
        m5_frames, h1_end=ent, m15_end=entry_bar)
    basis = "assembled"
    h1_missing = [s for s in symbols
                  if s not in frames or sig not in frames[s].index
                  or ent not in frames[s].index]
    if h1_missing:
        note = f"; {errors[0]}" if errors else ""
        return {"status": "DATA ERROR",
                "missing": (f"H1 sig/entry candles (derived "
                            f"from Twelve M5) for "
                            f"{len(h1_missing)} symbols: "
                            f"{', '.join(h1_missing)}{note}"),
                "basis": basis}

    # FIX Dec 1 (replay slot-time split): the cycle form floors
    # the H:30 slot to H:00 for the dealt pick while the gate
    # and the candidate ranking used the H:30 stamp. Floor the
    # slot to the hour once here, at the evaluation boundary,
    # so pick, gate and candidates all evaluate the same H:00
    # slot. The data windows above stay derived from the H:30
    # stamp (flooring before the derivation would put sig/ent
    # on non-hour bars and DATA ERROR every slot).
    slot = pd.Timestamp(slot).floor("h")
    bars = _m15_bars(mod, m15_frames)
    _ok, m15_missing = _window_ok(bars, slot)
    absent = [s for s in symbols if s not in bars]
    bad = sorted(set(m15_missing) | set(absent))
    if bad:
        note = f"; {errors[0]}" if errors else ""
        return {"status": "DATA ERROR",
                "missing": (f"M15 entry bar / 32-bar window "
                            f"(derived from Twelve M5) for "
                            f"{len(bad)} symbols: "
                            f"{', '.join(bad)}{note}"),
                "basis": basis}

    dealt = _stateless_entries(mod, month, frames, slot,
                               m15_frames=m15_frames,
                               m5_frames=m5_frames)
    out = _finish_side(mod, month, frames, bars, slot, dealt)
    out["basis"] = basis
    return out


# ------------------------------------------------------------------
# PRECHECK side — M5-only load, window ends check - 15 min
# ------------------------------------------------------------------

def replay_precheck(month: int, slot, state=None,
                    progress_cb=None) -> dict:
    """progress_cb — FIX Dec 1 (freeze): optional, threaded to the
    M5 load below (also read from the state dict when this runs
    on a background job thread)."""
    _cb_pre = progress_cb
    if _cb_pre is None:
        try:
            _cb_pre = (state or {}).get(
                "_check_async_progress_cb_20261201")
        except Exception:
            _cb_pre = None
    """Precheck inputs at the cutoff (check - 15 min), run
    FULLY like the check side. M5-ONLY load (user order
    2026-11-30): the M5 window ends at check - 15 min — the
    last M5 bar closes at the cutoff — and M15 (3 x M5) and
    H1 (12 x M5) are derived from those M5 bars in the
    calculating step, never fetched separately. The same
    28/28 gate, the same 32-bar M15 window ending at the
    entry bar, the same stateless panel evaluation, and the
    same second-best / near-miss ranking as CHECK. Only
    candles COMPLETED by the cutoff count — the proven
    true-precheck cuts (twelve_memory _precheck_frames):
    H1 bars closing by the cutoff (the sig bar completes by
    check - 30 and is required), M15 bars closing by
    check - 30, M5 bars closing by check - 20. The entry
    candle (check - 15) is calculated from that window:
    the 15-min entry bar is SYNTHESIZED flat at the last
    completed M15 close, exactly as in the proven
    true-precheck walk — no M5 bar closing after the cutoff
    ever reaches the evaluation. The bar starting AT the
    cutoff is never required."""
    system, mod = _month_module(month)
    symbols = list(mod.SYMBOLS)
    slot = pd.Timestamp(slot)
    cutoff = slot - pd.Timedelta(minutes=15)
    sig = slot - pd.Timedelta(hours=1, minutes=30)
    ent = slot - pd.Timedelta(minutes=30)
    m15_cut = slot - pd.Timedelta(minutes=30)
    m5_cut = slot - pd.Timedelta(minutes=20)
    try:
        pool = _twelve_pool(state)
    except Exception as exc:
        return {"status": "DATA ERROR",
                "missing": f"Twelve Data key pool unavailable: "
                           f"{exc}",
                "basis": "assembled"}
    errors: list = []
    # M5-ONLY load (user order 2026-11-30): the M5 window
    # ends at check - 15 min — the last M5 bar (starting
    # check - 20) closes exactly at the cutoff. H1 and M15
    # are derived from those M5 bars in the calculating step
    # below, never fetched separately.
    m5_frames = _twelve_frames(pool, symbols, "M5", m5_cut,
                               errors, progress_cb=_cb_pre)
    h1, m15_frames = _derive_frames(
        m5_frames, h1_end=sig, m15_end=m15_cut,
        h1_close_by=cutoff)
    basis = "assembled"
    h1_missing = [s for s in symbols
                  if s not in h1 or sig not in h1[s].index]
    if h1_missing:
        note = f"; {errors[0]}" if errors else ""
        return {"status": "DATA ERROR",
                "missing": (
                    f"H1 sig bar {sig} UTC (derived from "
                    f"Twelve M5) missing for "
                    f"{len(h1_missing)} symbols: "
                    f"{', '.join(h1_missing)}{note}"),
                "basis": basis}

    # The M5 frames end at check - 20, so the entry bar
    # itself can never be assembled from after-cutoff data
    # — it is synthesized below instead.
    # Synthesize the entry bar (check - 15) flat at the last
    # completed M15 close — the proven true-precheck method.
    for sym in symbols:
        if sym not in m15_frames:
            continue
        filled, ok = _synthesise_entry_bar(m15_frames[sym],
                                           slot)
        if ok:
            m15_frames[sym] = filled
    # FIX Dec 1 (replay slot-time split): same H:00 floor as the
    # CHECK side above -- pick, gate and candidates all evaluate
    # the same hour slot; the cutoff windows above stay derived
    # from the H:30 stamp, and the entry-bar synthesis above
    # already ran on that stamp.
    slot = pd.Timestamp(slot).floor("h")
    bars = _m15_bars(mod, m15_frames)
    _ok, m15_missing = _window_ok(bars, slot)
    absent = [s for s in symbols if s not in bars]
    bad = sorted(set(m15_missing) | set(absent))
    if bad:
        note = f"; {errors[0]}" if errors else ""
        return {"status": "DATA ERROR",
                "missing": (f"M15 entry bar / 32-bar window "
                            f"(derived from Twelve M5) for "
                            f"{len(bad)} symbols: "
                            f"{', '.join(bad)}{note}"),
                "basis": basis}

    # Stateless panel evaluation on the cutoff frames, at
    # the check slot — the same call the check side makes,
    # with the entry candle synthesized, never waited for.
    dealt = _stateless_entries(mod, month, h1, slot,
                               m15_frames=m15_frames,
                               m5_frames=m5_frames)
    out = _finish_side(mod, month, h1, bars, slot, dealt)
    out["basis"] = basis
    return out


# ------------------------------------------------------------------
# Compare to the past — read-only, AFTER the calculation
# ------------------------------------------------------------------

def _past_from_lists(delivered, processed, slot):
    """The slot's recorded result from one ledger's
    delivered / processed lists, or None when the ledger
    holds no record for the slot."""
    slot = pd.Timestamp(slot)
    for r in delivered or []:
        try:
            if pd.Timestamp(r["check"]) == slot:
                return {"kind": "pick",
                        "symbol": r["symbol"],
                        "direction": r["direction"],
                        "entry_px": float(r["entry_px"]),
                        "tp_pips": r.get("tp_pips"),
                        "sl_pips": r.get("sl_pips")}
        except Exception:
            continue
    for p in processed or []:
        try:
            if pd.Timestamp(p) == slot:
                return {"kind": "no_signal"}
        except Exception:
            continue
    return None


def _system_of(mod):
    """The registry cycle name for a cycle module
    (core.cycle93aj_best -> cycle93aj), or None."""
    try:
        name = str(getattr(mod, "__name__", "")).rsplit(".", 1)[-1]
        if name.endswith("_best"):
            return name[:-len("_best")]
    except Exception:
        pass
    return None


def _recorded_past_hist(system, slot):
    """The slot's recorded result from the repo's historical
    archive (data/walk_ledgers_hist/<cycle>_<year>.json) —
    the persistent store's full archive (user order
    2026-11-28), consulted only when the current walk ledger
    holds no record for the slot. Read-only; never used by
    the calculation."""
    try:
        if not system:
            return None
        slot = pd.Timestamp(slot)
        here = os.path.dirname(os.path.dirname(
            os.path.abspath(__file__)))
        path = os.path.join(
            here, "data", "walk_ledgers_hist",
            f"{system}_{slot.year}.json")
        if not os.path.exists(path):
            return None
        with open(path) as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return None
        found = _past_from_lists(
            data.get("delivered"), data.get("processed"), slot)
        if found is not None:
            found["source"] = "hist"
        return found
    except Exception:
        return None


def _recorded_past(mod, slot):
    """The slot's recorded result from the walk ledger
    (read-only): {"kind": "pick", ...} / {"kind": "no_signal"}
    / {"kind": "none"}. Falls back to the repo's historical
    archive when the current ledger holds no record for the
    slot (the returned dict then carries source="hist").
    Never used by the calculation."""
    try:
        form = mod.load_state_form()
        delivered = getattr(form, "delivered", []) or []
        processed = getattr(form, "processed", []) or []
    except Exception:
        delivered, processed = [], []
    found = _past_from_lists(delivered, processed, slot)
    if found is not None:
        found["source"] = "ledger"
        return found
    hist = _recorded_past_hist(_system_of(mod), slot)
    if hist is not None:
        return hist
    return {"kind": "none"}


def _compare(check: dict, past: dict) -> str:
    if check["status"] == "DATA ERROR":
        return "Not compared — the calculation did not run."
    calc = check["picks"][0] if check.get("picks") else None
    if past["kind"] == "none":
        return ("No recorded result for this slot — nothing "
                "to compare.")
    if past["kind"] == "pick":
        recorded = (f"{past['symbol']} {past['direction']} @ "
                    f"{past['entry_px']:.5f}")
        if calc is None:
            return (f"DIFFERENT — recorded {recorded}; the "
                    f"Twelve Data calculation gives NO SIGNAL.")
        if (calc["symbol"] == past["symbol"]
                and calc["direction"] == past["direction"]):
            return (f"MATCH — the Twelve Data calculation "
                    f"reproduces the recorded pick {recorded} "
                    f"(entry may differ by a few pips: Twelve "
                    f"vs Dukascopy prices).")
        return (f"DIFFERENT — recorded {recorded}; the Twelve "
                f"Data calculation gives {calc['symbol']} "
                f"{calc['direction']} @ {calc['entry_px']:.5f}.")
    # past == no_signal
    if calc is None:
        return "MATCH — recorded NO SIGNAL, and the Twelve " \
               "Data calculation also gives NO SIGNAL."
    return (f"DIFFERENT — recorded NO SIGNAL; the Twelve Data "
            f"calculation gives {calc['symbol']} "
            f"{calc['direction']} @ {calc['entry_px']:.5f}.")


def _not_run() -> dict:
    """Placeholder for a side the user did not choose to run."""
    return {"status": "NOT RUN", "picks": [],
            "second_best": None, "near_miss": None,
            "basis": ""}


def replay_slot(d: _dt.date, slot, state=None,
                mode: str = "CHECK") -> dict:
    """Run only the side(s) the user chose: CHECK, PRECHECK,
    or BOTH (default CHECK). The unchosen side is NOT RUN —
    no Twelve calls are made for it. Compare-to-past uses
    the chosen side (CHECK for CHECK/BOTH, PRECHECK for
    PRECHECK); BOTH also carries the precheck comparison."""
    mode = str(mode or "CHECK").upper()
    if mode not in ("CHECK", "PRECHECK", "BOTH"):
        mode = "CHECK"
    check = (replay_check(d.month, slot, state=state)
             if mode in ("CHECK", "BOTH") else _not_run())
    precheck = (replay_precheck(d.month, slot, state=state)
                if mode in ("PRECHECK", "BOTH") else _not_run())
    _system, mod = _month_module(d.month)
    past = _recorded_past(mod, slot)
    primary = check if mode in ("CHECK", "BOTH") else precheck
    out = {"date": str(d), "slot": str(slot),
           "month": int(d.month), "mode": mode,
           "recorded_at_utc": _dt.datetime.now(
               _dt.timezone.utc).isoformat(),
           "check": check, "precheck": precheck,
           "past": past,
           "compare_side": ("CHECK" if mode in ("CHECK", "BOTH")
                            else "PRECHECK"),
           "compare": _compare(primary, past)}
    if mode == "BOTH":
        out["compare_precheck"] = _compare(precheck, past)
    return out


# ------------------------------------------------------------------
# Dashboard rendering
# ------------------------------------------------------------------

def _default_replay_date():
    """Default replay date (fix 2026-11-26): the most recent
    weekday BEFORE today. The old default was today, whose slots
    have usually not completed yet, so the first thing a user saw
    on pressing Calculate was a DATA ERROR for a slot whose data
    cannot exist yet. Yesterday's (or Friday's) slots are
    complete and calculable."""
    d = _dt.date.today() - _dt.timedelta(days=1)
    while d.weekday() >= 5:  # Sat/Sun -> back to Friday
        d -= _dt.timedelta(days=1)
    return d


def _render_side(st, title: str, side: dict,
                 big_entry: bool = False):
    """Display one replay side: picks, second-best and
    near-miss — every one of them with TP and SL."""
    st.markdown(f"**{title}**")
    if side.get("status") == "NOT RUN":
        return
    # FIX Dec 1: BIG coloured signal card first (entry 32px,
    # TP green / SL red 20px) - same card Sections 1/2 use.
    try:
        from core.shared_signal_20261201 import (
            big_signal_card_html as _card)
        _picks = side.get("picks") or []
        if _picks:
            st.markdown(_card(_picks[0],
                              side.get("second_best"),
                              title), unsafe_allow_html=True)
    except Exception:
        pass
    if side["status"] == "DATA ERROR":
        st.error(f"DATA ERROR — {side.get('missing', '')}")
        return
    if side["status"] == "NO SIGNAL":
        st.markdown("**NO SIGNAL** — no symbol met the entry "
                    "condition in this read.")
    else:
        for p in side["picks"]:
            if big_entry:
                st.markdown(
                    f"<div style='font-size:22px;font-weight:800;"
                    f"margin:4px 0;'>{p['entry_line']}</div>",
                    unsafe_allow_html=True)
            st.markdown(
                f"{p['symbol']} {p['direction']} @ "
                f"{p['entry_px']:.5f} · TP {p['tp_px']:.5f} "
                f"({p['tp_pips']:.0f} pips) · SL {p['sl_px']:.5f} "
                f"({p['sl_pips']:.0f} pips) · "
                f"{_moved_text_rp(p['symbol'], p['direction'], p['entry_px'])}")
    if side.get("second_best"):
        s = side["second_best"]
        st.markdown(
            f"Second best: **{s['symbol']} {s['direction']} @ "
            f"{s['entry_px']:.5f}** — {s['status']} "
            f"({s['book']} book, sMC {s['sMC']:.4f}, "
            f"score {s['score']:.4f}) · "
            f"{s.get('tp_sl_line', '')}")
    elif side.get("near_miss"):
        n = side["near_miss"]
        st.markdown(
            f"Closest near-miss: **{n['symbol']} "
            f"{n['direction']} @ {n['entry_px']:.5f}** — "
            f"{n['status']} · {n.get('tp_sl_line', '')}")
    lbl = _basis_label(side.get("basis", ""))
    if lbl:
        st.caption(f"Data basis: {lbl}")


def render_replay_section(st):
    """Replay — the bottom of the dashboard, immediately
    before History (user order 2026-11-25)."""
    st.markdown(
        "<div style='border-top:8px solid #7c3aed;margin:22px 0 8px 0;'></div>"
        "<div style='background:#7c3aed;color:#fff;border-radius:10px;"
        "padding:10px 14px;font-size:20px;font-weight:800;'>"
        "🟣 REPLAY — past check calculator</div>"
        "<div style='font-size:14px;margin:6px 2px;'>"
        "Calculated from Twelve Data candles loaded for the "
        "picked time — no memory used. After calculating, the "
        "result is compared with the recorded past result.</div>",
        unsafe_allow_html=True)

    d = st.date_input("Date", value=_default_replay_date(),
                      key="replay_date")
    slots = slots_for_date(d)
    if not slots:
        st.caption("No check times on this date "
                   "(weekend, or no system for that month).")
        return
    labels = [lbl for _ts, lbl in slots]
    choice = st.selectbox("Check time", labels, key="replay_slot")
    slot = dict((lbl, ts) for ts, lbl in slots)[choice]
    # Side to calculate (user order 2026-11-30): CHECK,
    # PRECHECK, or BOTH. Default CHECK. Only the chosen
    # side(s) are calculated on Calculate; the choice lives
    # in session state via the widget key.
    side_choice = st.radio(
        "Side to calculate",
        ["CHECK", "PRECHECK", "BOTH"],
        index=0, key="replay_side", horizontal=True)

    if st.button("Calculate", key="replay_calc"):
        # FIX Dec 1: Calculate reloads LATEST data first —
        # evict this slot's Twelve cache (it caches even None
        # frames) so a re-run never reuses stale bars.
        try:
            _TWELVE_CACHE.clear()
        except Exception:
            pass
        with st.spinner("Calculating — loading this slot's "
                        "candles from Twelve Data and running "
                        "the raw calculation…"):
            try:
                st.session_state["replay_result"] = replay_slot(
                    d, slot, state=st.session_state,
                    mode=side_choice)
                # FIX Dec 1: publish to the ONE shared signal
                # bus so Sections 1/2 show the same signal.
                try:
                    from core.shared_signal_20261201 import (
                        publish_signal as _pub)
                    _res = st.session_state["replay_result"]
                    _side = ("CHECK" if side_choice == "CHECK"
                             else "PRECHECK")
                    _pub(st.session_state, _side.lower(),
                         _res.get("check" if _side == "CHECK"
                                  else "precheck"),
                         slot, d, "replay")
                except Exception:
                    pass
            except Exception as exc:
                st.session_state["replay_result"] = {
                    "date": str(d), "slot": str(slot),
                    "mode": side_choice,
                    "check": {"status": "DATA ERROR",
                              "missing": f"calculation failed: "
                                         f"{type(exc).__name__}: "
                                         f"{exc}",
                              "picks": [], "second_best": None,
                              "near_miss": None, "basis": ""},
                    "precheck": {"status": "DATA ERROR",
                                 "missing": "not run",
                                 "picks": [], "second_best": None,
                                 "near_miss": None, "basis": ""}}
    res = st.session_state.get("replay_result")
    if not res or res.get("slot") != str(slot) \
            or res.get("date") != str(d):
        return
    if res.get("mode") and res["mode"] != side_choice:
        st.caption(f"Side changed to {side_choice} — press "
                   f"Calculate to run it.")
        return

    if side_choice in ("CHECK", "BOTH"):
        _render_side(st, "CHECK", res["check"],
                     big_entry=True)
    if side_choice in ("PRECHECK", "BOTH"):
        _render_side(st, "PRECHECK (check − 15 min)",
                     res["precheck"])

    past = res.get("past") or {"kind": "none"}
    compare_side = res.get("compare_side", "CHECK")
    primary = (res["check"] if compare_side == "CHECK"
               else res["precheck"])
    st.markdown(f"**COMPARE TO PAST ({compare_side})**")
    _hist_note = (" (from the historical archive)"
                  if past.get("source") == "hist" else "")
    if past["kind"] == "pick":
        st.markdown(
            f"Recorded at the time: **{past['symbol']} "
            f"{past['direction']} @ {past['entry_px']:.5f}**"
            f" · {_moved_text_rp(past['symbol'], past['direction'], past['entry_px'])}"
            f"{_hist_note}")
    elif past["kind"] == "no_signal":
        st.markdown(
            f"Recorded at the time: **NO SIGNAL**{_hist_note}")
    else:
        st.markdown("Recorded at the time: — (no recorded "
                    "result for this slot)")
    if res.get("compare"):
        st.markdown(res["compare"])
        # Visual chip row for the verdict (user order
        # 2026-11-28): MATCH green / DIFFERENT orange, with a
        # chip for each side's pick beside it. Display only —
        # the compare text above stays the record.
        try:
            import html as _html_rp
            _cmp_rp = str(res["compare"])
            _chips = []
            _chip_css = ("display:inline-block;padding:3px 10px;"
                         "border-radius:999px;color:#fff;"
                         "font-size:12px;font-weight:700;"
                         "margin:2px 4px 2px 0;")
            if _cmp_rp.startswith("MATCH"):
                _chips.append(
                    f"<span style='{_chip_css}background:#16a34a;'>"
                    f"✅ MATCH</span>")
            elif _cmp_rp.startswith("DIFFERENT"):
                _chips.append(
                    f"<span style='{_chip_css}background:#ea580c;'>"
                    f"⚠️ DIFFERENT</span>")
            _calc0 = (primary.get("picks") or [None])[0]
            if _calc0:
                _chips.append(
                    f"<span style='{_chip_css}background:#2563eb;'>"
                    f"Calculated: {_html_rp.escape(str(_calc0['symbol']))} "
                    f"{_html_rp.escape(str(_calc0['direction']))}</span>")
            if past["kind"] == "pick":
                _chips.append(
                    f"<span style='{_chip_css}background:#64748b;'>"
                    f"Recorded: {_html_rp.escape(str(past['symbol']))} "
                    f"{_html_rp.escape(str(past['direction']))}</span>")
            elif past["kind"] == "no_signal":
                _chips.append(
                    f"<span style='{_chip_css}background:#64748b;'>"
                    f"Recorded: NO SIGNAL</span>")
            if _chips:
                st.markdown(
                    "<div style='margin:2px 0 6px 0;'>"
                    + "".join(_chips) + "</div>",
                    unsafe_allow_html=True)
        except Exception:
            pass
        # OpenRouter narration (user order 2026-11-28): one
        # plain line on WHY a DIFFERENT verdict differs.
        # Dormant without an [openrouter] key — the compare
        # text above is then the whole display, exactly as
        # before. Cached on the result dict, so re-renders
        # never re-call.
        if str(res["compare"]).startswith("DIFFERENT") \
                and "narration_reason" not in res:
            try:
                from core.data import narration as _narr
                res["narration_reason"] = _narr.one_line(
                    "replay_different",
                    {"compare": str(res["compare"]),
                     "slot": str(res.get("slot", ""))})
            except Exception:
                res["narration_reason"] = None
        if res.get("narration_reason"):
            st.caption(f"🧾 {res['narration_reason']}")

    # FIX Dec 1: TRADE-DESIGN compare (not only memory
    # compare) — current design vs second-best vs best
    # symbol by stored settled net, for THIS slot TODAY.
    try:
        from core.shared_signal_20261201 import (
            trade_design_compare_html as _tdc)
        st.markdown("**TRADE-DESIGN COMPARE — best symbol to "
                    "meet the entry condition (today)**")
        _settled = None
        try:
            import json as _js, os as _os
            _mem = _os.path.join(
                _os.getcwd(), "data", "twelve_memory")
            _settled = []
            if _os.path.isdir(_mem):
                for _fn in sorted(_os.listdir(_mem))[:200]:
                    if not _fn.endswith(".json"):
                        continue
                    try:
                        with open(_os.path.join(_mem, _fn),
                                  encoding="utf-8") as _fh:
                            _d = _js.load(_fh)
                        for _pk in (_d.get("picks") or []):
                            if isinstance(_pk, dict) and \
                                    _pk.get("net") is not None:
                                _settled.append(_pk)
                    except Exception:
                        continue
        except Exception:
            _settled = None
        st.markdown(_tdc((primary.get("picks") or [None])[0],
                         primary.get("second_best"), past,
                         _settled), unsafe_allow_html=True)
    except Exception:
        pass

    # BOTH: the precheck comparison too (the CHECK one is
    # shown above, under COMPARE TO PAST (CHECK)).
    if res.get("mode") == "BOTH" and res.get(
            "compare_precheck"):
        st.markdown("**COMPARE TO PAST (PRECHECK)**")
        st.markdown(res["compare_precheck"])
