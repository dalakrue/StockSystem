# April install (combined main cycle87v -- ONE main cycle holding THREE
# sub-cycles, one per check time, NOT mixed: each sub-cycle works only
# at its own check time, with its own fitted memory (tables), its own
# walk ledger and its own trade design. They share only the calendar.
#
#   16:00 UTC -> cycle87v_16 (r65c09_G2_gate_sswday_apr16, round 65;
#       board K3.375 [side,ss,ss_trq_posq] blended 0.35 with ssp
#       K6.733125 [side,ss,ss_week], third pos w0.05, PLUS the Batch-E
#       G2 admission gate ss_wday thr 0.6 min_n 8 -- 1/280 cells
#       admitted (AUDCAD BUY Monday); DISC 86.15% / +2,372.5,
#       UNSEEN 54.69% / +749.6; ledger
#       data/walk_ledgers_new8/cycle87v_16.json)
#   17:00 UTC -> cycle87v_17 (r23c01_child, round 23; DISC 67.69% /
#       +1,411.0, UNSEEN 48.44% / +647.4; ledger
#       data/walk_ledgers_new8/cycle87v_17.json)
#   18:00 UTC -> cycle87v_18 (r19c01_child, round 19; DISC 63.08% /
#       +1,474.0, UNSEEN 51.56% / +909.0; ledger
#       data/walk_ledgers_new8/cycle87v_18.json)
#
# All three sub-cycles: April only, Twelve Data basis, fixed
# TP 90 / SL 30 (RR 1:3), state at check -15 min, 1 pick per slot,
# open-trade lock per sub-cycle -- a symbol locked in one
# sub-cycle does NOT lock another's; they are separate cycles.
#
# REPLAY PROOFS (verify-by-replay): each sub-cycle's app form
# reproduces its programme walk over Apr 2020-2025: 87v_16 DISC 46/65
# exact + 19 net-only cap-vs-cap mismatches (all individually
# explained), UNSEEN 62/64 exact + 2 net-only cap-vs-cap mismatches
# (explained); 87v_17 DISC 52/65 + 13, UNSEEN 61/64 + 3; 87v_18 DISC
# 51/65 + 14, UNSEEN 64/64. Zero pick/side/entry_px/score/swapped/
# exit-epoch differences anywhere. See REPORT_APR.md and
# explain_cycle87v_*.txt.
"""Cycle87v -- April combined main (87v_16 + 87v_17 + 87v_18 sub-cycles)."""


from __future__ import annotations

import pandas as pd

from core import cycle87v_16_best as _S16
from core import cycle87v_17_best as _S17
from core import cycle87v_18_best as _S18

SYSTEM_NAME = "cycle87v"
CYCLE87V_CHECK_HOURS = (16, 17, 18)
CHECK_HOURS_UTC = CYCLE87V_CHECK_HOURS
MAX_HOLD = 48
COST_PIPS = 2.5
TP_FRAC = 3.0  # RR 1:3 LAW: TP = 3 x SL
FIXED_SL = 30.0
FIXED_TP = TP_FRAC * FIXED_SL

SYMBOLS = _S16.SYMBOLS
SYM_IDX = _S16.SYM_IDX

_SUBS = {16: _S16, 17: _S17, 18: _S18}


def _hour_of(check_time_utc):
    T = int(pd.Timestamp(check_time_utc).timestamp())
    T -= T % 3600
    return T, pd.Timestamp(T, unit="s", tz="UTC").hour


class _CombinedForm:
    """The combined walked stream: one sub-form per check hour,
    each bound to its OWN ledger file and lock state. With
    path=None the sub-forms use their own default ledger paths
    (the per-hour sub-cycle ledgers); with a path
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


def is_cycle87v_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLE87V_CHECK_HOURS and t.minute == 0


def _bars_from_frame(df):
    return _S16._bars_from_frame(df)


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


def fetch_cycle87v_m15_frames(state=None):
    # The shared M15 route over THIS system's own SYMBOLS (the
    # sub-cycles share the symbol set and the fetch route; the
    # scoring and state stay separate per sub-cycle).
    return _S16.fetch_cycle87v_16_m15_frames(state=state)


def evaluate_cycle87v_signals(frames: dict,
                              check_time_utc,
                              m15_frames: dict | None = None):
    return panel_entries(frames, check_time_utc, m15_frames)


def select_cycle87v_entries(signals: pd.DataFrame,
                            open_symbols=()) -> pd.DataFrame:
    if signals is None or not len(signals):
        return signals
    return signals
