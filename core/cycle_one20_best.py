#!/usr/bin/env python3
"""cycle_one20 app adapter -- ONE cycle, all 12 months, ONE check.

User replace order 2026-12-28: cycle_one20 is the app default for
ALL 12 months (MONTH_SYSTEMS[1..12] = "cycle_one20" in
core/signal_mode.py, which dispatches ledger systems to
core.cycle{system_name[5:]}_best.panel_entries, i.e. this module).
Previous month defaults are kept in the repo, not deleted
(archive/CYCLE_ONE20_REPLACE_20261228.md); restore by routing
MONTH_SYSTEMS back.

Design (Dept R71 main, core/cycle_one20_combined.py score_batch_r71 +
core/cycle_one20_combined_arrays.b64 + core/cycle_one20_package.json
+ exact pat-bank context core/cycle_one20_context.b64.part01-08;
installed 2026-12-31 user order make R71 main, replacing per-symbol combined cycle_one20v4):
- ONE check 17:30 Yangon = 11:00 UTC, same every month, weekdays.
- 20 symbols scored BUY+SELL (40 candidates), 1 BUY + 1 SELL,
  reject 0% (always enter), dup3 + correlation max 2 trailing 3d.
- TP150 / SL50 (RR 1:3), 48h cap (576th market M5 bar).
- Month context (standardization / ML heads / lose-pattern bank)
  is the check month's FIT context, exactly as measured; the
  design, check time, TP/SL/cap and entry rules are one all year.

LABELS (plainly, kept after install):
- **Forward FAIL plainly**: R71 Forward 45.29% win (<65%), +2,521.1 net,
  510 picks; DISC 43.16% +5,079.8, SEL 48.08% +3,461.6.
- **December-selected override plainly**: chosen after Dec2026 diagnostic
  replay holding +440.8; December seen, NOT proof. MR5/20 Cluster5/20
  recomputed; worse Forward than previous combined frozen 52.16% +4,171.4.

Panel contract:
- panel_entries(frames, check_time_utc, m15_frames=None,
  open_symbols=(), m5_frames=None) -> DataFrame with 2 rows
  (1 BUY + 1 SELL) at 11:00 UTC on a weekday, empty otherwise.
- Bars: m5_frames preferred per symbol, else frames. Each symbol
  frame may be a DataFrame (datetime/time/timestamp column or
  DatetimeIndex + Open/High/Low/Close), a tuple/list
  (ts, o, h, l, c) of sequences, or a dict of those sequences.
  Timestamps naive = UTC; epoch s/ms accepted.
- Weekend (Sat/Sun UTC) bars are excluded, matching the measured
  engine/replay convention (market bars only).
- Every symbol needs >=600 M5 bars strictly before the check bar;
  if any symbol is short/missing the panel returns EMPTY (no
  guessed pick). Entry price is the check-bar open when that bar
  is present (entry_exact=True), else the last close before the
  check (precheck, entry_exact=False).
- Exact pat-bank context is required: if the context sidecar is
  missing/unreadable the panel returns EMPTY rather than emit
  approximate (neutral pat_agree) picks. Fail loudly in proofs,
  never approximate live.
- History for dup3/correlation comes from the persistent ledger
  data/walk_ledgers_new8/cycle_one20.json (delivered picks,
  trailing <=3 days). Same check called again returns the same
  rows (idempotent). Ledger save is best-effort, never raises.
- open_symbols is accepted for router compatibility and ignored:
  the measured design has no open-trade lock (reject 0%).
"""
import datetime as _dt
import json
import os

SYSTEM_NAME = "cycle_one20"
CHECK_HOURS_UTC = (11,)          # 17:30 Yangon, same every month
CHECK_LABEL_MMT = "17:30"
TP_PIPS = 150.0
SL_PIPS = 50.0
MAX_HOLD_HOURS = 48
CAP_BARS = 576                   # 48h in market M5 bars
MIN_BARS = 600
SYMBOLS = ("AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD",
           "CHFJPY", "EURAUD", "EURCAD", "EURCHF", "EURGBP",
           "EURJPY", "EURNZD", "EURUSD", "GBPJPY", "GBPUSD",
           "NZDCAD", "NZDUSD", "USDCAD", "USDCHF", "USDJPY")

COLUMNS = ["check", "symbol", "direction", "entry_candle",
           "entry_time", "entry_px", "tp_pips", "sl_pips",
           "exit_time", "dist", "layer", "system", "slot",
           "score", "net_pips", "entry_exact", "tp_px", "sl_px",
           "check_time_utc", "pat_agree_source", "month_context",
           "p_tp", "p_sl", "expnet"]

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.dirname(_HERE)
_PACKAGE = None
_OC = None


def _onecycle():
    global _OC
    if _OC is None:
        try:
            from core import onecycle_20sym as oc
        except ImportError:
            import onecycle_20sym as oc
        _OC = oc
    return _OC


def _package():
    """Exact package (json + pat-bank context), cached. Raises if
    the exact context is unavailable; panel_entries turns that
    into an empty panel (no approximate picks)."""
    global _PACKAGE
    if _PACKAGE is None:
        pkg = _onecycle().load_package()
        if len(pkg.get("_patbanks", {})) != 12:
            raise RuntimeError(
                "cycle_one20 exact pat-bank context missing "
                f"({len(pkg.get('_patbanks', {}))}/12 months); "
                "refusing approximate picks")
        _PACKAGE = pkg
    return _PACKAGE


# ---------------------------------------------------------------- ledger
def ledger_path():
    return os.environ.get(
        "CYCLE_ONE20_LEDGER_PATH",
        os.path.join(_REPO_ROOT, "data", "walk_ledgers_new8",
                     "cycle_one20.json"))


def load_state_form(path=None):
    """Ledger state dict {system, delivered{check_key:[rows]},
    processed[check_key]}; empty state if absent/unreadable."""
    path = path or ledger_path()
    try:
        with open(path) as fh:
            state = json.load(fh)
        if isinstance(state, dict) and isinstance(
                state.get("delivered"), dict):
            state.setdefault("system", SYSTEM_NAME)
            state.setdefault("processed",
                             sorted(state["delivered"].keys()))
            return state
    except Exception:
        pass
    return {"system": SYSTEM_NAME, "delivered": {}, "processed": []}


def walk_ledger(path=None):
    return load_state_form(path)


def _save_state(state):
    """Best-effort atomic save; never raises."""
    try:
        path = ledger_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, "w") as fh:
            json.dump(state, fh, indent=1)
        os.replace(tmp, path)
    except Exception:
        pass


# ---------------------------------------------------------------- inputs
def _to_utc_dt(check_time_utc):
    """Normalize datetime/Timestamp/ISO-string to aware UTC dt."""
    if isinstance(check_time_utc, str):
        s = check_time_utc.strip().replace("Z", "+00:00")
        dt = _dt.datetime.fromisoformat(s)
    elif isinstance(check_time_utc, _dt.datetime):
        dt = check_time_utc
    elif hasattr(check_time_utc, "to_pydatetime"):
        dt = check_time_utc.to_pydatetime()
    else:
        raise TypeError(f"bad check_time_utc {check_time_utc!r}")
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=_dt.timezone.utc)
    return dt.astimezone(_dt.timezone.utc)


def _epoch_seconds(values):
    """Sequence of datetimes/strings/epoch numbers -> int epoch s."""
    import numpy as np
    out = []
    for v in values:
        if not isinstance(v, (str, _dt.datetime)) and not hasattr(
                v, "to_pydatetime"):
            x = float(v)         # int/float/numpy scalar epoch
            if x > 1e11:        # epoch milliseconds
                x /= 1000.0
            out.append(int(x))
        elif isinstance(v, _dt.datetime) or hasattr(
                v, "to_pydatetime"):
            out.append(int(_to_utc_dt(v).timestamp()))
        else:                    # ISO-like string
            out.append(int(_to_utc_dt(str(v)).timestamp()))
    return np.asarray(out, dtype="int64")


def _frame_arrays(frame):
    """One symbol frame -> (ts_epoch, o, h, l, c) numpy arrays,
    weekend UTC bars excluded, sorted, deduped (keep last)."""
    import numpy as np
    if frame is None:
        return None
    if isinstance(frame, dict):
        keys = {str(k).lower(): k for k in frame}
        ts_key = next((keys[k] for k in
                       ("ts", "datetime", "time", "timestamp", "date")
                       if k in keys), None)
        if ts_key is None:
            return None
        ts = _epoch_seconds(list(frame[ts_key]))
        cols = []
        for names in (("o", "open"), ("h", "high"),
                      ("l", "low"), ("c", "close")):
            k = next((keys[n] for n in names if n in keys), None)
            if k is None:
                return None
            cols.append(np.asarray(list(frame[k]), dtype=float))
        o, h, l, c = cols
    elif isinstance(frame, (tuple, list)):
        if len(frame) != 5:
            return None
        ts = _epoch_seconds(list(frame[0]))
        o, h, l, c = (np.asarray(list(x), dtype=float)
                      for x in frame[1:])
    else:  # DataFrame-like
        cols = {str(k).lower(): k for k in frame.columns}
        ts_key = next((cols[k] for k in
                       ("datetime", "time", "timestamp", "date", "ts")
                       if k in cols), None)
        if ts_key is not None:
            ts = _epoch_seconds(list(frame[ts_key]))
        else:
            ts = _epoch_seconds(list(frame.index))
        arrs = []
        for names in (("open", "o"), ("high", "h"),
                      ("low", "l"), ("close", "c")):
            k = next((cols[n] for n in names if n in cols), None)
            if k is None:
                return None
            arrs.append(np.asarray(frame[k], dtype=float))
        o, h, l, c = arrs
    n = min(len(ts), len(o), len(h), len(l), len(c))
    if n == 0:
        return None
    ts, o, h, l, c = ts[:n], o[:n], h[:n], l[:n], c[:n]
    ok = np.isfinite(o) & np.isfinite(h) & np.isfinite(l) \
        & np.isfinite(c)
    # Weekend UTC excluded (replay convention): epoch day 0 = Thu,
    # (day + 3) % 7 -> Mon=0 .. Sat=5, Sun=6.
    ok &= ((ts // 86400) + 3) % 7 < 5
    ts, o, h, l, c = ts[ok], o[ok], h[ok], l[ok], c[ok]
    if len(ts) == 0:
        return None
    order = np.argsort(ts, kind="stable")
    ts, o, h, l, c = ts[order], o[order], h[order], l[order], c[order]
    keep = np.ones(len(ts), dtype=bool)
    keep[:-1] = ts[1:] != ts[:-1]     # dedupe, keep last
    return ts[keep], o[keep], h[keep], l[keep], c[keep]


def _empty():
    import pandas as pd
    return pd.DataFrame(columns=COLUMNS)


def _rows_frame(rows):
    import pandas as pd
    out = []
    for r in rows:
        r = dict(r)
        for k in ("entry_candle", "entry_time", "exit_time"):
            if isinstance(r.get(k), str):
                r[k] = pd.Timestamp(r[k])
        out.append(r)
    return pd.DataFrame(out, columns=COLUMNS)


# ---------------------------------------------------------------- panel
def panel_entries(frames, check_time_utc, m15_frames=None,
                  open_symbols=(), m5_frames=None):
    """2 rows (1 BUY + 1 SELL) at 11:00 UTC weekday; empty else.

    Empty (never approximate/guessed) when: not the check hour,
    weekend, any of the 20 symbols missing/short (<600 market M5
    bars strictly before the check), or exact context missing.
    Idempotent per check via the persistent ledger.
    """
    try:
        check_dt = _to_utc_dt(check_time_utc)
    except Exception:
        return _empty()
    if check_dt.hour not in CHECK_HOURS_UTC or check_dt.minute != 0 \
            or check_dt.weekday() >= 5:
        return _empty()
    check_key = check_dt.strftime("%Y-%m-%dT%H:%MZ")
    state = load_state_form()
    if check_key in state["delivered"]:
        return _rows_frame(state["delivered"][check_key])

    import numpy as np
    check_ts = int(check_dt.timestamp())
    bars_by_symbol = {}
    full_by_symbol = {}
    entry_info = {}
    for sym in SYMBOLS:
        frame = None
        if m5_frames is not None and sym in m5_frames:
            frame = m5_frames[sym]
        elif frames is not None and sym in frames:
            frame = frames[sym]
        arr = _frame_arrays(frame)
        if arr is None:
            return _empty()
        ts, o, h, l, c = arr
        before = ts < check_ts
        if int(before.sum()) < MIN_BARS:
            return _empty()
        idx = np.flatnonzero(before)[-MIN_BARS:]
        bars_by_symbol[sym] = {"o": o[idx], "h": h[idx],
                               "l": l[idx], "c": c[idx]}
        full_by_symbol[sym] = (ts, o, h, l, c)
        at = np.flatnonzero(ts == check_ts)
        if len(at):
            entry_info[sym] = (float(o[at[0]]), True)
        else:
            entry_info[sym] = (float(c[idx[-1]]), False)

    try:
        oc = _onecycle()
        pkg = _package()
        month = check_dt.month
        try:
            from core import cycle_one20_combined as r223
        except ImportError:
            import cycle_one20_combined as r223
        # Frozen DISC/month centering: single-day deterministic.
        batch_dates = [check_dt.date().isoformat()]
        batch_X = [oc.compute_feature_rows(bars_by_symbol, month, pkg)]
        scores40, base = r223.score_batch_r71(
            np.stack(batch_X), month, batch_dates)
    except Exception:
        return _empty()

    history = []
    for key, rows in state["delivered"].items():
        try:
            d = _dt.date.fromisoformat(key[:10])
        except Exception:
            continue
        ago = (check_dt.date() - d).days
        if 0 < ago <= 3:
            for r in rows:
                history.append({"date": d.isoformat(),
                                "symbol": r["symbol"],
                                "direction": r["direction"]})
    hist = []
    for hrow in history:
        hist.append((_dt.date.fromisoformat(hrow["date"]).toordinal(),
                     hrow["symbol"],
                     0 if hrow["direction"] == "BUY" else 1))
    chosen, _hist = r223.select_day(
        scores40, hist, check_dt.date().toordinal())
    picks = [{"symbol": SYMBOLS[c % 20],
              "direction": "SELL" if c >= 20 else "BUY",
              "score": float(scores40[c]), "cand": int(c)}
             for c in chosen]
    month_name = list(pkg["month_context"].keys())[month - 1]
    rows = []
    for pk in picks:
        sym, direc = pk["symbol"], pk["direction"]
        entry_px, entry_exact = entry_info[sym]
        pip = 0.01 if sym.endswith("JPY") else 0.0001
        sgn = 1.0 if direc == "BUY" else -1.0
        rows.append({
            "check": CHECK_LABEL_MMT,
            "symbol": sym,
            "direction": direc,
            "entry_candle": check_dt.isoformat(),
            "entry_time": check_dt.isoformat(),
            "entry_px": entry_px,
            "tp_pips": TP_PIPS,
            "sl_pips": SL_PIPS,
            "exit_time": (check_dt + _dt.timedelta(
                hours=MAX_HOLD_HOURS)).isoformat(),
            "dist": None,
            "layer": 0,
            "system": SYSTEM_NAME,
            "slot": CHECK_LABEL_MMT,
            "score": float(pk["score"]),
            "net_pips": None,
            "entry_exact": bool(entry_exact),
            "tp_px": entry_px + sgn * TP_PIPS * pip,
            "sl_px": entry_px - sgn * SL_PIPS * pip,
            "check_time_utc": check_key,
            "pat_agree_source": "bank",
            "month_context": month_name,
            "p_tp": float(base["p_tp"][pk["cand"]]),
            "p_sl": float(base["p_sl"][pk["cand"]]),
            "expnet": float(base["expnet"][pk["cand"]]),
        })
    state["delivered"][check_key] = rows
    if check_key not in state["processed"]:
        state["processed"].append(check_key)
    _save_state(state)
    return _rows_frame(rows)
