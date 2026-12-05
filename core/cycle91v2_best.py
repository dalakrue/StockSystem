# September install (combined main cycle91v2 -- ONE main cycle holding THREE
# sub-cycles, one per check time, NOT mixed: each sub-cycle works only
# at its own check time, with its own fitted memory (tables), its own
# walk ledger and its own trade design. They share only the calendar.
#
#   01:00 UTC -> cycle91v2_01 (sep01 r14c10_child; ledger data/walk_ledgers_new8/cycle91v2_01.json)
#   11:00 UTC -> cycle91v2_11 (sep11 r1_ssp_only; ledger data/walk_ledgers_new8/cycle91v2_11.json)
#   18:00 UTC -> cycle91v2_18 (sep18 r46c05_child; ledger data/walk_ledgers_new8/cycle91v2_18.json)
#
# All three sub-cycles: September only, Twelve Data basis, fixed
# TP 90 / SL 30 (RR 1:3), state at check -15 min, 1 pick per slot,
# open-trade lock per sub-cycle -- a symbol locked in one
# sub-cycle does NOT lock another's; they are separate cycles.
#
# *** KNOWN-LOSING SUB-CYCLE: cycle91v2_11 (sep11) had NO passer in
# 400 rounds; it is the Round-1 ssp-only candidate, UNSEEN 40.62% /
# net -35.4. Liam may rule NO SIGNAL for that slot instead. Built
# exactly as specified; nothing substituted.
#
# Eras: DISC Sep 2020-2022 / UNSEEN Sep 2023-2025. Replaces the old September main cycle91z.
"""Cycle cycle91v2 -- September combined main (cycle91v2_01, cycle91v2_11, cycle91v2_18 sub-cycles)."""

from __future__ import annotations

import pandas as pd

from core import cycle91v2_01_best as _H1
from core import cycle91v2_11_best as _H11
from core import cycle91v2_18_best as _H18

SYSTEM_NAME = "cycle91v2"
CYCLE91V2_CHECK_HOURS = (1, 11, 18)
CHECK_HOURS_UTC = CYCLE91V2_CHECK_HOURS
MAX_HOLD = 48
COST_PIPS = 2.5
TP_FRAC = 3.0  # RR 1:3 LAW: TP = 3 x SL
FIXED_SL = 30.0
FIXED_TP = TP_FRAC * FIXED_SL

SYMBOLS = _H1.SYMBOLS
SYM_IDX = _H1.SYM_IDX

_SUBS = {1: _H1, 11: _H11, 18: _H18}


def _hour_of(check_time_utc):
    T = int(pd.Timestamp(check_time_utc).timestamp())
    T -= T % 3600
    return T, pd.Timestamp(T, unit="s", tz="UTC").hour


class _CombinedForm:
    """The combined walked stream: one sub-form per check hour,
    each bound to its OWN ledger file and lock state. With
    path=None the sub-forms use their own default ledger paths
    (the cycle91v2_01, cycle91v2_11, cycle91v2_18 ledgers); with a path
    (the replay section's stateless temp state) each sub-form
    gets a derived temp path, so a stateless evaluation never
    touches a real ledger."""

    def __init__(self, path=None):
        self.path = path
        self._forms = {}
        for hour, mod in _SUBS.items():
            if path is None:
                self._forms[hour] = mod._Form()
            else:
                self._forms[hour] = mod._Form(
                    path=f"{path}.h{hour}")

    # -- merged read views (compare-to-past / ledger readers) --
    @property
    def delivered(self):
        out = []
        for hour in sorted(self._forms):
            out.extend(self._forms[hour].delivered)
        out.sort(key=lambda r: int(
            pd.Timestamp(r["entry_time"]).timestamp()))
        return out

    @property
    def processed(self):
        out = []
        for hour in sorted(self._forms):
            out.extend(self._forms[hour].processed)
        return out

    @property
    def open_until(self):
        merged = {}
        for form in self._forms.values():
            merged.update(form.open_until)
        return merged

    def _settle(self, m15_bars):
        for form in self._forms.values():
            form._settle(m15_bars)

    def save(self):
        for form in self._forms.values():
            form.save()

    def step(self, frames, check_time_utc, m15_frames,
             open_symbols=(), m5_frames=None):
        _T, hour = _hour_of(check_time_utc)
        form = self._forms.get(hour)
        if form is None:
            return []
        return form.step(frames, check_time_utc, m15_frames,
                         open_symbols, m5_frames)


_STATE = None


def _state():
    global _STATE
    if _STATE is None:
        _STATE = _CombinedForm()
    return _STATE


def load_state_form(path=None):
    if path is not None:
        return _CombinedForm(path=path)
    return _state()


def is_cycle91v2_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLE91V2_CHECK_HOURS and t.minute == 0


def _bars_from_frame(df):
    return _H1._bars_from_frame(df)


def slot_scores(m15_bars, T, locked=()):
    """Scored candidate rows for the slot at epoch T, routed to
    the sub-cycle that owns T's check hour (the replay section's
    runner-up read). Hours outside the three check times score
    nothing."""
    T = int(T)
    T -= T % 3600
    hour = pd.Timestamp(T, unit="s", tz="UTC").hour
    mod = _SUBS.get(hour)
    if mod is None:
        return []
    return mod.slot_scores(m15_bars, T, locked=locked)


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
    """The combined delivered stream (all three sub-cycles,
    in entry order)."""
    return [dict(r) for r in _state().delivered]


def fetch_cycle91v2_m15_frames(state=None):
    # The shared M15 route over THIS system's own SYMBOLS (the
    # sub-cycles share the symbol set and the fetch route; the
    # scoring and state stay separate per sub-cycle).
    return _H1.fetch_cycle91v2_01_m15_frames(state=state)


def evaluate_cycle91v2_signals(frames: dict,
                              check_time_utc,
                              m15_frames: dict | None = None):
    return panel_entries(frames, check_time_utc, m15_frames)


def select_cycle91v2_entries(signals: pd.DataFrame,
                            open_symbols=()) -> pd.DataFrame:
    if signals is None or not len(signals):
        return signals
    return signals
