# June install (2026-12-17, user order 2026-12-17
# ~13:01 MMT): June's main system is now cycle89y --
# the Jun100B Round 16 design (target met), ONE cycle
# serving all three check times (01:00 / 15:00 / 18:00
# UTC = 07:30 / 21:30 / 00:30 MMT), replacing the
# cycle89v2 combined main (89v2_01/15/18 sub-cycles kept
# in repo, no longer June's routing). December cycle94y,
# October cycle92y, November cycle93y and August
# cycle89y untouched.
#
# Design (core/cycle89y_trade_design.json = cycle + trade
# design; core/cycle89y_memory.json = frozen memory):
# score = rankpct(0.767125*rankpct(mem slot/sym/side/dom
# k=1) + 0.135375*rankpct(logistic l2=5) + 0.0475*
# rankpct(mem slot/sym/side/wday k=5) + 0.05*
# rankpct(f_rsi_follow)) over 40 candidates (20 broker
# symbols x BUY/SELL, candidate order sym_i*2+side_i, BUY
# side_i=0), rankpct = pandas rank(pct=True) average ties
# within the slot (the filed recipe's outer blend parts
# are identical, so it reduces to this rank); memory =
# frozen FIT Jun 2020-2024 (wins + k*prior)/(n + k) at
# rung99, prior 0.33603; logistic coefficients/means/sds
# frozen from FIT; f_rsi_follow = rankpct(srsi); frozen
# quintile bin edges reproduce load_jun bins exactly on
# all 18,120 counterfactual rows; frozen score verified
# vs runner U80Components (max diff 1e-16).
# Walk (verbatim rounds semantics, jun_engine.JunWalker):
# ranked by score + tie epsilon (sym asc, BUY first); the
# best-ranked candidate clean under dup3 (no duplicate
# symbol+direction within 3 calendar days) AND the
# same-symbol-same-day block (block_same_sym_day True) is
# chosen first, then 877 overlay layers in order (404
# flip, 151 redeal, 153 redeal2, 169 redeal3) transform
# the chosen pick; flip/redeal targets must also be dup3-
# and same-day-clean, redeal scans the ranked order
# skipping the current pick and takes the 1st/2nd/3rd
# clean. Fixed TP 99 / SL 33 (RR 1:3), exits
# TP/SL/48h-cap, cost 2.5, SL-first.
#
# Measured (rounds walk, cap law): DISC 85.98% (227/264),
# UNSEEN Jun 2025 85.71% (54/63) -- meets the user's new
# target UNSEEN >= 85% + Monte Carlo pass (pooled 2-loss
# 3.23%, MC PASS p=0.0001); the original UNSEEN >= 90%
# target was NOT met (54/63, 3 wins short). UNSEEN-only
# 2-loss 22.22% (MC p=0.7018 at chance -- pooled pass is
# dilution-assisted, FIT cluster 0.0%). Overfit HIGH
# (FIT memory + logistic + 877 FIT-mined layers + UNSEEN
# gate selection); CUR Jun 2026 25/66, net -82.3 -- weak
# out-of-sample. Installed on the user's explicit order
# after those warnings.
#
# Feature state (signal-ready law, verbatim counterfactual
# builder): M15 bar starting T-30m (closes T-15m), M5 bar
# starting T-15m (closes T-10m -- the signal is ready
# exactly 10 minutes before entry), H1 bar starting T-2h.
# M5 only; M15/H1 derived locally from M5 (3x / 12x), never
# fetched. Entry price: M5 open at T when that bar is in
# hand (check/replay after the slot), else the last M5
# close before T (price at T-10m, precheck).
#
# REPLAY PROOF: install_jun100b_r16_20261217/verify_install.py
# re-walks Jun 2020-2026 through this module on stored M5
# and must reproduce the Round 16 picks 453/453 with DISC
# 227/264, UNSEEN 54/63, pooled 2-loss 3.23% before push.
"""Cycle89y -- June main (Jun100B Round 16 design)."""

from __future__ import annotations

import datetime as _dt
import json
import os

import numpy as np
import pandas as pd

SYSTEM_NAME = "cycle89y"
CYCLE89Y_CHECK_HOURS = (1, 15, 18)
CHECK_HOURS_UTC = CYCLE89Y_CHECK_HOURS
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
_SLOT_NAME = {1: "jun01", 15: "jun15", 18: "jun18"}
_SLOT_I = {1: 0, 15: 1, 18: 2}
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
        _DESIGN = _load_json("cycle89y_trade_design.json")
    return _DESIGN


def _memory():
    global _MEMORY
    if _MEMORY is None:
        _MEMORY = _load_json("cycle89y_memory.json")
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
    """Frozen quintile bin: edges = minimum counterfactual
    value of the next bin (load_jun qcut/qbin), searchsorted
    side='right' with the per-bin epsilon frozen at install;
    exact on all 18,120 counterfactual rows."""
    spec = _memory()["bins"][name]
    return int(np.searchsorted(spec["edges"],
                               float(x) + spec["eps"],
                               side="right"))


def _symbol_rows(sym, bars, T, slot_name, date):
    """The 2 candidate rows (BUY side=1, SELL side=0) for one
    symbol at slot epoch T, or None when history is short
    (builder coverage rule: M15 index >= 64, M5 >= 12,
    H1 >= 8) or no entry bar within 60 minutes. Feature
    formulas verbatim build_jun_counterfactuals."""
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
        entry = float(c[ei - 1])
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
        ccy_base=sym[:3],
        ccy_quote=sym[3:],
        base_ccy=_CCY_BASE[sym[:3]],
        quote_ccy=_CCY_QUOTE[sym[3:]],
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
        # load_jun qbin sources verbatim: bodyq/crangeq/
        # ret*q/m5q/h1q bin the RAW (unsigned) feature,
        # sposq/spos64q the side-signed position.
        row["bodyq"] = _bin("bodyq", row["body"])
        row["crangeq"] = _bin("crangeq", row["crange"])
        row["rng64q"] = _bin("rng64q", row["rng64"])
        row["ret64q"] = _bin("ret64q", row["ret64"])
        row["ret1q"] = _bin("ret1q", row["ret1"])
        row["ret2q"] = _bin("ret2q", row["ret2"])
        row["ret4q"] = _bin("ret4q", row["ret4"])
        row["ret16q"] = _bin("ret16q", row["ret16"])
        row["m5q"] = _bin("m5q", row["m5ret6"])
        row["h1q"] = _bin("h1q", row["h1ret4"])
        row["disthiq"] = _bin("disthiq", row["dist_hi32"])
        row["distloq"] = _bin("distloq", row["dist_lo32"])
        row["sposq"] = _bin("sposq", row["spos"])
        row["spos64q"] = _bin("spos64q", row["spos64"])
        row["volq"] = _bin("volq", row["rng_ratio"])
        row["vol16q"] = _bin("vol16q", row["rng_ratio16"])
        row["rsiq"] = int(np.clip(srsi // 20, 0, 4))
        rows.append(row)
    return rows


def _rank_pct(vals):
    """pandas Series.rank(pct=True) within the slot:
    average ties, 1-based rank / n (rounds rank_vec)."""
    vals = np.asarray(vals, dtype=np.float64)
    order = np.argsort(vals, kind="stable")
    ranks = np.empty(len(vals), dtype=np.float64)
    sv = vals[order]
    i = 0
    while i < len(vals):
        j = i
        while j + 1 < len(vals) and sv[j + 1] == sv[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2.0 + 1.0
        i = j + 1
    return ranks / len(vals)


def _mem_score(rows, comp):
    """rounds_engine.memory_score verbatim for one cell
    family: (wins + k*prior)/(n + k) from the frozen FIT
    table; an unseen cell scores the prior."""
    mem = _memory()
    prior = mem["prior"]
    k = comp["k"]
    table = comp["table"]
    cols = comp["cols"]
    out = np.empty(len(rows), dtype=np.float64)
    for i, r in enumerate(rows):
        key = "|".join(str(r[c]) for c in cols)
        wins, n = table.get(key, (0, 0))
        out[i] = (wins + k * prior) / (n + k)
    return out


def _logistic_score(rows):
    """rounds_models.logistic_score frozen: standardized
    design matrix (cat one-hots in frozen name order),
    intercept + coefficients fitted on FIT settled rows."""
    spec = _memory()["logistic"]
    names = spec["names"]
    mu = np.asarray(spec["mu"], dtype=np.float64)
    sd = np.asarray(spec["sd"], dtype=np.float64)
    coef = np.asarray(spec["coef"], dtype=np.float64)
    feat = {
        "d_ret2": lambda r: r["sret2"], "d_ret8": lambda r: r["sret8"],
        "d_ret32": lambda r: r["sret32"], "d_m5": lambda r: r["sm5ret6"],
        "d_h1": lambda r: r["sh1ret4"], "d_pos": lambda r: r["spos"],
        "rng_ratio": lambda r: r["rng_ratio"],
        "side": lambda r: r["side"], "pat8": lambda r: r["pat8"],
        "tfag": lambda r: r["tfag"], "posq": lambda r: r["posq"],
        "phase": lambda r: r["phase"], "wday": lambda r: r["wday"],
    }
    X = np.zeros((len(rows), len(names)), dtype=np.float64)
    for j, name in enumerate(names):
        if name.startswith("sym="):
            v = name[4:]
            X[:, j] = [1.0 if r["sym"] == v else 0.0 for r in rows]
        elif name.startswith("slot="):
            v = name[5:]
            X[:, j] = [1.0 if r["slot"] == v else 0.0 for r in rows]
        else:
            X[:, j] = [float(feat[name](r)) for r in rows]
    Xb = np.column_stack([np.ones(len(rows)), (X - mu) / sd])
    return Xb @ coef


def _score_rows(rows):
    """Recipe verbatim: inner = 0.767125*rankpct(mem dom
    k=1) + 0.135375*rankpct(logistic) + 0.0475*rankpct(mem
    wday k=5) + 0.05*rankpct(f_rsi_follow), f_rsi_follow =
    rankpct(srsi); filed outer blend parts are identical,
    so score = rankpct(inner). Rows in candidate order."""
    mem = _memory()
    inner = (0.767125 * _rank_pct(_mem_score(rows, mem["mem_dom"]))
             + 0.135375 * _rank_pct(_logistic_score(rows))
             + 0.0475 * _rank_pct(_mem_score(rows, mem["mem_wday"]))
             + 0.05 * _rank_pct(_rank_pct(
                 [r["srsi"] for r in rows])))
    return _rank_pct(inner)


def _candidates(m5_bars, T):
    """Scored candidate rows for slot T in candidate order
    (sym_i*2+side_i), or None when no symbol is a candidate.
    All 20 symbol frames must be present (20-symbol gate);
    a present frame with no entry bar within 60 minutes or
    short history is simply not a candidate, as the rounds
    counterfactual coverage dealt it (e.g. a slot where every
    symbol is gapped deals no pick)."""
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
        r["code"] = r["sym_i"] * 2 + r["side"]
    return rows


def _walk_pick(rows, delivered_dates, same_day_syms=()):
    """Rounds walk for one slot, verbatim
    jun_engine.JunWalker.walk semantics: ranked by
    score + tie epsilon ((20-sym_i)*1e-9 + side*1e-10,
    sym asc / BUY first); the first ranked candidate clean
    under dup3 (no duplicate symbol+direction within 3
    calendar days, same day included) AND the
    same-symbol-same-day block (design flag True) is
    chosen (fallback: the top); then the 877 layers
    transform the chosen pick in order -- flip to the
    opposite side when that candidate exists and is clean;
    redeal/redeal3 scan the ranked order skipping the
    current pick and unclean candidates and take the
    1st/3rd. delivered_dates: {(sym, side01): last
    delivered date ordinal}; same_day_syms: symbols already
    delivered on this date. Event: the top candidate was
    not the initially chosen one (rounds check-table
    event)."""
    date_ord = rows[0]["_date_ord"]
    by_code = {r["code"]: r for r in rows}
    score = np.array([r["score"] for r in rows],
                     dtype=np.float64)
    tb = np.array([(20 - r["sym_i"]) * 1e-9
                   + r["side"] * 1e-10 for r in rows])
    order = [rows[int(i)]["code"]
             for i in np.argsort(-(score + tb))]
    blocked = set()
    for (sym, side), prev in delivered_dates.items():
        if 0 <= date_ord - prev <= 3:
            blocked.add((sym, side))
    same_day = set(same_day_syms)

    def is_clean(code):
        r = by_code.get(code)
        return (r is not None
                and (r["sym"], r["side"]) not in blocked
                and r["sym"] not in same_day)

    chosen = next((c for c in order if is_clean(c)), order[0])
    top_not_chosen = order[0] != chosen
    for layer in _design()["design"]["layers"]:
        row = by_code.get(chosen)
        if row is None:
            break
        # runner layer_mask compares as strings (some
        # mined cell values are stored as strings, e.g.
        # disthiq "2"); match that exactly.
        if not all(str(row[k]) == str(v)
                   for k, v in layer["cell"].items()):
            continue
        action = layer["action"]
        if action == "flip":
            nc = chosen ^ 1
            if nc in by_code and is_clean(nc):
                chosen = nc
        else:
            depth = {"redeal": 1, "redeal2": 2,
                     "redeal3": 3}[action]
            seen_clean = 0
            for c in order:
                if c == chosen or not is_clean(c):
                    continue
                seen_clean += 1
                if seen_clean == depth:
                    chosen = c
                    break
    chosen_row = by_code[chosen]
    event = None
    if top_not_chosen:
        top_row = by_code[order[0]]
        event = dict(
            blocked=f"{top_row['sym']} "
                    f"{'BUY' if top_row['side'] == 1 else 'SELL'}",
            substituted=f"{chosen_row['sym']} "
                        f"{'BUY' if chosen_row['side'] == 1 else 'SELL'}")
    return chosen_row, event


def _state_path():
    base = os.path.dirname(_HERE)
    return os.path.join(base, "data", "walk_ledgers_new8",
                        f"{SYSTEM_NAME}.json")


class _Form:
    """The walked slot stream for cycle89y. Persisted ledger
    shape matches the other monthly forms ({system, fill,
    delivered, processed}); dup3 state is rebuilt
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
        slot_date = _dt.datetime.fromtimestamp(
            T, _dt.timezone.utc).date()
        same_day = {r["symbol"] for r in self.delivered
                    if pd.Timestamp(r["entry_time"]).date()
                    == slot_date}
        chosen, event = _walk_pick(rows,
                                   self._delivered_dates(),
                                   same_day)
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
              "layer": "score:cycle89y_jun100b_r16",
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


def is_cycle89y_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLE89Y_CHECK_HOURS and t.minute == 0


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
    """The delivered cycle89y stream."""
    return [dict(r) for r in _state().delivered]


def fetch_cycle89y_m15_frames(state=None):
    from core.pc_score import fetch_m15_frames
    return fetch_m15_frames(state=state, symbols=SYMBOLS)


def evaluate_cycle89y_signals(frames: dict, check_time_utc,
                              m15_frames: dict | None = None):
    return panel_entries(frames, check_time_utc, m15_frames)


def select_cycle89y_entries(signals: pd.DataFrame,
                            open_symbols=()) -> pd.DataFrame:
    if signals is None or not len(signals):
        return signals
    return signals
