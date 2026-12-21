# December B500 install (2026-12-21, explicit user install
# order): cycle94b500 = Dec500B Round B500 design, ML quant
# from scratch (no base cycle), ONE cycle all three check
# times 11/13/14 UTC (17:30/19:30/20:30 MMT), 20 broker
# symbols, TP110/SL36.6667 RR 1:3, 48h trading cap
# (576 M5 bars, Fri->Tue), cost 2.5, SL-first ties.
# Score: frozen logistic+GB-stump ML signals (FIT
# Dec2020-2024) compressed to 8 cols, elite weights,
# best BUY vs best SELL, dup3 sequential on the base pick
# (last-12 history, |days|<=3), then 149 mined layers in
# order (flip/sym/symf/redeal, redeal k = order[k]
# 0-indexed) with NO dup recheck -- exactly
# dec500b-shared/run_dec500b.py elite_detail/apply_layers.
#
# Measured (rounds walk): DISC 83.83% (223/266) net
# +10404.68, UNSEEN Dec2025 80.30% (53/66) net +1119.25,
# forward Dec2026 (to Dec15) 93.55% (29/31) net +1091.62.
# WARNINGS: overfit HIGH (ML + 500-round gate selection +
# 149 layers, selection-fitted); month-only LL 94.58%
# FAIL, pooled MC p=0.3757 FAIL -- both-tests target NOT
# met; forward is selection-shaped (forward was in the
# objective), WFA folds weak (18/66, 14/62, 14/62, 26/66);
# layers override dup3: 122/427 final picks repeat the
# same symbol+direction within 3 days, EURCHF SELL alone
# is 61/427 picks. Installed on explicit user order after
# warnings; replaces cycle94yfit10 December routing
# (94yfit10/94y kept in repo, no deletes).
#
# Frozen ML: deterministic retrain of build_signals(fit)
# reproduced dec500b-shared/signals.npy exactly
# (max abs diff 0.0, 17026x42); rung110 + pwin99 models,
# mu/sd, cell encodings, raw medians/stds and quintile
# bin thresholds are in cycle94b500_memory.json; elite
# weights + 149 layers in cycle94b500_trade_design.json.
# Feature formulas verbatim cap counterfactual builder
# via cycle94y _symbol_rows (M15 T-30m, M5 T-15m, H1
# T-2h; signal ready T-10m; M5 only, M15/H1 derived).
#
# REPLAY PROOF: install_dec500b_20261221/verify_install.py
# re-walks Dec 2020-2026 through this module on stored M5
# and must reproduce DISC 223/266, UNSEEN 53/66, forward
# 29/31 with exact nets before any push.
"""Cycle94b500 -- December main (Dec500B Round B500)."""
from __future__ import annotations
import datetime as _dt
import json
import os
import numpy as np
import pandas as pd
from core import cycle94y_best as _base

SYSTEM_NAME = "cycle94b500"
CYCLE94B500_CHECK_HOURS = (11, 13, 14)
CHECK_HOURS_UTC = CYCLE94B500_CHECK_HOURS
MAX_HOLD = 48
MAXHOLD_BARS = 192  # 48h on M15 (576 M5 bars trading cap)
COST_PIPS = 2.5
TP_FRAC = 3.0  # RR 1:3 LAW: TP = 3 x SL
FIXED_TP = 110.0
FIXED_SL = 110.0 / 3.0
SYMBOLS = _base.SYMBOLS
SYM_IDX = _base.SYM_IDX
_SLOT_NAME = _base._SLOT_NAME
_SLOT_OH = {"94u": 0, "94w": 1, "94x": 2}
_HERE = os.path.dirname(os.path.abspath(__file__))
_MEMORY = None
_DESIGN = None
_CAND_CACHE: dict = {}


def _load_json(name):
    with open(os.path.join(_HERE, name)) as fh:
        return json.load(fh)


def _memory():
    global _MEMORY
    if _MEMORY is None:
        _MEMORY = _load_json("cycle94b500_memory.json")
    return _MEMORY


def _design():
    global _DESIGN
    if _DESIGN is None:
        _DESIGN = _load_json("cycle94b500_trade_design.json")
    return _DESIGN


def _sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


def _model_prob(name, Xs):
    """Frozen logistic (+ GB stumps for win models), exactly
    run_dec500b.py build_signals: win = 0.5*log + 0.5*GB."""
    rec = _memory()["models"][name]
    p = _sigmoid(Xs @ np.array(rec["log_w"]) + rec["log_b"])
    if "gb_stumps" in rec:
        F = np.full(len(Xs), rec["gb_b"])
        for j, q, a, bb in rec["gb_stumps"]:
            F = F + np.where(Xs[:, j] <= q, a, bb)
        p = 0.5 * p + 0.5 * _sigmoid(F)
    return p


def _score_rows(rows):
    """Compress-8 score per candidate row (runner compress
    rung110 + elite weights, float32 as in the rounds)."""
    mem = _memory()
    feat = mem["feat"]
    X = np.array([[float(r[c]) for c in feat] for r in rows],
                 dtype=np.float64)
    X = np.nan_to_num(X, nan=0, posinf=0, neginf=0)
    oh = np.zeros((len(rows), 23))
    for i, r in enumerate(rows):
        oh[i, SYM_IDX[r["sym"]]] = 1
        oh[i, 20 + _SLOT_OH[r["slot"]]] = 1
    X = np.hstack([X, oh])
    Xs = np.clip((X - np.array(mem["mu"])) / np.array(mem["sd"]),
                 -6, 6)
    raw_cols = []
    for c in ("sret4", "sret16", "spos", "srsi", "sm5ret6",
              "sh1ret4"):
        spec = mem["raw"][c]
        v = np.nan_to_num(np.array([float(r[c]) for r in rows]))
        raw_cols.append(_sigmoid(np.clip(
            (v - spec["median"]) / (spec["std"] + 1e-9), -4, 4)))
    raw = np.array(raw_cols).T
    cell_cols = []
    for name, spec in mem["cells"].items():
        enc = spec["enc"]
        cell_cols.append(np.array([
            enc.get("|".join(str(r[c]) for c in spec["cols"]),
                    mem["cell_prior"]) for r in rows]))
    cell = np.array(cell_cols).T
    # cell order = runner cell_defs order; index 6 is
    # cell_sym_slot_side (compress F[:,36]).
    comp = np.column_stack([
        _model_prob("pwin110", Xs), _model_prob("ptp110", Xs),
        _model_prob("psl110", Xs), cell.mean(1), cell.max(1),
        raw.mean(1), _model_prob("pwin99", Xs), cell[:, 6],
    ]).astype(np.float32)
    w = np.array(_design()["elite_w"], dtype=np.float32)
    for r, c8 in zip(rows, comp):
        r["_comp8"] = c8
    return comp @ w


def _candidates(m5_bars, T):
    """Scored candidate rows for slot T, or None when no
    symbol is a candidate. All 20 symbol frames must be
    present (20-symbol gate); a symbol with no entry bar
    within 60 minutes or short history is not a candidate,
    exactly as the rounds counterfactual coverage dealt
    partial slots. Rows carry ci = side*20+sym_idx (runner
    candidate position), quintile bins and score."""
    hour = _dt.datetime.fromtimestamp(T, _dt.timezone.utc).hour
    slot_name = _SLOT_NAME.get(hour)
    if slot_name is None:
        return None
    date = _dt.datetime.fromtimestamp(T, _dt.timezone.utc).date()
    rows = []
    for sym in SYMBOLS:
        bars = (m5_bars or {}).get(sym)
        if bars is None:
            return None
        got = _base._symbol_rows(sym, bars, T, slot_name, date)
        if got is not None:
            rows.extend(got)
    if not rows:
        return None
    bins = _memory()["bins"]
    for r in rows:
        r["ci"] = r["side"] * 20 + SYM_IDX[r["sym"]]
        for name, spec in bins.items():
            r[name] = str(sum(1 for t in spec["thresholds"]
                              if float(r[spec["raw"]]) >= t))
    scores = _score_rows(rows)
    for r, s in zip(rows, scores):
        r["score"] = float(s)
    return rows


def _ci_scores(rows):
    """40-wide float32 score vector, missing candidates
    -1e9 (runner FT/mask semantics)."""
    scores = np.full(40, -1e9, dtype=np.float32)
    by_ci = {}
    for r in rows:
        scores[r["ci"]] = np.float32(r["score"])
        by_ci[r["ci"]] = r
    return scores, by_ci


def _walk_pick(rows, hist, date_ord):
    """Rounds walk for one slot (elite_detail + apply_layers
    verbatim): best BUY vs best SELL, dup3 sequential over
    [pick]+order against last-12 base-pick history, then
    149 layers in order with no dup recheck. hist is a list
    of (date_ordinal, ci) base picks in dealt order.
    Returns (chosen row, base ci, event or None). A layer
    targeting a missing candidate (never happened in the
    2020-2026 walk) keeps the current pick instead of
    dealing an unpriceable symbol -- documented deviation."""
    scores, by_ci = _ci_scores(rows)
    bi = int(np.argmax(scores[20:])) + 20
    si = int(np.argmax(scores[:20]))
    top = bi if scores[bi] >= scores[si] else si
    order = np.argsort(-scores)
    cands = [top] + [int(c) for c in order if c != top]
    base_ci = cands[0]
    for c in cands:
        if c not in by_ci:
            continue
        if any(hc == c and abs(date_ord - hd) <= 3
               for hd, hc in hist[-12:]):
            continue
        base_ci = c
        break
    pick = base_ci
    for layer in _design()["layers"]:
        row = by_ci.get(pick)
        if row is None:
            break
        if not all(str(row.get(k, "")) == str(v)
                   for k, v in layer["cell"].items()):
            continue
        act = layer["action"]
        if act == "flip":
            alt = (pick + 20) % 40
        elif act.startswith("symf"):
            alt = int(act[4:]) + (1 - (pick // 20)) * 20
        elif act.startswith("sym"):
            alt = int(act[3:]) + (pick // 20) * 20
        else:  # redeal k -> order[k], 0-indexed (runner)
            alt = int(order[int(act[-1])])
        if alt in by_ci:
            pick = alt
    chosen = by_ci[pick]
    event = None
    if pick != top:
        def lab(ci):
            return (f"{SYMBOLS[ci % 20]} "
                    f"{'BUY' if ci >= 20 else 'SELL'}")
        event = dict(blocked=lab(top), substituted=lab(pick),
                     base_pick=lab(base_ci),
                     dec500b_layers=True)
    return chosen, base_ci, event


def _state_path():
    base = os.path.dirname(_HERE)
    return os.path.join(base, "data", "walk_ledgers_new8",
                        f"{SYSTEM_NAME}.json")


class _Form:
    """Walked slot stream for cycle94b500. Own ledger
    (cycle94b500.json); dup3 history is the last-12 BASE
    picks (pre-layer), rebuilt from delivered rows'
    base_ci -- the rounds semantics. No seeding from the
    cycle94yfit10 ledger (different design/history); a
    temp-path form seeds read-only from the real B500
    ledger so stateless replay honours dup3."""

    def __init__(self, path=None):
        self.path = path or _state_path()
        self.delivered = []
        self.processed = []
        self.processed_T = []
        self.open_until = {}
        self._load(self.path)
        if path is not None and not self.delivered:
            real = _state_path()
            if os.path.abspath(real) != os.path.abspath(path):
                seeded = _Form.__new__(_Form)
                seeded.delivered = []
                seeded.processed = []
                seeded.processed_T = []
                seeded.open_until = {}
                seeded._load(real)
                self.delivered = seeded.delivered
                self.open_until = seeded.open_until

    def _load(self, path):
        if not path or not os.path.exists(path):
            return
        try:
            with open(path) as fh:
                d = json.load(fh)
        except Exception:
            return
        fill = d.get("fill", {})
        self.open_until = {k: int(v) for k, v in
                           fill.get("open_until", {}).items()}
        self.processed = d.get("processed", [])
        self.processed_T = [int(x) for x in
                            fill.get("processed_T", [])]
        out = []
        for r in d.get("delivered", []):
            r = dict(r)
            for k in ("check", "entry_time", "exit_time",
                      "entry_candle"):
                if r.get(k) is not None:
                    r[k] = pd.Timestamp(r[k])
            out.append(r)
        self.delivered = out

    def save(self):
        if not self.path:
            return
        os.makedirs(os.path.dirname(os.path.abspath(self.path)),
                    exist_ok=True)

        def ser(rows):
            out = []
            for r in rows:
                dd = dict(r)
                for k in ("check", "entry_time", "exit_time",
                          "entry_candle"):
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

    def _hist(self):
        hist = []
        for r in self.delivered:
            d = pd.Timestamp(r["entry_time"]).date().toordinal()
            ci = r.get("base_ci")
            if ci is None:
                ci = ((20 if r["direction"] == "BUY" else 0)
                      + SYM_IDX[r["symbol"]])
            hist.append((d, int(ci)))
        return hist

    def _settle(self, m5_bars):
        """Settle delivered picks from M5 bars in hand
        (TP110/SL36.6667/576-bar trading cap, SL-first,
        cost 2.5 -- build_outcomes semantics)."""
        if not m5_bars:
            return
        for r in self.delivered:
            if r.get("net_pips") is not None:
                continue
            bars = m5_bars.get(r["symbol"])
            if bars is None:
                continue
            ts, _o, h, l, c = bars
            T = int(pd.Timestamp(r["entry_time"]).timestamp())
            ei = int(np.searchsorted(ts, T, side="left"))
            if ei >= len(ts):
                continue
            if ts[ei] != T and not (ei > 0
                                    and T - ts[ei - 1] <= 3600):
                continue
            entry = float(r["entry_px"])
            p = _base._pip(r["symbol"])
            sgn = 1 if r["direction"] == "BUY" else -1
            fwd_h = h[ei:ei + 576]
            fwd_l = l[ei:ei + 576]
            if sgn > 0:
                fav = (fwd_h - entry) / p
                adv = (entry - fwd_l) / p
            else:
                fav = (entry - fwd_l) / p
                adv = (fwd_h - entry) / p
            if not len(fav):
                continue
            cmf = np.maximum.accumulate(fav)
            cma = np.maximum.accumulate(adv)
            i_tp = int(np.searchsorted(cmf, FIXED_TP,
                                       side="left"))
            i_sl = int(np.searchsorted(cma, FIXED_SL,
                                       side="left"))
            n = len(fav)

            def exit_ts(idx):
                return pd.Timestamp(_dt.datetime.fromtimestamp(
                    int(ts[ei + idx]) + 300,
                    _dt.timezone.utc).replace(tzinfo=None))

            if i_sl < n and i_sl <= i_tp:
                r["net_pips"] = -FIXED_SL - COST_PIPS
                r["exit_time"] = exit_ts(i_sl)
            elif i_tp < n and i_tp < i_sl:
                r["net_pips"] = FIXED_TP - COST_PIPS
                r["exit_time"] = exit_ts(i_tp)
            elif n >= 576:
                capfav = sgn * (float(c[ei + 575]) - entry) / p
                r["net_pips"] = float(capfav - COST_PIPS)
                r["exit_time"] = exit_ts(575)
        latest = {}
        for r in self.delivered:
            if r.get("net_pips") is not None:
                latest[r["symbol"]] = int(
                    pd.Timestamp(r["exit_time"]).timestamp())
            else:
                latest[r["symbol"]] = 2 ** 40
        self.open_until = latest

    def step(self, frames, check_time_utc, m15_frames=None,
             open_symbols=(), m5_frames=None):
        chk = pd.Timestamp(check_time_utc)
        T = int(chk.timestamp())
        T -= T % 3600
        hour = _dt.datetime.fromtimestamp(T, _dt.timezone.utc).hour
        if hour not in _SLOT_NAME:
            return []
        if T in self.processed_T or str(chk) in self.processed:
            return [r for r in self.delivered
                    if int(pd.Timestamp(r["entry_time"])
                           .timestamp()) == T]
        m5_bars = _base._m5_bars_from(frames, m5_frames)
        if m5_bars is None:
            return []
        self._settle(m5_bars)
        rows = _candidates(m5_bars, T)
        if rows is None:
            return []
        date_ord = _dt.datetime.fromtimestamp(
            T, _dt.timezone.utc).date().toordinal()
        for r in rows:
            r["_date_ord"] = date_ord
        _CAND_CACHE[T] = rows
        chosen, base_ci, event = _walk_pick(rows, self._hist(),
                                            date_ord)
        entry_candle = pd.Timestamp(_dt.datetime.fromtimestamp(
            T, _dt.timezone.utc).replace(tzinfo=None))
        dd = {"check": chk, "symbol": chosen["sym"],
              "direction": "BUY" if chosen["side"] == 1
              else "SELL",
              "entry_candle": entry_candle,
              "entry_time": entry_candle,
              "entry_px": float(chosen["entry"]),
              "tp_pips": float(FIXED_TP),
              "sl_pips": float(FIXED_SL),
              "exit_time": entry_candle
              + pd.Timedelta(hours=MAX_HOLD),
              "dist": float(FIXED_SL),
              "layer": "score:cycle94b500_dec500b_b500",
              "system": SYSTEM_NAME,
              "slot": chosen["slot"],
              "score": float(chosen["score"]),
              "base_ci": int(base_ci),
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


def is_cycle94b500_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLE94B500_CHECK_HOURS and t.minute == 0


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
    out = form.step(frames, check_time_utc, m15_frames,
                    open_symbols, m5_frames)
    if isinstance(out, pd.DataFrame):
        return out
    if not out:
        return pd.DataFrame()
    return pd.DataFrame(out)


def walk_ledger():
    return [dict(r) for r in _state().delivered]


def fetch_cycle94b500_m15_frames(state=None):
    from core.pc_score import fetch_m15_frames
    return fetch_m15_frames(state=state, symbols=SYMBOLS)


def evaluate_cycle94b500_signals(frames: dict, check_time_utc,
                                m15_frames: dict | None = None):
    return panel_entries(frames, check_time_utc, m15_frames)


def select_cycle94b500_entries(signals: pd.DataFrame,
                               open_symbols=()) -> pd.DataFrame:
    if signals is None or not len(signals):
        return signals
    return signals
