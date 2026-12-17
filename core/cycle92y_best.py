# October install (2026-12-17, user order 2026-12-17 10:22 MMT):
# October's main system is now cycle92y -- the Oct50B Round 38
# design, ONE cycle serving all three check times
# (15:00 / 17:00 / 18:00 UTC = 21:30 / 23:30 / 00:30 MMT),
# replacing the cycle92v combined main (92v_15/17/18 sub-cycles
# and cycle92l kept in repo, no longer October's routing).
# Slot assumption plainly: the filed STEP1_OCT card states no
# slots; 15/17/18 UTC is assumed from the old registry
# cycle92l, exactly as the rounds ran.
#
# Design (core/cycle92y_trade_design.json = cycle + trade
# design; core/cycle92y_memory.json = frozen memory):
# score = rank(rank(-spos) + rank(-rng_ratio)) + 0.5*deep*4
# over 40 candidates (20 broker symbols x BUY/SELL), rank =
# argsort(argsort)/39 in float32, candidate order
# sym_i*2+side_i (BUY side_i=0); deep = mean of 12 frozen
# memory spec tables (FIT Oct 2020-2024, rung99, k=1) plus
# frozen quintile bin edges. Then 93 overlay layers in order
# (52 flip, 41 redeal) transform each ranked candidate, and
# the first transformed candidate clean under the
# same-symbol-same-day block + dup3 rule (no duplicate
# symbol+direction within 3 calendar days) enters; fallback
# is the transformed top. Fixed TP 99 / SL 33 (RR 1:3),
# exits TP/SL/48h-cap, cost 2.5, SL-first.
#
# Measured (rounds walk, cap law): DISC 84.31% (215/255),
# UNSEEN Oct 2025 91.30% (63/69) TARGET MET, pooled 2-loss
# 7.41%, Monte Carlo PASS p=0.0110, UNSEEN-only 2-loss
# 0.00%. Overfit HIGH (93 FIT-mined layers + deep FIT memory
# + UNSEEN gate selection); CUR Oct 2026 26/66, net +206.1
# -- weak win rate out-of-sample. Installed on the user's
# explicit order after those warnings.
#
# Feature state (signal-ready law, verbatim counterfactual
# builder): M15 bar starting T-30m (closes T-15m), M5 bar
# starting T-15m (closes T-10m -- the signal is ready exactly
# 10 minutes before entry), H1 bar starting T-2h. M5 only;
# M15/H1 derived locally from M5 (3x / 12x), never fetched.
# Entry price: M5 open at T when that bar is in hand
# (check/replay after the slot), else the last M5 close
# (price at T-10m, precheck).
#
# REPLAY PROOF: install_oct50b_r38_20261217/verify_install.py
# re-walks Oct 2020-2026 through this module on stored M5 and
# must reproduce the Round 38 picks 459/459 with DISC
# 215/255, UNSEEN 63/69, pooled 2-loss 7.41% before any push.
"""Cycle92y -- October main (Oct50B Round 38 design)."""

from __future__ import annotations

import datetime as _dt
import json
import os

import numpy as np
import pandas as pd

SYSTEM_NAME = "cycle92y"
CYCLE92Y_CHECK_HOURS = (15, 17, 18)
CHECK_HOURS_UTC = CYCLE92Y_CHECK_HOURS
MAX_HOLD = 48
MAXHOLD_BARS = 192  # 48h on M15
COST_PIPS = 2.5
TP_FRAC = 3.0  # RR 1:3 LAW: TP = 3 x SL
FIXED_SL = 33.0
FIXED_TP = 99.0

SYMBOLS = ["AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD",
           "CHFJPY", "EURAUD", "EURCAD", "EURCHF", "EURGBP",
           "EURJPY", "EURNZD", "EURUSD", "GBPJPY", "GBPUSD",
           "NZDCAD", "NZDUSD", "USDCAD", "USDCHF", "USDJPY"]
SYM_IDX = {s: i for i, s in enumerate(SYMBOLS)}
_SLOT_NAME = {15: "92a", 17: "92b", 18: "92c"}
_SLOT_I = {15: 0, 17: 1, 18: 2}
_CCY_BASE = {c: i for i, c in enumerate(
    ["AUD", "CHF", "EUR", "GBP", "NZD", "USD"])}
_CCY_QUOTE = {c: i for i, c in enumerate(
    ["AUD", "CAD", "CHF", "GBP", "JPY", "NZD", "USD"])}

_HERE = os.path.dirname(os.path.abspath(__file__))
_DESIGN = None
_MEMORY = None
_CAND_CACHE: dict = {}


def _load_json(name):
    with open(os.path.join(_HERE, name)) as fh:
        return json.load(fh)


def _design():
    global _DESIGN
    if _DESIGN is None:
        _DESIGN = _load_json("cycle92y_trade_design.json")
    return _DESIGN


def _memory():
    global _MEMORY
    if _MEMORY is None:
        _MEMORY = _load_json("cycle92y_memory.json")
    return _MEMORY


def _pip(sym):
    return 0.01 if sym.endswith("JPY") else 0.0001


def _bars_from_frame(df):
    from core.pc_score import _bars_from_frame as _bf
    return _bf(df)


def _derive(ts, o, h, l, c, minutes):
    """Clock-aligned aggregation of M5 bars (verbatim rounds
    counterfactual builder): bucket open first, high max,
    low min, close last; partial buckets kept."""
    width = minutes * 60
    bucket = ts // width
    idx = np.flatnonzero(np.r_[True, bucket[1:] != bucket[:-1]])
    bc = np.empty(len(idx))
    bc[:-1] = c[idx[1:] - 1]
    bc[-1] = c[-1]
    return (bucket[idx] * width, o[idx],
            np.maximum.reduceat(h, idx),
            np.minimum.reduceat(l, idx), bc)


def _bin(name, x):
    """Frozen quintile bin (runner qcut label rule:
    searchsorted(inner edges, x, side='left')). 1e-9
    tolerance: the runner binned CSV-rounded feature values,
    so a raw app value a few ulp above an edge (pip-grid
    values cannot genuinely sit within 1e-9 of an edge)
    belongs to the lower bin, as in the rounds."""
    edges = _memory()["bins"][name]["edges"]
    return int(np.searchsorted(edges[1:-1], x - 1e-9,
                               side="left"))


def _symbol_rows(sym, bars, T, slot_name, date):
    """The 2 candidate rows (BUY side=1, SELL side=0) for one
    symbol at slot epoch T, or None when history is short
    (builder coverage rule: M15 index >= 64, M5 >= 12,
    H1 >= 8) or no entry bar within 60 minutes. Feature
    formulas verbatim build_oct_counterfactuals."""
    ts, o, h, l, c = bars
    if ts is None or not len(ts):
        return None
    lo = int(np.searchsorted(ts, T - 10 * 86400, side="left"))
    hi_w = int(np.searchsorted(ts, T + 3600, side="right"))
    ts, o, h, l, c = ts[lo:hi_w], o[lo:hi_w], h[lo:hi_w], \
        l[lo:hi_w], c[lo:hi_w]
    if not len(ts):
        return None
    m15 = _derive(ts, o, h, l, c, 15)
    h1 = _derive(ts, o, h, l, c, 60)
    m15_ts, m15_o, m15_h, m15_l, m15_c = m15
    h1_ts, _h1_o, _h1_h, _h1_l, h1_c = h1
    mi = int(np.searchsorted(m15_ts, T - 1800, side="right")) - 1
    m5i = int(np.searchsorted(ts, T - 900, side="right")) - 1
    hi = int(np.searchsorted(h1_ts, T - 7200, side="right")) - 1
    if mi < 64 or m5i < 12 or hi < 8:
        return None
    p = _pip(sym)
    ei = int(np.searchsorted(ts, T, side="left"))
    if ei < len(ts) and ts[ei] == T:
        entry = float(o[ei])
        entry_exact = True
    elif ei > 0 and T - ts[ei - 1] <= 3600:
        entry = float(c[m5i])
        entry_exact = False
    else:
        return None

    def R(arr, i, k):
        return float((arr[i] - arr[i - k]) / p)

    ret = {k: R(m15_c, mi, k) for k in (1, 2, 4, 8, 16, 32, 64)}
    rng = {k: float((m15_h[mi - k + 1:mi + 1].max()
                     - m15_l[mi - k + 1:mi + 1].min()) / p)
           for k in (8, 16, 32, 64)}
    lo32 = m15_l[mi - 31:mi + 1].min()
    hi32 = m15_h[mi - 31:mi + 1].max()
    pos = float((m15_c[mi] - lo32) / (rng[32] * p)) \
        if rng[32] > 0 else .5
    lo64 = m15_l[mi - 63:mi + 1].min()
    pos64 = float((m15_c[mi] - lo64) / (rng[64] * p)) \
        if rng[64] > 0 else .5
    atr14 = float(np.mean(m15_h[mi - 13:mi + 1]
                          - m15_l[mi - 13:mi + 1]) / p)
    body = float((m15_c[mi] - m15_o[mi]) / p)
    crange = float((m15_h[mi] - m15_l[mi]) / p)
    diffs = np.diff(m15_c[mi - 14:mi + 1]) / p
    gains = diffs[diffs > 0].sum()
    losses = -diffs[diffs < 0].sum()
    rsi = float(100 * gains / (gains + losses)) \
        if gains + losses > 0 else 50.0
    m5ret = {k: R(c, m5i, k) for k in (2, 6, 12)}
    h1ret = {k: R(h1_c, hi, k) for k in (1, 4, 8)}
    hour = _dt.datetime.fromtimestamp(T, _dt.timezone.utc).hour
    base = dict(
        slot=slot_name, sym=sym, sym_i=SYM_IDX[sym],
        slot_i=_SLOT_I[hour], dom=date.day,
        phase=min((date.day - 1) // 10, 2), wday=date.weekday(),
        week=(date.day - 1) // 7, entry=entry,
        entry_exact=entry_exact,
        ret1=ret[1], ret2=ret[2], ret4=ret[4], ret8=ret[8],
        ret16=ret[16], ret32=ret[32], ret64=ret[64],
        pos=pos, pos64=pos64, rng8=rng[8], rng16=rng[16],
        rng32=rng[32], rng64=rng[64],
        rng_ratio=rng[8] / rng[32] if rng[32] > 0 else 0,
        rng_ratio16=rng[16] / rng[64] if rng[64] > 0 else 0,
        atr14=atr14, body=body, crange=crange, rsi=rsi,
        m5ret2=m5ret[2], m5ret6=m5ret[6], m5ret12=m5ret[12],
        h1ret1=h1ret[1], h1ret4=h1ret[4], h1ret8=h1ret[8],
        dist_hi32=float((hi32 - m15_c[mi]) / p),
        dist_lo32=float((m15_c[mi] - lo32) / p),
        ccy_base=_CCY_BASE[sym[:3]],
        ccy_quote=_CCY_QUOTE[sym[3:]],
        jpy=int(sym.endswith("JPY")))
    rows = []
    for side in (1, 0):
        sgn = 1 if side == 1 else -1
        pat = ((1 if sgn * ret[32] > 0 else 0) * 4
               + (1 if sgn * ret[8] > 0 else 0) * 2
               + (1 if sgn * ret[2] > 0 else 0))
        pat16 = ((1 if sgn * ret[64] > 0 else 0) * 8
                 + (1 if sgn * ret[16] > 0 else 0) * 4
                 + (1 if sgn * ret[4] > 0 else 0) * 2
                 + (1 if sgn * ret[1] > 0 else 0))
        tfag = int((sgn * m5ret[6] > 0) + (sgn * ret[8] > 0)
                   + (sgn * h1ret[4] > 0))
        spos = pos if side == 1 else 1 - pos
        spos64 = pos64 if side == 1 else 1 - pos64
        srsi = rsi if side == 1 else 100 - rsi
        row = dict(base, side=side, side_i=1 - side,
                   pat8=pat, pat16=pat16, tfag=tfag,
                   posq=min(int(spos * 5), 4),
                   pos64q=min(int(spos64 * 5), 4),
                   spos=spos, spos64=spos64, srsi=srsi,
                   sbody=sgn * body,
                   sret1=sgn * ret[1], sret2=sgn * ret[2],
                   sret4=sgn * ret[4], sret8=sgn * ret[8],
                   sret16=sgn * ret[16], sret32=sgn * ret[32],
                   sret64=sgn * ret[64],
                   sm5ret2=sgn * m5ret[2], sm5ret6=sgn * m5ret[6],
                   sm5ret12=sgn * m5ret[12],
                   sh1ret1=sgn * h1ret[1], sh1ret4=sgn * h1ret[4],
                   sh1ret8=sgn * h1ret[8])
        row["rngq"] = _bin("rngq", row["rng32"])
        row["atrq"] = _bin("atrq", row["atr14"])
        row["ret8q"] = _bin("ret8q", row["sret8"])
        row["ret32q"] = _bin("ret32q", row["sret32"])
        row["rsiq"] = int(np.clip(srsi // 20, 0, 4))
        rows.append(row)
    return rows


def _rank39(vec):
    """Rounds rank: argsort(argsort(v))/39, float32 (v float64
    for spos/rng_ratio, float32 for the blend sum)."""
    v = np.asarray(vec)
    order = np.argsort(np.argsort(v))
    return (order / 39.0).astype(np.float32)


def _score_rows(rows):
    """blend_posfade_quiet + 0.5*deep*4, float32 exact as the
    rounds runner (verified against make_score)."""
    spos = np.array([r["spos"] for r in rows], dtype=np.float64)
    rngr = np.array([r["rng_ratio"] for r in rows],
                    dtype=np.float64)
    blend = _rank39(-_rank39(spos) + (-_rank39(rngr)))
    deep = np.zeros(len(rows), dtype=np.float32)
    for spec in _memory()["deep_specs"]:
        cols = spec["cols"]
        table = spec["table"]
        vals = np.array(
            [table.get("|".join(str(r[c]) for c in cols), 0.0)
             for r in rows], dtype=np.float32)
        deep = deep + vals
    deep = deep / len(_memory()["deep_specs"])
    return blend + np.float32(0.5) * deep * 4


def _candidates(m5_bars, T):
    """Scored candidate rows for slot T in candidate order
    (sym_i*2+side_i), or None when no symbol is a candidate.
    All 20 symbol frames must be present (20-symbol gate);
    a present frame with no entry bar within 60 minutes or
    short history is simply not a candidate, as the rounds
    counterfactual coverage dealt it (e.g. 2021-10-01, all
    symbols gapped, slot excluded entirely)."""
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
        got = _symbol_rows(sym, bars, T, slot_name, date)
        if got is not None:
            rows.extend(got)
    if not rows:
        return None
    rows.sort(key=lambda r: r["sym_i"] * 2 + r["side_i"])
    score = _score_rows(rows)
    for r, s in zip(rows, score):
        r["score"] = float(s)
        r["code"] = r["sym_i"] * 2 + r["side_i"]
    return rows


def _walk_pick(rows, delivered_dates, day_sym):
    """Rounds walk for one slot, verbatim trans semantics:
    order = argsort(-score); redeal target per symbol = top
    candidate, or first ranked different-symbol candidate
    for the top symbol; the 93 layers transform every ranked
    candidate in order; the first transformed candidate
    clean under same-symbol-same-day + dup3 enters, else the
    transformed top. delivered_dates: {(sym, side01): last
    delivered date ordinal}; day_sym: symbol of the last
    pick delivered on this date (or None)."""
    date_ord = rows[0]["_date_ord"]
    by_code = {r["code"]: r for r in rows}
    score = np.array([r["score"] for r in rows], dtype=np.float32)
    order = [rows[int(i)]["code"]
             for i in np.argsort(-score)]
    top = order[0]
    alt = next((c for c in order if c // 2 != top // 2), top)
    rt = {s: (alt if s == top // 2 else top)
          for s in range(len(SYMBOLS))}
    trans = {r["code"]: r["code"] for r in rows}
    for layer in _design()["design"]["layers"]:
        cell = layer["cell"]
        action = layer["action"]
        for cand in list(trans):
            cur = trans[cand]
            row = by_code.get(cur)
            if row is None:
                continue
            if not all(row[k] == v for k, v in cell.items()):
                continue
            if action == "flip":
                trans[cand] = cur ^ 1
            elif action == "redeal":
                trans[cand] = rt[cur // 2]
            elif action == "second":
                trans[cand] = order[1] if cur == order[0] \
                    else order[0]
    chosen = None
    for cand in order:
        c = trans[cand]
        row = by_code.get(c)
        if row is None:
            continue
        if day_sym is not None and day_sym == row["sym"]:
            continue
        prev = delivered_dates.get((row["sym"], row["side"]))
        if prev is not None and date_ord - prev <= 3:
            continue
        chosen = row
        break
    if chosen is None:
        chosen = by_code[trans[order[0]]]
    top_row = by_code[trans[order[0]]]
    event = None
    if (top_row["sym"], top_row["side"]) != (chosen["sym"],
                                             chosen["side"]):
        event = dict(
            blocked=f"{top_row['sym']} "
                    f"{'BUY' if top_row['side'] == 1 else 'SELL'}",
            substituted=f"{chosen['sym']} "
                        f"{'BUY' if chosen['side'] == 1 else 'SELL'}")
    return chosen, event


def _state_path():
    base = os.path.dirname(_HERE)
    return os.path.join(base, "data", "walk_ledgers_new8",
                        f"{SYSTEM_NAME}.json")


class _Form:
    """The walked slot stream for cycle92y. Persisted ledger
    shape matches the other monthly forms ({system, fill,
    delivered, processed}); dup3 + same-day state is rebuilt
    from the delivered ledger. A form opened on a temp path
    (replay / precheck stateless evaluation) seeds its
    history read-only from the real ledger."""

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

    def _delivered_dates(self):
        out = {}
        for r in self.delivered:
            d = pd.Timestamp(r["entry_time"]).date().toordinal()
            key = (r["symbol"],
                   1 if r["direction"] == "BUY" else 0)
            if key not in out or d > out[key]:
                out[key] = d
        return out

    def _day_sym(self, date_ord):
        """Symbol of the last pick delivered on this date
        (rounds day_sym state: overwritten every slot)."""
        sym = None
        for r in self.delivered:
            if pd.Timestamp(r["entry_time"]).date() \
                    .toordinal() == date_ord:
                sym = r["symbol"]
        return sym

    def _settle(self, m5_bars):
        """Settle delivered picks from M5 bars in hand
        (TP99/SL33/48h-cap, SL-first, cost 2.5 -- builder
        settle_cap semantics). Unresolved picks stay open."""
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
            if ts[ei] != T:
                if ei > 0 and T - ts[ei - 1] <= 3600:
                    ei = ei
                else:
                    continue
            entry = float(r["entry_px"])
            p = _pip(r["symbol"])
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
            i_tp = int(np.searchsorted(cmf, FIXED_TP, side="left"))
            i_sl = int(np.searchsorted(cma, FIXED_SL, side="left"))
            n = len(fav)
            if i_sl < n and i_sl <= i_tp:
                r["net_pips"] = -FIXED_SL - COST_PIPS
                r["exit_time"] = pd.Timestamp(
                    _dt.datetime.fromtimestamp(
                        int(ts[ei + i_sl]) + 300,
                        _dt.timezone.utc).replace(tzinfo=None))
            elif i_tp < n and i_tp < i_sl:
                r["net_pips"] = FIXED_TP - COST_PIPS
                r["exit_time"] = pd.Timestamp(
                    _dt.datetime.fromtimestamp(
                        int(ts[ei + i_tp]) + 300,
                        _dt.timezone.utc).replace(tzinfo=None))
            elif n >= 576:
                capfav = sgn * (float(c[ei + 575]) - entry) / p
                r["net_pips"] = float(capfav - COST_PIPS)
                r["exit_time"] = pd.Timestamp(
                    _dt.datetime.fromtimestamp(
                        T + MAX_HOLD * 3600,
                        _dt.timezone.utc).replace(tzinfo=None))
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
        m5_bars = _m5_bars_from(frames, m5_frames)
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
        chosen, event = _walk_pick(rows, self._delivered_dates(),
                                   self._day_sym(date_ord))
        entry_candle = pd.Timestamp(
            _dt.datetime.fromtimestamp(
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
              "layer": "score:cycle92y_oct50b_r38",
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


def _frame_bars(frame):
    if frame is None:
        return None
    if isinstance(frame, tuple):
        return frame
    return _bars_from_frame(frame)


def _m5_bars_from(frames, m5_frames):
    """M5 bar tuples per symbol from m5_frames, else from
    frames when frames themselves are M5 (median spacing
    300s). M15-only frames cannot reproduce the design's
    M5 features, so they yield None (no guessed pick)."""
    src = m5_frames if m5_frames else frames
    if not src:
        return None
    bars = {}
    for sym in SYMBOLS:
        b = _frame_bars(src.get(sym))
        if b is not None:
            bars[sym] = b
    if not bars:
        return None
    if not m5_frames:
        ts = next(iter(bars.values()))[0]
        if len(ts) > 2 and float(np.median(np.diff(ts))) > 300:
            return None
    return bars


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


def is_cycle92y_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLE92Y_CHECK_HOURS and t.minute == 0


def slot_scores(m15_bars, T, locked=(), m5_bars=None):
    """Scored candidate rows for slot T (replay runner-up
    read). Served from the panel evaluation cache for the
    same T, or computed from M5 bars when supplied."""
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
    """The delivered cycle92y stream."""
    return [dict(r) for r in _state().delivered]


def fetch_cycle92y_m15_frames(state=None):
    from core.pc_score import fetch_m15_frames
    return fetch_m15_frames(state=state, symbols=SYMBOLS)


def evaluate_cycle92y_signals(frames: dict, check_time_utc,
                              m15_frames: dict | None = None):
    return panel_entries(frames, check_time_utc, m15_frames)


def select_cycle92y_entries(signals: pd.DataFrame,
                            open_symbols=()) -> pd.DataFrame:
    if signals is None or not len(signals):
        return signals
    return signals
