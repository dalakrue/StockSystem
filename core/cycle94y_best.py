# December install (2026-12-17, user order 2026-12-17 09:38 MMT,
# confirmed 09:39): December's main system is now cycle94y --
# the Dec50B Round 4 design, ONE cycle serving all three check
# times (11:00 / 13:00 / 14:00 UTC = 17:30 / 19:30 / 20:30 MMT),
# replacing the cycle94v combined main (94u/94w/94x sub-cycles,
# kept in repo, no longer December's routing).
#
# Design (core/cycle94y_trade_design.json = cycle + trade design;
# core/cycle94y_memory.json = frozen memory): nested
# blend/by_key/rankprod score recipe over 40 candidates
# (20 broker symbols x BUY/SELL), learned leaves frozen from
# FIT Dec 2020-2024 (memory cell tables, memory-net tables,
# logistic coefficients, quintile bin breakpoints), then 363
# overlay layers in order (169 flip, 144 redeal, 26 redeal3,
# 24 redeal2). Check rule: no duplicate symbol+direction
# within 3 calendar days, else the next-ranked clean
# candidate (dup3); no open-trade lock and no same-symbol-day
# block -- exactly the rounds walk semantics. Fixed
# TP 99 / SL 33 (RR 1:3), exits TP/SL/48h-cap, cost 2.5.
#
# Measured (rounds walk, cap law): DISC 93.61% (249/266),
# UNSEEN Dec 2025 90.91% (60/66), pooled 2-loss 4.88%,
# Monte Carlo PASS p=0.0486 (marginal), UNSEEN-only 2-loss
# 33.33% (pooled pass FIT-dilution-assisted). Overfit HIGH
# (363 FIT-mined layers + UNSEEN gate selection); Dec 2026
# current-year read 13/29, net -138.9 -- weak out-of-sample.
# Installed on the user's explicit order after those warnings.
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
# REPLAY PROOF: install_dec50b_r4_20261217/verify_install.py
# re-walks Dec 2020-2026 through this module on stored M5 and
# must reproduce the Round 4 picks 427/427 with DISC 249/266,
# UNSEEN 60/66, pooled 2-loss 4.88% before any push.
"""Cycle94y -- December main (Dec50B Round 4 design)."""

from __future__ import annotations

import datetime as _dt
import json
import os

import numpy as np
import pandas as pd

SYSTEM_NAME = "cycle94y"
CYCLE94Y_CHECK_HOURS = (11, 13, 14)
CHECK_HOURS_UTC = CYCLE94Y_CHECK_HOURS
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
_SLOT_NAME = {11: "94u", 13: "94w", 14: "94x"}

_HERE = os.path.dirname(os.path.abspath(__file__))
_DESIGN = None
_MEMORY = None
_SCORE_CACHE: dict = {}
_CAND_CACHE: dict = {}


def _load_json(name):
    with open(os.path.join(_HERE, name)) as fh:
        return json.load(fh)


def _design():
    global _DESIGN
    if _DESIGN is None:
        _DESIGN = _load_json("cycle94y_trade_design.json")
    return _DESIGN


def _memory():
    global _MEMORY
    if _MEMORY is None:
        _MEMORY = _load_json("cycle94y_memory.json")
    return _MEMORY


def _pip(sym):
    return 0.01 if sym.endswith("JPY") else 0.0001


def _bars_from_frame(df):
    from core.pc_score import _bars_from_frame as _bf
    return _bf(df)


def _trade_outcome(bars, sym, entry_s, side, dist_pips=FIXED_SL):
    from core.pc_score import _trade_outcome as _to
    return _to(bars, sym, entry_s, side, dist_pips=dist_pips)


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
    spec = _memory()["bins"][name]
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        x = spec.get("median", 0.0)
    return int(sum(1 for t in spec["breakpoints"]
                   if t is not None and x >= t))


def _symbol_rows(sym, bars, T, slot_name, date):
    """The 2 candidate rows (BUY side=1, SELL side=0) for one
    symbol at slot epoch T, or None when history is short
    (builder coverage rule: M15 index >= 64, M5 >= 12,
    H1 >= 8). Feature formulas verbatim build_cap_counterfactuals."""
    ts, o, h, l, c = bars
    if ts is None or not len(ts):
        return None
    # Feature lookback is < 1 day (M15 mi-64, H1 hi-8); a
    # 10-day window keeps index semantics identical while
    # bounding derivation cost on full-history frames.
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
        # builder fallback (gap at entry bar): previous close;
        # precheck (bar T not yet printed) lands here too --
        # entry is then the price at T-10m.
        entry = float(c[m5i])
        entry_exact = False
    else:
        # Builder coverage rule: no entry bar and the previous
        # bar is over 60 minutes old (market closed / holiday
        # gap) -- the symbol is not a candidate at this slot.
        # The rounds walk dealt such partial slots from the
        # available candidates (e.g. Christmas slots), so the
        # app does the same; a symbol whose FRAME is missing
        # entirely still fails the 20-symbol gate in
        # _candidates.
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
    base = dict(
        slot=slot_name, sym=sym, dom=date.day,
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
        ccy_base=sym[:3], ccy_quote=sym[3:],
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
        row = dict(base, side=side, pat8=pat, pat16=pat16,
                   tfag=tfag, posq=min(int(spos * 5), 4),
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
        # directed aliases (cap_engine / load_u80)
        row["d_ret2"] = row["sret2"]
        row["d_ret8"] = row["sret8"]
        row["d_ret32"] = row["sret32"]
        row["d_m5"] = row["sm5ret6"]
        row["d_h1"] = row["sh1ret4"]
        row["d_pos"] = spos
        row["abs_ret32"] = abs(ret[32])
        row["abs_ret8"] = abs(ret[8])
        row["d_ret1"] = sgn * ret[1]
        row["d_ret4"] = sgn * ret[4]
        row["d_ret16"] = sgn * ret[16]
        row["d_ret64"] = sgn * ret[64]
        row["d_m5_2"] = sgn * m5ret[2]
        row["d_m5_12"] = sgn * m5ret[12]
        row["d_h1_1"] = sgn * h1ret[1]
        row["d_h1_8"] = sgn * h1ret[8]
        row["d_body"] = sgn * body
        row["d_pos64"] = spos64
        row["abs_ret64"] = abs(ret[64])
        row["abs_ret2"] = abs(ret[2])
        row["dist_sum32"] = base["dist_hi32"] + base["dist_lo32"]
        # frozen quintile bins (load_cap qcut + load_u80 qbin)
        for name in _memory()["bins"]:
            row[name] = _bin(name, row[_memory()["bins"][name]["raw"]])
        row["rsiq"] = int(np.clip(srsi // 20, 0, 4))
        rows.append(row)
    return rows


def _rank_vec(vec):
    """Per-slot percentile rank (rounds_models.rank_vec on the
    single slot group; NaN scores rank NaN, as in the rounds)."""
    return pd.Series(np.asarray(vec, dtype=float)).rank(
        pct=True).values


def _leaf_score(rec, rows):
    key = json.dumps(rec, sort_keys=True)
    frozen = _memory()["leaves"][key]
    if frozen["type"] in ("memory", "memory_net"):
        prior = frozen["prior"]
        total = np.zeros(len(rows))
        for table in frozen["tables"]:
            cols = table["cols"]
            prob = table["prob"]
            total += np.array([
                prob.get("|".join(str(r[c]) for c in cols), prior)
                for r in rows], dtype=float)
        return total / len(frozen["tables"])
    # logistic2: frozen standardisation + coefficients
    names = frozen["names"]
    mu = np.array(frozen["mu"], dtype=float)
    sd = np.array(frozen["sd"], dtype=float)
    coef = np.array(frozen["coef"], dtype=float)
    X = np.zeros((len(rows), len(names)))
    for j, name in enumerate(names):
        if "=" in name and name.split("=", 1)[0] in ("sym", "slot"):
            col, val = name.split("=", 1)
            X[:, j] = [1.0 if str(r[col]) == val else 0.0
                       for r in rows]
        else:
            X[:, j] = [float(r[name]) for r in rows]
    Xb = np.column_stack([np.ones(len(rows)), (X - mu) / sd])
    return Xb @ coef


def _recipe_score(rec, rows):
    key = json.dumps(rec, sort_keys=True)
    # cache per slot: rows identity is the slot's candidate set
    cache_key = (id(rows), key)
    if cache_key in _SCORE_CACHE:
        return _SCORE_CACHE[cache_key]
    t = rec["type"]
    if t in ("memory", "memory_net", "logistic2"):
        s = _leaf_score(rec, rows)
    elif t == "blend":
        total = None
        wsum = 0.0
        for comp, w in rec["parts"]:
            r = _rank_vec(_recipe_score(comp, rows))
            total = w * r if total is None else total + w * r
            wsum += w
        s = total / wsum
    elif t == "by_key":
        out = _rank_vec(_recipe_score(rec["default"], rows)).copy()
        keys = [str(r[rec["col"]]) for r in rows]
        for k, sub in rec["map"].items():
            mask = np.array([kk == str(k) for kk in keys])
            if mask.any():
                out[mask] = _rank_vec(
                    _recipe_score(sub, rows))[mask]
        s = out
    elif t in ("rankprod", "minrank", "maxrank"):
        ranks = [_rank_vec(_recipe_score(comp, rows))
                 for comp, _w in rec["parts"]]
        weights = [w for _comp, w in rec["parts"]]
        if t == "rankprod":
            s = np.exp(sum(w * np.log(np.maximum(r, 1e-6))
                           for r, w in zip(ranks, weights))
                       / sum(weights))
        elif t == "minrank":
            s = np.minimum.reduce(ranks)
        else:
            s = np.maximum.reduce(ranks)
    else:
        raise ValueError(f"cycle94y recipe type {t!r} not ported")
    if len(_SCORE_CACHE) > 4096:
        _SCORE_CACHE.clear()
    _SCORE_CACHE[cache_key] = s
    return s


def _candidates(m5_bars, T):
    """Scored candidate rows for slot T, or None when no
    symbol is a candidate. All 20 symbol frames must be
    present (20-symbol gate -- a missing frame is a DATA
    ERROR upstream, never a guessed signal from a partial
    panel); a symbol whose frame is present but has no
    entry bar within 60 minutes (holiday gap) or short
    history is simply not a candidate, exactly as the
    rounds counterfactual coverage dealt partial slots."""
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
    score = _recipe_score(_design()["design"]["recipe"], rows)
    for r, s in zip(rows, score):
        r["score"] = float(s)
    return rows


def _ranked(rows):
    """Ranked candidate indices: score desc, tie-break symbol
    asc then BUY first (FastWalker.ranked verbatim)."""
    s = np.array([r["score"] for r in rows], dtype=float)
    tb = np.array([(20 - SYM_IDX[r["sym"]]) * 1e-9
                   + r["side"] * 1e-10 for r in rows])
    return np.argsort(-(s + tb))


def _cell_match(cell, row):
    return all(str(row[k]) == str(v) for k, v in cell.items())


def _walk_pick(rows, ranked, delivered_dates):
    """Rounds walk for one slot: first dup3-clean candidate,
    then the 363 overlay layers in order. delivered_dates:
    {(sym, side01): last delivered date ordinal}. Returns
    (chosen row, check-table event or None)."""
    date_ord = rows[0]["_date_ord"]

    def clean(r):
        ls = delivered_dates.get((r["sym"], r["side"]))
        return ls is None or not (0 <= date_ord - ls <= 3)

    cands = [rows[int(i)] for i in ranked]
    chosen = next((r for r in cands if clean(r)), cands[0])
    top = cands[0]
    event = None
    if (top["sym"], top["side"]) != (chosen["sym"],
                                     chosen["side"]):
        event = dict(
            blocked=f"{top['sym']} "
                    f"{'BUY' if top['side'] == 1 else 'SELL'}",
            substituted=f"{chosen['sym']} "
                        f"{'BUY' if chosen['side'] == 1 else 'SELL'}")
    by_code = {(r["sym"], r["side"]): r for r in rows}
    for layer in _design()["design"]["layers"]:
        if not _cell_match(layer["cell"], chosen):
            continue
        action = layer["action"]
        if action == "flip":
            alt = by_code.get((chosen["sym"], 1 - chosen["side"]))
            if alt is not None and clean(alt):
                chosen = alt
        else:
            depth = {"redeal": 1, "redeal2": 2,
                     "redeal3": 3}.get(action, 1)
            seen_clean = 0
            for r in cands:
                if (r["sym"], r["side"]) != (chosen["sym"],
                                             chosen["side"]) \
                        and clean(r):
                    seen_clean += 1
                    if seen_clean == depth:
                        chosen = r
                        break
    return chosen, event


def _state_path():
    base = os.path.dirname(_HERE)
    return os.path.join(base, "data", "walk_ledgers_new8",
                        f"{SYSTEM_NAME}.json")


class _Form:
    """The walked slot stream for cycle94y. Persisted ledger
    shape matches the other December forms ({system, fill,
    delivered, processed}); dup3 state is rebuilt from the
    delivered ledger. A form opened on a temp path (replay /
    precheck stateless evaluation) seeds its dup3 history
    read-only from the real ledger, so a stateless read still
    honours the 3-day duplicate rule against recorded picks
    without ever writing the real ledger."""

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
                    ei = ei  # forward from first bar at/after T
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
                        int(ts[ei + i_sl]) + 300, _dt.timezone.utc).replace(tzinfo=None))
            elif i_tp < n and i_tp < i_sl:
                r["net_pips"] = FIXED_TP - COST_PIPS
                r["exit_time"] = pd.Timestamp(
                    _dt.datetime.fromtimestamp(
                        int(ts[ei + i_tp]) + 300, _dt.timezone.utc).replace(tzinfo=None))
            elif n >= 576:
                capfav = sgn * (float(c[ei + 575]) - entry) / p
                r["net_pips"] = float(capfav - COST_PIPS)
                r["exit_time"] = pd.Timestamp(
                    _dt.datetime.fromtimestamp(T + MAX_HOLD * 3600, _dt.timezone.utc).replace(tzinfo=None))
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
            # No candidates (missing frame / all symbols gapped):
            # no pick and the
            # slot is NOT marked processed, so a later complete
            # load can still deal it (never a guessed signal).
            return []
        date_ord = _dt.datetime.fromtimestamp(T, _dt.timezone.utc).date() \
            .toordinal()
        for r in rows:
            r["_date_ord"] = date_ord
        ranked = _ranked(rows)
        _CAND_CACHE[T] = rows
        chosen, event = _walk_pick(rows, ranked,
                                   self._delivered_dates())
        entry_candle = pd.Timestamp(
            _dt.datetime.fromtimestamp(T, _dt.timezone.utc).replace(tzinfo=None))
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
              "layer": "score:cycle94y_dec50b_r4",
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


def is_cycle94y_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLE94Y_CHECK_HOURS and t.minute == 0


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
    """The delivered cycle94y stream."""
    return [dict(r) for r in _state().delivered]


def fetch_cycle94y_m15_frames(state=None):
    from core.pc_score import fetch_m15_frames
    return fetch_m15_frames(state=state, symbols=SYMBOLS)


def evaluate_cycle94y_signals(frames: dict, check_time_utc,
                              m15_frames: dict | None = None):
    return panel_entries(frames, check_time_utc, m15_frames)


def select_cycle94y_entries(signals: pd.DataFrame,
                            open_symbols=()) -> pd.DataFrame:
    if signals is None or not len(signals):
        return signals
    return signals
