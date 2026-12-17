# December IMPROVED main install (2026-12-17, Liam confirmed
# 3:13 PM MMT exact scope: install improved Dec as main,
# today prechecks use it): cycle94yfit10 = cycle94y
# (Dec50B Round 4, kept in repo, no deletes) + 3 stack
# layers from DEC94Y_FIT10 programme (R2/R4/R5 fields),
# applied exactly as dec94y-fit10/verify.py apply_stack.
# ONE cycle all three check times 11/13/14 UTC
# (5:30/7:30/8:30 PM MMT), 20 broker symbols, score 40
# candidates best enters, dup3 check rule, TP99/SL33
# RR 1:3, exits TP/SL/48h-CAP, cost 2.5.
#
# Measured cap law (fresh re-walk): DISC 93.98% (250/266),
# UNSEEN Dec 2025 95.45% (63/66), month-only 2-loss
# 12.09%, same-day 66.67% (WORSE than base 33.33%),
# robustness PASS / overfit NOT HIGH for the 3 layers,
# base cycle94y overfit HIGH. Target UNSEEN>=85 +
# (month-only<30 OR same-day<30) PASS; ALL3 FAIL
# (same-day worsened). NO-CAP TP/SL-only diagnostic:
# DISC 63.16% (168/266), UNSEEN 53.03% (35/66) -- the
# headline numbers are 48h-cap law, NOT TP/SL-only.
# Proxy/unvalidated, selection-multiplicity warning.
# Installed on Liam's explicit order after warnings.
"""Cycle94yfit10 -- December main (cycle94y + FIT10 stack)."""
from __future__ import annotations
import datetime as _dt
import json
import os
import numpy as np
import pandas as pd
from core import cycle94y_best as _base

SYSTEM_NAME = "cycle94yfit10"
CYCLE94YFIT10_CHECK_HOURS = (11, 13, 14)
CHECK_HOURS_UTC = CYCLE94YFIT10_CHECK_HOURS
MAX_HOLD = _base.MAX_HOLD
MAXHOLD_BARS = _base.MAXHOLD_BARS
COST_PIPS = _base.COST_PIPS
TP_FRAC = _base.TP_FRAC
FIXED_SL = _base.FIXED_SL
FIXED_TP = _base.FIXED_TP
SYMBOLS = _base.SYMBOLS
SYM_IDX = _base.SYM_IDX
_HERE = os.path.dirname(os.path.abspath(__file__))
_STACK = None
_CAND_CACHE: dict = {}

def _stack():
    global _STACK
    if _STACK is None:
        with open(os.path.join(_HERE, "cycle94yfit10_trade_design.json")) as fh:
            _STACK = json.load(fh)["stack_layers"]
    return _STACK

# Scorer/formulas are cycle94y's, unchanged.
_candidates = _base._candidates
_ranked = _base._ranked
_walk_pick = _base._walk_pick

def apply_stack(rows, ranked, chosen, delivered, date_ord):
    """Exactly dec94y-fit10/verify.py apply_stack."""
    for rank, idx in enumerate(ranked):
        rows[idx]['scoreq'] = min(4, int(rank / 8))
    def clean(r):
        ls = delivered.get((r['sym'], r['side']))
        return ls is None or not (0 <= date_ord - ls <= 3)
    for layer in _stack():
        if not all(str(chosen.get(k)) == str(v) for k, v in layer['cell'].items()):
            continue
        by = {(r['sym'], r['side']): r for r in rows}
        act = layer['action']
        if act == 'flip':
            alt = by.get((chosen['sym'], 1 - chosen['side']))
            if alt is not None and clean(alt):
                chosen = alt
        elif act.startswith('redeal'):
            depth = int(act[-1]) if act[-1].isdigit() else 1
            seen = 0
            for i in ranked:
                r = rows[int(i)]
                if (r['sym'], r['side']) != (chosen['sym'], chosen['side']) and clean(r):
                    seen += 1
                    if seen == depth:
                        chosen = r
                        break
        elif act == 'fixedalt':
            alt = by.get((layer['alt_sym'], layer['alt_side']))
            if alt is not None and clean(alt):
                chosen = alt
    return chosen

def _state_path():
    base = os.path.dirname(_HERE)
    return os.path.join(base, "data", "walk_ledgers_new8", f"{SYSTEM_NAME}.json")

class _Form(_base._Form):
    """cycle94y form + FIT10 stack after the base walk pick.
    Own ledger (cycle94yfit10.json); an empty ledger seeds
    dup3 history read-only from the cycle94y ledger so
    December delivered picks still honour the 3-day rule."""
    def __init__(self, path=None):
        self.path = path or _state_path()
        self.delivered = []
        self.processed = []
        self.processed_T = []
        self.open_until = {}
        self._load(self.path)
        if not self.delivered:
            real = _base._state_path()
            if os.path.abspath(real) != os.path.abspath(self.path):
                seeded = _base._Form.__new__(_base._Form)
                seeded.delivered = []
                seeded.processed = []
                seeded.processed_T = []
                seeded.open_until = {}
                seeded._load(real)
                self.delivered = seeded.delivered
                self.open_until = seeded.open_until
    def save(self):
        if not self.path:
            return
        os.makedirs(os.path.dirname(os.path.abspath(self.path)), exist_ok=True)
        def ser(rows):
            out = []
            for r in rows:
                dd = dict(r)
                for k in ("check", "entry_time", "exit_time", "entry_candle"):
                    if dd.get(k) is not None:
                        dd[k] = pd.Timestamp(dd[k]).isoformat()
                out.append(dd)
            return out
        with open(self.path, "w") as fh:
            json.dump({"system": SYSTEM_NAME,
                       "fill": {"open_until": self.open_until,
                                "processed_T": self.processed_T,
                                "prev_pick": None},
                       "delivered": ser(self.delivered),
                       "processed": self.processed}, fh)
    def step(self, frames, check_time_utc, m15_frames=None,
             open_symbols=(), m5_frames=None):
        chk = pd.Timestamp(check_time_utc)
        T = int(chk.timestamp())
        T -= T % 3600
        hour = _dt.datetime.fromtimestamp(T, _dt.timezone.utc).hour
        if hour not in _base._SLOT_NAME:
            return []
        if T in self.processed_T or str(chk) in self.processed:
            return [r for r in self.delivered
                    if int(pd.Timestamp(r["entry_time"]).timestamp()) == T]
        m5_bars = _base._m5_bars_from(frames, m5_frames)
        if m5_bars is None:
            return []
        self._settle(m5_bars)
        _base._SCORE_CACHE.clear()  # id(rows) cache: never reuse across slots
        rows = _candidates(m5_bars, T)
        if rows is None:
            return []
        date_ord = _dt.datetime.fromtimestamp(T, _dt.timezone.utc).date().toordinal()
        for r in rows:
            r["_date_ord"] = date_ord
        ranked = _ranked(rows)
        _CAND_CACHE[T] = rows
        delivered_dates = self._delivered_dates()
        chosen, event = _walk_pick(rows, ranked, delivered_dates)
        base_pick = chosen
        chosen = apply_stack(rows, ranked, chosen, delivered_dates, date_ord)
        if (chosen["sym"], chosen["side"]) != (base_pick["sym"], base_pick["side"]):
            event = dict(
                blocked=f"{base_pick['sym']} {'BUY' if base_pick['side'] == 1 else 'SELL'}",
                substituted=f"{chosen['sym']} {'BUY' if chosen['side'] == 1 else 'SELL'}",
                fit10_stack=True)
        entry_candle = pd.Timestamp(
            _dt.datetime.fromtimestamp(T, _dt.timezone.utc).replace(tzinfo=None))
        dd = {"check": chk, "symbol": chosen["sym"],
              "direction": "BUY" if chosen["side"] == 1 else "SELL",
              "entry_candle": entry_candle,
              "entry_time": entry_candle,
              "entry_px": float(chosen["entry"]),
              "tp_pips": float(FIXED_TP),
              "sl_pips": float(FIXED_SL),
              "exit_time": entry_candle + pd.Timedelta(hours=MAX_HOLD),
              "dist": float(FIXED_SL),
              "layer": "score:cycle94yfit10_dec94y_fit10_stack3",
              "system": SYSTEM_NAME,
              "slot": chosen["slot"],
              "score": float(chosen["score"]),
              "swapped": bool(event),
              "check_event": event,
              "net_pips": None}
        self.delivered.append(dd)
        self.open_until[chosen["sym"]] = T + MAX_HOLD * 3600
        self.processed.append(str(chk))
        self.processed_T.append(T)
        self.save()
        return [dd]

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

def is_cycle94yfit10_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLE94YFIT10_CHECK_HOURS and t.minute == 0

def slot_scores(m15_bars, T, locked=(), m5_bars=None):
    T = int(T)
    T -= T % 3600
    rows = _CAND_CACHE.get(T)
    if rows is None and m5_bars:
        rows = _candidates(m5_bars, T)
        if rows is not None:
            _CAND_CACHE[T] = rows
    if not rows:
        return []
    return [{"sym": r["sym"],
             "side": 1 if r["side"] == 1 else -1,
             "side01": r["side"],
             "score": float(r["score"]),
             "entry_px": float(r["entry"]),
             "pos": float(r["pos"])} for r in rows]

def panel_entries(frames: dict, check_time_utc,
                  m15_frames: dict | None = None,
                  open_symbols=(),
                  m5_frames: dict | None = None) -> pd.DataFrame:
    form = _state()
    out = form.step(frames, check_time_utc, m15_frames, open_symbols, m5_frames)
    if isinstance(out, pd.DataFrame):
        return out
    if not out:
        return pd.DataFrame()
    return pd.DataFrame(out)

def walk_ledger():
    return [dict(r) for r in _state().delivered]

def fetch_cycle94yfit10_m15_frames(state=None):
    from core.pc_score import fetch_m15_frames
    return fetch_m15_frames(state=state, symbols=SYMBOLS)

def evaluate_cycle94yfit10_signals(frames: dict, check_time_utc,
                                   m15_frames: dict | None = None):
    return panel_entries(frames, check_time_utc, m15_frames)

def select_cycle94yfit10_entries(signals: pd.DataFrame,
                                 open_symbols=()) -> pd.DataFrame:
    if signals is None or not len(signals):
        return signals
    return signals
