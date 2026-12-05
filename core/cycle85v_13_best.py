# February install (combined main cycle85v, sub-cycle 13:00 UTC):
# February BEST 13:00 programme rounds_feb13 r11c00_child (round 11,
# compB.K 15.0->11.25; third->mom0.1; DISC 82.5000% / +1203.9, UNSEEN 52.4590% / +429.7 filed),
# replacing the old February main for the 13:00 slot.
#
# Thin module: SPEC verbatim + tables path; everything else
# delegates to core.pc_score (see CONVERSION_SPEC §4).
# Fixed TP 90 / SL 30 (RR 1:3), exits TP/SL/48h only.
# HARD STEP (Liam's permanent step): if the argmax pick equals
# the immediately preceding processed slot's pick and a second
# candidate exists, the second-best is delivered instead
# (swapped=True). Tracked as prev_pick, persisted in the ledger.
# LIVE re-walk (pc_lib.walk on current on-disk master):
#   DISC 82.5000% / +1203.9 (n=40, wins=33, swaps=0);
#   UNSEEN 52.4590% / +429.7 (n=61, wins=32, swaps=4).
# WARNING: step() has NO hour guard -- a direct call at a
# non-own hour returns off-design picks that must NOT be
# delivered. Only the combined router (core/cycle85v_best.py)
# may step this form, and only at this module's check hour.
"""Cycle cycle85v_13 -- February 13:00 UTC sub-cycle (Twelve)."""

from __future__ import annotations

import os

import numpy as np
import pandas as pd

from core import pc_score as _engine

# ---- header block: change per sub-cycle (everything below delegates) ----
SYSTEM_NAME = "cycle85v_13"
CYCLE85V_13_CHECK_HOURS = (13,)
CHECK_HOUR_UTC = 13
SPEC = {'name': 'r11c00_child',
 'compA': {'kind': 'board', 'K': 2.25, 'levels': ['side', 'ss', 'ss_trq']},
 'compB': {'kind': 'ssp', 'K': 11.25, 'levels': ['side', 'ss', 'ss_posq']},
 'wA': 0.6,
 'third': {'kind': 'mom', 'weight': 0.1},
 'mutation': 'compB.K 15.0->11.25; third->mom0.1'}
_TABLES_FILE = "cycle85v_13_tables.json"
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
    """The walked slot stream for cycle85v_13 (see core.pc_score.PcForm).
    WARNING: no hour guard -- only the combined router may step this
    form, and only at 13:00 UTC."""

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


def is_cycle85v_13_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLE85V_13_CHECK_HOURS and t.minute == 0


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
    """The delivered cycle85v_13 stream."""
    return [dict(r) for r in _state().delivered]


def fetch_cycle85v_13_m15_frames(state=None):
    # Fetch THIS system's own SYMBOLS through the shared route
    # (same repair pattern as cycle94t: the legacy subset fetch
    # silently starved most symbols of M15 bars).
    return _engine.fetch_m15_frames(state=state, symbols=SYMBOLS)


def evaluate_cycle85v_13_signals(frames: dict,
                                 check_time_utc,
                                 m15_frames: dict | None = None):
    return panel_entries(frames, check_time_utc, m15_frames)


def select_cycle85v_13_entries(signals: pd.DataFrame,
                               open_symbols=()) -> pd.DataFrame:
    if signals is None or not len(signals):
        return signals
    return signals
