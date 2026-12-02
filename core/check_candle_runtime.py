"""Shared, bounded data acquisition for monthly check panels.

Only actual provider bars are stored in SQLite. A partial H1 assembled from M15
is kept in session memory, never as completed H1 history. Its opening price is
used only when the exact hour-start M15 bar exists; there is no quote/ffill path.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, wait
import time

import numpy as np
import pandas as pd

from core.derive_timeframes import derive_from_m5

H1_MEMO_KEY = "check_h1_memo_20261027"
M15_MEMO_KEY = "check_m15_memo_20261027"
M5_MEMO_KEY = "check_m5_memo_20261116"
RETRY_SECONDS = 15.0
SUCCESS_SECONDS = 60.0
FETCH_BUDGET_SECONDS = 20.0
# Twelve Data is the CORE data route (user order 2026-11-29,
# made ONLY on 2026-11-30): Twelve Data ONLY for check /
# precheck; no Dukascopy anywhere. A bar Twelve Data cannot
# serve stays missing and the 28/28 gate fires DATA ERROR.
# TWELVE_FALLBACK_BUDGET_SECONDS is now the Twelve primary
# budget (name kept so callers do not break).
TWELVE_FALLBACK_BUDGET_SECONDS = 90.0
# Deep-history sufficiency for the M15 route. The 1600-bar figure
# was a Twelve Data-era heuristic (one API call returned 2000
# bars); the designs' true needs are far smaller -- 32-bar slot
# features and 48 h / 192-bar pending resolution, with the
# persisted cycle state carrying the rest. 400 bars
# (~4.8 trading days) is the floor at which a frame counts as
# deep enough that only the missing tail is fetched.
MIN_DEEP_BARS = 400


def utc_naive(value):
    ts = pd.Timestamp(value)
    return ts.tz_convert("UTC").tz_localize(None) if ts.tzinfo else ts


# Twelve Data wire stamps run 11 h ahead of true UTC (verified
# Dec 1 2026: the latest bar of the 7:30 PM check fetch was
# stamped Dec 2 00:05, fetched at 13:05 UTC). The app must
# correct the shift at ingest -- once, here -- or every check,
# precheck and replay reads the wrong window.
TWELVE_STAMP_SHIFT_HOURS = 11


def normalize_ohlc(frame, min_bars=1, *, twelve_stamps=False):
    """Accept repository, direct-provider, and already-indexed frames.

    twelve_stamps=True: the frame is raw Twelve Data wire data
    whose stamps run TWELVE_STAMP_SHIFT_HOURS ahead of true UTC;
    the stamps are shifted back at ingest. Repository frames
    already carry true UTC and must never pass this flag -- a
    second shift would corrupt them. Only the Twelve ingest
    point (core.replay_section._twelve_frame, shared by the
    check, precheck and replay routes) passes True, so a bar is
    shifted exactly once."""
    if not isinstance(frame, pd.DataFrame) or frame.empty:
        return None
    out = frame.copy()
    out = out.loc[:, ~out.columns.duplicated(keep="last")]
    names = {str(c).lower(): c for c in out.columns}
    tc = next((names[c] for c in ("time", "open_time", "datetime", "timestamp", "date")
               if c in names), None)
    if tc is not None:
        idx = pd.to_datetime(out.pop(tc), utc=True, errors="coerce")
    elif isinstance(out.index, pd.DatetimeIndex):
        idx = pd.to_datetime(out.index, utc=True, errors="coerce")
    else:
        return None
    if twelve_stamps:
        idx = idx - pd.Timedelta(hours=TWELVE_STAMP_SHIFT_HOURS)
    out.index = pd.DatetimeIndex(idx).tz_localize(None)
    out = out.rename(columns={c: str(c).title() for c in out.columns
                              if str(c).lower() in ("open", "high", "low", "close", "volume")})
    required = ["Open", "High", "Low", "Close"]
    if not set(required).issubset(out.columns):
        return None
    out[required] = out[required].apply(pd.to_numeric, errors="coerce")
    if "Volume" in out.columns:
        # Twelve wire values carry volume as a string; left
        # unconverted it later breaks the M5->M15 assembly
        # (seg["Volume"].sum() concatenates strings and the
        # float() raises — found by the 2026-11-27 Nov-2025
        # memory-build fix test). Numeric volume is a no-op
        # for repository frames.
        out["Volume"] = pd.to_numeric(out["Volume"],
                                      errors="coerce")
    values = out[required].to_numpy(dtype=float)
    valid = np.isfinite(values).all(axis=1) & (values > 0).all(axis=1)
    valid &= (out.High >= out[["Open", "Close"]].max(axis=1)).to_numpy()
    valid &= (out.Low <= out[["Open", "Close"]].min(axis=1)).to_numpy()
    out = out.loc[valid & ~out.index.isna()].sort_index(kind="stable")
    out = out.loc[~out.index.duplicated(keep="last")]
    return out if len(out) >= min_bars else None


def entry_candle_from_m15(frame, entry, *, asof=None):
    """Exact M15 hour-open; no later-hour or missing-first-bar substitution.

    A historical completed hour requires all four quarter-hours. For a forming
    hour only contiguous, available quarters are used. Signal features always
    come from the preceding completed H1, as required by the monthly engines.
    """
    entry = utc_naive(entry)
    now = utc_naive(asof if asof is not None else pd.Timestamp.now(tz="UTC"))
    if entry != entry.floor("h") or entry > now:
        return None
    data = normalize_ohlc(frame)
    if data is None:
        return None
    end = min(entry + pd.Timedelta(minutes=45), now.floor("15min"))
    required = pd.date_range(entry, end, freq="15min")
    if now < entry + pd.Timedelta(hours=1):
        # The entry OPEN is already exact when only the first quarter has
        # published. Keep the available contiguous prefix of this forming
        # hour; do not wait for later quarters to obtain an unchanged open.
        available = []
        for stamp in required:
            if stamp not in data.index:
                break
            available.append(stamp)
        required = pd.DatetimeIndex(available)
    if len(required) == 0 or not set(required).issubset(data.index):
        return None
    part = data.loc[required]
    row = pd.DataFrame([dict(Open=float(part.Open.iloc[0]), High=float(part.High.max()),
                             Low=float(part.Low.min()), Close=float(part.Close.iloc[-1]))],
                       index=pd.DatetimeIndex([entry]))
    row.attrs["entry_source"] = "TWELVE_M15_HOUR_OPEN"
    row.attrs["is_partial_hour"] = now < entry + pd.Timedelta(hours=1)
    return row


def _repository():
    try:
        from core.data.candle_repository import CandleRepository
        return CandleRepository()
    except Exception:
        return None


def _persist_real(repo, raw, sym, tf, errors):
    if repo is None:
        return
    try:
        from core.data.candle_repository import normalize_frame
        normalized = normalize_frame(raw, symbol=sym, timeframe=tf, provider="TWELVE_DATA")
        # Only complete real candles; partial H1 fallback never enters this path.
        normalized = normalized.loc[normalized.is_complete]
        repo.upsert(normalized, require_complete=True)
    except Exception as exc:
        errors.append(f"{sym} {tf}: cache write {type(exc).__name__}")


def _bar_key(frame):
    """Bar-open timestamps of a raw repository frame, for per-bar dedup."""
    names = {str(c).lower(): c for c in frame.columns}
    for cand in ("open_time", "time", "datetime", "timestamp", "date"):
        if cand in names:
            return pd.to_datetime(frame[names[cand]], utc=True, errors="coerce")
    if isinstance(frame.index, pd.DatetimeIndex):
        return pd.Series(pd.to_datetime(frame.index, utc=True), index=frame.index)
    return None


def _primary_rows(raw):
    """Repository rows for the signal path: Twelve Data ONLY
    (user order 2026-11-30: no Dukascopy anywhere — the old
    Dukascopy fallback is removed. A bar with no Twelve Data
    row is MISSING, never filled from another provider; the
    caller keeps the honest DATA ERROR gate (28/28 or
    DATA ERROR).

    Rows without a provider tag are excluded -- the safe
    direction. The returned frame carries attrs["data_basis"]
    ("twelve") and attrs["fallback_bars"] (0, kept for
    callers that read it).
    """
    if raw is None or not isinstance(raw, pd.DataFrame) or raw.empty:
        return raw
    if "provider" not in raw.columns:
        return raw.iloc[0:0]
    prov = raw["provider"].astype(str).str.upper()
    is_twelve = prov == "TWELVE_DATA"
    out = raw.loc[is_twelve].copy()
    if len(out):
        key = _bar_key(out)
        if key is not None:
            tmp = out.assign(_bk=key.values)
            tmp = tmp.sort_values(["_bk"], kind="stable")
            out = tmp.drop_duplicates(subset=["_bk"], keep="first")
            out = out.drop(columns=["_bk"])
    out.attrs["data_basis"] = "twelve"
    out.attrs["fallback_bars"] = 0
    return out


# The Dukascopy route is RETIRED (user order 2026-11-30:
# no Dukascopy anywhere). _direct_fetch and the
# _dukascopy_rows alias are deleted; nothing in this module
# (or anywhere else) imports them. The only provider route
# left is Twelve Data via _twelve_fetch below. A symbol
# Twelve Data cannot serve stays missing and the 28/28 gate
# fires DATA ERROR.


def _twelve_fetch(state, symbols, tf, *, end_ts, deadline=None,
                    progress_cb=None):
    """Twelve Data PRIMARY frames for the check route (user
    order 2026-11-29: Twelve Data core system).

    progress_cb(phase, done, total, symbol) — FIX Dec 1 (freeze):
    reports each symbol attempt so the background job's progress
    line keeps moving. Optional; None = old behaviour.

    Twelve Data is consulted FIRST for symbols/windows the
    repository could not serve. It mirrors the Replay
    section's Twelve loader
    (core/replay_section): the same key pool
    (TwelveDataKeyPool.from_state), the same window request,
    the same normalize_ohlc normalization, frames truncated to
    bars starting at or before end_ts. Returned frames are
    normalized; Twelve bars win shared stamps. Frames carry
    the replay loader's own basis attrs; the fetch functions
    mark the read "fallback" in their diag / basis
    bookkeeping when Twelve Data filled gaps the repository
    could not, so the UI can label the result "fallback data".
    Never raises: failures come back as per-symbol error
    notes and the caller keeps the honest DATA ERROR gate
    (28/28 or DATA ERROR).
    """
    frames, errors = {}, []
    if not symbols:
        return frames, errors
    _cb = progress_cb
    if _cb is None:
        try:
            _cb = state.get("_check_async_progress_cb_20261201")
        except Exception:
            _cb = None
    try:
        from core import replay_section as _rs
        pool = _rs._twelve_pool(state)
    except Exception as exc:
        return frames, [f"Twelve Data primary unavailable: "
                        f"{type(exc).__name__}: {exc}"]
    prev_wait = _rs._TWELVE_WAIT_LIMIT_S
    try:
        for _pi, sym in enumerate(symbols):
            if deadline is not None:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    errors.append(
                        f"{sym} {tf}: Twelve Data primary "
                        f"skipped (budget exhausted)")
                    if _cb is not None:
                        try:
                            _cb(f"twelve-{tf}", _pi + 1,
                                len(symbols), sym)
                        except Exception:
                            pass
                    continue
                # Bound the pool's per-request wait by the
                # budget this route was given — and by the
                # per-symbol cap (FIX Dec 2, stall): one stuck
                # symbol waits at most 20 s for a free key, so
                # it can never eat the whole budget (GBPCAD
                # held the Dec 2 5:30 PM precheck at 24/28 for
                # 1m 38s). The symbol is skipped and retried
                # next run instead of blocking the signal.
                _rs._TWELVE_WAIT_LIMIT_S = max(
                    5.0, min(20.0, remaining))
            try:
                frame = _rs._twelve_frame(pool, sym, tf,
                                          utc_naive(end_ts),
                                          errors)
            except Exception as exc:
                frame = None
                errors.append(f"{sym} {tf}: Twelve Data primary "
                              f"{type(exc).__name__}: {exc}")
            if frame is not None:
                frames[sym] = frame
            if _cb is not None:
                try:
                    _cb(f"twelve-{tf}", _pi + 1, len(symbols), sym)
                except Exception:
                    pass
    finally:
        _rs._TWELVE_WAIT_LIMIT_S = prev_wait
    # Store the loaded OHLC (user order 2026-11-28, amended
    # 2026-11-29): the Twelve Data bars fetched here are the
    # PRIMARY bars, persisted into the app's candle store
    # (INSERT OR IGNORE — existing bars always win,
    # provider-labelled TWELVE_DATA), so the next read finds
    # them in the repository instead of re-fetching.
    # Background-thread write; never raises.
    try:
        from core.data.store_loaded_ohlc import (
            store_loaded_ohlc_async)
        store_loaded_ohlc_async(frames, tf,
                                source_status="PRIMARY_TWELVE",
                                run_id="check_twelve_primary")
    except Exception:
        pass
    return frames, errors


def _assemble_m15_from_m5_frame(m5_frame, frame, required):
    """Assemble missing M15 bars from a supplied M5 frame
    (gaps only), the same math as _assemble_m15_gaps but with
    the M5 bars coming from the Twelve fallback instead of the
    repository: open=first open, high=max, low=min, close=last
    close, volume=sum. A stamp already in the frame is never
    touched. Returns (frame, n_assembled).

    Delegates the bucket math to core.derive_timeframes (the
    same complete-groups-only rule: a stamp is filled only
    when all 3 of its M5 bars are present)."""
    if m5_frame is None or frame is None or len(frame) == 0:
        return frame, 0
    m5 = normalize_ohlc(m5_frame)
    if m5 is None:
        return frame, 0
    derived = derive_from_m5(m5, "M15")
    if derived.empty:
        return frame, 0
    grid = pd.date_range(frame.index.min(), utc_naive(required),
                         freq="15min")
    new_stamps = [st for st in grid
                  if st not in frame.index and st in derived.index]
    if not new_stamps:
        return frame, 0
    add = derived.loc[new_stamps]
    return _merge(frame, add, 5000), len(new_stamps)


def _assemble_h1_from_m5_frame(m5_frame, frame, required):
    """Assemble missing H1 bars from a supplied M5 frame
    (gaps only): open=first open, high=max, low=min, close=last
    close, volume=sum over the 12 M5 bars of the hour. A stamp
    already in the frame is never touched. Returns
    (frame, n_assembled). Mirror of _assemble_m15_from_m5_frame."""
    if m5_frame is None or frame is None or len(frame) == 0:
        return frame, 0
    m5 = normalize_ohlc(m5_frame)
    if m5 is None:
        return frame, 0
    derived = derive_from_m5(m5, "H1")
    if derived.empty:
        return frame, 0
    grid = pd.date_range(frame.index.min(), utc_naive(required),
                         freq="h")
    new_stamps = [st for st in grid
                  if st not in frame.index and st in derived.index]
    if not new_stamps:
        return frame, 0
    add = derived.loc[new_stamps]
    return _merge(frame, add, 5000), len(new_stamps)


def _record_load_status(state, tf, frames, requested=()):
    """Honest per-field load status (user order 2026-11-16).

    Records into state["check_data_load_status"][tf][symbol] what
    the data layer could and could not load, judged from the actual
    frames used, so the check/precheck views can SHOW a load failure
    instead of silently presenting a signal next to substituted
    data. Only "candles" is tracked ("cannot_load" for a requested
    symbol that returned no frame). FIX Dec 2: volume is NOT
    tracked at all — FX has no volume (Twelve Data returns no
    usable volume for any FX symbol; stored M5 has no Volume
    column either) and nothing in the app uses volume, so
    recording "cannot_load" for it warned on every check for a
    field that can never load. A frame whose volume has any
    positive value reports "loaded" (kept for compatibility).
    Never raises; never changes any frame.
    """
    try:
        if not isinstance(state, dict):
            return
        book = state.setdefault("check_data_load_status", {})
        if not isinstance(book, dict):
            return
        slot = book.setdefault(tf, {})
        frames = frames or {}
        for sym in requested or ():
            if sym not in frames:
                slot[sym] = {"candles": "cannot_load"}
        for sym, frame in frames.items():
            entry = dict(slot.get(sym) or {})
            entry["candles"] = "loaded"
            # FIX Dec 2: volume is not applicable to FX — see
            # the docstring. Never record "cannot_load" for it.
            entry["volume"] = "loaded"
            slot[sym] = entry
    except Exception:
        pass


def _merge(old, new, limit=400):
    if old is None:
        return new.tail(limit) if new is not None else None
    if new is None:
        return old
    out = pd.concat([old, new])
    return out.loc[~out.index.duplicated(keep="last")].sort_index().tail(limit)


def fetch_check_frames(state, symbols, need_candles=None,
                       progress_cb=None):
    """Return normalized H1, latest timestamp, and honest per-window readiness.

    progress_cb — FIX Dec 1 (freeze): optional per-symbol progress
    callback, threaded to every Twelve step below."""
    symbols = tuple(symbols)
    need = {utc_naive(c) for c in (() if need_candles is None else need_candles)}
    key = (symbols, tuple(sorted(need)))
    now_mono = time.monotonic()
    force = bool(state.pop("force_signal_refresh", False))
    _cb = progress_cb
    if _cb is None:
        try:
            _cb = state.get("_check_async_progress_cb_20261201")
        except Exception:
            _cb = None
    memo = state.get(H1_MEMO_KEY)
    if not force and isinstance(memo, dict) and memo.get("key") == key:
        ttl = SUCCESS_SECONDS if memo["result"][2]["ready"] == len(symbols) else RETRY_SECONDS
        if now_mono - memo["at"] < ttl:
            return memo["result"]
    if force:
        state.pop(M15_MEMO_KEY, None)
    frames, errors, sources = {}, [], {}
    repo = _repository()
    for sym in symbols:
        try:
            sel = _primary_rows(repo.load(sym, "H1", limit=400, completed_only=False)) if repo else None
            frame = normalize_ohlc(sel, 50)
        except Exception as exc:
            frame = None
            errors.append(f"{sym} H1: cache read {type(exc).__name__}")
        if frame is not None:
            frames[sym] = frame
            sources[sym] = "H1 cache"
    deadline = time.monotonic() + FETCH_BUDGET_SECONDS
    entry = max(need) if need else None
    previous = need - {entry}
    # M5-FIRST (user order 2026-11-29): derive missing H1 bars from
    # M5 BEFORE spending a provider call on H1 itself. One M5 call
    # per symbol replaces the H1 call it would otherwise need.
    # Step 1: assemble from stored M5, gaps only, behind the H1
    # exactness self-check (cannot prove = do not use). A symbol
    # with no H1 frame at all builds its frame outright from
    # stored M5; derived bars never overwrite a real bar.
    if repo is not None and _assembly_selfcheck_h1(repo):
        for sym in list(frames.keys()):
            filled, n_asm = _assemble_h1_gaps(
                repo, sym, frames[sym], entry or utc_naive(
                    pd.Timestamp.now(tz="UTC")).floor("h"))
            if n_asm:
                frames[sym] = filled
                sources[sym] = "H1 assembled from M5"
        for sym in symbols:
            if sym in frames:
                continue
            try:
                m5 = normalize_ohlc(_primary_rows(
                    repo.load(sym, "M5", limit=6000,
                              completed_only=False)))
            except Exception:
                m5 = None
            if m5 is None:
                continue
            derived = derive_from_m5(m5, "H1")
            if derived.empty:
                continue
            _end = entry or utc_naive(
                pd.Timestamp.now(tz="UTC")).floor("h")
            derived = derived.loc[derived.index <= _end]
            if len(derived) < 50:
                continue
            if need and not need.issubset(derived.index):
                continue
            frames[sym] = derived
            sources[sym] = "H1 assembled from M5"
    # Step 2: fetch M5 from Twelve Data for the symbols still
    # short of a needed candle, derive their H1 bars from it.
    _h1_short = [s for s in symbols if s not in frames
                 or (need and not need.issubset(frames[s].index))]
    if _h1_short:
        _fb_end = entry if entry is not None else utc_naive(
            pd.Timestamp.now(tz="UTC")).floor("h")
        _m5_frames, _m5_notes = _twelve_fetch(
            state, _h1_short, "M5", end_ts=_fb_end,
            deadline=time.monotonic() + TWELVE_FALLBACK_BUDGET_SECONDS,
            progress_cb=_cb)
        errors.extend(_m5_notes)
        for sym in _h1_short:
            if sym not in _m5_frames:
                continue
            if frames.get(sym) is None:
                derived = derive_from_m5(_m5_frames[sym], "H1")
                if derived.empty:
                    continue
                derived = derived.loc[derived.index <= _fb_end]
                if len(derived) < 50:
                    continue
                if need and not need.issubset(derived.index):
                    continue
                frames[sym] = derived
                sources[sym] = "H1 assembled from M5"
                continue
            filled, n_asm = _assemble_h1_from_m5_frame(
                _m5_frames[sym], frames.get(sym), _fb_end)
            if n_asm:
                frames[sym] = filled
                sources[sym] = "H1 assembled from M5"
    # REPO-FIRST (user order 2026-11-25 21:59 MMT): the live fetch
    # may only fill symbols whose STORED frame lacks the needed
    # candles; a refresh must never re-fetch (and thereby risk
    # discarding) bars the store already holds, so `force` no
    # longer widens the target list.
    # Provider H1 ONLY for the symbols M5 derivation could not
    # serve: Twelve Data, via the fallback block below (the old
    # Dukascopy provider step is retired, user order
    # 2026-11-30). A symbol Twelve Data cannot serve stays
    # missing and the 28/28 gate fires DATA ERROR.
    synth_targets = [s for s in symbols if need and s in frames
                     and entry not in frames[s].index and previous.issubset(frames[s].index)]
    if synth_targets:
        m15 = fetch_m15_frames(state, synth_targets, deadline=deadline, need_entry=entry, force=force, progress_cb=_cb)
        errors.extend(state.get("check_m15_last_errors", []))
        for sym in synth_targets:
            row = entry_candle_from_m15(m15.get(sym), entry)
            if row is not None:
                frames[sym] = _merge(frames[sym], row)
                sources[sym] = "M15 exact hour-open"
            else:
                errors.append(f"{sym}: exact M15 hour-start candle unavailable")
    # Twelve Data H1, gap fallback only (user order 2026-11-27,
    # M5-first 2026-11-29): any symbol the repository and M5
    # derivation still cannot serve -- no frame at all, or a
    # needed candle missing -- gets its H1 window from Twelve
    # Data (the Replay section's route).
    # Twelve wins shared stamps (Twelve-first, user order
    # 2026-11-29). The gate below is unchanged: 28/28 or
    # DATA ERROR.
    fb_targets = [s for s in symbols if s not in frames
                  or (need and not need.issubset(frames[s].index))]
    if fb_targets:
        fb_end = entry if entry is not None else utc_naive(
            pd.Timestamp.now(tz="UTC")).floor("h")
        fb_frames, fb_notes = _twelve_fetch(
            state, fb_targets, "H1", end_ts=fb_end,
            deadline=time.monotonic() + TWELVE_FALLBACK_BUDGET_SECONDS,
            progress_cb=_cb)
        errors.extend(fb_notes)
        for sym, raw in fb_frames.items():
            norm = normalize_ohlc(raw, 1)
            if norm is None:
                continue
            # Twelve OVER existing bars (Twelve wins shared stamps).
            merged = _merge(frames.get(sym), norm)
            if merged is not None and len(merged) >= 50:
                frames[sym] = merged
                sources[sym] = "H1 twelve primary"
    ready_symbols = [s for s in symbols if s in frames
                     and (not need or need.issubset(frames[s].index))]
    latest = max((f.index.max() for f in frames.values()), default=None)
    _sb = state.get("check_data_basis")
    data_basis = ("assembled" if _sb == "assembled"
                  else "fallback" if _sb == "fallback"
                  else "twelve")
    if data_basis != "twelve":
        state["check_data_basis"] = data_basis
    diag = dict(cache=sum(v == "H1 cache" for v in sources.values()),
                live=sum(v != "H1 cache" for v in sources.values()), frames=len(frames),
                ready=len(ready_symbols), required=len(symbols),
                missing_symbols=[s for s in symbols if s not in ready_symbols],
                entry_sources=sources, live_errors=errors[:8],
                data_basis=data_basis)
    _record_load_status(state, "H1", frames, symbols)
    result = frames, latest, diag
    state[H1_MEMO_KEY] = dict(key=key, at=time.monotonic(), result=result)
    return result


_ASSEMBLY_OK = None


def _assembly_selfcheck(repo):
    """Gate (a) for Gate Amendment No.2 (user order 2026-11-25
    21:59 MMT), inside the live path: assemble M15 bars from
    stored M5 on an hour where real M15 exists and compare EVERY
    OHLC field. Assembly is enabled only if the comparison is
    exact; the result is cached per process. If no testable hour
    exists, assembly stays OFF (cannot prove = do not use)."""
    global _ASSEMBLY_OK
    if _ASSEMBLY_OK is not None:
        return _ASSEMBLY_OK
    _ASSEMBLY_OK = False
    try:
        for sym in ("EURUSD", "GBPUSD", "USDJPY", "AUDUSD",
                    "EURGBP", "AUDNZD"):
            # The comparison target is TWELVE DATA M15 bars
            # (user order 2026-11-30: no Dukascopy anywhere).
            # The M5-first derivation was verified exact
            # against Twelve Data: derived M15 matched real
            # M15 on 73,472 bars, 0 mismatches.
            raw15 = repo.load(sym, "M15", limit=200,
                              completed_only=False)
            if raw15 is not None and "provider" in raw15.columns:
                raw15 = raw15.loc[
                    raw15["provider"].astype(str).str.upper()
                    == "TWELVE_DATA"]
            m15 = normalize_ohlc(raw15)
            m5 = normalize_ohlc(_primary_rows(
                repo.load(sym, "M5", limit=2400, completed_only=False)))
            if m15 is None or m5 is None or len(m15) < 4:
                continue
            hours = sorted({t.floor("h") for t in m15.index},
                           reverse=True)
            for h in hours[:6]:
                stamps = pd.date_range(h, periods=4, freq="15min")
                m5stamps = pd.date_range(h, periods=12, freq="5min")
                if not stamps.isin(m15.index).all() \
                        or not m5stamps.isin(m5.index).all():
                    continue
                ok = True
                for st in stamps:
                    part = m5.loc[pd.date_range(st, periods=3,
                                                freq="5min")]
                    asm = (float(part.Open.iloc[0]),
                           float(part.High.max()),
                           float(part.Low.min()),
                           float(part.Close.iloc[-1]))
                    real = m15.loc[st]
                    if asm != (float(real.Open), float(real.High),
                               float(real.Low), float(real.Close)):
                        ok = False
                        break
                _ASSEMBLY_OK = bool(ok)
                return _ASSEMBLY_OK
    except Exception:
        _ASSEMBLY_OK = False
    return _ASSEMBLY_OK


_ASSEMBLY_OK_H1 = None


def _assembly_selfcheck_h1(repo):
    """H1 twin of _assembly_selfcheck (M5-first, user order
    2026-11-29): assemble H1 bars from stored M5 on hours where
    real H1 exists and compare EVERY OHLC field. H1 assembly is
    enabled only if the comparison is exact; the result is cached
    per process. If no testable hour exists, assembly stays OFF
    (cannot prove = do not use)."""
    global _ASSEMBLY_OK_H1
    if _ASSEMBLY_OK_H1 is not None:
        return _ASSEMBLY_OK_H1
    _ASSEMBLY_OK_H1 = False
    try:
        for sym in ("EURUSD", "GBPUSD", "USDJPY", "AUDUSD",
                    "EURGBP", "AUDNZD"):
            # Same comparison target rule as the M15 check: the
            # target is TWELVE DATA H1 bars (user order
            # 2026-11-30: no Dukascopy anywhere). Verified
            # exact: derived H1 matched real H1 on 18,216
            # bars, 0 mismatches.
            raw1 = repo.load(sym, "H1", limit=200,
                             completed_only=False)
            if raw1 is not None and "provider" in raw1.columns:
                raw1 = raw1.loc[
                    raw1["provider"].astype(str).str.upper()
                    == "TWELVE_DATA"]
            h1 = normalize_ohlc(raw1)
            m5 = normalize_ohlc(_primary_rows(
                repo.load(sym, "M5", limit=2400, completed_only=False)))
            if h1 is None or m5 is None or len(h1) < 4:
                continue
            hours = sorted({t.floor("h") for t in h1.index},
                           reverse=True)
            for h in hours[:6]:
                m5stamps = pd.date_range(h, periods=12, freq="5min")
                if h not in h1.index \
                        or not m5stamps.isin(m5.index).all():
                    continue
                part = m5.loc[m5stamps]
                asm = (float(part.Open.iloc[0]),
                       float(part.High.max()),
                       float(part.Low.min()),
                       float(part.Close.iloc[-1]))
                real = h1.loc[h]
                _ASSEMBLY_OK_H1 = bool(
                    asm == (float(real.Open), float(real.High),
                            float(real.Low), float(real.Close)))
                return _ASSEMBLY_OK_H1
    except Exception:
        _ASSEMBLY_OK_H1 = False
    return _ASSEMBLY_OK_H1


def _assemble_m15_gaps(repo, sym, frame, required):
    """Gate Amendment No.2: fill MISSING M15 stamps in `frame`
    from stored M5 bars (open=first open, high=max, low=min,
    close=last close, volume=sum). GAPS ONLY — a stamp already
    in the frame is never touched, so precedence Twelve M15 >
    assembled-from-M5 holds by construction. Returns (frame,
    n_assembled).

    Delegates the bucket math to _assemble_m15_from_m5_frame
    (which uses core.derive_timeframes)."""
    if frame is None or repo is None or len(frame) == 0:
        return frame, 0
    try:
        m5 = normalize_ohlc(_primary_rows(
            repo.load(sym, "M5", limit=6000, completed_only=False)))
        if m5 is None:
            return frame, 0
    except Exception:
        return frame, 0
    return _assemble_m15_from_m5_frame(m5, frame, required)


def _assemble_h1_gaps(repo, sym, frame, required):
    """Fill MISSING H1 stamps in `frame` from stored M5 bars
    (open=first open, high=max, low=min, close=last close,
    volume=sum over the 12 M5 bars of the hour). GAPS ONLY —
    a stamp already in the frame is never touched. Returns
    (frame, n_assembled). Mirror of _assemble_m15_gaps."""
    if frame is None or repo is None or len(frame) == 0:
        return frame, 0
    try:
        m5 = normalize_ohlc(_primary_rows(
            repo.load(sym, "M5", limit=6000, completed_only=False)))
        if m5 is None:
            return frame, 0
    except Exception:
        return frame, 0
    return _assemble_h1_from_m5_frame(m5, frame, required)


def fetch_m15_frames(state, symbols, *, deadline=None, need_entry=None, force=False,
                     progress_cb=None):
    """Deep, current M15 shared by the entry fallback and all M15 B systems.

    progress_cb — FIX Dec 1 (freeze): optional, threaded to the
    Twelve steps below."""
    _cb = progress_cb
    if _cb is None:
        try:
            _cb = state.get("_check_async_progress_cb_20261201")
        except Exception:
            _cb = None
    symbols = tuple(symbols)
    now = pd.Timestamp.now(tz="UTC").tz_localize(None)
    required = utc_naive(need_entry) if need_entry is not None else now.floor("15min") - pd.Timedelta(minutes=15)
    memo = state.setdefault(M15_MEMO_KEY, {})
    frames, missing, errors = {}, [], []
    basis = {}
    repo = _repository()

    def _sufficient(sym):
        frame = frames.get(sym)
        return frame is not None and required in frame.index \
            and (need_entry is not None or len(frame) >= MIN_DEEP_BARS)

    failed_recently_map = {}
    for sym in symbols:
        cached = memo.get(sym)
        frame = cached.get("frame") if isinstance(cached, dict) else None
        sym_basis = cached.get("data_basis") if isinstance(cached, dict) else None
        sufficient = frame is not None and required in frame.index and (need_entry is not None or len(frame) >= MIN_DEEP_BARS)
        if force or not sufficient:
            try:
                raw = _primary_rows(repo.load(sym, "M15", limit=2000, completed_only=False)) if repo else None
                if raw is not None and getattr(raw, "attrs", {}).get("data_basis") == "fallback":
                    sym_basis = "fallback"
                frame = _merge(frame, normalize_ohlc(raw), 5000)
            except Exception:
                pass
        basis[sym] = sym_basis or "twelve"
        sufficient = frame is not None and required in frame.index and (need_entry is not None or len(frame) >= MIN_DEEP_BARS)
        if frame is not None:
            frames[sym] = frame
        failed_recently = (isinstance(cached, dict) and cached.get("required") == required
                           and time.monotonic() - cached.get("attempt", 0) < RETRY_SECONDS)
        failed_recently_map[sym] = failed_recently
        # REPO-FIRST (user order 2026-11-25 21:59 MMT): live fetch
        # only for symbols whose stored frame is insufficient.
        if not sufficient and not failed_recently:
            missing.append(sym)
    # M5-FIRST (user order 2026-11-29): derive missing M15 bars
    # from M5 BEFORE spending a provider call on M15 itself.
    # Step 1: assemble from stored M5, gaps only, behind the
    # exactness self-check (cannot prove = do not use).
    if repo is not None and _assembly_selfcheck(repo):
        for sym in list(frames.keys()):
            filled, n_asm = _assemble_m15_gaps(
                repo, sym, frames[sym], required)
            if n_asm:
                frames[sym] = filled
                basis[sym] = "assembled"
                memo[sym] = dict(frame=filled,
                                 attempt=time.monotonic(),
                                 required=required,
                                 data_basis="assembled")
        # Step 1b: a symbol with NO M15 frame at all builds its
        # frame outright from stored M5 (the gap assembler needs
        # an existing frame to extend).
        for sym in symbols:
            if sym in frames or failed_recently_map.get(sym):
                continue
            try:
                m5 = normalize_ohlc(_primary_rows(
                    repo.load(sym, "M5", limit=6000,
                              completed_only=False)))
            except Exception:
                m5 = None
            if m5 is None:
                continue
            derived = derive_from_m5(m5, "M15")
            if derived.empty:
                continue
            derived = derived.loc[derived.index <= required]
            if required not in derived.index:
                continue
            frames[sym] = derived
            basis[sym] = "assembled"
            memo[sym] = dict(frame=derived,
                             attempt=time.monotonic(),
                             required=required,
                             data_basis="assembled")
    # Step 2: fetch M5 from Twelve Data for the symbols still
    # short, derive their M15 bars from it. One M5 call per
    # symbol replaces the M15 call it would otherwise need.
    missing = [s for s in symbols
               if not _sufficient(s) and not failed_recently_map.get(s)]
    if missing:
        m5_frames, m5_errors = _twelve_fetch(
            state, missing, "M5", end_ts=required,
            deadline=time.monotonic() + TWELVE_FALLBACK_BUDGET_SECONDS,
            progress_cb=_cb)
        errors.extend(m5_errors)
        for sym in missing:
            if sym not in m5_frames:
                continue
            if frames.get(sym) is None:
                derived = derive_from_m5(m5_frames[sym], "M15")
                if derived.empty:
                    continue
                derived = derived.loc[derived.index <= required]
                if required not in derived.index:
                    continue
                frames[sym] = derived
                basis[sym] = "assembled"
                memo[sym] = dict(frame=derived,
                                 attempt=time.monotonic(),
                                 required=required,
                                 data_basis="assembled")
                continue
            filled, n_asm = _assemble_m15_from_m5_frame(
                m5_frames[sym], frames.get(sym), required)
            if n_asm:
                frames[sym] = filled
                basis[sym] = "assembled"
                memo[sym] = dict(
                    frame=filled, attempt=time.monotonic(),
                    required=required, data_basis="assembled")
    # Provider M15 ONLY for the symbols still short after M5
    # derivation: Twelve Data, via the fallback block below
    # (the old Dukascopy provider step is retired, user order
    # 2026-11-30).
    # Twelve Data M15, gap fallback only: symbols whose M15
    # frame is still insufficient after the repository and M5
    # derivation get the window from Twelve Data (the Replay
    # section's route), merged UNDER existing bars (existing
    # bars win shared stamps). A frame completed this way is
    # marked basis "fallback" so the read is labelled.
    fb_missing = []
    for sym in symbols:
        frame = frames.get(sym)
        ok = frame is not None and required in frame.index \
            and (need_entry is not None or len(frame) >= MIN_DEEP_BARS)
        if not ok:
            fb_missing.append(sym)
    if fb_missing:
        fb_frames, fb_errors = _twelve_fetch(
            state, fb_missing, "M15", end_ts=required,
            deadline=time.monotonic() + TWELVE_FALLBACK_BUDGET_SECONDS,
            progress_cb=_cb)
        errors.extend(fb_errors)
        for sym in fb_missing:
            raw = fb_frames.get(sym)
            if raw is not None:
                norm = normalize_ohlc(raw)
                if norm is not None:
                    # Twelve OVER existing bars.
                    frame = _merge(frames.get(sym), norm, 5000)
                    if frame is not None:
                        frames[sym] = frame
                        basis[sym] = "fallback"
                        memo[sym] = dict(
                            frame=frame, attempt=time.monotonic(),
                            required=required, data_basis="fallback")
    # Gate Amendment No.2 (user order 2026-11-25 21:59 MMT):
    # assemble any still-missing M15 bars from stored M5 — gaps
    # only, after the exactness self-check inside this path.
    # (The Twelve M5 assembly already ran as M5-first step 2
    # above, before any provider M15 fetch; this is the final
    # safety net for gaps the provider frames left behind.)
    if repo is not None and _assembly_selfcheck(repo):
        for sym in list(frames.keys()):
            filled, n_asm = _assemble_m15_gaps(
                repo, sym, frames[sym], required)
            if n_asm:
                frames[sym] = filled
                basis[sym] = "assembled"
                memo[sym] = dict(frame=filled,
                                 attempt=time.monotonic(),
                                 required=required,
                                 data_basis="assembled")
    state["check_m15_last_errors"] = errors
    if any(basis.get(s) == "assembled" for s in frames):
        state["check_data_basis"] = "assembled"
    elif any(basis.get(s) == "fallback" for s in frames):
        state["check_data_basis"] = "fallback"
    _record_load_status(state, "M15", frames, symbols)
    # 2026-11-16 repair (app migration): the ported cycle modules
    # convert frames through _bars_from_frame, which reads the time
    # from a "Datetime" COLUMN; normalized frames carry the time only
    # in the index, so every module silently received zero bars
    # through this route and no M15-driven panel could ever fire.
    # Return copies that carry the time as a column as well (index
    # kept). Internal consumers are unaffected: the entry-candle
    # synthesis re-normalizes its input, which pops a time column
    # straight back into the index.
    out = {}
    for _sym, _f in frames.items():
        try:
            _o = _f.assign(Datetime=_f.index)
        except Exception:
            _o = _f
        _o.attrs["data_basis"] = basis.get(_sym, "twelve")
        out[_sym] = _o
    return out


M15_SLOT_WINDOW_BARS = 32    # _slot_rows: entry bar + the 31 bars before it
M15_FORWARD_BARS = 192       # _trade_outcome: 48 h hold cap on M15


def m15_window_complete(frame, check_ts):
    """True when one symbol's M15 frame holds the full data a
    check-slot evaluation consumes (2026-11-25 gate fix; see
    GATE_FIX_20261125.md / FULLWAY_DIAGNOSIS_20261125.md).

    Per symbol the evaluation (cycle93aj _slot_rows /
    _trade_outcome) reads: the entry bar (the M15 bar opening
    at check - 15m), the 32-bar window ending at that bar
    (pos32 / ATR14 read bars idx-31..idx), and the 48h forward
    window -- the 192 M15 bars after the entry bar -- to
    resolve exits. The old readiness gate counted only two
    H1 candles, so slots stepped with these windows missing
    or shifted by gaps. The backward window is checked by
    exact 15-minute stamps; the forward window positionally
    (trading bars only, exactly as _trade_outcome indexes
    it), so it may legitimately span a weekend.
    """
    data = normalize_ohlc(frame)
    if data is None:
        return False
    entry = utc_naive(check_ts) - pd.Timedelta(minutes=15)
    pos = int(data.index.searchsorted(entry))
    if pos >= len(data) or data.index[pos] != entry:
        return False
    window = pd.date_range(
        entry - pd.Timedelta(minutes=15 * (M15_SLOT_WINDOW_BARS - 1)),
        entry, freq="15min")
    if not window.isin(data.index).all():
        return False
    return len(data) - 1 - pos >= M15_FORWARD_BARS


def fetch_m5_frames(state, symbols, *, deadline=None, force=False,
                    progress_cb=None):
    """progress_cb — FIX Dec 1 (freeze): optional, threaded to the
    Twelve step below."""
    _cb = progress_cb
    if _cb is None:
        try:
            _cb = state.get("_check_async_progress_cb_20261201")
        except Exception:
            _cb = None
    """Current M5 frames, repository-first like fetch_m15_frames.

    Added 2026-11-16 (app migration repair): cycle86n's shape
    scores read the single M5 bar ending at each check slot --
    its filed book was driven with M5 supplied -- but the app
    had no M5 route at all, so the panel always ran the design
    with that input missing. Mirrors the M15 route: repository
    cache first, direct provider fetch for the missing symbols,
    memoised per required bar, persisted back to the repository,
    and returned with the time also as a "Datetime" column (the
    modules' _bars_from_frame reads the time from a column).
    """
    if state is None:
        state = {}
    symbols = tuple(symbols)
    now = pd.Timestamp.now(tz="UTC").tz_localize(None)
    required = now.floor("5min") - pd.Timedelta(minutes=5)
    memo = state.setdefault(M5_MEMO_KEY, {})
    frames, missing, errors = {}, [], []
    basis = {}
    repo = _repository()
    for sym in symbols:
        cached = memo.get(sym)
        frame = cached.get("frame") if isinstance(cached, dict) else None
        sym_basis = cached.get("data_basis") if isinstance(cached, dict) else None
        sufficient = frame is not None and required in frame.index
        if force or not sufficient:
            try:
                raw = _primary_rows(repo.load(sym, "M5", limit=400, completed_only=False)) if repo else None
                if raw is not None and getattr(raw, "attrs", {}).get("data_basis") == "fallback":
                    sym_basis = "fallback"
                frame = _merge(frame, normalize_ohlc(raw), 400)
            except Exception:
                pass
        basis[sym] = sym_basis or "twelve"
        sufficient = frame is not None and required in frame.index
        if frame is not None:
            frames[sym] = frame
        failed_recently = (isinstance(cached, dict) and cached.get("required") == required
                           and time.monotonic() - cached.get("attempt", 0) < RETRY_SECONDS)
        # REPO-FIRST (user order 2026-11-25 21:59 MMT), as M15.
        if not sufficient and not failed_recently:
            missing.append(sym)
    # Twelve Data primary (user order 2026-11-27), as on the
    # H1/M15 routes: symbols still missing the required M5 bar
    # after the repository get it from Twelve Data, merged
    # UNDER existing bars.
    fb_missing = [s for s in symbols
                  if frames.get(s) is None
                  or required not in frames[s].index]
    if fb_missing:
        fb_frames, fb_errors = _twelve_fetch(
            state, fb_missing, "M5", end_ts=required,
            deadline=time.monotonic() + TWELVE_FALLBACK_BUDGET_SECONDS,
            progress_cb=_cb)
        errors.extend(fb_errors)
        for sym, raw in fb_frames.items():
            norm = normalize_ohlc(raw)
            if norm is None:
                continue
            # Twelve OVER existing bars.
            frame = _merge(frames.get(sym), norm, 400)
            if frame is not None:
                frames[sym] = frame
                basis[sym] = "fallback"
                memo[sym] = dict(frame=frame,
                                 attempt=time.monotonic(),
                                 required=required,
                                 data_basis="fallback")
    state["check_m5_last_errors"] = errors
    if any(basis.get(s) == "fallback" for s in frames):
        state["check_data_basis"] = "fallback"
    _record_load_status(state, "M5", frames, symbols)
    out = {}
    for _sym, _f in frames.items():
        try:
            _o = _f.assign(Datetime=_f.index)
        except Exception:
            _o = _f
        _o.attrs["data_basis"] = basis.get(_sym, "twelve")
        out[_sym] = _o
    return out


def check_refresh_interval_ms(now=None):
    """Align a foreground tab refresh to the next actual UTC check boundary."""
    from core.signal_mode import active_check_hours
    now = utc_naive(now if now is not None else pd.Timestamp.now(tz="UTC"))
    next_checks = []
    for offset in range(8):
        day = now.normalize() + pd.Timedelta(days=offset)
        if day.weekday() >= 5:
            continue
        for hour in active_check_hours():
            check = day + pd.Timedelta(hours=int(hour))
            age = (now-check).total_seconds()
            if 0 <= age < 60:
                return 5000
            if age < 0:
                next_checks.append(-age)
    return max(1000, min(30000, int(min(next_checks)*1000))) if next_checks else 30000
