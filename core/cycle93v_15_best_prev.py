# November install (combined main cycle93v, sub-cycle 15:00 UTC):
# November BEST 15:00 programme rounds_nov15 r16c09_child (round 16,
# compA board K1.7999999999999998 [side,ss,ss_trq]; compB ssp K4.05 [side,ss,ss_posq]; wA 0.65;
# DISC 66.1538% / +1,780.5 (43/65, swaps 3), UNSEEN 53.9683% / +625.0 (34/63, swaps 5)), replacing the old November main
# cycle for the 15:00 slot.
# FILED PSTATE UNSEEN net +696.0 does NOT reproduce live (live +625.0, same 34 wins) -- see REPORT_NOV.md
#
# THIS FILE IS A THIN MODULE: it holds its SPEC verbatim + tables path
# and delegates everything to core.pc_score (see
# ~/workspace/combined12m/engine/ENGINE_README.md). Do not hand-edit
# the scoring logic here.
#
# DESIGN (November only, Twelve Data basis):
#   * ONE check per November weekday: 21:30 MMT = 15:00 UTC.
#   * State as of check -15 min: features come from M15 bars
#     completed by the state bar (the M15 bar starting T-1800).
#   * Tables fitted on DISC November 2020-2022 only, in
#     cycle93v_15_tables.json (exported from the programme's own fitted
#     arrays -- bit-exact).
#   * Trade design: fixed TP 90 / SL 30 (RR 1:3), entry = close of
#     the M15 bar [T-900, T), SL-first on ties, 48h cap close-out,
#     cost 2.5 pips. One pick per slot (argmax). A symbol carrying
#     this cycle's own still-open trade is skipped (open-trade lock,
#     released at the trade's exit or the 48h cap).
#   * HARD STEP (Liam's permanent step): if the argmax pick equals
#     the immediately preceding processed slot's pick and a second
#     candidate exists, the second-best is delivered instead
#     (swapped=True). Tracked as prev_pick, persisted in the ledger.
#   * WARNING: step() has NO hour guard -- a direct call at a
#     non-own hour returns off-design picks that must NOT be
#     delivered. Only the combined router (core/cycle93v_best.py)
#     may step this form, and only at this module's check hour.

"""cycle93v_15 -- November 15:00 UTC sub-cycle (Twelve)."""


from __future__ import annotations

import os

import numpy as np
import pandas as pd

from core import pc_score as _engine

# ---- header block: change per sub-cycle (everything below delegates) ----
SYSTEM_NAME = "cycle93v_15"
CYCLE93V_15_CHECK_HOURS = (15,)
CHECK_HOUR_UTC = 15
SPEC = {
    "name": "r16c09_child",
    "compA": {
        "kind": "board",
        "K": 1.7999999999999998,
        "levels": [
            "side",
            "ss",
            "ss_trq"
        ]
    },
    "compB": {
        "kind": "ssp",
        "K": 4.05,
        "levels": [
            "side",
            "ss",
            "ss_posq"
        ]
    },
    "wA": 0.65,
    "third": {
        "kind": "none",
        "weight": 0.0
    },
    "mutation": "compB.K 5.3999999999999995->4.05"
}
_TABLES_FILE = "cycle93v_15_tables.json"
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
    """The walked slot stream for cycle93v_15 (see core.pc_score.PcForm).
    WARNING: no hour guard -- only the combined router may step this
    form, and only at 15:00 UTC."""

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


def is_cycle93v_15_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLE93V_15_CHECK_HOURS and t.minute == 0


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
    """The delivered cycle93v_15 stream."""
    return [dict(r) for r in _state().delivered]


def fetch_cycle93v_15_m15_frames(state=None):
    # Fetch THIS system's own SYMBOLS through the shared route
    # (same repair pattern as cycle94t: the legacy subset fetch
    # silently starved most symbols of M15 bars).
    return _engine.fetch_m15_frames(state=state, symbols=SYMBOLS)


def evaluate_cycle93v_15_signals(frames: dict,
                                 check_time_utc,
                                 m15_frames: dict | None = None):
    return panel_entries(frames, check_time_utc, m15_frames)


def select_cycle93v_15_entries(signals: pd.DataFrame,
                               open_symbols=()) -> pd.DataFrame:
    if signals is None or not len(signals):
        return signals
    return signals
