# December 94x install (engine-rules job, Liam's order Dec 6, 2026,
# ~11:00 PM): December 94x BEST by win -- dp17_AJ6_94x_H1_C3S107
# (filed DISC 85.29% / UNSEEN 65.08%), replacing cycle94x v39_c02
# (bespoke hand-written module).
# LIVE (app law, merged-engine replay Dec 7, 2026): DISC 57/68 net
# +2145.5 / UNSEEN 40/63 net +1069.1 -- sole cause of the 1-win-per-era
# shortfall vs filed is the engine M15-clock 48h cap vs the programme
# M5 bar-count cap. Still beats the live v39_c02 cycle (DISC 51/68 /
# UNSEEN 33/63). All 9 rule interventions are TRUE same-symbol flips.
# Base memory: filed tab spec dp13_r3_U1-94x_K8.1633 (kind "tab",
# K=8.1633, levels [side, ss, ss_patx], TP 90 / SL 30) -- mapped to the
# engine as a single ssp component (compA, same K and levels); the
# engine scores a single component by rank of pw, the programme by raw
# pw -- picks are identical (verified: top pick identical on all 134
# slots, top-2 identical at the one hard-step firing slot; see
# REPLAY_94x.json). Rule: AJ6 cell_prevquote_0 flip on family
# aj6_dir_h1ret4q_halfmonth cells [[1, 0, 0]] (dir=BUY, h1ret4q=0,
# halfmonth=0, top quote != prev pick quote). The flip is a TRUE flip
# (same symbol, opposite side), verified pick-for-pick against the
# AJ6 matrix walk (all 9 interventions BUY->SELL, same symbol).
# Fixed TP 90 / SL 30 (RR 1:3), TP/SL/48h exits only, hard 2-day step
# ON (rule applied AFTER the hard step, as in the programme walk).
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
    "name": "dp13_r3_U1-94x_K8.1633",
    "compA": {
        "kind": "ssp",
        "K": 8.1633,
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
    "rule": {
        "family": "aj6_dir_h1ret4q_halfmonth",
        "cells": [
            [
                1,
                0,
                0
            ]
        ],
        "action": "flip",
        "mode": "cell_prevquote_0"
    }
}
_TABLES_FILE = "cycle94x_tables.json"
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
    """The walked slot stream for cycle94x (see core.pc_score.PcForm).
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
