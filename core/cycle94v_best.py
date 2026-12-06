# December install (2026-12-04, user order 2026-12-04 19:11 MMT):
# December's main system is now the COMBINED cycle94v -- ONE main
# cycle holding THREE sub-cycles, one per check time, NOT mixed:
# each sub-cycle works only at its own check time, with its own
# fitted memory (tables), its own walk ledger and its own trade
# design. They share only the calendar.
#
#   17:30 MMT (11:00 UTC) -> cycle94u (s191_c10, series-3 best;
#       dp8_r9c08 board K12 blended 0.5 with ssp K1.5, rule ninth_flip dir_dommod7 [1,3];
#       ledger data/walk_ledgers_new8/cycle94u.json, carried over
#       unchanged from the 2026-12-04 94u install)
#   19:30 MMT (13:00 UTC) -> cycle94w (u39_c11, dedicated 19:30
#       programme rounds5_1930 best; tab ssp_phase K3 pwin;
#       ledger data/walk_ledgers_new8/cycle94w.json)
#   20:30 MMT (14:00 UTC) -> cycle94x (v39_c02, dedicated 20:30
#       programme rounds6_2030 best; tab shape_patx K15 pwin;
#       ledger data/walk_ledgers_new8/cycle94x.json)
#
# All three sub-cycles: December only, Twelve Data basis, fixed
# TP 90 / SL 30 (RR 1:3), state at check -15 min, 1 pick per slot,
# open-trade lock per sub-cycle -- a symbol locked in one
# sub-cycle does NOT lock another's; they are separate cycles.
# (r1_c09 is NOT part of this main: it is one mixed 3-slot cycle,
# the design the user's one-cycle-one-check-time law retired.)
#
# REPLAY PROOFS (verify-by-replay): each sub-cycle's app form
# reproduces its programme walk over Dec 2020-2025 pick-for-pick,
# 131/131 (94u: install_94u_20261204/; 94w + 94x:
# install_94v_20261204/REPLAY_PROOF.md).
"""Cycle94v -- December combined main (94u + 94w + 94x sub-cycles)."""

from __future__ import annotations

import pandas as pd

from core import cycle94u_best as _U
from core import cycle94w_best as _W
from core import cycle94x_best as _X

SYSTEM_NAME = "cycle94v"
CYCLE94V_CHECK_HOURS = (11, 13, 14)
CHECK_HOURS_UTC = CYCLE94V_CHECK_HOURS
MAX_HOLD = 48
COST_PIPS = 2.5
TP_FRAC = 3.0  # RR 1:3 LAW: TP = 3 x SL
FIXED_SL = 30.0
FIXED_TP = TP_FRAC * FIXED_SL

SYMBOLS = _U.SYMBOLS
SYM_IDX = _U.SYM_IDX

_SUBS = {11: _U, 13: _W, 14: _X}


def _hour_of(check_time_utc):
    T = int(pd.Timestamp(check_time_utc).timestamp())
    T -= T % 3600
    return T, pd.Timestamp(T, unit="s", tz="UTC").hour


class _CombinedForm:
    """The combined walked stream: one sub-form per check hour,
    each bound to its OWN ledger file and lock state. With
    path=None the sub-forms use their own default ledger paths
    (the carried 94u ledger + the 94w / 94x ledgers); with a path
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


def is_cycle94v_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLE94V_CHECK_HOURS and t.minute == 0


def _bars_from_frame(df):
    return _U._bars_from_frame(df)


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


def fetch_cycle94v_m15_frames(state=None):
    # The shared M15 route over THIS system's own SYMBOLS (the
    # sub-cycles share the symbol set and the fetch route; the
    # scoring and state stay separate per sub-cycle).
    return _U.fetch_cycle94u_m15_frames(state=state)


def evaluate_cycle94v_signals(frames: dict,
                              check_time_utc,
                              m15_frames: dict | None = None):
    return panel_entries(frames, check_time_utc, m15_frames)


def select_cycle94v_entries(signals: pd.DataFrame,
                            open_symbols=()) -> pd.DataFrame:
    if signals is None or not len(signals):
        return signals
    return signals
