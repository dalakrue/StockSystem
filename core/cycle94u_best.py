# December install (phase-19 filed best, Liam's order Dec 6, 2026):
# December 94u BEST by UNSEEN -- bj3_94u_union-fullclean_flip-u7-r7
# (filed DISC 85.29% / UNSEEN 69.84%), replacing cycle94u dp8_r9c08.
# LIVE (app law, merged-engine replay Dec 7, 2026): DISC 55/68 net
# +2006.5 / UNSEEN 43/63 net +1655.7 -- the M15-clock 48h cap law and
# the master's artificial USDCHF gap Dec 1-15, 2021 cost 3 DISC + 1
# UNSEEN win vs the filed programme-law numbers above. Still beats
# the live dp8 cycle (DISC 48/68 / UNSEEN 41/63).
# Base spec dp12j_r5c11_AE1_K-Ax0.984375: compA board K11.2939
# [side, ss, ss_posq] blended 0.49375 with compB ssp K1.3183
# [side, ss, ss_trq], third none.
# Rule: cell4u union-flip on 5 groups (1 cell each):
#   bj3_dir_dommod3_dommod5_prevdir [BUY, 2, 2, 0]
#   bj3_base_m15_ret16_m5_pos96_prevwin2 [AUD, 1, 0, 1]
#   bj3_base_isoparity_prevdir_prevquote2 [USD, 0, 1, 0]
#   bj3_h1_ret4_m5_pos32_m5_ret48_samesym3 [1, 1, 0, 0]
#   bj3_h1_trq_prevbase_prevwin2_wday [1, 0, 1, 3]
# (fires when the top pick's context matches ANY group cell; flip =
# same symbol, opposite side). Engine: core.pc_score (cell4u rule
# support added Dec 6, 2026 -- TF tercile bins + realised-pick ctx).
# Fixed TP 90 / SL 30 (RR 1:3), TP/SL/48h exits only, hard 2-day step
# ON (rule applied AFTER the hard step, as in the programme walk).
# WARNING: step() has NO hour guard -- a direct call at a non-own hour
# returns off-design picks that must NOT be delivered. Only the
# combined router may step this form, and only at this module's
# check hour.
"""Cycle cycle94u -- December 11:00 UTC sub-cycle (Twelve)."""

from __future__ import annotations

import os

import numpy as np
import pandas as pd

from core import pc_score as _engine

# ---- header block: change per sub-cycle (everything below delegates) ----
SYSTEM_NAME = "cycle94u"
CYCLE94U_CHECK_HOURS = (11,)
CHECK_HOUR_UTC = 11
SPEC = {
    "name": "dp12j_r5c11_AE1_K-Ax0.984375",
    "compA": {
        "K": 11.2939,
        "kind": "board",
        "levels": [
            "side",
            "ss",
            "ss_posq"
        ]
    },
    "compB": {
        "K": 1.3183,
        "kind": "ssp",
        "levels": [
            "side",
            "ss",
            "ss_trq"
        ]
    },
    "wA": 0.49375,
    "third": {
        "kind": "none",
        "weight": 0.0
    },
    "mutation": "AE1:K-Ax0.984375 from dp12j_r3c04_AE1_K-Ax1.01667",
    "rule": {
        "mode": "cell4u",
        "action": "flip",
        "groups": [
            {
                "family": "bj3_dir_dommod3_dommod5_prevdir",
                "factors": [
                    "dir",
                    "dommod3",
                    "dommod5",
                    "prevdir"
                ],
                "cells": [
                    [
                        "BUY",
                        "2",
                        "2",
                        "0"
                    ]
                ]
            },
            {
                "family": "bj3_base_m15_ret16_m5_pos96_prevwin2",
                "factors": [
                    "base",
                    "m15_ret16",
                    "m5_pos96",
                    "prevwin2"
                ],
                "cells": [
                    [
                        "AUD",
                        "1",
                        "0",
                        "1"
                    ]
                ]
            },
            {
                "family": "bj3_base_isoparity_prevdir_prevquote2",
                "factors": [
                    "base",
                    "isoparity",
                    "prevdir",
                    "prevquote2"
                ],
                "cells": [
                    [
                        "USD",
                        "0",
                        "1",
                        "0"
                    ]
                ]
            },
            {
                "family": "bj3_h1_ret4_m5_pos32_m5_ret48_samesym3",
                "factors": [
                    "h1_ret4",
                    "m5_pos32",
                    "m5_ret48",
                    "samesym3"
                ],
                "cells": [
                    [
                        "1",
                        "1",
                        "0",
                        "0"
                    ]
                ]
            },
            {
                "family": "bj3_h1_trq_prevbase_prevwin2_wday",
                "factors": [
                    "h1_trq",
                    "prevbase",
                    "prevwin2",
                    "wday"
                ],
                "cells": [
                    [
                        "1",
                        "0",
                        "1",
                        "3"
                    ]
                ]
            }
        ]
    }
}
_TABLES_FILE = "cycle94u_tables.json"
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
    """The walked slot stream for cycle94u (see core.pc_score.PcForm).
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


def is_cycle94u_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLE94U_CHECK_HOURS and t.minute == 0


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
    """The delivered cycle94u stream."""
    return [dict(r) for r in _state().delivered]


def fetch_cycle94u_m15_frames(state=None):
    # Fetch THIS system's own SYMBOLS through the shared route
    # (same repair pattern as cycle94t: the legacy subset fetch
    # silently starved most symbols of M15 bars).
    return _engine.fetch_m15_frames(state=state, symbols=SYMBOLS)


def evaluate_cycle94u_signals(frames: dict,
                                 check_time_utc,
                                 m15_frames: dict | None = None):
    return panel_entries(frames, check_time_utc, m15_frames)


def select_cycle94u_entries(signals: pd.DataFrame,
                               open_symbols=()) -> pd.DataFrame:
    if signals is None or not len(signals):
        return signals
    return signals
