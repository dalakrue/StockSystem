# April install (combined main cycle87v, sub-cycle 16:00 UTC):
# April BEST 16:00 programme rounds_apr16 r65c09_G2_gate_sswday_apr16
# (round 65); DISC 86.1538% / +2,372.5 (56/65, swaps 1),
# UNSEEN 54.6875% / +749.6 (35/64, swaps 2) -- live gated re-walk of
# the stored spec, == filed PSTATE.
#
# THIS FILE IS A THIN SUB-CYCLE MODULE: it holds its SPEC verbatim +
# tables path and delegates everything to core.pc_score (see
# ~/workspace/combined12m/engine/ENGINE_README.md). Fixed TP 90 / SL 30
# (RR 1:3), TP/SL/48h exits only, hard 2-day step (prev_pick) live.
#
# ADMISSION GATE (Batch-E G2, the only gated sub-cycle of the 33):
# spec['_gate'] = {kind: 'ss_wday', thr: 0.6, min_n: 8}. The gate is a
# DISC-built admission filter over (symbol, side, weekday) cells: a
# cell is admitted iff its DISC fit has n >= 8 rows and win rate >=
# 0.6. Exactly ONE cell of 280 is admitted -- (AUDCAD, BUY, Monday),
# 12 DISC rows. At a slot, rows whose cell is not admitted are
# excluded from ranking (ranks computed over kept rows only); if no
# row is admitted, fallback=True ranks ALL rows normally, so entries
# per day are preserved. The gate is applied AFTER the open-trade
# lock and BEFORE scoring and the hard step -- verbatim
# pc_lib_gate.walk_gated (~/workspace/fx/design_janjun_E/prog_gate/
# rounds_apr16/pc_lib_gate.py); the gate table IS the exported
# ss_wday level table in cycle87v_16_tables.json. Plain pc_lib.walk
# IGNORES _gate and does NOT reproduce the filed numbers (DISC
# 89.23% / UNSEEN 51.56%) -- the gate is load-bearing, not cosmetic.
#
# WARNING: step() has NO hour guard -- a direct call at a non-own hour
# returns off-design picks that must NOT be delivered. Only the combined
# router (core/cycle87v_best.py) may step this form, and only at
# 16:00 UTC.
"""cycle87v_16 -- April 16:00 UTC sub-cycle (Twelve)."""


from __future__ import annotations

import os

import numpy as np
import pandas as pd

from core import pc_score as _engine

# ---- header block: change per sub-cycle (everything below delegates) ----
SYSTEM_NAME = "cycle87v_16"
CYCLE87V_16_CHECK_HOURS = (16,)
CHECK_HOUR_UTC = 16
SPEC = {'name': 'r65c09_G2_gate_sswday_apr16', 'compA': {'kind': 'board', 'K': 3.375, 'levels': ['side', 'ss', 'ss_trq_posq']}, 'compB': {'kind': 'ssp', 'K': 6.733125, 'levels': ['side', 'ss', 'ss_week']}, 'wA': 0.35, 'third': {'kind': 'pos', 'weight': 0.05}, '_gate': {'kind': 'ss_wday', 'thr': 0.6, 'min_n': 8}}
_TABLES_FILE = "cycle87v_16_tables.json"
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
    """The walked slot stream for cycle87v_16 (see core.pc_score.PcForm).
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


def is_cycle87v_16_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLE87V_16_CHECK_HOURS and t.minute == 0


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
    """The delivered cycle87v_16 stream."""
    return [dict(r) for r in _state().delivered]


def fetch_cycle87v_16_m15_frames(state=None):
    # Fetch THIS system's own SYMBOLS through the shared route
    # (same repair pattern as cycle94t: the legacy subset fetch
    # silently starved most symbols of M15 bars).
    return _engine.fetch_m15_frames(state=state, symbols=SYMBOLS)


def evaluate_cycle87v_16_signals(frames: dict,
                                 check_time_utc,
                                 m15_frames: dict | None = None):
    return panel_entries(frames, check_time_utc, m15_frames)


def select_cycle87v_16_entries(signals: pd.DataFrame,
                               open_symbols=()) -> pd.DataFrame:
    if signals is None or not len(signals):
        return signals
    return signals
