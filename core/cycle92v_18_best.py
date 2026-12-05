# October install (combined main cycle92v, sub-cycle 18:00 UTC):
# October BEST 18:00 programme rounds_oct18 r48c10_child (round 48,
# compA board K6.65 [side,ss,ss_wday]; compB ssp K28.8 [side,ss,ss_posq]; wA 0.15; third pos w0.25;
# DISC 57.8125% / +1,010.5 (37/64, swaps 4), UNSEEN 48.5294% / +658.8 (33/68, swaps 8)), replacing the old October main
# cycle for the 18:00 slot.

#
# THIS FILE IS A THIN MODULE: it holds its SPEC verbatim + tables path
# and delegates everything to core.pc_score (see
# ~/workspace/combined12m/engine/ENGINE_README.md). Do not hand-edit
# the scoring logic here.
#
# DESIGN (October only, Twelve Data basis):
#   * ONE check per October weekday: 00:30 MMT = 18:00 UTC.
#   * State as of check -15 min: features come from M15 bars
#     completed by the state bar (the M15 bar starting T-1800).
#   * Tables fitted on DISC October 2020-2022 only, in
#     cycle92v_18_tables.json (exported from the programme's own fitted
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
#     delivered. Only the combined router (core/cycle92v_best.py)
#     may step this form, and only at this module's check hour.

"""cycle92v_18 -- October 18:00 UTC sub-cycle (Twelve)."""


from __future__ import annotations

import os

import numpy as np
import pandas as pd

from core import pc_score as _engine

# ---- header block: change per sub-cycle (everything below delegates) ----
SYSTEM_NAME = "cycle92v_18"
CYCLE92V_18_CHECK_HOURS = (18,)
CHECK_HOUR_UTC = 18
SPEC = {
    "name": "r48c10_child",
    "compA": {
        "kind": "board",
        "K": 6.65,
        "levels": [
            "side",
            "ss",
            "ss_wday"
        ]
    },
    "compB": {
        "kind": "ssp",
        "K": 28.8,
        "levels": [
            "side",
            "ss",
            "ss_posq"
        ]
    },
    "wA": 0.15,
    "third": {
        "kind": "pos",
        "weight": 0.25
    },
    "mutation": "compB.K 18.0->28.80; third.w->0.25"
}
_TABLES_FILE = "cycle92v_18_tables.json"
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
    """The walked slot stream for cycle92v_18 (see core.pc_score.PcForm).
    WARNING: no hour guard -- only the combined router may step this
    form, and only at 18:00 UTC."""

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


def is_cycle92v_18_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLE92V_18_CHECK_HOURS and t.minute == 0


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
    """The delivered cycle92v_18 stream."""
    return [dict(r) for r in _state().delivered]


def fetch_cycle92v_18_m15_frames(state=None):
    # Fetch THIS system's own SYMBOLS through the shared route
    # (same repair pattern as cycle94t: the legacy subset fetch
    # silently starved most symbols of M15 bars).
    return _engine.fetch_m15_frames(state=state, symbols=SYMBOLS)


def evaluate_cycle92v_18_signals(frames: dict,
                                 check_time_utc,
                                 m15_frames: dict | None = None):
    return panel_entries(frames, check_time_utc, m15_frames)


def select_cycle92v_18_entries(signals: pd.DataFrame,
                               open_symbols=()) -> pd.DataFrame:
    if signals is None or not len(signals):
        return signals
    return signals
