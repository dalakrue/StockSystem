# May install (combined main cycle88v, sub-cycle 00:00 UTC):
# May BEST 00:00 programme rounds_may00 r170c07_B06_third_pos005_may00 (round 170);
# DISC 56.0000% / +1059.5 (28/50), UNSEEN 49.0909% / +690.2 (27/55) (live re-walk of the stored spec).
#
# FLAG: FILED UNSEEN 52.7273%/+850.4 (29 wins) does NOT reproduce live; live walk gives
# 49.0909%/+690.2 (27 wins). Batch-B report lists the live numbers. Built from stored spec; live
# numbers are what this module delivers.
#
# THIS FILE IS A THIN SUB-CYCLE MODULE: it holds its SPEC verbatim +
# tables path and delegates everything to core.pc_score (see
# ~/workspace/combined12m/engine/ENGINE_README.md). Fixed TP 90 / SL 30
# (RR 1:3), TP/SL/48h exits only, hard 2-day step (prev_pick) live.
#
# WARNING: step() has NO hour guard -- a direct call at a non-own hour
# returns off-design picks that must NOT be delivered. Only the combined
# router (core/cycle88v_best.py) may step this form, and only at
# 00:00 UTC.
"""cycle88v_00 -- May 00:00 UTC sub-cycle (Twelve)."""

from __future__ import annotations

import os

import numpy as np
import pandas as pd

from core import pc_score as _engine

# ---- header block: change per sub-cycle (everything below delegates) ----
SYSTEM_NAME = "cycle88v_00"
CYCLE88V_00_CHECK_HOURS = (0,)
CHECK_HOUR_UTC = 0
SPEC = {'name': 'r170c07_B06_third_pos005_may00', 'compA': {'kind': 'board', 'K': 10.64, 'levels': ['side', 'ss', 'ss_trq']}, 'compB': None, 'wA': 1.0, 'third': {'kind': 'pos', 'weight': 0.05}}
_TABLES_FILE = "cycle88v_00_tables.json"
# ---- end header block ----

MAX_HOLD = 48
MAXHOLD_BARS = 192  # 48h on M15
COST_PIPS = 2.5
TP_FRAC = 3.0  # RR 1:3 LAW: TP = 3 x SL
FIXED_SL = 30.0
FIXED_TP = TP_FRAC * FIXED_SL

SYMBOLS = _engine.SYMBOLS
SYM_IDX = _engine.SYM_IDX

_TABLES = None


def _tables_path():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        _TABLES_FILE)


def _tables():
    global _TABLES
    if _TABLES is None:
        _TABLES = _engine.load_tables(_tables_path())
    return _TABLES


def _state_path():
    return _engine.default_state_path(SYSTEM_NAME)


def _bars_from_frame(df):
    return _engine._bars_from_frame(df)


def _trade_outcome(bars, sym, entry_s, side, dist_pips=FIXED_SL):
    return _engine.trade_outcome(bars, sym, entry_s, side)


def slot_scores(m15_bars, T, locked=(), m5_bars=None):
    """Scored candidate rows for slot T (see core.pc_score.slot_scores).
    m5_bars: optional M5 bar tuples, required only when the spec's
    third kind is pos10/pos20/mom10/mom20."""
    return _engine.slot_scores(m15_bars, T, SPEC, _tables(),
                               locked=locked, m5_bars=m5_bars)


class _Form(_engine.PcForm):
    """The walked slot stream for cycle88v_00 (see core.pc_score.PcForm).
    WARNING: no hour guard -- only the combined router may step this
    form, and only at 00:00 UTC."""

    def __init__(self, path=None):
        super().__init__(SYSTEM_NAME, SPEC, _tables_path(),
                         CHECK_HOUR_UTC, path=path)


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


def is_cycle88v_00_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLE88V_00_CHECK_HOURS and t.minute == 0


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
    """The delivered cycle88v_00 stream."""
    return [dict(r) for r in _state().delivered]


def fetch_cycle88v_00_m15_frames(state=None):
    # Fetch THIS system's own SYMBOLS through the shared route
    # (same repair pattern as cycle94t: the legacy subset fetch
    # silently starved most symbols of M15 bars).
    return _engine.fetch_m15_frames(state=state, symbols=SYMBOLS)


def evaluate_cycle88v_00_signals(frames: dict,
                                 check_time_utc,
                                 m15_frames: dict | None = None):
    return panel_entries(frames, check_time_utc, m15_frames)


def select_cycle88v_00_entries(signals: pd.DataFrame,
                               open_symbols=()) -> pd.DataFrame:
    if signals is None or not len(signals):
        return signals
    return signals
