# June install (combined main cycle89v2, sub-cycle 01:00 UTC):
# June BEST 01:00 programme rounds_jun01 r70c07_D_W_SYM_DIR (round 70);
# DISC 62.2642% / +1186.5 (33/53), UNSEEN 54.0000% / +313.8 (27/50) (live re-walk of the stored spec).
#
# FLAG: FILED numbers (DISC 64.1509%/+1301.5, UNSEEN 56.0%/+341.8) were graded with the Batch-D fill
# wrapper fill_lib.walk_fill(W_SYM_DIR, 44 kept cells), NOT plain pc_lib.walk. This engine implements
# plain walk only, so this module delivers the LIVE plain-walk numbers. The stored spec's 'walk':
# 'D:W_SYM_DIR' marker is kept verbatim but the D-fill rule is NOT implemented.
#
# THIS FILE IS A THIN SUB-CYCLE MODULE: it holds its SPEC verbatim +
# tables path and delegates everything to core.pc_score (see
# ~/workspace/combined12m/engine/ENGINE_README.md). Fixed TP 90 / SL 30
# (RR 1:3), TP/SL/48h exits only, hard 2-day step (prev_pick) live.
#
# WARNING: step() has NO hour guard -- a direct call at a non-own hour
# returns off-design picks that must NOT be delivered. Only the combined
# router (core/cycle89v2_best.py) may step this form, and only at
# 01:00 UTC.
"""cycle89v2_01 -- June 01:00 UTC sub-cycle (Twelve)."""

from __future__ import annotations

import os

import numpy as np
import pandas as pd

from core import pc_score as _engine

# ---- header block: change per sub-cycle (everything below delegates) ----
SYSTEM_NAME = "cycle89v2_01"
CYCLE89V2_01_CHECK_HOURS = (1,)
CHECK_HOUR_UTC = 1
SPEC = {'name': 'r70c07_D_W_SYM_DIR', 'compA': {'kind': 'board', 'K': 3.99, 'levels': ['side', 'ss', 'ss_trq']}, 'compB': {'kind': 'ssp', 'K': 15.0, 'levels': ['side', 'ss', 'ss_week']}, 'wA': 0.75, 'third': {'kind': 'none', 'weight': 0.0}}
_TABLES_FILE = "cycle89v2_01_tables.json"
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
    """The walked slot stream for cycle89v2_01 (see core.pc_score.PcForm).
    WARNING: no hour guard -- only the combined router may step this
    form, and only at 01:00 UTC."""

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


def is_cycle89v2_01_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLE89V2_01_CHECK_HOURS and t.minute == 0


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
    """The delivered cycle89v2_01 stream."""
    return [dict(r) for r in _state().delivered]


def fetch_cycle89v2_01_m15_frames(state=None):
    # Fetch THIS system's own SYMBOLS through the shared route
    # (same repair pattern as cycle94t: the legacy subset fetch
    # silently starved most symbols of M15 bars).
    return _engine.fetch_m15_frames(state=state, symbols=SYMBOLS)


def evaluate_cycle89v2_01_signals(frames: dict,
                                 check_time_utc,
                                 m15_frames: dict | None = None):
    return panel_entries(frames, check_time_utc, m15_frames)


def select_cycle89v2_01_entries(signals: pd.DataFrame,
                               open_symbols=()) -> pd.DataFrame:
    if signals is None or not len(signals):
        return signals
    return signals
