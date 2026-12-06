# November install (engine-rules job, Liam's option-B order Dec 6, 2026):
# November nov13 BEST by UNSEEN -- 12d_r10_sym_dir_streak_loss-streak_n-3->2 (filed DISC 71.88% /
# UNSEEN 63.49%), replacing cycle93v_13 (rounds_nov13 r169c05).
# Rule: streak_loss redeal on family
# sym_dir cells []
# (streak scope pair, n=2
# for streak_loss rules). Engine: core.pc_score (rule support added
# Dec 6, 2026 -- blends, veto2, cell/streak_loss/cell_w2 rules).
# Fixed TP 90 / SL 30 (RR 1:3), TP/SL/48h exits only, hard 2-day step
# ON (rule applied AFTER the hard step, as in the programme walk).
# WARNING: step() has NO hour guard -- a direct call at a non-own hour
# returns off-design picks that must NOT be delivered. Only the
# combined router may step this form, and only at this module's
# check hour.
"""Cycle cycle93v_13 -- November 13:00 UTC sub-cycle (Twelve)."""

from __future__ import annotations

import os

import numpy as np
import pandas as pd

from core import pc_score as _engine

# ---- header block: change per sub-cycle (everything below delegates) ----
SYSTEM_NAME = "cycle93v_13"
CYCLECYCLE93V_13_CHECK_HOURS = (13,)
CHECK_HOUR_UTC = 13
SPEC = {
    "compA": {
        "K": 12.0,
        "kind": "board",
        "levels": [
            "side",
            "ss",
            "ss_trq"
        ]
    },
    "compB": {
        "K": 3.430144746,
        "kind": "ssp",
        "levels": [
            "side",
            "ss",
            "ss_posq"
        ]
    },
    "mutation": "D12:K-A12 from r169c05_child",
    "name": "12d_r8c08_D12_K-A12",
    "third": {
        "kind": "pos10",
        "weight": 0.2
    },
    "wA": 0.5,
    "rule": {
        "action": "redeal",
        "cells": [],
        "family": "sym_dir",
        "mode": "streak_loss",
        "name": "12d_D5_pair-redeal-n2",
        "scope": "pair",
        "streak_n": 2
    }
}
_TABLES_FILE = "cycle93v_13_tables.json"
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
    """The walked slot stream for cycle93v_13 (see core.pc_score.PcForm).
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


def is_cycle93v_13_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLECYCLE93V_13_CHECK_HOURS and t.minute == 0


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
    """The delivered cycle93v_13 stream."""
    return [dict(r) for r in _state().delivered]


def fetch_cycle93v_13_m15_frames(state=None):
    # Fetch THIS system's own SYMBOLS through the shared route
    # (same repair pattern as cycle94t: the legacy subset fetch
    # silently starved most symbols of M15 bars).
    return _engine.fetch_m15_frames(state=state, symbols=SYMBOLS)


def evaluate_cycle93v_13_signals(frames: dict,
                                 check_time_utc,
                                 m15_frames: dict | None = None):
    return panel_entries(frames, check_time_utc, m15_frames)


def select_cycle93v_13_entries(signals: pd.DataFrame,
                               open_symbols=()) -> pd.DataFrame:
    if signals is None or not len(signals):
        return signals
    return signals
