# cycle94t_best.py -- DECEMBER SCORE ENGINE (S25C), LIVE.
#
# SCORE SYSTEM LIVE (Liam order, 2026-12-03): the score engine is the CORE
# engine for December cycle94t. There is NO threshold, NO entry-condition
# function, NO minimum score / win-rate gate, and NO fill anywhere in the
# Dec live path this file runs through. Every slot with complete data
# produces exactly 1 pick by construction: score all 56 (symbol,
# direction) candidates, best-scoring enters.
#
# FORMULA S25C (Round 109, ADOPTED, new operative base):
#   base4 = round(0.5 * strength + 0.3 * dyn_mem_wr_all12
#                 + 0.2 * dyn_exp_norm_all12, 4)   (half-life 75d)
#   score = round(base4 + bonus, 6)
#   strength = rank-position score from the live books
#     (DR4 top-1 1.0 / top-2 0.66 / top-3 0.33; BA8 same;
#      CJ4 top-1 1.0 / top-2 0.5; strength = (dr4 + ba8 + cj4) / 3)
#   dyn_mem_wr_all12 / dyn_exp_norm_all12 = decayed win-rate / expectancy
#     of that exact (symbol, direction) over ALL 12 months' delivered
#     picks STRICTLY BEFORE the slot date, hl=75d, fallback 0.5 if the
#     decayed weight sum < 1.0.
#   bonus = SUM of all that apply:
#     + dir_term[direction], where dir_term = round(0.20*(2*dir_wr75-1), 4)
#       with dir_wr75 = decayed win-rate pooled by DIRECTION across all
#       symbols over the all-12 pool strictly before the slot date,
#       hl=75d, and dir_term = 0.0 when the direction's decayed weight
#       < 1.0 (S15B term);
#     + 0.10 to the BA8_top2 candidate at iso_week == 49 slots ONLY
#       (MEM-465);
#     + 0.10 on (AUDCAD, BUY) at every slot;
#     + 0.10 on (EURGBP, BUY) at every slot;
#     + 0.10 to AUD-base candidates (symbol starts with AUD, both
#       directions) at Tuesday slots;
#     + 0.20 to AUD-base candidates at Tuesday h14 slots (so Tue h14
#       AUD-base candidates get +0.30 total from the two Tuesday terms).
#   NOTE the 4dp intermediate rounding of base4: it is part of the graded
#   formula (Round 109 _mk_terms) and DIFFERS from the S3A file's direct
#   6dp rounding -- pick_winner_s25c reproduces the graded rounding
#   exactly; pick_winner_s3a (dormant, kept below) keeps its own.
#   Winner = argmax score among admissible candidates; ties by mom desc,
#     then candidate order. mom is used ONLY as the tie-breaker.
#   TP90/SL30 (RR 1:3 LAW: TP = 3 x SL). Entries/day 2.81 by construction
#   (1 pick per slot, 349 stored slots).
#
# GRADED (proxy, Round 109): S25C 57.55% DISC both pricings (141/245,
# net +8,957.5) / AUDIT P1 35.58% (37/104, net +1,060.0) / P2 37.50%
# (39/104, net +1,300.0). Still 12.45pp short of the 70% DISC HIT.
# Supersedes S3A (49.80% DISC, the previous live file, now kept dormant
# as pick_winner_s3a in this file and archived as
# core/cycle94t_best_prev.py). The threshold best (MEM-488/489, 74.70%)
# is SUPERSEDED -- it is NOT installed here. Proxy only, validated 0.00pp.
#
# BLOCK EXCLUSION -- READ BEFORE REMOVING ANYTHING: the graded S25C
# excludes BLOCK-refused candidates (the 9 R8-Dec BLOCK cells, verbatim
# below) from WINNING, with an unrestricted-argmax fallback when all 56
# are refused. This is a CANDIDATE FILTER with a fallback, NOT a score
# gate: the score is never compared to a floor, no candidate is ever
# refused for scoring low, and every slot still yields exactly 1 pick
# (graded: BLOCK changed the winner at 113/349 slots; 6 slots are
# BLOCK-fallback, the slot-wide (iso48,13) cell). The no-threshold
# verification (NO_THRESHOLD_CHECK.md) reports this nuance explicitly so
# the parent can rule on removing it too. If it is removed, the winner
# is simply the unrestricted argmax at every slot.
#
# INTERFACE (same as the live MEM-412A file this replaces, smallest
# change): panel_entries / evaluate_cycle94t_signals / select_cycle94t_entries
# / walk_ledger / is_cycle94t_check_time / fetch_cycle94t_m15_frames /
# load_state_form. The app calls panel_entries/evaluate_cycle94t_signals
# and expects a DataFrame of signals; select_cycle94t_entries returns
# signals as-is. Other months untouched. The old threshold engine
# (_Book / FillState / DecStackFillState / redeal + fill legs / CELL
# tables / EQUATIONS) is NOT in this file and is NOT called from it.
#
# BOOKS: strength comes from core/ranking_books.py via book_ranks() +
# strength_from_ranks(); the dynamic pair terms via dyn_mem_wr() /
# dyn_exp_norm(); the per-direction term via dyn_dir_term(). The live
# path is score_slot() below, which calls pick_winner_s25c().
#
# S3A (dormant, kept for control/comparison -- NOT called by the live
# path): pick_winner_s3a below, 0.5*strength + 0.3*dyn_mem_wr_all12 +
# 0.2*dyn_exp_norm_all12 with direct 6dp rounding, graded Round 66
# 49.80% DISC / 33.65% AUDIT P1. Do NOT delete it: the panel re-walk
# runs it as the S3A control.
#
# MOM (tie-break only): ret12 = closes[idx-2] / closes[idx-14] - 1.0,
# idx = searchsorted index of the entry time in the M5 frame, exactly
# as graded; direction-signed (BUY +ret12, SELL -ret12). Needs M5
# closes: panel_entries takes m5_frames when the caller has them,
# otherwise fetches them through the app's own repo-first route
# (core.check_candle_runtime.fetch_m5_frames). No live Twelve call is
# made by this module except through that existing app route.
#
# 28/28 GATE: all 28 symbols must have the M15 signal bar (T-900) and
# >= 14 M5 closes before the slot. Anything less is a DATA ERROR, not
# a no-signal: _Form.step records it in LAST_GATE_ERROR and returns no
# rows for that check (the app surfaces it as DATA ERROR). The gate is
# a data-completeness check, not a score/entry gate.
#
# B3BS1 (diagnostic only, graded alongside -- NOT deployed, NOT called
# by the live path): 0.9 * strength_lin + 0.1 * rpos_trend, where
# strength_lin = (dr4 + ba8) / 2 (DR4/BA8 only, no CJ4) and rpos_trend
# = entry-price range position (BUY: rpos, SELL: 1 - rpos). Graded Job 3:
# 49.39% DISC / 45.19% AUDIT P1. See pick_winner_b3bs1 + the re-walk.
from __future__ import annotations

import datetime as _dt
import os

import numpy as np
import pandas as pd

# ---- books (real module first, local stub only while it is absent) ----
try:
    from core.ranking_books import (  # type: ignore
        book_ranks, dyn_dir_term, dyn_exp_norm, dyn_mem_wr,
        load_all12_memory, load_dec_memory, mom_for, strength_from_ranks)
    _BOOKS_SOURCE = "core.ranking_books"
    _BOOKS_IMPORT_ERROR = None
except ImportError as _e1:  # pragma: no cover - stub path (work dir only)
    try:
        from core.ranking_books_stub import (  # type: ignore
            book_ranks, dyn_exp_norm, dyn_mem_wr, load_all12_memory,
            load_dec_memory, mom_for, strength_from_ranks)
        _BOOKS_SOURCE = "core.ranking_books_stub (LOCAL STUB -- NOT FOR PUSH)"
        _BOOKS_IMPORT_ERROR = None
        dyn_dir_term = None
    except ImportError as _e2:
        book_ranks = dyn_dir_term = dyn_exp_norm = dyn_mem_wr = None
        load_all12_memory = load_dec_memory = None
        mom_for = strength_from_ranks = None
        _BOOKS_SOURCE = None
        _BOOKS_IMPORT_ERROR = f"{_e1} / {_e2}"

SYSTEM_NAME = "cycle94t"
STATUS_LABEL = ("SCORE S25C live base4 + bonus -- NO threshold, NO "
                "entry condition, NO fill; best-scoring of 56 enters at "
                "every slot, TP90/SL30 RR 1:3. Graded proxy R109: 57.55% "
                "DISC both pricings (141/245, net +8,957.5) / AUDIT P1 "
                "35.58% (37/104) / P2 37.50% (39/104); 2.81 entries/day. "
                "Still 12.45pp short of the 70% DISC HIT. Proxy only, "
                "validated 0.00pp.")
CYCLE94T_CHECK_HOURS = (11, 13, 14)
SURFACE_GRID = (11, 13, 14)
MAX_HOLD = 48
MAXHOLD_BARS = 192  # 48h on M15
COST_PIPS = 2.5
TP_FRAC = 3.0  # RR 1:3 LAW: TP = 3 x SL
FIXED_SL = 30.0  # uniform stop on every trade
TP_PIPS = TP_FRAC * FIXED_SL  # 90.0
SL_PIPS = FIXED_SL  # 30.0
OFFICE_HOURS = ()

SYMBOLS = ["AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD",
           "CADCHF", "CADJPY", "CHFJPY", "EURAUD", "EURCAD",
           "EURCHF", "EURGBP", "EURJPY", "EURNZD", "EURUSD",
           "GBPAUD", "GBPCAD", "GBPCHF", "GBPJPY", "GBPNZD",
           "GBPUSD", "NZDCAD", "NZDCHF", "NZDJPY", "NZDUSD",
           "USDCAD", "USDCHF", "USDJPY"]
SYM_IDX = {s: i for i, s in enumerate(SYMBOLS)}

# S25C weights (Round 109; same 0.5/0.3/0.2 as S3A Round 66).
W_STR, W_MEM, W_EXP = 0.5, 0.3, 0.2
HL_DAYS = 75.0
# B3BS1 weights (diagnostic only): 0.9 * strength_lin + 0.1 * rpos_trend.
W_B3_STR, W_B3_RPOS = 0.9, 0.1

# ---- R8-Dec BLOCK exclusion (verbatim from the graded R66 file) ----
# A candidate filter with unrestricted-argmax fallback -- NOT a score
# gate (see header). BLOCK = 9-cell minimal cover; a refused candidate
# is scored but cannot win. If NO candidate is admissible (the
# slot-wide (iso48,13) cell, 6 stored slots), the winner is the
# unrestricted argmax, flagged block_fallback.
R4_DEC = lambda r: r["weekday"] == "Fri" or r["iso_week"] == 52
UNION11_DEC = lambda r: r["week_of_month"] == 5 or r["symbol"] == "GBPAUD" or (r["week_of_month"] == 3 and r["weekday"] == "Mon") or (r["week_of_month"] == 5 and r["hour"] == 11) or (r["week_of_month"] == 1 and r["weekday"] == "Thu" and r["hour"] == 14) or (r["week_of_month"] == 3 and r["weekday"] == "Wed" and r["hour"] == 13) or (r["symbol"] == "EURAUD" and r["week_of_month"] == 3) or (r["symbol"] == "GBPAUD" and r["week_of_month"] == 3) or (r["symbol"] == "CADCHF" and r["hour"] == 13) or (r["direction"] == "SELL" and r["week_of_month"] == 5) or (r["symbol"] == "GBPAUD" and r["direction"] == "SELL")
R7_DEC = lambda r: R4_DEC(r) or UNION11_DEC(r)
BLOCK_DEC = lambda r: (
    r["symbol"] == "GBPJPY"
    or (r["symbol"] == "USDJPY" and r["week_of_month"] == 3 and r["hour"] == 11)
    or (r["symbol"] == "AUDCAD" and r["week_of_month"] == 3 and r["weekday"] == "Thu")
    or (r["symbol"] == "GBPCHF" and r["week_of_month"] == 3 and r["hour"] == 14)
    or r["symbol"] == "EURCHF" or r["symbol"] == "GBPNZD"
    or (r["symbol"] == "USDCAD" and r["week_of_month"] == 1)
    or (r["iso_week"] == 48 and r["hour"] == 13)
    or (r["symbol"] == "GBPCHF" and r["weekday"] == "Tue" and r["hour"] == 11))
R8_REFUSE_DEC = lambda r: R7_DEC(r) or BLOCK_DEC(r)


def _require_books():
    if _BOOKS_SOURCE is None:
        raise RuntimeError(
            "cycle94t SCORE: no ranking_books module available "
            f"({_BOOKS_IMPORT_ERROR}); the score engine cannot run "
            "without core/ranking_books.py (books worker deliverable).")


def _pip_of(sym):
    return 0.01 if "JPY" in sym else 0.0001


def _bars_from_frame(df):
    """App frame (DataFrame with a time column and OHLC) -> (ts, o, h, l, c)
    numpy arrays sorted by time. (Same helper as the live MEM-412A file.)"""
    if df is None or not len(df):
        return None
    try:
        tcol = next(c for c in df.columns
                    if c.lower() in ("datetime", "time",
                                     "timestamp"))
        ts = (pd.to_datetime(df[tcol], utc=True)
              .astype("int64") // 10 ** 9).to_numpy(np.int64)
        o = df["Open"].to_numpy(np.float64)
        h = df["High"].to_numpy(np.float64)
        l = df["Low"].to_numpy(np.float64)
        c = df["Close"].to_numpy(np.float64)
    except Exception:
        return None
    order = np.argsort(ts, kind="stable")
    return (ts[order], o[order], h[order], l[order],
            c[order])


def _slot_info(slot_dt):
    """Slot dict for the BLOCK filter + scoring, from a UTC datetime."""
    d = slot_dt.date() if isinstance(slot_dt, _dt.datetime) else slot_dt
    hour = slot_dt.hour if isinstance(slot_dt, _dt.datetime) else 0
    iso = d.isocalendar()
    return {"date": d.isoformat(), "hour": hour,
            "weekday": d.strftime("%a"),
            "iso_week": int(iso[1]),
            "week_of_month": (d.day - 1) // 7 + 1}


def _blocked(slot, sym, direction):
    pseudo = {"symbol": sym, "direction": direction,
              "hour": slot["hour"], "weekday": slot["weekday"],
              "iso_week": slot["iso_week"],
              "week_of_month": slot["week_of_month"]}
    return bool(BLOCK_DEC(pseudo))


def _argmax(scored):
    """Winner of a scored list: highest score, ties by mom desc, then
    candidate order (lowest index). scored entries carry idx."""
    best = None
    best_key = None
    for s in scored:
        mom = s["mom"] if s["mom"] is not None else float("-inf")
        key = (s["score"], mom, -s["idx"])
        if best_key is None or key > best_key:
            best_key = key
            best = s
    return best


def pick_winner_s3a(candidates, slot, strengths, mem_wr, exp_norm,
                    weights=(W_STR, W_MEM, W_EXP)):
    """S3A winner-selection, exactly as graded (R66 grading script).

    candidates: [(symbol, direction, mom)] -- all 56, in dump order.
    slot: dict with date/hour/weekday/iso_week/week_of_month.
    strengths / mem_wr / exp_norm: dicts keyed (symbol, direction).
    weights: (w_strength, w_mem, w_exp) = (0.5, 0.3, 0.2).
    Scores are rounded to 6dp before the argmax, exactly as graded.
    Returns (winner, scored, block_fallback): winner is a dict with
    symbol/direction/score/strength/mem_wr/exp_norm/mom/block_fallback;
    scored is the full 56-candidate list (each with blocked flag).
    ALWAYS returns a winner -- no threshold, no no-signal outcome."""
    w_str, w_mem, w_exp = weights
    scored = []
    for i, (sym, direction, mom) in enumerate(candidates):
        strength = strengths.get((sym, direction), 0.0)
        mwr = mem_wr.get((sym, direction), 0.5)
        enorm = exp_norm.get((sym, direction), 0.5)
        sc = round(w_str * strength + w_mem * mwr + w_exp * enorm, 6)
        scored.append({"idx": i, "symbol": sym, "direction": direction,
                       "mom": mom, "strength": strength,
                       "mem_wr": mwr, "exp_norm": enorm, "score": sc,
                       "blocked": _blocked(slot, sym, direction)})
    admissible = [x for x in scored if not x["blocked"]]
    pool = admissible if admissible else scored
    block_fallback = len(admissible) == 0
    winner = _argmax(pool)
    winner = dict(winner)
    winner["block_fallback"] = block_fallback
    return winner, scored, block_fallback


def pick_winner_s25c(candidates, slot, strengths, mem_wr, exp_norm,
                     dir_term, ba8_top2, weights=(W_STR, W_MEM, W_EXP)):
    """S25C winner-selection, exactly as graded (Round 109 grading script).

    candidates: [(symbol, direction, mom)] -- all 56, in dump order.
    slot: dict with date/hour/weekday/iso_week/week_of_month.
    strengths / mem_wr / exp_norm: dicts keyed (symbol, direction).
    dir_term: dict keyed by direction ("BUY"/"SELL") -- the S15B
      per-direction term for THIS slot, round(0.20*(2*dir_wr75-1), 4),
      0.0 on fallback (from core.ranking_books.dyn_dir_term).
    ba8_top2: (symbol, direction) of the BA8 rank-2 candidate at this
      slot, or None if absent (from book_ranks: the candidate whose
      ba8 rank == 2).
    weights: (w_strength, w_mem, w_exp) = (0.5, 0.3, 0.2).
    base4 = round(0.5*strength + 0.3*mem_wr + 0.2*exp_norm, 4) -- the
    4dp intermediate rounding is part of the graded formula (Round 109
    _mk_terms); score = round(base4 + bonus, 6), where bonus is the SUM
    of all that apply: dir_term[direction]; +0.10 to ba8_top2 at
    iso_week == 49 slots ONLY (MEM-465); +0.10 on (AUDCAD, BUY); +0.10
    on (EURGBP, BUY); +0.10 to AUD-base candidates at Tuesday slots;
    +0.20 to AUD-base candidates at Tuesday h14 slots (Tue h14 AUD-base
    total +0.30 from the two Tuesday terms).
    Returns (winner, scored, block_fallback): winner is a dict with
    symbol/direction/score/base4/bonus/dir_term/strength/mem_wr/
    exp_norm/mom/block_fallback; scored is the full 56-candidate list
    (each with blocked flag). ALWAYS returns a winner -- no threshold,
    no no-signal outcome."""
    w_str, w_mem, w_exp = weights
    is_tue = slot["weekday"] == "Tue"
    is_tue_h14 = is_tue and slot["hour"] == 14
    is_iso49 = slot["iso_week"] == 49
    scored = []
    for i, (sym, direction, mom) in enumerate(candidates):
        strength = strengths.get((sym, direction), 0.0)
        mwr = mem_wr.get((sym, direction), 0.5)
        enorm = exp_norm.get((sym, direction), 0.5)
        dterm = dir_term.get(direction, 0.0)
        base4 = round(w_str * strength + w_mem * mwr + w_exp * enorm, 4)
        bonus = dterm
        if is_iso49 and ba8_top2 is not None and (sym, direction) == ba8_top2:
            bonus += 0.10
        if (sym, direction) == ("AUDCAD", "BUY"):
            bonus += 0.10
        if (sym, direction) == ("EURGBP", "BUY"):
            bonus += 0.10
        if is_tue and sym.startswith("AUD"):
            bonus += 0.10
        if is_tue_h14 and sym.startswith("AUD"):
            bonus += 0.20
        sc = round(base4 + bonus, 6)
        scored.append({"idx": i, "symbol": sym, "direction": direction,
                       "mom": mom, "strength": strength,
                       "mem_wr": mwr, "exp_norm": enorm,
                       "dir_term": dterm, "base4": base4,
                       "bonus": bonus, "score": sc,
                       "blocked": _blocked(slot, sym, direction)})
    admissible = [x for x in scored if not x["blocked"]]
    pool = admissible if admissible else scored
    block_fallback = len(admissible) == 0
    winner = _argmax(pool)
    winner = dict(winner)
    winner["block_fallback"] = block_fallback
    return winner, scored, block_fallback


def pick_winner_b3bs1(candidates, slot, strengths_lin, rpos_trend):
    """B3BS1 -- DIAGNOSTIC ONLY, graded alongside S3A, NOT deployed and
    NOT called by the live path. 0.9 * strength_lin + 0.1 * rpos_trend,
    strength_lin = (dr4 + ba8) / 2 (DR4/BA8 only, no CJ4), rpos_trend =
    entry-price range position (BUY: rpos, SELL: 1 - rpos). Same BLOCK
    exclusion + mom tie-break as S3A. Graded Job 3: 49.39% DISC /
    45.19% AUDIT P1."""
    scored = []
    for i, (sym, direction, mom) in enumerate(candidates):
        s = strengths_lin.get((sym, direction), 0.0)
        rp = rpos_trend.get((sym, direction), 0.5)
        sc = round(W_B3_STR * s + W_B3_RPOS * rp, 6)
        scored.append({"idx": i, "symbol": sym, "direction": direction,
                       "mom": mom, "strength_lin": s, "rpos_trend": rp,
                       "score": sc,
                       "blocked": _blocked(slot, sym, direction)})
    admissible = [x for x in scored if not x["blocked"]]
    pool = admissible if admissible else scored
    block_fallback = len(admissible) == 0
    winner = dict(_argmax(pool))
    winner["block_fallback"] = block_fallback
    return winner, scored, block_fallback


class GateError(Exception):
    """28/28 data gate failure: some symbols lack the bars the score
    needs. A DATA ERROR, not a no-signal (see header)."""
    def __init__(self, missing):
        self.missing = list(missing)
        super().__init__(
            "DATA ERROR 28/28 gate: %d/28 symbols lack bars: %s"
            % (28 - len(self.missing), ", ".join(self.missing)))


LAST_GATE_ERROR = None  # last GateError detail dict, or None
LAST_PICK_DETAIL = None  # last pick's score components (diagnostics)


def _check_28_gate(m15_bars, m5_closes, T):
    """All 28 symbols must have the M15 signal bar (T-900) and >= 14
    M5 closes before the slot (mom needs closes[idx-14..idx-2]).
    Returns {sym: (m15_idx, m5_idx)} or raises GateError."""
    missing = []
    idxs = {}
    for sym in SYMBOLS:
        bars = m15_bars.get(sym)
        closes = m5_closes.get(sym)
        ok = False
        if bars is not None and closes is not None:
            ts, _o, _h, _l, _c = bars
            i15 = int(np.searchsorted(ts, T - 900))
            i5 = int(np.searchsorted(closes[0], T))
            if (i15 < len(ts) and ts[i15] == T - 900 and i15 >= 0
                    and i5 >= 14 and i5 <= len(closes[0])):
                idxs[sym] = (i15, i5)
                ok = True
        if not ok:
            missing.append(sym)
    if missing:
        raise GateError(missing)
    return idxs


def score_slot(slot_dt, m15_bars, m5_closes):
    """Score one slot from live bars. Returns (winner_row_dict, detail).

    slot_dt: check datetime (UTC). m15_bars: {sym: (ts,o,h,l,c)} M15
    bars. m5_closes: {sym: (ts, closes)} M5 closes with timestamps.
    Raises GateError when the 28/28 gate fails.
    The winner is ALWAYS one of the 56 candidates -- no threshold."""
    _require_books()
    T = int(slot_dt.timestamp())
    T -= T % 3600  # entries fire at H:00 UTC
    slot_dt = _dt.datetime.utcfromtimestamp(T)
    idxs = _check_28_gate(m15_bars, m5_closes, T)
    slot = _slot_info(slot_dt)
    picks_dec = load_dec_memory()
    pool = load_all12_memory()
    cands = []
    mom = {}
    for sym in SYMBOLS:
        i5 = idxs[sym][1]
        closes = m5_closes[sym][1]
        for direction in ("BUY", "SELL"):
            m = mom_for(sym, direction, {sym: closes}, i5)
            cands.append((sym, direction, m))
            mom[(sym, direction)] = m
    ranks = book_ranks([(s, d) for (s, d, _m) in cands],
                       picks_dec, slot_dt, mom)
    strengths, mem_wr, exp_norm = {}, {}, {}
    for (sym, direction, _m) in cands:
        k = (sym, direction)
        strengths[k] = strength_from_ranks(ranks[k])
        mem_wr[k] = dyn_mem_wr(slot_dt, sym, direction, pool, HL_DAYS)
        exp_norm[k] = dyn_exp_norm(slot_dt, sym, direction, pool, HL_DAYS)
    # S25C-only terms: per-direction term (same slot for both directions)
    # and the BA8 rank-2 candidate (MEM-465 source, None if absent).
    dir_term = {d: dyn_dir_term(slot_dt, d, pool, HL_DAYS)
                for d in ("BUY", "SELL")}
    ba8_top2 = next((k for k, v in ranks.items() if v.get("ba8") == 2), None)
    winner, scored, block_fallback = pick_winner_s25c(
        cands, slot, strengths, mem_wr, exp_norm, dir_term, ba8_top2)
    i15, _i5 = idxs[winner["symbol"]]
    entry_px = float(m15_bars[winner["symbol"]][4][i15])
    detail = {"slot": slot, "winner": winner, "scored": scored,
              "block_fallback": block_fallback,
              "books_source": _BOOKS_SOURCE, "n_candidates": len(cands)}
    return winner, entry_px, detail


def _state_path():
    try:
        from core.new8_candidate import default_state_path
        return default_state_path(SYSTEM_NAME)
    except Exception:
        return None


_M5_STATE = {}  # memo for the app's repo-first M5 fetch route


def _fetch_m5_frames(symbols):
    """M5 frames through the app's own repo-first route (no new live
    API surface: the app already fetches M5 this way at check time).
    core.check_candle_runtime.fetch_m5_frames returns a plain
    {sym: DataFrame} dict (each frame carries a Datetime column).
    Returns {} when the route cannot supply a symbol."""
    from core.check_candle_runtime import fetch_m5_frames
    frames = fetch_m5_frames(_M5_STATE, tuple(symbols))
    return frames or {}


class _Form:
    """The score slot stream. Persisted: the delivered ledger and the
    processed checks. NO fill state, NO threshold state -- there is
    nothing to settle before the next slot: each slot is scored fresh
    from live bars + live books + the memory pools."""

    def __init__(self, path=None):
        self.path = path if path is not None else _state_path()
        self.delivered = []
        self.processed = []
        self._load()

    def _load(self):
        import json
        if not self.path or not os.path.exists(self.path):
            return
        try:
            with open(self.path) as fh:
                d = json.load(fh)
        except Exception:
            return
        self.processed = d.get("processed", [])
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
        import json
        if not self.path:
            return
        os.makedirs(os.path.dirname(
            os.path.abspath(self.path)), exist_ok=True)

        def ser(rows):
            out = []
            for r in rows:
                dd = dict(r)
                for k in ("check", "entry_time",
                          "exit_time", "entry_candle"):
                    if dd.get(k) is not None:
                        dd[k] = pd.Timestamp(
                            dd[k]).isoformat()
                out.append(dd)
            return out
        with open(self.path, "w") as fh:
            json.dump({"system": SYSTEM_NAME,
                       "delivered": ser(self.delivered),
                       "processed": self.processed}, fh)

    def step(self, frames, check_time_utc, m15_frames,
             open_symbols=(), m5_frames=None):
        global LAST_GATE_ERROR, LAST_PICK_DETAIL
        chk = pd.Timestamp(check_time_utc)
        if str(chk) in self.processed:
            return [r for r in self.delivered
                    if pd.Timestamp(r["check"]) == chk]
        T = int(chk.timestamp())
        T -= T % 3600  # entries fire at H:00 UTC
        if m15_frames is None:
            m15_frames = fetch_cycle94t_m15_frames()
        m15_bars = {}
        for sym in SYMBOLS:
            b = _bars_from_frame(
                m15_frames.get(sym) if m15_frames else None)
            if b is not None:
                m15_bars[sym] = b
        if m5_frames is None:
            try:
                m5_frames = _fetch_m5_frames(SYMBOLS)
            except Exception:
                m5_frames = {}
        m5_closes = {}
        for sym in SYMBOLS:
            b = _bars_from_frame(
                m5_frames.get(sym) if m5_frames else None)
            if b is not None:
                m5_closes[sym] = (b[0], b[4])
        entry_candle = pd.Timestamp(
            _dt.datetime.utcfromtimestamp(T))
        try:
            winner, entry_px, detail = score_slot(
                _dt.datetime.utcfromtimestamp(T), m15_bars, m5_closes)
        except GateError as ge:
            LAST_GATE_ERROR = {"check": str(chk), "missing": ge.missing,
                               "error": str(ge)}
            self.processed.append(str(chk))
            self.save()
            return []
        LAST_GATE_ERROR = None
        LAST_PICK_DETAIL = detail
        dd = {"check": chk, "symbol": winner["symbol"],
              "direction": winner["direction"],
              "entry_candle": entry_candle,
              "entry_time": entry_candle,
              "entry_px": float(entry_px),
              "tp_pips": float(TP_PIPS),
              "sl_pips": float(SL_PIPS),
              "exit_time": entry_candle
              + pd.Timedelta(hours=MAX_HOLD),
              "dist": float(FIXED_SL),
              "layer": "score_s25c",
              "system": SYSTEM_NAME}
        self.delivered.append(dd)
        self.processed.append(str(chk))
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


def last_gate_error():
    """Last 28/28 gate failure detail, or None."""
    return LAST_GATE_ERROR


def last_pick_detail():
    """Last pick's score components (diagnostics, not in the row)."""
    return LAST_PICK_DETAIL


def is_cycle94t_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLE94T_CHECK_HOURS and t.minute == 0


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
    """The delivered cycle94t stream."""
    return [dict(r) for r in _state().delivered]


def fetch_cycle94t_m15_frames(state=None):
    # Same route as the live MEM-412A file: THIS system's own SYMBOLS
    # through the shared route (cycle78's fetcher requests the full
    # symbol set -- the legacy 15-symbol subset silently starved 13
    # symbols before the 2026-11-16 repair).
    from core.cycle78_best import fetch_cycle78_m15_frames
    return fetch_cycle78_m15_frames(state=state, symbols=SYMBOLS)


def evaluate_cycle94t_signals(frames: dict,
                              check_time_utc,
                              m15_frames: dict | None = None,
                              m5_frames: dict | None = None):
    return panel_entries(frames, check_time_utc,
                         m15_frames, m5_frames=m5_frames)


def select_cycle94t_entries(signals: pd.DataFrame,
                            open_symbols=()
                            ) -> pd.DataFrame:
    # Score engine: the single best-scoring pick is already the entry.
    # No second pass, no threshold, no fill -- return signals as-is.
    if signals is None or not len(signals):
        return signals
    return signals
