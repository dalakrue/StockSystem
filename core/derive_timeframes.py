"""M5-first timeframe derivation (user order 2026-11-29).

The app used to load M5 + M15 + H1 separately from Twelve Data: 3 API
calls per symbol (84 per full 28-symbol load). This module derives the
higher timeframes from M5 instead: 1 M5 call per symbol (28 per load),
M15 = groups of 3 M5 bars, H1 = groups of 12 M5 bars (or 4 M15 bars).

The math is the exact math the app already uses in
core/check_candle_runtime.py ``_assemble_m15_gaps`` (and the bulk
``aggregate_m5.py`` that built the Twelve Data memory): open = first open,
high = max high, low = min low, close = last close, volume = sum.
A derived bar is emitted ONLY when every component bar is present
(3 for M15, 12 for H1, 4 M15 for H1-from-M15); an incomplete group is
skipped, never fabricated. Groups are clock-aligned: M15 at
:00/:15/:30/:45, H1 on the hour.

Derived bars are in-memory only. They are never persisted to the candle
store: only actual provider bars live in SQLite (see the module docstring
of core/check_candle_runtime.py), and a real provider bar always wins a
shared stamp over a derived one.

Twelve Data charges 1 credit per time_series call whatever the interval,
so one M5 call returning up to 5,000 bars replaces three calls. The one
case this does NOT win is bulk range downloads (the build worker): there
chunk windows are sized to the 5,000-bar cap per timeframe, so deriving
an H1 chunk from M5 would need more calls than fetching H1 directly.
The worker therefore keeps direct timeframe fetches on purpose.
"""
from __future__ import annotations

import pandas as pd

M5_BARS_PER_M15 = 3
M5_BARS_PER_H1 = 12
M15_BARS_PER_H1 = 4

#: Target timeframes derivable from M5, with their bucket size in minutes.
_DERIVABLE_FROM_M5 = {"M15": 15, "H1": 60}


def _as_ohlc(frame: pd.DataFrame) -> pd.DataFrame | None:
    """Normalize any OHLC frame to a tz-naive DatetimeIndex with
    Open/High/Low/Close (+ optional Volume), deduped keep-last."""
    if not isinstance(frame, pd.DataFrame) or frame.empty:
        return None
    out = frame.copy()
    out = out.loc[:, ~out.columns.duplicated(keep="last")]
    names = {str(c).lower(): c for c in out.columns}
    time_col = next(
        (names[c] for c in ("open_time", "time", "datetime", "timestamp", "date")
         if c in names),
        None,
    )
    if time_col is not None:
        idx = pd.to_datetime(out.pop(time_col), utc=True, errors="coerce")
    elif isinstance(out.index, pd.DatetimeIndex):
        idx = pd.to_datetime(out.index, utc=True, errors="coerce")
    else:
        return None
    out.index = pd.DatetimeIndex(idx).tz_localize(None)
    out = out.rename(columns={
        c: str(c).title() for c in out.columns
        if str(c).lower() in ("open", "high", "low", "close", "volume")
    })
    required = ["Open", "High", "Low", "Close"]
    if not set(required).issubset(out.columns):
        return None
    out[required] = out[required].apply(pd.to_numeric, errors="coerce")
    if "Volume" in out.columns:
        out["Volume"] = pd.to_numeric(out["Volume"], errors="coerce")
    out = out.dropna(subset=required)
    out = out.sort_index(kind="stable")
    out = out.loc[~out.index.duplicated(keep="last")]
    return out


def _aggregate(m5: pd.DataFrame, minutes: int, need: int) -> pd.DataFrame:
    """Bucket `m5` (already OHLC-normalized) into `minutes`-minute bars.

    Only buckets holding exactly `need` component bars are emitted.
    """
    if m5 is None or m5.empty:
        return pd.DataFrame(
            columns=["Open", "High", "Low", "Close"],
            index=pd.DatetimeIndex([], name=None),
        )
    work = m5.copy()
    work["__bucket"] = work.index.floor(f"{minutes}min")
    rows = {}
    for bucket, group in work.groupby("__bucket"):
        if len(group) != need:
            continue  # incomplete bucket: skip, never fabricate
        group = group.sort_index()
        row = {
            "Open": float(group["Open"].iloc[0]),
            "High": float(group["High"].max()),
            "Low": float(group["Low"].min()),
            "Close": float(group["Close"].iloc[-1]),
        }
        if "Volume" in group.columns:
            row["Volume"] = float(group["Volume"].sum())
        rows[bucket] = row
    if not rows:
        return pd.DataFrame(
            columns=["Open", "High", "Low", "Close"],
            index=pd.DatetimeIndex([], name=None),
        )
    out = pd.DataFrame.from_dict(rows, orient="index")
    out.index = pd.DatetimeIndex(out.index)
    out = out.sort_index()
    return out


def derive_from_m5(m5_frame: pd.DataFrame, target_tf: str) -> pd.DataFrame:
    """Derive M15 (3 M5 bars) or H1 (12 M5 bars) from an M5 OHLC frame.

    Input accepts a DatetimeIndex frame or one with an open_time/time/
    datetime column, with Open/High/Low/Close columns (case-insensitive).
    Output is a tz-naive DatetimeIndex frame with Open/High/Low/Close
    (+ Volume when the input had it), holding only complete groups.
    """
    tf = str(target_tf or "").upper().strip()
    if tf not in _DERIVABLE_FROM_M5:
        raise ValueError(f"Cannot derive {target_tf!r} from M5")
    minutes = _DERIVABLE_FROM_M5[tf]
    m5 = _as_ohlc(m5_frame)
    if m5 is None:
        return pd.DataFrame(
            columns=["Open", "High", "Low", "Close"],
            index=pd.DatetimeIndex([], name=None),
        )
    return _aggregate(m5, minutes, minutes // 5)


def derive_h1_from_m15(m15_frame: pd.DataFrame) -> pd.DataFrame:
    """Derive H1 (4 M15 bars) from an M15 OHLC frame. Same complete-group
    rule as derive_from_m5; used when M5 is incomplete but M15 is not."""
    m15 = _as_ohlc(m15_frame)
    if m15 is None:
        return pd.DataFrame(
            columns=["Open", "High", "Low", "Close"],
            index=pd.DatetimeIndex([], name=None),
        )
    return _aggregate(m15, 60, M15_BARS_PER_H1)


def derive_frame(frame: pd.DataFrame, source_tf: str, target_tf: str) -> pd.DataFrame:
    """Derive `target_tf` from `source_tf`. Supported: M5->M15, M5->H1,
    M15->H1. Anything else raises ValueError."""
    source = str(source_tf or "").upper().strip()
    target = str(target_tf or "").upper().strip()
    if source == "M5" and target in ("M15", "H1"):
        return derive_from_m5(frame, target)
    if source == "M15" and target == "H1":
        return derive_h1_from_m15(frame)
    raise ValueError(f"Cannot derive {target!r} from {source!r}")


def missing_stamps(frame: pd.DataFrame | None, stamps) -> list:
    """Stamps (tz-naive datetimes) absent from `frame`'s index."""
    if frame is None or not isinstance(frame, pd.DataFrame) or frame.empty:
        return list(stamps)
    index = frame.index
    if not isinstance(index, pd.DatetimeIndex):
        return list(stamps)
    return [s for s in stamps if s not in index]


__all__ = [
    "M5_BARS_PER_M15",
    "M5_BARS_PER_H1",
    "M15_BARS_PER_H1",
    "derive_from_m5",
    "derive_h1_from_m15",
    "derive_frame",
    "missing_stamps",
]
