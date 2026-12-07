# December 94w install (Liam's order Dec 7, 2026, 7:51 AM):
# December 94w BEST by win -- cj1_94w_cj1-domband4-h1ret48q5_flip-u3
# (filed DISC 66.18% / UNSEEN 63.49%, phase-19), replacing cycle94w
# u39_c11 (bespoke hand-written module, DISC 88.24% / UNSEEN 46.03%).
# Base memory: filed blend spec r139_c01_bl_C13_C3_w50_K20 (kind
# "blend", K=20 / K_b=20, levels [side, ss, posq_phase] blended 0.5
# with [side, ss, ss_posq]) -- mapped to the engine as two ssp
# components (compA/compB, same K and levels) with blend "arith_raw":
# the programme scores the blend on RAW pw (walk._score_all), while
# the engine's "arith" ranks each component first -- rank-arith picks
# a different top candidate on 31/131 slots, so arith_raw was added
# (Dec 7, 2026, backward-compatible, no existing spec uses it) and
# verified to reproduce the programme blend bit-exactly on all 131
# slots (work/blend_check.py). Tables: fitted fresh from master.npz
# DISC rows (pw0 0.3203416978109984, 3,746 rows); the programme codes
# ss_posq as si*10 + s01*5 + posq while the engine's _key (pc_lib
# KEYFNS) is base*10 + posq -- the exported tables re-encode the 280
# ss_posq cells to engine keys (same cells, same (n, w); verified by
# blend_check.py). posq is digitised from the UNROUNDED pos
# ("posq_unrounded": True in SPEC) because the 94w master stores pos
# unrounded, unlike the 12c/d + 94u masters which round to 4dp -- the
# rounded pos flips posq on 28 rows (27 slots) and cost the first
# replay 22 score mismatches and 2 wrong picks. Rule: CJ1 cell flip on family
# cj1_domband4_h1ret48q5 cells [[7,1],[0,0],[4,4]] (domband4 =
# (day-1)//4, h1ret48q5 = quintile bin of the RAW 48-H1-bar return at
# signal time T-600, NOT side-adjusted). In the filed walk the rule
# fires 16 times: 14 TRUE flips (same symbol, opposite side) + 2
# re-deals (Dec 2024 day 2 and day 4, flip target locked / == prev
# pick) -- the engine's apply_rule has the identical flip-then-
# re-deal fallback, so both are reproduced (see REPLAY_94w.json).
# Fixed TP 90 / SL 30 (RR 1:3), TP/SL/48h exits only, hard 2-day step
# ON (rule applied AFTER the hard step, as in the programme walk).
# App-law replay numbers (bar replay vs the filed walk) are filed in
# INSTALLED_APP_LAW_94w.json; the programme-law filed best is kept
# separately in work/gt_94w.json.
# WARNING: step() has NO hour guard -- a direct call at a non-own hour
# returns off-design picks that must NOT be delivered. Only the
# combined router may step this form, and only at this module's
# check hour.
"""Cycle cycle94w -- December 13:00 UTC sub-cycle (Twelve)."""

from __future__ import annotations

import os

import numpy as np
import pandas as pd

from core import pc_score as _engine

# ---- header block: change per sub-cycle (everything below delegates) ----
SYSTEM_NAME = "cycle94w"
CYCLE94W_CHECK_HOURS = (13,)
CHECK_HOUR_UTC = 13
SPEC = {
    "name": "r139_c01_bl_C13_C3_w50_K20",
    "compA": {
        "kind": "ssp",
        "K": 20,
        "levels": [
            "side",
            "ss",
            "posq_phase"
        ]
    },
    "compB": {
        "kind": "ssp",
        "K": 20,
        "levels": [
            "side",
            "ss",
            "ss_posq"
        ]
    },
    "wA": 0.5,
    "blend": "arith_raw",
    "third": {
        "kind": "none",
        "weight": 0.0
    },
    "posq_unrounded": True,
    "rule": {
        "family": "cj1_domband4_h1ret48q5",
        "cells": [
            [
                7,
                1
            ],
            [
                0,
                0
            ],
            [
                4,
                4
            ]
        ],
        "action": "flip",
        "mode": "cell"
    }
}
_TABLES_FILE = "cycle94w_tables.json"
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
    """The walked slot stream for cycle94w (see core.pc_score.PcForm).
    WARNING: no hour guard -- only the combined router may step this
    form, and only at 11:00 UTC."""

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


def is_cycle94w_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLE94W_CHECK_HOURS and t.minute == 0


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
    """The delivered cycle94w stream."""
    return [dict(r) for r in _state().delivered]


def fetch_cycle94w_m15_frames(state=None):
    # Fetch THIS system's own SYMBOLS through the shared route
    # (same repair pattern as cycle94t: the legacy subset fetch
    # silently starved most symbols of M15 bars).
    return _engine.fetch_m15_frames(state=state, symbols=SYMBOLS)


def evaluate_cycle94w_signals(frames: dict,
                                 check_time_utc,
                                 m15_frames: dict | None = None):
    return panel_entries(frames, check_time_utc, m15_frames)


def select_cycle94w_entries(signals: pd.DataFrame,
                               open_symbols=()) -> pd.DataFrame:
    if signals is None or not len(signals):
        return signals
    return signals
