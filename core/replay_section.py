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

One result per slot — PRECHECK only (user order
2026-12-04: the CHECK section and every check-related
option were deleted from this calculator; Sections 1/2
keep their own live check/precheck panels, untouched):
- PRECHECK (check - 15 min): the raw calculation on the
  data as it stood 15 minutes before the check — H1/M15/M5
  all loaded from Twelve ending at the cutoff, the 32-bar
  M15 window ending at the entry bar, the same 28/28 gate,
  the same stateless panel evaluation, and the same
  second-best / near-miss ranking. A precheck never
  waits for the entry candle (user rule 2026-11-26): it is
  judged on the H1 sig bar (completed by check - 30) and the
  history before it, with the entry candle synthesized flat
  at the last completed M15 close — the same method as the
  proven true-precheck walk. Every calculated pick and
  second-best carries its HOLDING NET: settled net when
  TP / SL / the 48h cap was hit, else the floating net at
  the latest price (after the 2.5-pip cost).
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

EARLY CALCULATE (Dec 1, Liam): the Calculate buttons work
from 10 minutes before the check time. The old CHECK
demanded bars up to the check time itself — the M15 entry
bar (slot - 15 min) has not closed yet at check - 10 min —
so it answered DATA ERROR ("not get data"). An early CHECK
now loads the LAST CLOSED bars instead (the precheck-style
cutoff frames: M5 ending check - 20 min, M15 ending
check - 30 min, entry bar synthesized flat at the last
completed M15 close) and is labelled "early — last closed
bars, check time not yet reached". A slot further than 10
minutes ahead is refused with a clear not-yet message
instead of a misleading missing-bars error. After the check
time has passed, a calculated signal also carries its NET:
settled net when TP/SL was hit, else floating net at the
latest price (both net of the 2.5-pip cost).

DECEMBER MIGRATION (2026-12-04, user order): December's
registry cycle is cycle94u (s191_c10 score design, fitted
tables, fixed TP 90 / SL 30) — this section resolves it
through MONTH_SYSTEMS like every other month, so the
migration is structural: the stateless form evaluation runs
the score design, the runner-up is the second-highest score
(not the old band near-miss, which is meaningless for a
score design), the compare-to-past matches the ledger's
floored-hour check stamps, the check-time labels name the
true check hour (17:30 MMT = 11:00 UTC), and the picker
offers all three December check times plus an "ALL 3 check
times" option that runs the PRECHECK for the whole day.

DECEMBER COMBINED (2026-12-04, user order 19:11 MMT):
December's registry cycle is now cycle94v — ONE main cycle
holding THREE sub-cycles, one per check time, NOT mixed
(17:30 -> cycle94u / s191_c10, 19:30 -> cycle94w / u39_c11,
20:30 -> cycle94x / v39_c02; each with its own fitted
tables, walk ledger and open-trade lock). The resolution
stays structural: the combined module carries all three
check hours itself, its panel evaluation routes each slot
to the owning sub-cycle, slot_scores routes the same way
for the runner-up, and the compare-to-past reads the
combined form's merged ledgers. The picker still offers
all three check times plus the "ALL 3 check times" option
(which now runs the three PRECHECKs).

OCTOBER OCT50B R38 (2026-12-17, user order): October's
registry cycle is now cycle92y — ONE cycle for all three
check times 15/17/18 UTC (slots assumed from cycle92l;
filed STEP1_OCT card states no slots; Oct50B Round 38
design, 20 symbols, TP99/SL33, same-symbol-day + dup3
check rule, 93 overlay layers; DISC 84.31 / UNSEEN 91.30
TARGET MET measured, overfit HIGH). Resolution stays
structural through MONTH_SYSTEMS; the module carries all
three check hours, slot_scores serves the runner-up from
the same read, and the stateless form seeds dup3 history
read-only from the real ledger. Replaces the cycle92v
combined main.

NOVEMBER NOV50B R17 (2026-12-17, user order): November's
registry cycle is now cycle93y — ONE cycle for all three
check times 13/15/17 UTC (Nov50B Round 17 elite design
carried to Round 50, 20 symbols, TP99/SL33, dup3 check
rule, no same-symbol-day block, 137 overlay layers;
DISC 79.69 / UNSEEN 86.67 measured -- new target
UNSEEN>=85 + MC pass met, original >=90 not met, overfit
HIGH). Resolution stays structural through MONTH_SYSTEMS;
the module carries all three check hours, slot_scores
serves the runner-up from the same read, and the stateless
form seeds dup3 history read-only from the real ledger.
Replaces the cycle93v combined main.

AUGUST AUG50B R50 (2026-12-17, user order): August's
registry cycle is now cycle67y — ONE cycle for all three
check times 1/16/17 UTC (Aug50B Round 50 elite design,
20 symbols, TP99/SL33, same-symbol-day + dup3 check
rule, 156 overlay layers; DISC 78.38 / UNSEEN 85.71
measured -- new target UNSEEN>=85 + MC pass met,
original >=90 not met, overfit HIGH). Resolution stays
structural through MONTH_SYSTEMS; the module carries all
three check hours, slot_scores serves the runner-up from
the same read, and the stateless form seeds dup3 /
same-day history read-only from the real ledger.
Replaces the cycle67v combined main.

JUNE JUN100B R16 (2026-12-17, user order): June's
registry cycle is now cycle89y — ONE cycle for all three
check times 1/15/18 UTC (Jun100B Round 16 target-met
design, 20 symbols, TP99/SL33, same-symbol-day + dup3
check rule, 877 overlay layers; DISC 85.98 / UNSEEN
85.71 measured -- new target UNSEEN>=85 + MC pass met,
original >=90 not met, overfit HIGH). Resolution stays
structural through MONTH_SYSTEMS; the module carries all
three check hours, slot_scores serves the runner-up from
the same read, and the stateless form seeds dup3 /
same-day history read-only from the real ledger.
Replaces the cycle89v2 combined main.

DECEMBER B500 (2026-12-21 explicit user order): registry cycle now cycle94b500 TP110/SL36.67 DISC83.83 UNSEEN80.30 forward93.55 HIGH selection-fitted LL/MC FAIL, replaces cycle94r100 kept archived.
DECEMBER DEC50B R4 (2026-12-17, user order): December's
registry cycle is now cycle94y — ONE cycle for all three
check times (Dec50B Round 4 design, 20 symbols, TP99/SL33,
dup3 check rule, 363 overlay layers; DISC 93.61 / UNSEEN
90.91 measured, overfit HIGH). Resolution stays structural
through MONTH_SYSTEMS; the module carries all three check
hours, slot_scores serves the runner-up from the same read,
and the stateless form seeds dup3 history read-only from
the real ledger. Replaces the cycle94v combined main.

STAMP-MODE PROBE (2026-12-04, user order): the alignment
guard below could not separate the two stamp readings for
a PAST window: Twelve caps a true-stamped response at the
stamp-space end_date, so BOTH readings "cover" the window
(the shifted one's bar stamped at the window end is really
the bar from 11 h later) and the tie kept the shifted
reading — REPLAY 2026-12-03 17:30 still gave the evening
CADJPY BUY @ 112.75546 instead of EURCHF SELL @ 0.91943.
Stamp readings cannot be separated from a windowed
response alone; they CAN be separated at "now", where the
true time is known: _twelve_stamp_mode probes the API's
latest bar once per 10 minutes — a latest stamp more than
an hour in the future means the API is wire-stamping
(+11 h, shifted reading); a latest stamp at true now
means true stamps (unshifted reading). The probe's mode
decides every frame of the batch; the per-response guard
remains the fallback when the probe is inconclusive, and
a future-bar veto still overrides an impossible reading.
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
    months without check hours. The label names the check by
    its MMT time and its UTC check hour (the floored hour the
    cycle form evaluates — 17:30 MMT = 11:00 UTC, 19:30 =
    13:00, 20:30 = 14:00; label fix 2026-12-04: the old label
    printed the :30 slot stamp as the UTC time, 30 minutes
    late). The slot stamp itself stays at H:30 — sig / entry
    derivations and the evaluation floor depend on it.

    December (cycle94y Dec50B Round 4, install 2026-12-17):
    ONE main cycle carries all three check times (17:30 /
    19:30 / 20:30 MMT), so the three slots offered here are
    the module's own hours, no extension needed. (Before
    2026-12-17 December was the cycle94v combined main with
    one sub-cycle per check time.)
    (Under the earlier 94u-only main the triple came from
    the extension below: a score-design module with a single
    live check hour got the December check triple applied
    raw to each slot's state.)"""
    if d.weekday() >= 5:
        return []
    try:
        _system, mod = _month_module(d.month)
    except Exception:
        return []
    hours = _check_hours(mod, _system)
    if len(hours) < 3 and hasattr(mod, "slot_scores"):
        hours = (11, 13, 14)
    out = []
    for h in hours:
        ts = pd.Timestamp(_dt.datetime(d.year, d.month, d.day, h, 30))
        floored = ts.floor("h")
        mmt = floored + pd.Timedelta(hours=6, minutes=30)
        label = (f"{mmt:%H:%M} MMT check "
                 f"· {floored:%H:%M} UTC")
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
# M5 outputsize 5000 (fix 2026-12-04): the old 400-bar M5
# load (~33 h) starved the cycles' longer feature windows
# (a 500-bar M15 trailing rank = 1500 M5 bars; volume
# z-scores trail 672 M15 bars = 2016 M5 bars), so a raw
# replay could score a slot differently from the walked
# programme — REPLAY 2026-12-03 20:30 gave AUDCAD BUY on
# 400 bars where the full-history walk gives USDJPY BUY @
# 160.43137 (proven locally: the pick flips to USDJPY once
# the window reaches the features' lookback). Still one
# request per symbol; the extra history also gives
# signal_net a ~17-day reach for settled/holding nets.
_TWELVE_TF = {"H1": ("1h", 450, 60), "M15": ("15min", 400, 15),
              "M5": ("5min", 5000, 5)}
_TWELVE_CACHE: dict = {}
# SHARED TWELVE FRAME CACHE (GAP 1 speed fix, Dec 10):
# one fetched M5 frame per symbol, kept at its widest
# extent, so calls with an EARLIER end_ts reuse it by
# truncation instead of each fetching their own 5000 bars.
# The auto-replay section was making 9 slots x 28 symbols
# = 252 fetches (plus nets/charts) because the exact-key
# cache keys on end_ts and every slot ends at a different
# time; a pre-warmed frame ending at `now` covers every
# slot in the 3-day window. Reuse is value-identical: M5
# bars are 5-minute aligned, so a stored frame whose last
# bar is at or after the last 5-minute boundary <= end_ts
# contains exactly the bars a fresh fetch ending at
# end_ts would return, and the 8-day lookback requirement
# keeps the eval window whole (longest replay lookback is
# 2016 M5 bars = 7 days of volume-z history).
_TWELVE_SHARED: dict = {}
_SHARED_M5_LOOKBACK = pd.Timedelta(days=8)


def _twelve_shared_store(sym, tf, frame, mode=None):
    """Keep the widest fetched frame per (symbol, tf) for
    truncation-reuse by later calls with an earlier end_ts,
    with the stamp reading it was built under ("shifted" /
    "unshifted") so a later probe flip can refuse the reuse
    (see _twelve_shared_for). M5 only — M15/H1 are derived
    from M5 in this path, and their derivation is NOT
    shareable (a shared derivation would see bars past the
    slot end — lookahead). Never raises."""
    try:
        if frame is None or not len(frame) or tf != "M5":
            return
        key = (sym, tf)
        cur = _TWELVE_SHARED.get(key)
        if cur is None:
            _TWELVE_SHARED[key] = (frame, mode)
            return
        _cur_frame = cur[0] if isinstance(cur, tuple) else cur
        _new_max = pd.Timestamp(frame.index.max())
        _cur_max = pd.Timestamp(_cur_frame.index.max())
        if _new_max > _cur_max or (
                _new_max == _cur_max
                and pd.Timestamp(frame.index.min())
                < pd.Timestamp(_cur_frame.index.min())):
            _TWELVE_SHARED[key] = (frame, mode)
    except Exception:
        pass


def _twelve_shared_for(sym, tf, end_ts, pool=None):
    """Truncation of the shared frame for (sym, tf) ending
    at end_ts, or None when the shared frame does not cover
    the needed window. Returns a copy — callers may mutate
    the frame (e.g. _twelve_frames sets index.name). Never
    raises. Refuses the reuse on a direct stamp-mode
    conflict (the frame was read shifted but the current
    probe says wire, or vice versa) — a stale reading
    would put every bar 11 h off; an inconclusive probe
    (None) does not block, because the alignment guard
    then decides per response exactly as it would on a
    fresh fetch."""
    try:
        if tf != "M5":
            return None
        stored = _TWELVE_SHARED.get((sym, tf))
        if stored is None:
            return None
        if isinstance(stored, tuple):
            stored, _stored_mode = stored
        else:
            _stored_mode = None
        if stored is None or not len(stored):
            return None
        if pool is not None and _stored_mode is not None:
            try:
                _cur_mode = _twelve_stamp_mode(pool)
            except Exception:
                _cur_mode = None
            if (_cur_mode == "wire"
                    and _stored_mode == "unshifted"):
                return None
            if (_cur_mode == "true"
                    and _stored_mode == "shifted"):
                return None
        end = pd.Timestamp(end_ts)
        # Last 5-minute bar boundary at or before end_ts:
        # a fresh fetch ending at end_ts returns bars up to
        # exactly this bar.
        last_bar = end.floor("5min")
        if pd.Timestamp(stored.index.max()) < last_bar:
            return None
        if pd.Timestamp(stored.index.min()) > (
                end - _SHARED_M5_LOOKBACK):
            return None
        out = stored.loc[:end].copy()
        if out is None or not len(out):
            return None
        try:
            out = out.assign(Datetime=out.index)
            out.attrs["data_basis"] = "twelve"
        except Exception:
            pass
        return out
    except Exception:
        return None


def shared_m5_frame(sym, end_ts):
    """Public read of the shared M5 frame for one symbol,
    truncated to end_ts (the auto-replay feed path uses it
    for signal_net so the net walk needs no extra fetch).
    None when no covering frame is cached."""
    return _twelve_shared_for(sym, "M5", end_ts)


def _twelve_cache_clear():
    """Evict both Twelve caches (Calculate reloads latest
    data first — a re-run must never reuse stale bars)."""
    try:
        _TWELVE_CACHE.clear()
    except Exception:
        pass
    try:
        _TWELVE_SHARED.clear()
    except Exception:
        pass
_TWELVE_WAIT_LIMIT_S = 150.0
# FIX Dec 2 (precheck DATA ERROR): Twelve wire stamps run
# TWELVE_STAMP_SHIFT_HOURS ahead of true UTC (proven live Dec 2:
# true 10:57 UTC, latest M5 bar stamped 21:55; end_date=11:00 true
# UTC returned bars stamped 11:00 = true 00:00, 11 h stale).
# _TWELVE_WAIT_LIMIT_S bounds a single call's total wait; the
# per-symbol key wait is capped separately below so one stuck
# symbol (GBPCAD stalled 24/28 for 1m 38s on Dec 2) can never eat
# the whole load budget — it is skipped and retried next run.
_TWELVE_KEY_WAIT_CAP_S = 20.0
try:
    from core.check_candle_runtime import (
        TWELVE_STAMP_SHIFT_HOURS as _TWELVE_SHIFT_H)
except Exception:
    _TWELVE_SHIFT_H = 11

# EARLY CALCULATE (Dec 1, Liam) — see the module docstring.
# A Calculate from this many minutes before the check time
# runs on the last closed bars. TRADE_COST_PIPS is the
# per-trade cost the memory's "@2.5-pip net" convention nets
# off every settled and floating net.
EARLY_CALC_MINUTES = 10
TRADE_COST_PIPS = 2.5
EARLY_LABEL = ("early — last closed bars, check time not yet "
               "reached")
PRECHECK_TPSL_LABEL = ("precheck price — TP/SL re-calculated "
                       "at check-time price")


def _now_utc_naive():
    """Current UTC as a naive Timestamp (the slots in this
    module are naive UTC)."""
    return pd.Timestamp(_dt.datetime.now(
        _dt.timezone.utc).replace(tzinfo=None))


def _is_early_slot(slot, now=None) -> bool:
    """True when ``now`` is inside the early-Calculate window
    for ``slot``: [slot - 10 min, slot)."""
    now_ts = (pd.Timestamp(now) if now is not None
              else _now_utc_naive())
    slot_ts = pd.Timestamp(slot)
    return ((slot_ts - pd.Timedelta(minutes=EARLY_CALC_MINUTES))
            <= now_ts < slot_ts)


def slot_reached_or_early(slot, now=None) -> bool:
    """True once the early window has opened for ``slot``
    (now >= slot - 10 min) — i.e. a calculation for the slot
    may run on real data. False for slots further ahead."""
    now_ts = (pd.Timestamp(now) if now is not None
              else _now_utc_naive())
    return (now_ts >= pd.Timestamp(slot)
            - pd.Timedelta(minutes=EARLY_CALC_MINUTES))


def _not_yet_message(slot) -> str:
    """Clear refusal for a slot whose early window has not
    opened yet (Dec 1): never a misleading missing-bars
    DATA ERROR for a future slot."""
    try:
        # Label fix 2026-12-04: the check is named by its
        # floored hour (the :30 stamp + 6:30 named a time 30
        # minutes after the check). MMT = floored UTC + 6:30.
        base = pd.Timestamp(slot).floor("h")
        mmt = (base + pd.Timedelta(
            hours=6, minutes=30)).strftime("%H:%M")
        opens = (base - pd.Timedelta(
            minutes=EARLY_CALC_MINUTES) + pd.Timedelta(
            hours=6, minutes=30)).strftime("%H:%M")
    except Exception:
        mmt, opens = str(slot), ""
    return (f"check time not yet reached — the {mmt} MMT check "
            f"opens for early Calculate {EARLY_CALC_MINUTES} "
            f"minutes before, at {opens} MMT")


def _next_slot_index(slots, now=None) -> int:
    """Default check-time picker index (Dec 1): the next
    upcoming slot for the picked date — the first slot at or
    after now, else 0 (all slots passed, or a past/future
    date)."""
    if not slots:
        return 0
    now_ts = (pd.Timestamp(now) if now is not None
              else _now_utc_naive())
    for i, (ts, _lbl) in enumerate(slots):
        if pd.Timestamp(ts) >= now_ts:
            return i
    return 0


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
            # FIX Dec 2 (stall): a single symbol waits at most
            # _TWELVE_KEY_WAIT_CAP_S for a free key, even when
            # the caller's budget is larger — one stuck symbol
            # must never eat the whole load (GBPCAD held the
            # Dec 2 5:30 PM precheck at 24/28 for 1m 38s). The
            # symbol is skipped with a clear note and retried
            # on the next run instead of blocking the signal.
            if waited >= _TWELVE_KEY_WAIT_CAP_S:
                return None, ("Twelve Data keys are at their "
                              "per-minute limit (symbol skipped "
                              "— retry next run)")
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
            # FIX Dec 2: end_date is sent in TWELVE'S STAMP
            # SPACE (true UTC + TWELVE_STAMP_SHIFT_HOURS) --
            # Twelve wire stamps run 11 h ahead of true UTC,
            # so an end_date in true UTC returns 11-hour-old
            # bars and every windowed check DATA ERRORs on a
            # missing H1 sig bar (Dec 2 5:30 PM: 28/28). The
            # returned stamps are shifted back once at ingest
            # (normalize_ohlc, twelve_stamps=True), so the
            # frame the caller truncates is true UTC again.
            "end_date": (end_ts + pd.Timedelta(
                hours=_TWELVE_SHIFT_H,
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


def _window_end_shortfall(frame, end_ts):
    """Hours by which a frame's last bar at or before end_ts
    falls short of the requested window end (inf when the
    frame has no bar at or before end_ts)."""
    if frame is None or len(frame) == 0:
        return float("inf")
    sub = frame.loc[:pd.Timestamp(end_ts)]
    if len(sub) == 0:
        return float("inf")
    return (pd.Timestamp(end_ts)
            - sub.index.max()).total_seconds() / 3600.0


def _choose_twelve_alignment(shifted, unshifted, end_ts,
                             step_minutes):
    """ALIGNMENT GUARD (2026-12-04, user order): Twelve wire
    stamps USUALLY run +11 h ahead of true UTC (proven live
    Dec 1/2), but some responses arrive stamped in true time
    (proven Dec 3 by price fingerprint and Dec 4 live: the
    blanket -11 h shift then pushed every bar 11 h back, the
    loaded window ended ~11 h before the requested end, and
    the replay DATA ERRORed on a missing H1 sig bar). The
    shift arithmetic itself is unchanged; this guard only
    CHOOSES, per response, which reading of the stamps the
    bars get:

    - an alignment is IMPOSSIBLE when its latest bar lands
      in the future (beyond a small tolerance) -- the wire
      reading of a true-stamped response is the only one
      that can do that, and vice versa;
    - of the possible alignments, the one whose bars
      actually COVER the requested window wins (its last
      bar at or before end_ts reaches the window end,
      within the same 1 h freshness bound the stale-bar
      diagnostic uses);
    - a tie, both-cover, or neither-cover keeps the
      SHIFTED reading -- the live-proven default -- so a
      genuinely stale window still surfaces the honest
      DATA ERROR downstream, never a guessed alignment.

    Returns (frame, mode) with the UNTRUNCATED normalized
    frame in the chosen alignment; the caller truncates."""
    now = _now_utc_naive()
    future_tol = pd.Timedelta(minutes=2 * step_minutes + 5)

    def _possible(f):
        return (f is not None and len(f) > 0
                and f.index.max() <= now + future_tol)

    def _covers(f):
        return _window_end_shortfall(f, end_ts) <= 1.0

    s_ok, u_ok = _possible(shifted), _possible(unshifted)
    if s_ok and not u_ok:
        return shifted, "shifted"
    if u_ok and not s_ok:
        return unshifted, "unshifted"
    if _covers(unshifted) and not _covers(shifted):
        return unshifted, "unshifted"
    return shifted, "shifted"


# STAMP-MODE PROBE (2026-12-04) — see the module docstring.
# One tiny request per TTL window decides the stamp mode of
# the whole batch: the API's LATEST bar must sit at true
# "now" in true time, so a latest stamp in the future is
# only possible under the +11 h wire reading.
_TWELVE_MODE_CACHE: dict = {"mode": None, "at": 0.0}
_TWELVE_MODE_TTL_S = 600.0


def _twelve_stamp_mode(pool):
    """\"wire\" / \"true\" / None (inconclusive). Wire means
    the API's stamps run +11 h ahead of true UTC (the
    shifted reading is correct); true means the stamps are
    already true UTC (the unshifted reading is correct).
    Cached for _TWELVE_MODE_TTL_S seconds; never raises."""
    try:
        now_mono = time.monotonic()
        if (_TWELVE_MODE_CACHE.get("mode") is not None
                and now_mono - float(
                    _TWELVE_MODE_CACHE.get("at") or 0.0)
                < _TWELVE_MODE_TTL_S):
            return _TWELVE_MODE_CACHE["mode"]
        now = _now_utc_naive()
        values, _note = _twelve_fetch_values(
            pool, "EURUSD", "5min", 5,
            now + pd.Timedelta(days=2), step_minutes=5)
        mode = None
        if values:
            stamps = pd.to_datetime(
                [v.get("datetime") for v in values],
                utc=True, errors="coerce")
            stamps = stamps.dropna()
            if len(stamps):
                latest = stamps.max()
                if latest.tzinfo is not None:
                    latest = latest.tz_convert(
                        "UTC").tz_localize(None)
                age_h = (latest - now).total_seconds() / 3600.0
                if age_h > 1.0:
                    mode = "wire"
                elif age_h >= -3.0:
                    mode = "true"
        _TWELVE_MODE_CACHE.update(
            {"mode": mode, "at": now_mono})
        return mode
    except Exception:
        return None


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
    # GAP 1 (Dec 10): reuse the shared frame when it covers
    # this window — a truncation, not a new fetch. Value-
    # identical by construction (see _twelve_shared_for);
    # the pool is passed so a stamp-mode flip can refuse
    # the reuse.
    shared = _twelve_shared_for(sym, tf, end_ts, pool)
    if shared is not None:
        _TWELVE_CACHE[key] = shared
        return shared
    values, note = _twelve_fetch_values(pool, sym, interval,
                                        bars, end_ts,
                                        step_minutes=step_minutes)
    frame = None
    wire_note = ""
    _mode = None  # stamp reading used ("shifted"/"unshifted")
    if values:
        raw = pd.DataFrame(values)
        # FIX Dec 1 (Twelve +11h stamp shift): Twelve wire stamps
        # run 11 h ahead of true UTC (verified Dec 1: latest bar
        # stamped Dec 2 00:05, fetched 13:05 UTC). Corrected
        # once at ingest here -- the single Twelve ingest point
        # shared by the check, precheck and replay routes.
        # ALIGNMENT GUARD Dec 4: the correction is now chosen
        # per response (see _choose_twelve_alignment) -- some
        # responses arrive stamped in true time, and shifting
        # those back 11 h loses the whole window.
        _shifted = normalize_ohlc(raw, 1, twelve_stamps=True)
        _unshifted = normalize_ohlc(raw, 1, twelve_stamps=False)
        # STAMP-MODE PROBE Dec 4: the batch probe decides the
        # reading — for a past window both readings "cover"
        # and the guard's tie kept the shifted (evening) bars
        # on a true-stamped response. The guard remains the
        # fallback when the probe is inconclusive, and the
        # future veto below still overrides an impossible
        # reading either way.
        _probe_mode = _twelve_stamp_mode(pool)
        if _probe_mode == "wire":
            frame, _mode = _shifted, "shifted"
        elif _probe_mode == "true":
            frame, _mode = _unshifted, "unshifted"
        else:
            frame, _mode = _choose_twelve_alignment(
                _shifted, _unshifted, end_ts, step_minutes)
        if frame is not None and len(frame):
            _now_v = _now_utc_naive()
            _tol_v = pd.Timedelta(
                minutes=2 * step_minutes + 5)
            if frame.index.max() > _now_v + _tol_v:
                _other = (_unshifted if _mode == "shifted"
                          else _shifted)
                if (_other is not None and len(_other)
                        and _other.index.max()
                        <= _now_v + _tol_v):
                    frame = _other
                    _mode = ("unshifted" if _mode == "shifted"
                             else "shifted")
        if frame is not None:
            frame = frame.loc[:end_ts]
            if frame.empty:
                frame = None
            else:
                # FIX Dec 2 (8:35 PM stale bars): record how stale
                # the fetched window is under the chosen reading,
                # so the next stale load is diagnosable from the
                # screen instead of needing code archaeology.
                # Judged against end_ts (the requested window
                # end): a fresh window ends within ~1 h of it.
                # Diagnostic only -- the frame itself is unchanged.
                _short_h = (pd.Timestamp(end_ts)
                            - frame.index.max()
                            ).total_seconds() / 3600.0
                if _short_h > 1.0:
                    if _mode == "shifted":
                        _wire_max = (frame.index.max()
                                     + pd.Timedelta(
                                         hours=_TWELVE_SHIFT_H))
                        wire_note = (
                            f"Twelve window ends "
                            f"{_wire_max.strftime('%Y-%m-%d %H:%M')} wire "
                            f"({frame.index.max().strftime('%Y-%m-%d %H:%M')} true) "
                            f"— {_short_h:.1f}h short of window end "
                            f"{pd.Timestamp(end_ts).strftime('%Y-%m-%d %H:%M')}; "
                            f"end_date sent in Twelve stamp space (+11h)")
                    else:
                        wire_note = (
                            f"Twelve window ends "
                            f"{frame.index.max().strftime('%Y-%m-%d %H:%M')} true "
                            f"— {_short_h:.1f}h short of window end "
                            f"{pd.Timestamp(end_ts).strftime('%Y-%m-%d %H:%M')}; "
                            f"stamps read as true UTC (alignment guard)")
                elif _mode == "unshifted":
                    # This response is read in true time:
                    # leave the evidence in the load notes so
                    # the reading is visible on screen, not
                    # silent.
                    _s_short = _window_end_shortfall(
                        _shifted, end_ts)
                    _how = ("stamp-mode probe: the API's "
                            "latest bar is stamped at true "
                            "time, not +11h wire time"
                            if _probe_mode == "true" else
                            "alignment guard: the +11h wire "
                            "reading ends "
                            f"{_s_short:.1f}h short of window "
                            "end "
                            f"{pd.Timestamp(end_ts).strftime('%Y-%m-%d %H:%M')}")
                    wire_note = (
                        f"Twelve stamps read as true UTC "
                        f"({_how})")
    if frame is None and note and len(errors) < 8:
        errors.append(f"{sym} {tf}: {note}")
    if wire_note and len(errors) < 8:
        errors.append(f"{sym} {tf}: {wire_note}")
    if frame is not None and tf in ("M15", "M5"):
        frame = frame.assign(Datetime=frame.index)
        frame.attrs["data_basis"] = "twelve"
    _TWELVE_CACHE[key] = frame
    _twelve_shared_store(sym, tf, frame, _mode)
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


def _admissible_second_best(mod, frames, bars, slot, dealt_keys):
    """Top ADMISSIBLE runner-up row (FIX Dec 2): the first
    candidate row in the existing (-sMC, -score) order that is
    not dealt, in-band and cell-eligible, and not refused by the
    module's pass-3 / BEST12 refusal rule when the module exposes
    one. Rows carrying no in_band / eligible keys are treated as
    admissible, so other months' modules keep the old behaviour.
    Returns the _second_best_view dict or None — None means the
    near-miss line is the honest display, never a cell-vetoed or
    out-of-band row (Dec 1 replay showed GBPCHF BUY @ 1.10047,
    sMC 0.9201, cell-vetoed and out of band, as second-best while
    the admissible top was EURCAD SELL @ 1.55520). Never raises."""
    try:
        refuse = getattr(mod, "_pass3_refuse94t", None)
        for _book, r in _candidate_rows(mod, frames, bars, slot):
            _key = (r["sym"],
                    "BUY" if r["side"] > 0 else "SELL")
            if _key in (dealt_keys or set()):
                continue
            if r.get("in_band", True) is False:
                continue
            if r.get("eligible", True) is False:
                continue
            if refuse is not None:
                try:
                    if refuse(r):
                        continue
                except Exception:
                    pass
            return _second_best_view(r, mod, _book)
    except Exception:
        return None
    return None


def _score_runner_up(mod, bars, slot, dealt_keys):
    """Runner-up for a SCORE-design module (cycle94u,
    migrated 2026-12-04; the cycle94v sub-cycles since the
    combined install): the highest-scored candidate that
    was not dealt, from the module's own slot_scores on the
    same bars — the honest second place for a design whose
    ranking is a blended score, not a band. The band
    near-miss (_near_miss) is meaningless for such a design
    and is never shown for it. Returns a second-best view
    dict (TP/SL at the cycle's FIXED_SL, TP = 3 x SL) or
    None when no undealt candidate exists. Never raises."""
    try:
        import numpy as _np
        T = int(pd.Timestamp(slot).timestamp())
        T -= T % 3600  # the form floors the slot to the hour
        cands = mod.slot_scores(bars, T, locked=())
        if not cands:
            return None
        cands = sorted(cands, key=lambda c: -float(c["score"]))
        for c in cands:
            direction = "BUY" if c["side"] > 0 else "SELL"
            if (c["sym"], direction) in (dealt_keys or set()):
                continue
            entry = float(c["entry_px"])
            tp, sl, tp_pips, sl_pips = _tp_sl_px(
                c["sym"], direction, entry, mod)
            score = float(c["score"])
            return {"symbol": c["sym"], "direction": direction,
                    "entry_px": entry, "book": "SCORE",
                    "sMC": score, "score": score,
                    "pos_adj": float(c.get("pos", 0.0) or 0.0),
                    "tp_pips": tp_pips, "sl_pips": sl_pips,
                    "tp_px": tp, "sl_px": sl,
                    "status": "second-highest score in this "
                              "read; not dealt (runner-up)",
                    "tp_sl_line": (
                        f"TP {tp:.5f} ({tp_pips:.0f} pips) "
                        f"· SL {sl:.5f} ({sl_pips:.0f} pips)")}
    except Exception:
        return None
    return None


def _finish_side(mod, month, frames, bars, slot, dealt):
    """Picks + second-best + near-miss for one side, from a
    stateless evaluation already run on that side's frames.
    Shared by CHECK and PRECHECK so both sides rank and
    display identically."""
    picks = [_pick_view(r) for r in dealt]
    dealt_keys = {(p["symbol"], p["direction"]) for p in picks}
    second = _admissible_second_best(mod, frames, bars, slot,
                                     dealt_keys)
    if second is None and hasattr(mod, "slot_scores"):
        second = _score_runner_up(mod, bars, slot, dealt_keys)
    near = None
    if second is None and not hasattr(mod, "slot_scores"):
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


def _cutoff_frames(pool, mod, symbols, slot, errors,
                   progress_cb=None):
    """Frames as of the precheck cutoff (check - 15 min),
    shared by replay_precheck and the EARLY check (Dec 1):
    M5 loaded ending at check - 20 min, H1 derived with bars
    closing by the cutoff, M15 ending at check - 30 min, and
    the entry bar (check - 15 min) SYNTHESIZED flat at the
    last completed M15 close — the proven true-precheck
    method. Only candles COMPLETED by the cutoff count, so
    this construction works from check - 10 min (and any
    later time before the check): it never demands the
    not-yet-closed entry bar. Returns (h1, m15_frames,
    m5_frames, sig_stamp)."""
    slot = pd.Timestamp(slot)
    cutoff = slot - pd.Timedelta(minutes=15)
    sig = slot - pd.Timedelta(hours=1, minutes=30)
    m15_cut = slot - pd.Timedelta(minutes=30)
    m5_cut = slot - pd.Timedelta(minutes=20)
    m5_frames = _twelve_frames(pool, symbols, "M5", m5_cut,
                               errors, progress_cb=progress_cb)
    h1, m15_frames = _derive_frames(
        m5_frames, h1_end=sig, m15_end=m15_cut,
        h1_close_by=cutoff)
    for sym in symbols:
        if sym not in m15_frames:
            continue
        filled, ok = _synthesise_entry_bar(m15_frames[sym],
                                           slot)
        if ok:
            m15_frames[sym] = filled
    return h1, m15_frames, m5_frames, sig


# ------------------------------------------------------------------
# Signal NET (Dec 1, Liam) — settled net when TP/SL was hit,
# else floating net at the latest price. Both net of the
# 2.5-pip trade cost (the memory's "@2.5-pip net"
# convention). Local-read floating net needs no fetch.
# ------------------------------------------------------------------

def floating_net_text(symbol, direction, entry) -> str:
    """\"floating net: +X.X pips (after 2.5 cost)\" for one
    open signal, from the latest locally stored close
    (core.data.moved_pips — local read only, no provider
    call). \"\" when no later price exists. Never raises."""
    try:
        from core.data.moved_pips import moved_pips as _mp
        mv = _mp(symbol, direction, entry)
        if mv is None:
            return ""
        return (f"floating net: "
                f"{float(mv) - TRADE_COST_PIPS:+.1f} pips "
                f"(after 2.5 cost)")
    except Exception:
        return ""


def signal_net(symbol, direction, entry_px, tp_px, sl_px,
               slot, state=None, now=None, m5_frame=None):
    """Net of one signal entered at ``slot`` (the :30 check
    stamp). Walks M5 bars from the check time in time order:
    the first bar whose range touches TP settles a win, the
    first touching SL settles a loss; a bar touching BOTH in
    the same 5 minutes settles at SL (conservative — the
    adverse level is assumed hit first). No touch within
    48 h of entry settles at the 48h cap (the close of the
    last bar at or before entry + 48h) once the loaded bars
    reach the cap; before that it is floating at the latest
    close. Net is always after the
    2.5-pip cost: win +tp_pips - 2.5, loss -(sl_pips + 2.5),
    floating moved_pips - 2.5. Returns {status, net_pips,
    text, latest_px, note}; status is settled_tp /
    settled_sl / settled_cap / floating / no_price. Never
    raises; when the M5 window does not reach back to the
    entry (older than the ~17 days a 5000-bar load covers)
    settlement is NOT guessed — the result is floating with
    a note."""
    out = {"status": "no_price", "net_pips": None,
           "text": "", "latest_px": None, "note": ""}
    try:
        entry = float(entry_px)
        pip = _pip_of(symbol)
        sgn = 1 if str(direction).upper() == "BUY" else -1
        tp_pips = (abs(float(tp_px) - entry) / pip
                   if tp_px is not None else 90.0)
        sl_pips = (abs(float(sl_px) - entry) / pip
                   if sl_px is not None else 30.0)
        tp = float(tp_px) if tp_px is not None else (
            entry + sgn * tp_pips * pip)
        sl = float(sl_px) if sl_px is not None else (
            entry - sgn * sl_pips * pip)
        entry_ts = pd.Timestamp(slot)
        frame = m5_frame
        if frame is None or not len(frame) \
                or pd.Timestamp(frame.index.min()) > entry_ts:
            # Fresh M5 load ending now (one call, this
            # symbol only) for the post-entry walk.
            try:
                pool = _twelve_pool(state)
            except Exception:
                pool = None
            if pool is not None:
                errors: list = []
                frames = _twelve_frames(
                    pool, [symbol], "M5",
                    pd.Timestamp(now) if now is not None
                    else _now_utc_naive(), errors)
                frame = frames.get(symbol)
            if frame is None or not len(frame):
                frame = None
        if frame is not None and len(frame):
            frame = frame.sort_index()
            if pd.Timestamp(frame.index.min()) <= entry_ts:
                # 48h cap (trade design): a trade that touches
                # neither TP nor SL within 48 h of entry exits
                # at the cap — touches after the cap never
                # settle it, and once the loaded bars pass the
                # cap the net is the settled cap net, not a
                # floating one.
                cap_ts = entry_ts + pd.Timedelta(hours=48)
                post = frame.loc[entry_ts:]
                for _ts, _row in post.iterrows():
                    if _ts > cap_ts:
                        break
                    try:
                        hi = float(_row["High"])
                        lo = float(_row["Low"])
                    except Exception:
                        continue
                    if sgn > 0:
                        tp_hit = hi >= tp
                        sl_hit = lo <= sl
                    else:
                        tp_hit = lo <= tp
                        sl_hit = hi >= sl
                    if tp_hit and sl_hit:
                        # Both touched in one 5-min bar:
                        # conservative — settle at SL.
                        out.update({
                            "status": "settled_sl",
                            "net_pips": round(
                                -(sl_pips + TRADE_COST_PIPS), 1),
                            "text": (
                                f"Net: "
                                f"{-(sl_pips + TRADE_COST_PIPS):+.1f} "
                                f"pips — SL hit (settled, after "
                                f"2.5 cost; TP and SL both touched "
                                f"in one 5-min bar)")})
                        return out
                    if tp_hit:
                        out.update({
                            "status": "settled_tp",
                            "net_pips": round(
                                tp_pips - TRADE_COST_PIPS, 1),
                            "text": (
                                f"Net: "
                                f"{tp_pips - TRADE_COST_PIPS:+.1f} "
                                f"pips — TP hit (settled, after "
                                f"2.5 cost)")})
                        return out
                    if sl_hit:
                        out.update({
                            "status": "settled_sl",
                            "net_pips": round(
                                -(sl_pips + TRADE_COST_PIPS), 1),
                            "text": (
                                f"Net: "
                                f"{-(sl_pips + TRADE_COST_PIPS):+.1f} "
                                f"pips — SL hit (settled, after "
                                f"2.5 cost)")})
                        return out
                if len(post) and pd.Timestamp(
                        post.index.max()) >= cap_ts:
                    cap_close = float(
                        frame.loc[:cap_ts]["Close"].iloc[-1])
                    moved = (cap_close - entry) * sgn / pip
                    out.update({
                        "status": "settled_cap",
                        "net_pips": round(
                            moved - TRADE_COST_PIPS, 1),
                        "latest_px": cap_close,
                        "text": (
                            f"Net: "
                            f"{moved - TRADE_COST_PIPS:+.1f} "
                            f"pips — 48h cap exit (settled, "
                            f"after 2.5 cost)")})
                    return out
                latest = float(frame["Close"].iloc[-1])
                moved = (latest - entry) * sgn / pip
                out.update({
                    "status": "floating",
                    "net_pips": round(moved - TRADE_COST_PIPS, 1),
                    "latest_px": latest,
                    "text": (
                        f"Net (floating): "
                        f"{moved - TRADE_COST_PIPS:+.1f} pips at "
                        f"latest price {latest:.5f} (after 2.5 "
                        f"cost)")})
                return out
            out["note"] = ("settlement not checked — the loaded "
                           "M5 window starts after the entry")
        # No post-entry bars: fall back to the latest locally
        # stored close for a floating net only.
        try:
            from core.data.moved_pips import (
                latest_stored_close as _latest,
                moved_pips as _mp)
            latest = _latest(symbol)
            if latest is not None:
                moved = _mp(symbol, direction, entry,
                            latest=latest)
                if moved is not None:
                    out.update({
                        "status": "floating",
                        "net_pips": round(
                            float(moved) - TRADE_COST_PIPS, 1),
                        "latest_px": float(latest),
                        "text": (
                            f"Net (floating): "
                            f"{float(moved) - TRADE_COST_PIPS:+.1f} "
                            f"pips at latest price "
                            f"{float(latest):.5f} (after 2.5 cost)"),
                        "note": out["note"]})
                    return out
        except Exception:
            pass
        return out
    except Exception:
        return out


def attach_signal_nets(side, slot, state=None, now=None):
    """Attach {"net": signal_net(...)} to a calculated side's
    pick and second-best — only once the slot has passed
    (before the check there is no entry yet, so no net).
    Never raises; on any failure the side is returned
    unchanged (renderers fall back to the local floating
    net)."""
    try:
        if not isinstance(side, dict):
            return side
        if side.get("status") == "DATA ERROR":
            return side
        now_ts = (pd.Timestamp(now) if now is not None
                  else _now_utc_naive())
        if now_ts < pd.Timestamp(slot):
            return side
        picks = side.get("picks") or []
        if picks:
            p = picks[0]
            p["net"] = signal_net(
                p.get("symbol"), p.get("direction"),
                p.get("entry_px"), p.get("tp_px"),
                p.get("sl_px"), slot, state=state, now=now_ts)
        sb = side.get("second_best")
        if isinstance(sb, dict):
            sb["net"] = signal_net(
                sb.get("symbol"), sb.get("direction"),
                sb.get("entry_px"), sb.get("tp_px"),
                sb.get("sl_px"), slot, state=state, now=now_ts)
        return side
    except Exception:
        return side


def precheck_tpsl_display(pre_pick, slot, state=None,
                          now=None):
    """TP/SL display for a PRECHECK pick under Liam's Dec 1
    entry rule (this reverses his earlier check - 1 min
    rule): the precheck signal is ENTERED AT CHECK TIME, and
    TP/SL are calculated from the CHECK-TIME price. Before
    the check time, TP/SL come from the last available price
    (the precheck pick's own entry) and the label says so.
    At/after the check time the check-time price is the
    CHECK pick's entry for the same slot and symbol (shared
    signal bus) when one exists, else the latest locally
    stored close for the symbol. Returns {entry_px, tp_px,
    sl_px, basis, label, entry_rule}; basis is
    precheck_price / check_time_price / latest_price. This
    changes ONLY the app's display — stored precheck memory
    files keep their own entry rule. Never raises."""
    try:
        sym = pre_pick.get("symbol")
        direction = pre_pick.get("direction")
        pip = _pip_of(sym)
        sgn = 1 if str(direction).upper() == "BUY" else -1
        tp_pips = float(pre_pick.get("tp_pips") or 90.0)
        sl_pips = float(pre_pick.get("sl_pips") or 30.0)

        def _tpsl(entry):
            return (entry + sgn * tp_pips * pip,
                    entry - sgn * sl_pips * pip)

        now_ts = (pd.Timestamp(now) if now is not None
                  else _now_utc_naive())
        slot_ts = pd.Timestamp(slot)
        entry_rule = "enter_at_check_time"
        if now_ts < slot_ts:
            entry = float(pre_pick.get("entry_px"))
            tp, sl = _tpsl(entry)
            return {"entry_px": entry, "tp_px": tp,
                    "sl_px": sl, "basis": "precheck_price",
                    "label": PRECHECK_TPSL_LABEL,
                    "entry_rule": entry_rule}
        # At/after check time: same-symbol CHECK pick first.
        check_entry = None
        try:
            from core.shared_signal_20261201 import (
                get_shared_signal as _get_bus)
            bus = _get_bus(state or {})
            if (isinstance(bus, dict)
                    and bus.get("kind") == "check"
                    and str(bus.get("slot")) == str(slot_ts)):
                _bp = bus.get("pick") or {}
                if (_bp.get("symbol") == sym
                        and _bp.get("entry_px") is not None):
                    check_entry = float(_bp["entry_px"])
        except Exception:
            check_entry = None
        if check_entry is not None:
            tp, sl = _tpsl(check_entry)
            return {"entry_px": check_entry, "tp_px": tp,
                    "sl_px": sl, "basis": "check_time_price",
                    "label": ("TP/SL re-calculated at check-time "
                              f"price (check entry "
                              f"{check_entry:.5f})"),
                    "entry_rule": entry_rule}
        try:
            from core.data.moved_pips import (
                latest_stored_close as _latest)
            latest = _latest(sym)
        except Exception:
            latest = None
        if latest is not None:
            tp, sl = _tpsl(float(latest))
            return {"entry_px": float(latest), "tp_px": tp,
                    "sl_px": sl, "basis": "latest_price",
                    "label": ("TP/SL from latest price — "
                              "re-calculated at check-time price"),
                    "entry_rule": entry_rule}
        entry = float(pre_pick.get("entry_px"))
        tp, sl = _tpsl(entry)
        return {"entry_px": entry, "tp_px": tp, "sl_px": sl,
                "basis": "precheck_price",
                "label": ("check-time price not available — "
                          "TP/SL from precheck price"),
                "entry_rule": entry_rule}
    except Exception:
        return {"entry_px": pre_pick.get("entry_px"),
                "tp_px": pre_pick.get("tp_px"),
                "sl_px": pre_pick.get("sl_px"),
                "basis": "precheck_price",
                "label": PRECHECK_TPSL_LABEL,
                "entry_rule": "enter_at_check_time"}


# ------------------------------------------------------------------
# NEVER-AGAIN degradation ladder (FIX Dec 2, Liam: this kind of
# error must never appear again, no matter what).
#
# Root cause of the Dec 2 7:30 PM live failure: the c3b72855 fix
# was correct at the API level (proven live Dec 2: a stamp-space
# end_date returns current bars, and replay_precheck on the real
# saved 28-symbol M5 bars is OK), but the live app's Twelve fetch
# returned NOTHING for all 28 symbols — its key pool had no usable
# key after the redeploys wiped the pasted in-app keys — and every
# path blamed the H1 sig bar instead of the fetch. So:
#  (1) a failed load is diagnosed HONESTLY (no keys / fetch failed /
#      stale bars) and never mislabelled as a missing bar;
#  (2) symbols that cannot load are skipped BY NAME and the rest
#      still evaluate — a partial check beats a dead check, and the
#      second-best still shows;
#  (3) when no symbol has the sig bar but H1 bars exist, the
#      evaluation retries once at the previous completed slot and
#      says so; only a total absence of bars is a DATA ERROR.
# ------------------------------------------------------------------

NO_TWELVE_KEYS_MESSAGE = (
    "Twelve Data API keys are not configured in this app — no bars "
    "could be loaded, so no signal can be calculated. Re-enter the "
    "keys in Settings (keys in Streamlit Secrets survive a redeploy; "
    "keys pasted in the app are wiped by every push/redeploy). The "
    "app retries automatically once the keys are back.")


def _twelve_key_count(pool) -> int:
    """Configured keys in the pool (0 when the app has none)."""
    try:
        return int(pool.active_key_count())
    except Exception:
        pass
    try:
        return len(pool.keys())
    except Exception:
        return 0


def _load_failure(errors, pool, basis, early=False,
                  early_label=None):
    """DATA ERROR dict for a TOTAL load failure, diagnosed
    honestly: no keys / fetch failed / empty source — never
    blamed on a missing bar (the Dec 2 7:30 PM misdiagnosis)."""
    n_keys = _twelve_key_count(pool) if pool is not None else 0
    first = str((errors or [""])[0]) if errors else ""
    if n_keys == 0:
        msg = NO_TWELVE_KEYS_MESSAGE
        if first:
            msg += f" First load note: {first}"
        reason = "no_api_keys"
    elif first:
        msg = ("Twelve Data fetch failed — no bars were loaded for "
               f"any symbol (first note: {first}). The H1 sig bar "
               "cannot be checked until the fetch works. Check the "
               "data connection and key limits; the app retries "
               "automatically.")
        reason = "fetch_failed"
    else:
        msg = ("No bars were loaded for any symbol and the fetch "
               "reported no error — the data source returned empty. "
               "Retrying automatically; if it persists, check the "
               "data connection.")
        reason = "no_bars"
    out = {"status": "DATA ERROR", "missing": msg, "basis": basis,
           "reason": reason}
    if early:
        out["early"] = True
        if early_label:
            out["early_label"] = early_label
    return out


def _eval_side_frames(mod, month, h1, m15_frames, m5_frames,
                      symbols, slot, sig, ent, errors, pool,
                      basis, early=False, early_label=None):
    """Evaluate one side on already-loaded frames, with the
    never-again ladder (see the header above). ``ent`` is the H1
    entry bar (slot - 30 min) or None when the entry bar is
    synthesized (early check / precheck). Returns the
    _finish_side dict — with partial / late_slot / degraded_note
    keys when degraded — or a DATA ERROR dict."""
    slot = pd.Timestamp(slot)
    sig = pd.Timestamp(sig)
    ent = pd.Timestamp(ent) if ent is not None else None
    attempts = [(slot, sig, ent, False),
                (slot - pd.Timedelta(hours=1),
                 sig - pd.Timedelta(hours=1),
                 (ent - pd.Timedelta(hours=1)
                  if ent is not None else None),
                 True)]
    last_stale = ""
    for att_slot, att_sig, att_ent, is_retry in attempts:
        slot_eval = att_slot.floor("h")
        have = [s for s in symbols
                if s in (h1 or {})
                and att_sig in h1[s].index
                and (att_ent is None or att_ent in h1[s].index)]
        if not have:
            if h1 and any(len(f) for f in h1.values()):
                last = max(f.index.max() for f in h1.values()
                           if len(f))
                sig_any = any(att_sig in h1[s].index
                              for s in symbols if s in h1)
                ent_any = (att_ent is None or any(
                    att_ent in h1[s].index
                    for s in symbols if s in h1))
                if not sig_any:
                    last_stale = (
                        f"loaded H1 bars end at {last} UTC — the "
                        f"sig bar {att_sig} UTC is not in the "
                        f"loaded bars")
                elif not ent_any:
                    last_stale = (
                        f"loaded H1 bars end at {last} UTC — the "
                        f"H1 entry bar {att_ent} UTC is not in "
                        f"the loaded bars (the sig bar {att_sig} "
                        f"UTC is present)")
                else:
                    last_stale = (
                        "no single symbol has BOTH the sig bar "
                        f"{att_sig} UTC and the entry bar "
                        f"{att_ent} UTC in the loaded bars "
                        f"(loaded H1 bars end at {last} UTC)")
                continue  # retry once at the previous slot
            return _load_failure(errors, pool, basis, early,
                                 early_label)
        missing = [s for s in symbols if s not in have]
        h1_use = {s: h1[s] for s in have if s in h1}
        m15_use = {s: m15_frames[s] for s in have
                   if m15_frames and s in m15_frames}
        m5_use = {s: m5_frames[s] for s in have
                  if m5_frames and s in m5_frames}
        bars_all = _m15_bars(mod, m15_use)
        _ok, win_missing = _window_ok(bars_all, slot_eval)
        bars = {s: b for s, b in bars_all.items()
                if s not in win_missing}
        skipped = sorted(set(missing) | set(win_missing))
        if not bars:
            if h1 and any(len(f) for f in h1.values()):
                last_stale = (
                    "no symbol has the full 32-bar M15 window "
                    f"ending at the entry bar for slot {slot_eval}")
                continue  # retry once at the previous slot
            return _load_failure(errors, pool, basis, early,
                                 early_label)
        dealt = _stateless_entries(mod, month, h1_use, slot_eval,
                                   m15_frames=m15_use,
                                   m5_frames=m5_use)
        out = _finish_side(mod, month, h1_use, bars, slot_eval,
                           dealt)
        out["basis"] = basis
        if early:
            out["early"] = True
            if early_label:
                out["early_label"] = early_label
        if skipped:
            out["partial"] = True
            out["missing_symbols"] = skipped
            out["degraded_note"] = (
                f"Partial read — {len(skipped)} symbol(s) skipped "
                f"(no H1 sig bar / no full M15 window): "
                f"{', '.join(skipped)}. Signal is from the "
                f"{len(bars)} loaded symbol(s); skipped symbols "
                f"are retried on the next run.")
        if is_retry:
            out["late_slot"] = True
            out["requested_slot"] = str(slot)
            out["late_slot_note"] = (
                f"Evaluated on the last closed slot {slot_eval} "
                f"UTC because the requested slot's bars were not "
                f"complete in the loaded data ({last_stale}). This "
                f"is the previous hour's read, not the requested "
                f"slot.")
        return out
    return {"status": "DATA ERROR",
            "missing": (
                f"H1 sig bar {sig} UTC (derived from Twelve M5) "
                f"missing for all {len(symbols)} symbols: "
                f"{last_stale}. The loaded data is stale — the "
                f"fetch returned old bars, not current ones. "
                f"Retrying automatically."
                + (f" First load note: {errors[0]}"
                   if errors else "")),
            "basis": basis, "reason": "stale_bars",
            **({"early": True, "early_label": early_label}
               if early and early_label else {})}


# ------------------------------------------------------------------
# CHECK side — raw calculation on Twelve Data candles for the slot
# ------------------------------------------------------------------

def replay_check(month: int, slot, state=None,
                 progress_cb=None, early=None, now=None) -> dict:
    """progress_cb — FIX Dec 1 (freeze): optional, threaded to the
    M5 load below (also read from the state dict when this runs
    on a background job thread).

    early — EARLY CALCULATE (Dec 1, Liam): None (default)
    auto-detects — inside [slot - 10 min, slot) the check runs
    on the LAST CLOSED bars (the precheck-style cutoff frames
    with the entry bar synthesized flat at the last completed
    M15 close) and the result carries early=True + early_label.
    Pass True to force it, False to force the full check. A
    slot further than 10 minutes ahead is refused with a
    clear not-yet DATA ERROR, never a misleading missing-bars
    error. ``now`` is an injectable clock (tests); None means
    real now."""
    system, mod = _month_module(month)
    symbols = list(mod.SYMBOLS)
    slot = pd.Timestamp(slot)
    sig = slot - pd.Timedelta(hours=1, minutes=30)
    ent = slot - pd.Timedelta(minutes=30)
    entry_bar = slot - pd.Timedelta(minutes=15)
    now_ts = (pd.Timestamp(now) if now is not None
              else _now_utc_naive())
    if early is None:
        early = _is_early_slot(slot, now_ts)
    if early and now_ts >= slot:
        early = False
    if not early and not slot_reached_or_early(slot, now_ts):
        return {"status": "DATA ERROR",
                "missing": _not_yet_message(slot),
                "basis": "assembled", "not_yet": True}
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
    if early:
        # EARLY: last closed bars only — the precheck-style
        # cutoff frames. The H1 entry bar (slot - 30 min) has
        # not closed yet, so it is NOT required here; the sig
        # bar and the 32-bar M15 window ending at the
        # synthesized entry bar are the gate. FIX Dec 2
        # (never-again): the gate degrades instead of dying —
        # skipped symbols are named, a stale load retries the
        # previous slot, a failed load says why.
        h1f, m15_frames, m5_frames, _sig_e = _cutoff_frames(
            pool, mod, symbols, slot, errors, progress_cb=_cb)
        return _eval_side_frames(
            mod, month, h1f, m15_frames, m5_frames, symbols,
            slot, sig, None, errors, pool, "assembled",
            early=True, early_label=EARLY_LABEL)
    m5_frames = _twelve_frames(pool, symbols, "M5", entry_bar,
                               errors, progress_cb=_cb)
    frames, m15_frames = _derive_frames(
        m5_frames, h1_end=ent, m15_end=entry_bar)
    # FIX Dec 1 (replay slot-time split): the cycle form floors
    # the H:30 slot to H:00 for the dealt pick while the gate
    # and the candidate ranking used the H:30 stamp. Floor the
    # slot to the hour once here, at the evaluation boundary,
    # so pick, gate and candidates all evaluate the same H:00
    # slot. The data windows above stay derived from the H:30
    # stamp (flooring before the derivation would put sig/ent
    # on non-hour bars and DATA ERROR every slot). The floor
    # itself happens inside _eval_side_frames.
    return _eval_side_frames(
        mod, month, frames, m15_frames, m5_frames, symbols,
        slot, sig, ent, errors, pool, "assembled")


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
    if int(month) == 6:
        # Jun precheck = cycle89y Jun100B Round 16
        # (user install order 2026-12-17; DISC 85.98 /
        # UNSEEN 85.71 measured, app re-walk 453/453 exact),
        # 20-symbol gate (module SYMBOLS is the broker20
        # already).
        pass
    if int(month) == 8:
        # Aug precheck = cycle67y Aug50B Round 50 elite
        # (user install order 2026-12-17; DISC 78.38 /
        # UNSEEN 85.71 measured, app re-walk 451/451 exact),
        # 20-symbol gate (module SYMBOLS is the broker20
        # already).
        pass
    if int(month) == 10:
        # Oct precheck = cycle92y Oct50B Round 38 (user
        # install order 2026-12-17; DISC 84.31 / UNSEEN
        # 91.30 TARGET MET measured, app re-walk 459/459
        # exact), 20-symbol gate (module SYMBOLS is the
        # broker20 already).
        pass
    if int(month) == 11:
        # Nov precheck = cycle93y Nov50B Round 17 elite
        # (user install order 2026-12-17; DISC 79.69 /
        # UNSEEN 86.67 measured, app re-walk 447/447 exact),
        # 20-symbol gate (module SYMBOLS is the broker20
        # already).
        pass
    if int(month) == 12:
        # Dec precheck = cycle94y Dec50B Round 4 (user install
        # order 2026-12-17; DISC 93.61 / UNSEEN 90.91 measured,
        # app re-walk 427/427 exact), 20-symbol gate. Old
        # 28-symbol process stopped, removed 8 never
        # candidates.
        _broker20 = ["AUDCAD","AUDCHF","AUDJPY","AUDNZD",
            "AUDUSD","CHFJPY","EURAUD","EURCAD","EURCHF",
            "EURGBP","EURJPY","EURNZD","EURUSD","GBPJPY",
            "GBPUSD","NZDCAD","NZDUSD","USDCAD","USDCHF",
            "USDJPY"]
        symbols = [x for x in _broker20 if x in symbols]
    slot = pd.Timestamp(slot)
    sig = slot - pd.Timedelta(hours=1, minutes=30)
    try:
        pool = _twelve_pool(state)
    except Exception as exc:
        return {"status": "DATA ERROR",
                "missing": f"Twelve Data key pool unavailable: "
                           f"{exc}",
                "basis": "assembled"}
    errors: list = []
    # M5-ONLY load (user order 2026-11-30): the cutoff frames
    # (shared _cutoff_frames — same construction the EARLY
    # check uses): the M5 window ends at check - 20 min, H1
    # bars close by the cutoff, M15 ends at check - 30 min,
    # and the entry bar (check - 15) is synthesized flat at
    # the last completed M15 close. No M5 bar closing after
    # the cutoff ever reaches the evaluation. The bar starting
    # AT the cutoff is never required.
    h1, m15_frames, m5_frames, _sig_p = _cutoff_frames(
        pool, mod, symbols, slot, errors,
        progress_cb=_cb_pre)
    # The entry bar was already synthesized inside
    # _cutoff_frames (flat at the last completed M15 close).
    # FIX Dec 1 (replay slot-time split): same H:00 floor as the
    # CHECK side above -- pick, gate and candidates all evaluate
    # the same hour slot; the cutoff windows above stay derived
    # from the H:30 stamp, and the entry-bar synthesis above
    # already ran on that stamp. The floor itself happens inside
    # _eval_side_frames. FIX Dec 2 (never-again): the gate
    # degrades instead of dying — see _eval_side_frames.
    return _eval_side_frames(
        mod, month, h1, m15_frames, m5_frames, symbols,
        slot, sig, None, errors, pool, "assembled")


# ------------------------------------------------------------------
# Compare to the past — read-only, AFTER the calculation
# ------------------------------------------------------------------

def _past_from_lists(delivered, processed, slot):
    """The slot's recorded result from one ledger's
    delivered / processed lists, or None when the ledger
    holds no record for the slot."""
    slot = pd.Timestamp(slot)
    if slot.tzinfo is not None:
        slot = slot.tz_convert("UTC").tz_localize(None)

    def _naive(x):
        # Ledger stamps may be tz-aware (the December
        # sub-cycle forms record UTC-aware checks) while this section's
        # slots are naive UTC — normalize before comparing,
        # or an aware stamp never equals a naive one.
        t = pd.Timestamp(x)
        if t.tzinfo is not None:
            t = t.tz_convert("UTC").tz_localize(None)
        return t

    for r in delivered or []:
        try:
            if _naive(r["check"]) == slot:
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
            if _naive(p) == slot:
                return {"kind": "no_signal"}
        except Exception:
            continue
    # Floor-hour fallback (December fix 2026-12-04): forms
    # that floor the check to the hour (the December
    # sub-cycle forms) record their
    # checks at H:00 while this section's slot stamps are
    # H:30 — the exact pass above can never match them, so
    # December's recorded past always read "no recorded
    # result". A record in the same floored hour is the same
    # slot (a system delivers at most one check per hour);
    # exact matches above always win, so other months are
    # unaffected.
    slot_h = slot.floor("h")
    for r in delivered or []:
        try:
            if _naive(r["check"]).floor("h") == slot_h:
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
            if _naive(p).floor("h") == slot_h:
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
                    f"vs the recorded prices).")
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


def replay_slot(d: _dt.date, slot, state=None) -> dict:
    """Run the slot's PRECHECK — the only side this
    calculator has (user order 2026-12-04: the CHECK side
    and the CHECK / PRECHECK / BOTH selector were deleted
    from the replay calculator; the live check calculation
    itself is untouched and still serves Sections 1/2).
    Once the slot has passed, the pick and the second-best
    carry their holding net (settled at TP / SL / the 48h
    cap, else floating at the latest price). The pick keeps
    its own TP/SL — the check-time-price TP/SL recalculation
    display went with the CHECK side. Compare-to-past is
    against the precheck."""
    precheck = replay_precheck(d.month, slot, state=state)
    attach_signal_nets(precheck, slot, state=state)
    _system, mod = _month_module(d.month)
    past = _recorded_past(mod, slot)
    return {"date": str(d), "slot": str(slot),
            "month": int(d.month), "mode": "PRECHECK",
            "recorded_at_utc": _dt.datetime.now(
                _dt.timezone.utc).isoformat(),
            "precheck": precheck,
            "past": past,
            "compare": _compare(precheck, past)}


# ------------------------------------------------------------------
# Dashboard rendering
# ------------------------------------------------------------------

def _default_replay_date():
    """Default replay date (fix Dec 1, Liam): TODAY, always.
    The old default was the most recent weekday BEFORE today
    (yesterday, or Friday) — complete slots, but the wrong
    day: Liam opens the app to calculate TODAY's checks, and
    the picker defaulted to yesterday. Today it is today; on
    a weekend slots_for_date returns [] and the picker says
    so honestly (no check times on a weekend). The check-time
    picker itself always offers ALL of that date's check
    times (Dec: 5:30 / 7:30 / 8:30 PM MMT), defaulting to
    the next upcoming one via _next_slot_index."""
    return _dt.date.today()


def _net_line_rp(pick):
    """One-line net for a displayed Replay pick: the attached
    settled/floating net when the calculation attached one,
    else the local floating net. \"\" when neither exists.
    Never raises."""
    try:
        net = (pick or {}).get("net") or {}
        if net.get("text"):
            return str(net["text"])
        return floating_net_text(pick.get("symbol"),
                                 pick.get("direction"),
                                 pick.get("entry_px"))
    except Exception:
        return ""


def _render_side(st, title: str, side: dict,
                 big_entry: bool = False, slot=None,
                 kind=None):
    """Display one replay side: picks, second-best and
    near-miss — every one of them with TP and SL, and (Dec 1)
    with its net: settled/floating net per pick, floating net
    per second-best / near-miss, and the early label for an
    early calculation."""
    st.markdown(f"**{title}**")
    if side.get("status") == "NOT RUN":
        return
    # Early label (Dec 1): an early calculation says so.
    if side.get("early"):
        st.caption(f"⏰ {side.get('early_label', EARLY_LABEL)}")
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
            _nl = _net_line_rp(p)
            if _nl:
                st.markdown(f"**{_nl}**")
    if side.get("second_best"):
        s = side["second_best"]
        _sb_net = _net_line_rp(s)
        st.markdown(
            f"Second best: **{s['symbol']} {s['direction']} @ "
            f"{s['entry_px']:.5f}** — {s['status']} "
            f"({s['book']} book, sMC {s['sMC']:.4f}, "
            f"score {s['score']:.4f}) · "
            f"{s.get('tp_sl_line', '')}"
            + (f" · {_sb_net}" if _sb_net else ""))
    elif side.get("near_miss"):
        n = side["near_miss"]
        _nm_net = floating_net_text(
            n.get("symbol"), n.get("direction"),
            n.get("entry_px"))
        st.markdown(
            f"Closest near-miss: **{n['symbol']} "
            f"{n['direction']} @ {n['entry_px']:.5f}** — "
            f"{n['status']} · {n.get('tp_sl_line', '')}"
            + (f" · {_nm_net}" if _nm_net else ""))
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
        "🟣 REPLAY — past precheck calculator</div>"
        "<div style='font-size:14px;margin:6px 2px;'>"
        "Calculated from Twelve Data candles loaded for the "
        "picked time — no memory used. PRECHECK only: the "
        "state as of check − 15 min, with the pick's holding "
        "net. After calculating, the result is compared with "
        "the recorded past result.</div>",
        unsafe_allow_html=True)

    d = st.date_input("Date", value=_default_replay_date(),
                      key="replay_date")
    slots = slots_for_date(d)
    if not slots:
        st.caption("No check times on this date "
                   "(weekend, or no system for that month).")
        return
    labels = [lbl for _ts, lbl in slots]
    # ALL check times (user order 2026-12-04): one extra
    # option that calculates the PRECHECK for EVERY check
    # time of the picked day (three results for a three-check
    # day) instead of a single specific slot.
    all_label = (f"ALL {len(slots)} check times"
                 if len(slots) >= 2 else None)
    options = labels + ([all_label] if all_label else [])
    # Dec 1: default to the next upcoming check time today
    # (not always the first slot of the day).
    choice = st.selectbox("Check time", options,
                          index=_next_slot_index(slots),
                          key="replay_slot")
    all_mode = all_label is not None and choice == all_label
    slot = dict((lbl, ts) for ts, lbl in slots).get(choice)
    if all_mode:
        st.caption("ALL mode: Calculate runs PRECHECK for "
                   "every check time of this day, one after "
                   "another.")
    # No side selector: this calculator is PRECHECK-only
    # (user order 2026-12-04 — the CHECK section and all
    # check-related options were deleted from it).

    if st.button("Calculate", key="replay_calc"):
        # FIX Dec 1: Calculate reloads LATEST data first —
        # evict this slot's Twelve cache (it caches even None
        # frames) so a re-run never reuses stale bars. The
        # shared-frame cache goes with it (GAP 1, Dec 10).
        _twelve_cache_clear()
        if all_mode:
            # ALL check times (user order 2026-12-04): the
            # PRECHECK for every slot of the day. Not published
            # to the shared signal bus — this is a calculator
            # view over the whole day, not one live signal.
            with st.spinner("Calculating — loading candles "
                            "from Twelve Data and running "
                            "PRECHECK for every check time of "
                            "this day…"):
                all_res = []
                for _ts, _lbl in slots:
                    try:
                        _r = replay_slot(
                            d, _ts, state=st.session_state)
                    except Exception as exc:
                        _err = {"status": "DATA ERROR",
                                "missing": (
                                    f"calculation failed: "
                                    f"{type(exc).__name__}: "
                                    f"{exc}"),
                                "picks": [],
                                "second_best": None,
                                "near_miss": None,
                                "basis": ""}
                        _r = {"date": str(d),
                              "slot": str(_ts),
                              "mode": "PRECHECK",
                              "precheck": dict(_err),
                              "past": {"kind": "none"},
                              "compare": ""}
                    _r["slot_label"] = _lbl
                    all_res.append(_r)
                st.session_state["replay_result_all"] = {
                    "date": str(d), "results": all_res}
        else:
          with st.spinner("Calculating — loading this slot's "
                        "candles from Twelve Data and running "
                        "the raw calculation…"):
            try:
                st.session_state["replay_result"] = replay_slot(
                    d, slot, state=st.session_state)
                # FIX Dec 1: publish to the ONE shared signal
                # bus so Sections 1/2 show the same signal.
                try:
                    from core.shared_signal_20261201 import (
                        publish_signal as _pub)
                    _res = st.session_state["replay_result"]
                    _pub(st.session_state, "precheck",
                         _res.get("precheck"),
                         slot, d, "replay")
                except Exception:
                    pass
            except Exception as exc:
                st.session_state["replay_result"] = {
                    "date": str(d), "slot": str(slot),
                    "mode": "PRECHECK",
                    "precheck": {"status": "DATA ERROR",
                                 "missing": f"calculation failed: "
                                            f"{type(exc).__name__}: "
                                            f"{exc}",
                                 "picks": [], "second_best": None,
                                 "near_miss": None, "basis": ""}}
    if all_mode:
        # ALL check times render (user order 2026-12-04):
        # every slot of the day, its PRECHECK, each with its
        # recorded-past compare.
        all_res = st.session_state.get("replay_result_all")
        if not all_res or all_res.get("date") != str(d):
            return
        for _r in all_res.get("results") or []:
            _slot_ts = None
            try:
                _slot_ts = pd.Timestamp(_r.get("slot"))
            except Exception:
                pass
            st.markdown(
                f"### {_r.get('slot_label', _r.get('slot', ''))}")
            _render_side(st, "PRECHECK (check − 15 min)",
                         _r["precheck"], big_entry=True,
                         slot=_slot_ts, kind="precheck")
            _past = _r.get("past") or {"kind": "none"}
            if _past["kind"] == "pick":
                st.markdown(
                    f"Recorded at the time: **{_past['symbol']} "
                    f"{_past['direction']} @ "
                    f"{_past['entry_px']:.5f}**")
            elif _past["kind"] == "no_signal":
                st.markdown(
                    "Recorded at the time: **NO SIGNAL**")
            else:
                st.markdown("Recorded at the time: — (no "
                            "recorded result for this slot)")
            if _r.get("compare"):
                st.markdown(_r["compare"])
            st.markdown("---")
        return

    res = st.session_state.get("replay_result")
    if not res or res.get("slot") != str(slot) \
            or res.get("date") != str(d):
        return

    _render_side(st, "PRECHECK (check − 15 min)",
                 res["precheck"], big_entry=True, slot=slot,
                 kind="precheck")

    past = res.get("past") or {"kind": "none"}
    primary = res["precheck"]
    st.markdown("**COMPARE TO PAST (PRECHECK)**")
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
