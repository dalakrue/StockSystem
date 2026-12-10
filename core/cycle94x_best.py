# December 94x install (Liam's order Dec 10, 2026, 4:07 PM): December
# 94x BEST by win -- R7 pick jd32_tp_dyn7 variant 52 on base
# dp13_r1_U1-94x_K7.1429 (filed FIT 20/22 / UNSEEN 22/25, combined
# 42/47 = 89.36%, net +1,081.4), replacing installed cycle94x dp17
# (dp13_r3 + AJ6 rule, cycle94v).
# Layer chain (verified by re-walk, see BUILD_94X.md):
#   base dp13_r1 (K 7.1429, levels [side, ss, ss_patx])
#   + R2 jd27_sym_dir_m5sign12:flip, cells [[4, 1, 1]]
#   + R6-8 jd31_sym_h1sign3_wday:flip1, cells [[2,-1,3],[3,-1,2],
#     [5,-1,0],[10,1,1],[27,1,4]]
#   + R6-8 jd31_sym_dir_h1sign3_wday:flip1, cells [[2,1,-1,3],
#     [3,1,-1,2],[5,0,-1,0],[10,0,1,1],[27,1,1,4]]
#   + R7-3 SL 52 / TP 156 (RR 1:3, TP = 3 x SL, every trade) + dup3 gate
# (3-day delivered-pick check). The chain is sequential: each rule
# sees the pick left by the previous one (programme ChainOverlay).
# Requires the ENGINE_PATCH_94x.diff engine patch (rules list, m5sign12
# / h1sign3 factors, per-spec SL, dup_days) -- the stock engine
# supports only ONE rule, fixed SL30/TP90, and no dup gate.
# Fixed SL 52 / TP 156 (RR 1:3), TP/SL/48h exits only, hard 2-day step
# ON (rules applied AFTER the hard step, dup3 AFTER the rules, as in
# the programme DupWalker).
# WARNING: step() has NO hour guard -- a direct call at a non-own hour
# returns off-design picks that must NOT be delivered. Only the
# combined router may step this form, and only at this module's
# check hour.
"""Cycle cycle94x -- December 14:00 UTC sub-cycle (Twelve)."""

from __future__ import annotations

import os

import numpy as np
import pandas as pd

from core import pc_score as _engine

# ---- header block: change per sub-cycle (everything below delegates) ----
SYSTEM_NAME = "cycle94x"
CYCLE94X_CHECK_HOURS = (14,)
CHECK_HOUR_UTC = 14
SPEC = {
    "name": "dp13_r1_U1-94x_K7.1429",
    "compA": {
        "kind": "ssp",
        "K": 7.1429,
        "levels": [
            "side",
            "ss",
            "ss_patx"
        ]
    },
    "wA": 0.5,
    "third": {
        "kind": "none",
        "weight": 0.0
    },
    "rule": None,
    "sl_pips": 52.0,
    "dup_days": 3,
    "rules": [
        {
            "family": "sym_dir_m5sign12",
            "cells": [
                [
                    4,
                    1,
                    1
                ]
            ],
            "action": "flip",
            "mode": "cell"
        },
        {
            "family": "sym_h1sign3_wday",
            "cells": [
                [
                    2,
                    -1,
                    3
                ],
                [
                    3,
                    -1,
                    2
                ],
                [
                    5,
                    -1,
                    0
                ],
                [
                    10,
                    1,
                    1
                ],
                [
                    27,
                    1,
                    4
                ]
            ],
            "action": "flip",
            "mode": "cell"
        },
        {
            "family": "sym_dir_h1sign3_wday",
            "cells": [
                [
                    2,
                    1,
                    -1,
                    3
                ],
                [
                    3,
                    1,
                    -1,
                    2
                ],
                [
                    5,
                    0,
                    -1,
                    0
                ],
                [
                    10,
                    0,
                    1,
                    1
                ],
                [
                    27,
                    1,
                    1,
                    4
                ]
            ],
            "action": "flip",
            "mode": "cell"
        }
    ]
}
_TABLES_FILE = "cycle94x_tables.json"
# ---- end header block ----

MAX_HOLD = 48
MAXHOLD_BARS = 192  # 48h on M15
COST_PIPS = 2.5
TP_FRAC = 3.0  # RR 1:3 LAW: TP = 3 x SL
FIXED_SL = 52.0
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
    return _engine._trade_outcome(bars, sym, entry_s, side,
                                  dist_pips=dist_pips)


def slot_scores(m15_bars, T, locked=(), m5_bars=None):
    """Scored candidate rows for slot T (see core.pc_score.slot_scores).
    m5_bars: REQUIRED for this spec -- the m5sign12 / h1sign3 rule
    factors are built from stored M5 bars (never live API)."""
    return _engine.slot_scores(m15_bars, T, SPEC, _tables(),
                               locked=locked, m5_bars=m5_bars)


class _Form(_engine.PcForm):
    """The walked slot stream for cycle94x (see core.pc_score.PcForm).
    WARNING: no hour guard -- only the combined router may step this
    form, and only at this module's check hour (14:00 UTC)."""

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


def is_cycle94x_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLE94X_CHECK_HOURS and t.minute == 0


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
    """The delivered cycle94x stream."""
    return [dict(r) for r in _state().delivered]


def fetch_cycle94x_m15_frames(state=None):
    # Fetch THIS system's own SYMBOLS through the shared route
    # (same repair pattern as cycle94t: the legacy subset fetch
    # silently starved most symbols of M15 bars).
    return _engine.fetch_m15_frames(state=state, symbols=SYMBOLS)


def evaluate_cycle94x_signals(frames: dict,
                                 check_time_utc,
                                 m15_frames: dict | None = None):
    return panel_entries(frames, check_time_utc, m15_frames)


def select_cycle94x_entries(signals: pd.DataFrame,
                               open_symbols=()) -> pd.DataFrame:
    if signals is None or not len(signals):
        return signals
    return signals
