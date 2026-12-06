"""pc_score.py -- SHARED scoring engine for the combined main cycles.

ONE engine, all 33 per-slot sub-cycles delegate to it (CONVERSION_SPEC §4).
Each thin sub-cycle module (see subcycle_template.py) holds its SPEC
verbatim + its tables JSON path and delegates everything here.

Semantics are the programmes' pc_lib.py, verbatim:
  * Tables fitted on DISC rows only: per level {int_key_str: [n, w]} for
    ALL keys 0..NKEYS-1; pw0 = mean win over DISC fit rows.
  * Key encodings: side -> s01; ss -> si*2+s01;
    ss_trq -> (si*2+s01)*5+trq; ss_posq -> (si*2+s01)*10+posq;
    ss_wday -> (si*2+s01)*5+wday; ss_week -> (si*2+s01)*5+(week-1);
    ss_trq_posq -> ((si*2+s01)*5+trq)*10+posq;
    ss_posq_wday -> ((si*2+s01)*10+posq)*5+wday;
    ss_year -> (si*2+s01)*6+year;
    ss_wday_week -> ((si*2+s01)*5+wday)*5+(week-1);
    ss_week_year -> ((si*2+s01)*5+(week-1))*6+year;
    ss_epxq -> (si*2+s01)*5+epxq; ss_epxr -> (si*2+s01)*5+epxr;
    ss_epxd -> (si*2+s01)*10+epxd;
    base -> CURR.index(base_ccy)*2+s01; quote -> CURR.index(quote_ccy)*2+s01.
  * Hierarchical shrinkage: pw = pw0; for lv in levels (coarsest->finest):
    pw = (w[key] + K*pw) / (n[key] + K).
  * Component values: kind board* -> pw*TP - (1-pw)*SL (EV at TP90/SL30);
    kind ssp* -> pw.
  * Combine: pc_lib._combine, verbatim -- 'arith' is the live
    default (base = wA*rank(valA) + (1-wA)*rank(valB)); 'min' /
    'max' / 'geo' / 'prod' rank-blend; 'pwprod' / 'evpw' / 'pwsum'
    rank the pw products/sums. Single comp -> rank of that comp;
    no comps -> rank of third (or 0).
    _rank(v) = argsort(argsort(v)) / (len-1), SAME argsort semantics as
    pc_lib._rank (default kind -- do NOT make it stable).
  * Third: mom -> signed RET16; pos -> adj POS (pos BUY, 1-pos SELL);
    mom10/mom20 -> signed RET10/RET20; pos10/pos20 -> adj POS10/POS20.
    score = (1-wT)*base + wT*rank(third) when wT > 0.
  * Veto: level fitted on DISC with K=5 board EV; mode veto -> score -inf
    where EV < thr, only if at least one candidate keeps; mode boost ->
    +delta where EV > thr. A second level ('veto2') is applied the
    same way, after 'veto'.
  * Admission gate (Batch-E G2, `spec['_gate']`): an admission filter
    over candidate rows, applied AFTER the open-trade lock and BEFORE
    scoring and the hard step -- exactly `walk_gated` in the Batch-E
    gate wrapper (`pc_lib_gate.py`). A cell is admitted iff its DISC
    fit has n >= min_n and win rate >= thr, where the cell key is the
    gate level's key encoding (`ss` -> (symbol, side); `ss_wday` ->
    (symbol, side, wday)) and the (n, w) counts are the same DISC
    fit the tables builder exports for that level (i.e. the gate
    table IS the level's table -- no separate fit). Rows whose cell
    is not admitted are excluded from ranking, so ranks are computed
    over the kept rows only. If no row is admitted at a slot,
    fallback=True (the default, and what the filed apr16 numbers
    use) ranks ALL rows normally (entries/day preserved);
    fallback=False yields no pick at that slot (prev_pick resets,
    as in `walk_gated`). The gate is INACTIVE for specs without
    `_gate` -- all other specs behave exactly as before.
  * Candidate order: SYMBOLS order, BUY (side01=1) before SELL per symbol.
    Candidates = present symbols with WIN >= 0 rows, minus locked symbols.
  * Features from M15 bars at slot T (state bar = M15 bar starting
    T-1800; entry bar = M15 bar starting T-900): pos = _pos32 (close
    position in last-32-M15-bar range, None if fewer than 32 bars);
    ret16 = (close[state] - close[state-16]) / pip, 0.0 if fewer than
    97 bars (ip < 96); ret10/ret20, pos10/pos20 over 10/20-min bars
    from M5 (see extra_features_from_m5); bmom = mean ret16 over present
    symbols; trq = digitize(bmom, trq_edges); posq = digitize(adj_pos,
    posq10_edges); wday = slot date weekday 0-4; week = (day-1)//7 + 1;
    year = slot year - 2020; epxq = digitize(entry_px, per-symbol DISC
    entry-price quintile edges [0.2,0.4,0.6,0.8]); entry_px = close of
    the M15 bar starting T-900.
  * Outcome / lock (_trade_outcome, copied verbatim from
    core/cycle94u_best.py): M15 bars, 192-bar (48h) window after the
    entry bar, SL-first on ties, cap = close of the 192nd bar,
    net = signed pips - 2.5. Lock open_until = true exit epoch once
    settled, else far-future sentinel; released at the trade's true
    exit epoch.
  * HARD STEP (Liam's permanent step): in PcForm.step, prev_pick
    (symbol, side01) = the pick of the immediately preceding processed
    slot, reset to None when a slot yields no pick. If the argmax pick
    equals prev_pick and a second candidate exists, deliver the
    second-best instead and record swapped=True. Persisted under `fill`
    in the state file. This replicates pc_lib.walk(), NOT the prose
    6-check-times reading. NOTE: cycle94u/w/x do NOT have this step.

Geometry is FIXED: SL 30 / TP 90, RR 1:3, cost 2.5. Exits TP/SL/48h only.

Rules (Dec 6, 2026 — Liam's option-B order): a spec may carry
`spec['rule']` (mode 'cell' / 'streak_loss' / 'cell_w2'; actions
'flip' / 'redeal' / 'redeal3' / 'ninth_flip'), applied in PcForm.step
AFTER the hard 2-day step, exactly as the phase walks do. Blends
('arith','geo','prod','max','min','pwprod','evpw','pwsum') and a
second veto level ('veto2') are supported. Streak rules keep realised-
pick streak state, updated when picks settle and persisted under
`fill.streak`. Specs without a rule walk exactly as before.

Specs the engine REFUSES (fail loudly, never fudge): kind 'net'/'tpsl'
comps, 'hl' recency-weighted tables, third kinds settle_*/tpsl*,
levels ss_epxr/ss_epxd (their keys need rolling history, not static
edges), rule modes/actions/families outside the supported sets above.
None of the 33 filed Dec-5 specs uses any of these.
"""

from __future__ import annotations

import datetime as _dt
import json
import os

import numpy as np
import pandas as pd

# ---- fixed geometry (CONVERSION_SPEC §3) ----
SL = 30.0
TP = 90.0
COST = 2.5
FIXED_SL = 30.0
FIXED_TP = 90.0
TP_FRAC = 3.0  # RR 1:3 LAW: TP = 3 x SL
COST_PIPS = 2.5
MAX_HOLD = 48
MAXHOLD_BARS = 192  # 48h on M15

SYMBOLS = ["AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD",
           "CADCHF", "CADJPY", "CHFJPY", "EURAUD", "EURCAD",
           "EURCHF", "EURGBP", "EURJPY", "EURNZD", "EURUSD",
           "GBPAUD", "GBPCAD", "GBPCHF", "GBPJPY", "GBPNZD",
           "GBPUSD", "NZDCAD", "NZDCHF", "NZDJPY", "NZDUSD",
           "USDCAD", "USDCHF", "USDJPY"]
SYM_IDX = {s: i for i, s in enumerate(SYMBOLS)}

CURR = ["AUD", "CAD", "CHF", "EUR", "GBP", "JPY", "NZD", "USD"]

NKEYS = {'side': 2, 'ss': 56, 'ss_trq': 280, 'ss_posq': 560,
         'ss_wday': 280, 'ss_week': 280, 'ss_trq_posq': 2800,
         'ss_posq_wday': 2800, 'ss_year': 336, 'ss_wday_week': 1400,
         'ss_week_year': 1680, 'ss_epxq': 280, 'ss_epxr': 280,
         'ss_epxd': 560, 'base': 16, 'quote': 16}

_THIRD_KINDS = ('none', 'pos', 'mom', 'pos10', 'pos20', 'mom10', 'mom20')
_THIRD_NEEDS_EXTRA = ('pos10', 'pos20', 'mom10', 'mom20')
_FAR_FUTURE = 2 ** 40  # lock sentinel for an unresolved pick

# ------------------------------------------------------------------- rules
# Rule support (Dec 6, 2026 — Liam's option-B order): the phase 12c/12d/
# 12e + Dec-push rule specs whose filed win rates depend on a rule
# (flip / re-deal on a loss-cluster cell, streak-loss flip / re-deal,
# ninth_flip). Ported verbatim from rules12c._apply_rule /
# rules12d._apply_rule2 / rules_dp8._apply_rule2 for the modes and
# actions below; anything else FAILS LOUDLY (never silently ignored).
#   * modes: 'cell' (top pick's cell in the set), 'streak_loss'
#     (top pick's pair / any pair on a realised-loss streak >= n),
#     'cell_w2' (plain cell match; new actions redeal15/ninth_flip).
#   * actions: 'flip' (same symbol, opposite side; falls back to
#     re-deal), 'redeal' (next-ranked candidate), 'redeal3' (3rd
#     ranked), 'ninth_flip' (flip the 9th-ranked pick's direction).
#   * blends: pc_lib._combine, verbatim ('arith','geo','prod','max',
#     'min','pwprod','evpw','pwsum'); 'veto2' is a second veto level,
#     applied after 'veto' with identical semantics.
# Streak state is realised-pick state: it is updated only when a pick
# SETTLES (see PcForm.step). In replay the full bar series settles
# each pick by the next slot, matching the programme walk's immediate
# outcome knowledge; live, a still-open pick leaves the streak
# lagging until it settles -- an inherent property of streak rules,
# not a bug.
_RULE_MODES = ('cell', 'streak_loss', 'cell_w2')
_RULE_ACTIONS = ('flip', 'redeal', 'redeal3', 'ninth_flip')
_BLENDS = ('arith', 'geo', 'prod', 'max', 'min', 'pwprod', 'evpw',
           'pwsum')
_CELL_FACTORS = {
    'dir_epxq_wday': ('dir', 'epxq', 'wday'),
    'sym_dir_wday_isoband': ('sym', 'dir', 'wday', 'isoband'),
    'dir_posq_wday': ('dir', 'posq', 'wday'),
    'dir_trq': ('dir', 'trq'),
    'dir_trq_week': ('dir', 'trq', 'week'),
    'dir_dommod7': ('dir', 'dommod7'),
}
_RULE_NEEDS_EPXQ = ('dir_epxq_wday',)


# ---------------------------------------------------------------- tables
def load_tables(path):
    """Load a tables JSON as exported by build_tables.py."""
    with open(path) as fh:
        return json.load(fh)


def spec_needs_extra(spec):
    """True when the spec's third kind needs 10/20-min features from M5."""
    third = spec.get('third') or {}
    return third.get('kind') in _THIRD_NEEDS_EXTRA


def _validate_spec(spec):
    """Refuse specs the engine cannot convert faithfully (never fudge)."""
    if spec.get('hl') is not None:
        raise ValueError("spec uses 'hl' recency-weighted tables: "
                         "not convertible by this engine")
    if spec.get('veto2') is not None:
        v2 = spec['veto2']
        if v2.get('level') not in NKEYS:
            raise ValueError(f"veto2 level {v2.get('level')!r} unknown")
        if v2.get('level') in ('ss_epxr', 'ss_epxd'):
            raise ValueError("veto2 level needs rolling history: "
                             "not convertible")
    blend = spec.get('blend')
    if blend is not None and blend not in _BLENDS:
        raise ValueError(f"spec uses blend {blend!r}: only "
                         f"{', '.join(_BLENDS)} are convertible by this "
                         "engine")
    for comp_name in ('compA', 'compB'):
        comp = spec.get(comp_name)
        if not comp:
            continue
        if not (comp['kind'].startswith('board')
                or comp['kind'].startswith('ssp')):
            raise ValueError(f"{comp_name} kind {comp['kind']!r}: only "
                             "'board*'/'ssp*' convertible by this engine")
        for lv in comp['levels']:
            if lv not in NKEYS:
                raise ValueError(f"unknown level {lv!r}")
            if lv in ('ss_epxr', 'ss_epxd'):
                raise ValueError(f"level {lv!r} needs rolling history, "
                                 "not static edges: not convertible")
    third = spec.get('third') or {'kind': 'none', 'weight': 0.0}
    if third.get('kind') not in _THIRD_KINDS:
        raise ValueError(f"third kind {third.get('kind')!r}: not "
                         "convertible by this engine")
    veto = spec.get('veto')
    if veto and veto.get('level') not in NKEYS:
        raise ValueError(f"veto level {veto.get('level')!r} unknown")
    if veto and veto.get('level') in ('ss_epxr', 'ss_epxd'):
        raise ValueError("veto level needs rolling history: not convertible")
    rule = spec.get('rule')
    if rule is not None:
        if not isinstance(rule, dict):
            raise ValueError("spec['rule'] must be a dict")
        mode = rule.get('mode', 'cell')
        if mode not in _RULE_MODES:
            raise ValueError(f"rule mode {mode!r}: only "
                             f"{', '.join(_RULE_MODES)} are supported by "
                             "this engine")
        action = rule.get('action', 'redeal')
        if action not in _RULE_ACTIONS:
            raise ValueError(f"rule action {action!r}: only "
                             f"{', '.join(_RULE_ACTIONS)} are supported "
                             "by this engine")
        if mode in ('cell', 'cell_w2'):
            fam = rule.get('family')
            if fam not in _CELL_FACTORS:
                raise ValueError(f"rule family {fam!r}: not supported "
                                 "by this engine")
            for c in rule.get('cells', []):
                if len(c) != len(_CELL_FACTORS[fam]):
                    raise ValueError(f"rule cell {c!r} does not match "
                                     f"family {fam!r}")
        if mode == 'streak_loss':
            if rule.get('scope', 'pair') not in ('pair', 'global'):
                raise ValueError("streak_loss scope must be 'pair' or "
                                 "'global'")
            try:
                int(rule.get('streak_n', 2))
            except (TypeError, ValueError):
                raise ValueError("streak_loss needs an integer streak_n")
    gate = spec.get('_gate')
    if gate is not None:
        if not isinstance(gate, dict):
            raise ValueError("_gate must be a dict {kind, thr, min_n}")
        if gate.get('kind') not in ('ss', 'ss_wday'):
            raise ValueError(f"_gate kind {gate.get('kind')!r}: only "
                             "'ss'/'ss_wday' convertible by this engine")
        try:
            thr = float(gate.get('thr'))
            min_n = int(gate.get('min_n'))
        except (TypeError, ValueError):
            raise ValueError("_gate needs numeric thr and min_n")
        if not (0.0 <= thr <= 1.0) or min_n < 0:
            raise ValueError("_gate thr must be in [0, 1] and min_n >= 0")
        if ('fallback' in gate
                and not isinstance(gate['fallback'], bool)):
            raise ValueError("_gate fallback must be a bool")


# ---------------------------------------------------------------- helpers
def _pip_of(sym):
    return 0.01 if "JPY" in sym else 0.0001


def _pos32(h, l, c, idx):
    """Close position in the last-32-M15-bar range [0, 1]
    (verbatim cycle94u_best._pos32)."""
    if idx < 31:
        return None
    hh = float(np.max(h[idx - 31:idx + 1]))
    ll = float(np.min(l[idx - 31:idx + 1]))
    if hh <= ll:
        return None
    return (float(c[idx]) - ll) / (hh - ll)


def _rank(v):
    """Per-slot ranks 0..1 (pc_lib._rank, verbatim -- default argsort
    kind, do NOT stabilise)."""
    v = np.asarray(v, dtype=float)
    order = np.argsort(np.argsort(v))
    return order / max(len(v) - 1, 1)


def _bars_from_frame(df):
    """App frame (DataFrame with a time column and OHLC) ->
    (ts, o, h, l, c) numpy arrays sorted by time (verbatim 94u)."""
    if df is None or not len(df):
        return None
    try:
        tcol = next(c for c in df.columns
                    if c.lower() in ("datetime", "time", "timestamp"))
        ts = (pd.to_datetime(df[tcol], utc=True)
              .astype("int64") // 10 ** 9).to_numpy(np.int64)
        o = df["Open"].to_numpy(np.float64)
        h = df["High"].to_numpy(np.float64)
        l = df["Low"].to_numpy(np.float64)
        c = df["Close"].to_numpy(np.float64)
    except Exception:
        return None
    order = np.argsort(ts, kind="stable")
    return (ts[order], o[order], h[order], l[order], c[order])


def _trade_outcome(bars, sym, entry_s, side, dist_pips=FIXED_SL):
    """(exit_epoch, net) under the module outcome law at the fixed
    TP90/SL30 geometry (SL-first, 48h cap, cost 2.5); (None, None)
    while unresolved in the available bars. Verbatim
    cycle94u_best._trade_outcome."""
    ts, _o, h, l, c = bars
    idx = int(np.searchsorted(ts, entry_s - 900))
    if idx >= len(ts) or ts[idx] != entry_s - 900:
        return None, None
    ph = h[idx + 1:idx + 1 + MAXHOLD_BARS]
    pl = l[idx + 1:idx + 1 + MAXHOLD_BARS]
    fwd = ts[idx + 1:idx + 1 + MAXHOLD_BARS]
    entry = float(c[idx])
    pip = _pip_of(sym)
    dist_price = dist_pips * pip
    if side > 0:
        sl_hit = pl <= entry - dist_price
        tp_hit = ph >= entry + TP_FRAC * dist_price
    else:
        sl_hit = ph >= entry + dist_price
        tp_hit = pl <= entry - TP_FRAC * dist_price
    isl = int(np.argmax(sl_hit)) if sl_hit.any() else 10 ** 9
    itp = int(np.argmax(tp_hit)) if tp_hit.any() else 10 ** 9
    if isl == 10 ** 9 and itp == 10 ** 9:
        if len(ph) >= MAXHOLD_BARS:
            gross = side * (float(c[idx + MAXHOLD_BARS]) - entry) / pip
            return entry_s + MAX_HOLD * 3600, gross - COST_PIPS
        return None, None
    if isl <= itp:
        return int(fwd[isl]) + 900, -dist_pips - COST_PIPS
    return int(fwd[itp]) + 900, TP_FRAC * dist_pips - COST_PIPS


def trade_outcome(bars, sym, entry_s, side):
    """Public wrapper for _trade_outcome."""
    return _trade_outcome(bars, sym, entry_s, side)


def default_state_path(system_name):
    """data/walk_ledgers_new8/<system>.json inside the app tree
    (identical to core.new8_candidate.default_state_path)."""
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, "data", "walk_ledgers_new8",
                        f"{system_name}.json")


def fetch_m15_frames(state=None, symbols=None):
    """Shared Twelve M15 route (as cycle94u_best does). Lazy import so
    this engine imports cleanly without the app tree."""
    from core.cycle78_best import fetch_cycle78_m15_frames
    return fetch_cycle78_m15_frames(state=state,
                                    symbols=symbols or SYMBOLS)


# ------------------------------------------------------- 10/20-min extras
def _aggregate_m5(ts, o, h, l, c, width):
    """Clock-aligned aggregation of M5 bars to `width`-second bars
    (open first, high max, low min, close last; partial buckets
    allowed). Verbatim build_extra.py aggregate()."""
    b = ts - (ts % width)
    ub, start = np.unique(b, return_index=True)
    cnt = np.searchsorted(b, ub, side='right') - start
    mo = o[start]
    mh = np.array([h[s:s + n].max() for s, n in zip(start, cnt)])
    ml = np.array([l[s:s + n].min() for s, n in zip(start, cnt)])
    mc = c[start + cnt - 1]
    return ub.astype(np.int64), mo, mh, ml, mc


def _series_at(bars, T, width):
    """Last aggregated bar starting at or before T-1800 (the bar that
    contains T-1800). For 10-min bars T-1800 is an exact bucket start;
    for 20-min bars it falls inside the :20 bucket, so the containing
    bar (start T-1800-600) is used. Verbatim build_extra.py."""
    ub, _mo, mh, ml, mc = bars
    ip = int(np.searchsorted(ub, T - 1800, side='right')) - 1
    if ip < 0 or ub[ip] <= T - 1800 - width:
        return None
    return ip, mh, ml, mc


def _extra_from_agg(b10, b20, sym, T):
    """{ret10, ret20, pos10, pos20} for one symbol at slot T from
    pre-aggregated 10/20-min bars. ret = 16-bar return in pips at the
    bar containing T-1800 (float32 cast, 0.0 if <97 bars); pos = 32-bar
    range position at that bar (round 4dp, 0.5 if <32 bars / flat /
    missing bar). Neutral fill matches build_extra.py / pc_lib._EX."""
    pip = _pip_of(sym)
    feats = {}
    for bars, rk, pk, width in ((b10, 'ret10', 'pos10', 600),
                                (b20, 'ret20', 'pos20', 1200)):
        got = _series_at(bars, T, width)
        if got is None:
            feats[rk] = 0.0
            feats[pk] = 0.5
            continue
        ip, mh, ml, mc = got
        if ip >= 96:
            feats[rk] = float(np.float32((mc[ip] - mc[ip - 16]) / pip))
        else:
            feats[rk] = 0.0
        if ip >= 31:
            hh = float(np.max(mh[ip - 31:ip + 1]))
            ll = float(np.min(ml[ip - 31:ip + 1]))
            if hh > ll:
                feats[pk] = round(float((float(mc[ip]) - ll)
                                      / (hh - ll)), 4)
            else:
                feats[pk] = 0.5
        else:
            feats[pk] = 0.5
    return feats


def extra_features_from_m5(m5_bars, T, agg_cache=None):
    """{sym: {ret10, ret20, pos10, pos20}} for slot T from M5 bar
    tuples {sym: (ts, o, h, l, c)}. agg_cache (optional dict) keeps
    the per-symbol 10/20-min aggregations across slots so a walk does
    not re-aggregate the whole M5 series per slot."""
    out = {}
    for sym, bars in (m5_bars or {}).items():
        if bars is None:
            continue
        if agg_cache is not None and sym in agg_cache:
            b10, b20 = agg_cache[sym]
        else:
            ts, o, h, l, c = bars
            b10 = _aggregate_m5(ts, o, h, l, c, 600)
            b20 = _aggregate_m5(ts, o, h, l, c, 1200)
            if agg_cache is not None:
                agg_cache[sym] = (b10, b20)
        out[sym] = _extra_from_agg(b10, b20, sym, T)
    return out


# ------------------------------------------------------------- key/scoring
def _key(level, row):
    """Table key for one candidate row (pc_lib KEYFNS, verbatim)."""
    si = row['symi']
    s01 = row['side01']
    base = si * 2 + s01
    if level == 'side':
        return s01
    if level == 'ss':
        return base
    if level == 'ss_trq':
        return base * 5 + row['trq']
    if level == 'ss_posq':
        return base * 10 + row['posq']
    if level == 'ss_wday':
        return base * 5 + row['wday']
    if level == 'ss_week':
        return base * 5 + (row['week'] - 1)
    if level == 'ss_trq_posq':
        return (base * 5 + row['trq']) * 10 + row['posq']
    if level == 'ss_posq_wday':
        return (base * 10 + row['posq']) * 5 + row['wday']
    if level == 'ss_year':
        return base * 6 + row['year']
    if level == 'ss_wday_week':
        return (base * 5 + row['wday']) * 5 + (row['week'] - 1)
    if level == 'ss_week_year':
        return (base * 5 + (row['week'] - 1)) * 6 + row['year']
    if level == 'ss_epxq':
        return base * 5 + row['epxq']
    if level == 'ss_epxr':
        return base * 5 + row['epxr']
    if level == 'ss_epxd':
        return base * 10 + row['epxd']
    if level == 'base':
        return CURR.index(row['sym'][:3]) * 2 + s01
    if level == 'quote':
        return CURR.index(row['sym'][3:]) * 2 + s01
    raise ValueError(f"unknown level {level!r}")


def _shrink(groups, pw0, levels, K, row):
    """Hierarchical shrinkage pw for one candidate row."""
    pw = float(pw0)
    for lv in levels:
        n, w = groups[lv].get(str(_key(lv, row)), (0, 0.0))
        pw = (float(w) + K * pw) / (float(n) + K)
    return pw


def _comp_value(comp, groups, pw0, row):
    """Component value for one candidate row: EV (board*) or pw (ssp*)."""
    pw = _shrink(groups, pw0, comp['levels'], comp['K'], row)
    if comp['kind'].startswith('board'):
        return pw * TP - (1.0 - pw) * SL
    return pw


def _comp_pw(comp, groups, pw0, row):
    """Shrunk win probability for one candidate row (pc_lib.comp_pw_all)."""
    return _shrink(groups, pw0, comp['levels'], comp['K'], row)


def _combine_vals(valsA, valsB, pwA, pwB, wA, blend):
    """pc_lib._combine, verbatim: combine two component value arrays
    into one base score (ranks via _rank)."""
    rA = _rank(valsA) if valsA is not None else None
    rB = _rank(valsB) if valsB is not None else None
    if rA is not None and rB is not None:
        b = blend or 'arith'
        if b == 'arith':
            return wA * rA + (1.0 - wA) * rB
        if b == 'geo':
            return np.sqrt(np.maximum(rA * rB, 0.0))
        if b == 'prod':
            return rA * rB
        if b == 'max':
            return np.maximum(rA, rB)
        if b == 'min':
            return np.minimum(rA, rB)
        if b == 'pwprod':
            return _rank(pwA * pwB)
        if b == 'evpw':
            return _rank(valsA * pwB)
        if b == 'pwsum':
            return _rank(pwA + pwB)
        raise ValueError(f"unknown blend {b!r}")
    if rA is not None:
        return rA
    if rB is not None:
        return rB
    return None


def _third_value(kind, row):
    """Third-leg value for one candidate row (signed/adjusted)."""
    s01 = row['side01']
    if kind == 'mom':
        v = row['ret16']
        return v if s01 == 1 else -v
    if kind == 'pos':
        v = row['pos']
        return v if s01 == 1 else 1.0 - v
    if kind == 'mom10':
        v = row['ret10']
        return v if s01 == 1 else -v
    if kind == 'mom20':
        v = row['ret20']
        return v if s01 == 1 else -v
    if kind == 'pos10':
        v = row['pos10']
        return v if s01 == 1 else 1.0 - v
    if kind == 'pos20':
        v = row['pos20']
        return v if s01 == 1 else 1.0 - v
    raise ValueError(f"unknown third kind {kind!r}")


def score_rows(rows, spec, tables):
    """Score candidate rows -> np.ndarray of scores, same order as rows.

    rows: list of dicts in walk order (symbol order, BUY before SELL),
    each with sym, symi, side01, entry_px and the features the spec's
    levels/third need: pos, ret16, ret10/ret20, pos10/pos20, trq,
    posq, wday, week, year, epxq. Missing features raise KeyError.
    tables: loaded tables JSON (groups/pw0)."""
    _validate_spec(spec)
    groups = tables['groups']
    pw0 = tables['pw0']
    n = len(rows)
    if n == 0:
        return np.zeros(0, dtype=float)
    vals = {}
    pws = {}
    for comp_name in ('A', 'B'):
        comp = spec.get('comp' + comp_name)
        if not comp:
            continue
        vals[comp_name] = np.array(
            [_comp_value(comp, groups, pw0, r) for r in rows], dtype=float)
        pws[comp_name] = np.array(
            [_comp_pw(comp, groups, pw0, r) for r in rows], dtype=float)
    third = spec.get('third') or {'kind': 'none', 'weight': 0.0}
    valT = None
    if third.get('kind') not in (None, 'none'):
        valT = np.array([_third_value(third['kind'], r) for r in rows],
                        dtype=float)
    wA = spec.get('wA', 0.5)
    wT = third.get('weight', 0.0)
    base = _combine_vals(vals.get('A'), vals.get('B'),
                         pws.get('A'), pws.get('B'), wA,
                         spec.get('blend'))
    if base is None:
        base = _rank(valT) if valT is not None else np.zeros(n, dtype=float)
    if valT is not None and wT > 0.0:
        score = (1.0 - wT) * base + wT * _rank(valT)
    else:
        score = base
    for veto in (spec.get('veto'), spec.get('veto2')):
        if not veto:
            continue
        veto_vals = np.array(
            [_shrink(groups, pw0, [veto['level']], 5.0, r) for r in rows],
            dtype=float)
        ev = veto_vals * TP - (1.0 - veto_vals) * SL
        if veto.get('mode') == 'veto':
            keep = ev >= float(veto.get('thr', 0.0))
            if keep.any():
                score = np.where(keep, score, -np.inf)
        elif veto.get('mode') == 'boost':
            score = score + np.where(
                ev > float(veto.get('thr', 10.0)),
                float(veto.get('delta', 0.10)), 0.0)
        else:
            raise ValueError(f"unknown veto mode {veto.get('mode')!r}")
    return score


def gate_admitted(spec, tables):
    """Admitted gate-cell keys for a gated spec (Batch-E G2), as a set
    of int keys, or None when the spec has no `_gate`. The gate level
    is the gate kind itself ('ss' / 'ss_wday'): the cell key is that
    level's key encoding (see _key), and the (n, w) counts are the
    level's DISC-fitted table from the tables JSON -- the same fit
    `pc_lib_gate.build_gate` builds from DISC rows (admit iff
    n >= min_n and w/n >= thr). Raises if the tables lack the gate
    level (fail loudly, never score ungated)."""
    gate = spec.get('_gate')
    if not gate:
        return None
    level = gate['kind']
    groups = tables.get('groups', {})
    if level not in groups:
        raise ValueError(f"spec has _gate kind {level!r} but tables "
                         "have no group for that level")
    thr = float(gate['thr'])
    min_n = int(gate['min_n'])
    adm = set()
    for key_str, (n, w) in groups[level].items():
        n = float(n)
        w = float(w)
        if n >= min_n and n > 0 and (w / n) >= thr:
            adm.add(int(key_str))
    return adm


def apply_gate(rows, spec, tables):
    """Admission-gate filter (Batch-E G2, verbatim `walk_gated`):
    keep only candidate rows whose gate cell is admitted; if none is
    admitted, fall back to all rows when fallback is True (default),
    else return no rows (no pick at that slot). Returns
    (kept_rows, gated_out) where gated_out is True only when the
    gate emptied the slot with fallback False. Inactive (returns
    rows unchanged) for specs without `_gate`."""
    adm = gate_admitted(spec, tables)
    if adm is None:
        return rows, False
    level = spec['_gate']['kind']
    kept = [r for r in rows if _key(level, r) in adm]
    if kept:
        return kept, False
    if spec['_gate'].get('fallback', True):
        return rows, False
    return [], True


# ------------------------------------------------------------ rule support
class StreakState:
    """Per-walk realised-pick streak state (rules12d._Streak, verbatim).
    A pair's streak counts consecutive realised picks OF THAT PAIR
    (other pairs' picks do not reset it); global_loss counts
    consecutive realised losses on any pair; broke = pairs whose >=2
    win streak was just broken by a loss (cleared when the pair is
    picked again or the break rule fires). Pairs are (symbol, side01).
    Only global_loss resets on a no-pick slot (reset_none)."""

    def __init__(self):
        self.loss = {}
        self.win = {}
        self.global_loss = 0
        self.broke = set()

    def update(self, pair, win):
        if win:
            self.win[pair] = self.win.get(pair, 0) + 1
            self.loss[pair] = 0
            self.global_loss = 0
            self.broke.discard(pair)
        else:
            if self.win.get(pair, 0) >= 2:
                self.broke.add(pair)
            self.loss[pair] = self.loss.get(pair, 0) + 1
            self.win[pair] = 0
            self.global_loss += 1

    def reset_none(self):
        self.global_loss = 0

    def to_dict(self):
        return {"loss": {f"{s},{d}": n
                         for (s, d), n in self.loss.items()},
                "win": {f"{s},{d}": n
                        for (s, d), n in self.win.items()},
                "global_loss": int(self.global_loss),
                "broke": [[s, d] for (s, d) in sorted(self.broke)]}

    @classmethod
    def from_dict(cls, d):
        st = cls()
        if not d:
            return st
        for k, v in (d.get("loss") or {}).items():
            s, dd = k.rsplit(",", 1)
            st.loss[(s, int(dd))] = int(v)
        for k, v in (d.get("win") or {}).items():
            s, dd = k.rsplit(",", 1)
            st.win[(s, int(dd))] = int(v)
        st.global_loss = int(d.get("global_loss", 0))
        st.broke = {(s, int(dd)) for s, dd in (d.get("broke") or [])}
        return st


def _norm_rule(rule):
    """Normalise a rule dict (rules12c._norm_rule, verbatim)."""
    if rule is None:
        return None
    r = dict(rule)
    r['cell_set'] = {tuple(c) for c in r.get('cells', [])}
    r['mode'] = r.get('mode', 'cell')
    return r


def _rule_needs_streak(spec):
    """True when the spec's rule needs realised-pick streak state."""
    rule = (spec or {}).get('rule')
    return bool(rule) and rule.get('mode') == 'streak_loss'


def _slot_factors(T):
    """Calendar factors for slot epoch T (UTC date): ISO week/band and
    day-of-month mod 7 (rules12c._factors / fam_W3 cell_key_r)."""
    day = pd.Timestamp(T, unit="s", tz="UTC")
    iso = int(day.isocalendar()[1])
    return {'isoweek': iso, 'isoband': (iso - 1) // 13,
            'dommod7': int(day.day) % 7}


def _cell_key(row, T, family, factors=None):
    """Cell key for one candidate row at slot T (rules12c.cell_key,
    verbatim for the supported families). row carries the app row
    features (side01/symi/wday/week/trq/posq/epxq); isoband/dommod7
    come from the slot date."""
    if family not in _CELL_FACTORS:
        raise ValueError(f"unknown rule family {family!r}")
    if factors is None:
        factors = _slot_factors(T)
    vals = {
        'dir': row['side01'],
        'sym': row['symi'],
        'wday': row['wday'],
        'week': row['week'],
        'trq': row['trq'],
        'posq': row['posq'],
        'epxq': row['epxq'],
        'isoband': factors['isoband'],
        'dommod7': factors['dommod7'],
        'base': CURR.index(row['sym'][:3]),
        'quote': CURR.index(row['sym'][3:]),
    }
    return tuple(vals[f] for f in _CELL_FACTORS[family])


def _redeal_target(rows_idx, order, best_i, prev, skip=0):
    """Next-ranked candidate (in `order`) other than best_i and prev;
    skip=N takes the (N+1)-th such candidate (rules12d._redeal_target,
    verbatim). rows_idx: [(sym, side01)] in walk order."""
    cands = [int(i) for i in order
             if int(i) != best_i and rows_idx[int(i)] != prev]
    if not cands:
        return best_i
    return cands[skip] if len(cands) > skip else cands[0]


def apply_rule(rows, order, best_i, prev, rule, streak, T):
    """Rule step after the hard 2-day step (rules12c._apply_rule /
    rules12d._apply_rule2 / rules_dp8._apply_rule2, for the supported
    modes/actions only). rows: candidate dicts in walk order; order:
    ranked indices (best first); best_i: post-hard-step pick index;
    prev: (sym, side01) of the previous slot's pick or None; streak:
    StreakState or None (required for streak_loss); T: slot epoch.
    Returns the ruled pick index (may equal best_i)."""
    if rule is None:
        return best_i
    mode = rule.get('mode', 'cell')
    if mode not in _RULE_MODES:
        raise ValueError(f"rule mode {mode!r}: not supported by this "
                         "engine")
    action = rule.get('action', 'redeal')
    if action not in _RULE_ACTIONS:
        raise ValueError(f"rule action {action!r}: not supported by "
                         "this engine")
    rows_idx = [(r['sym'], r['side01']) for r in rows]
    top = rows_idx[best_i]
    fire = False
    if mode == 'cell':
        fire = _cell_key(rows[best_i], T,
                         rule['family']) in rule['cell_set']
    elif mode == 'streak_loss':
        if streak is None:
            raise ValueError("streak_loss rule needs streak state")
        n = int(rule.get('streak_n', 2))
        if rule.get('scope', 'pair') == 'global':
            fire = streak.global_loss >= n
        else:
            fire = streak.loss.get(top, 0) >= n
    elif mode == 'cell_w2':
        fire = _cell_key(rows[best_i], T,
                         rule['family']) in rule['cell_set']
    if not fire:
        return best_i
    if mode == 'cell_w2' and action == 'ninth_flip':
        # W4: flip the NINTH-best pick's direction and enter it.
        if len(order) > 8:
            si0, s01_0 = rows_idx[int(order[8])]
            alt = (si0, 1 - s01_0)
            if alt in rows_idx and alt != prev:
                return rows_idx.index(alt)
        return best_i
    if action == 'flip':
        alt = (top[0], 1 - top[1])
        if alt in rows_idx and alt != prev:
            return rows_idx.index(alt)
    elif action == 'redeal3':
        return _redeal_target(rows_idx, order, best_i, prev, skip=1)
    return _redeal_target(rows_idx, order, best_i, prev, skip=0)


# ------------------------------------------------------------ bar features
def _slot_rows(m15_bars, T, spec, tables, extra=None):
    """Candidate rows for slot T (epoch, floored check hour) from M15
    bar tuples {sym: (ts, o, h, l, c)}: per symbol present with a usable
    -15 state and an entry bar. Order = SYMBOLS order, BUY before SELL
    per symbol (walk order)."""
    levels_used = set()
    for comp_name in ('compA', 'compB'):
        comp = spec.get(comp_name)
        if comp:
            levels_used.update(comp['levels'])
    veto = spec.get('veto')
    if veto:
        levels_used.add(veto['level'])
    veto2 = spec.get('veto2')
    if veto2:
        levels_used.add(veto2['level'])
    need_epxq = 'ss_epxq' in levels_used
    rule = spec.get('rule')
    if rule and rule.get('family') in _RULE_NEEDS_EPXQ:
        need_epxq = True
    if need_epxq and 'epxq_edges' not in tables:
        raise ValueError("spec needs ss_epxq but tables have no "
                         "epxq_edges")
    if spec_needs_extra(spec) and extra is None:
        raise ValueError("spec third kind "
                         f"{(spec.get('third') or {}).get('kind')!r} needs "
                         "10/20-min features: pass extra= or m5_bars=")
    per_sym = {}
    for sym in SYMBOLS:
        bars = m15_bars.get(sym)
        if bars is None:
            continue
        ts, _o, h, l, c = bars
        ip = int(np.searchsorted(ts, T - 1800))
        if ip >= len(ts) or ts[ip] != T - 1800:
            continue
        pos = _pos32(h, l, c, ip)
        if pos is None:
            continue
        ie = int(np.searchsorted(ts, T - 900))
        if ie >= len(ts) or ts[ie] != T - 900:
            continue
        ret16 = 0.0
        if ip >= 96:
            ret16 = float(np.float32((c[ip] - c[ip - 16])
                                     / _pip_of(sym)))
        per_sym[sym] = {"sym": sym, "symi": SYM_IDX[sym],
                        "pos": round(float(pos), 4), "ret16": ret16,
                        "entry_px": float(c[ie])}
    present = [s for s in SYMBOLS if s in per_sym]
    if not present:
        return []
    bmom = float(np.mean([per_sym[s]["ret16"] for s in present]))
    trq = int(np.digitize(bmom, tables["trq_edges"]))
    day = pd.Timestamp(T, unit="s", tz="UTC")
    wday = int(day.weekday())
    week = (int(day.day) - 1) // 7 + 1
    year = int(day.year) - 2020
    rows = []
    for sym in present:
        r = per_sym[sym]
        epxq = None
        if need_epxq:
            epxq = int(np.digitize(r["entry_px"],
                                  tables["epxq_edges"][sym]))
        ex = (extra or {}).get(sym) or {}
        for side01 in (1, 0):
            adj = r["pos"] if side01 == 1 else 1.0 - r["pos"]
            posq = int(np.digitize(adj, tables["posq10_edges"]))
            row = {"sym": sym, "symi": r["symi"], "side01": side01,
                   "side": 1 if side01 == 1 else -1,
                   "pos": r["pos"], "ret16": r["ret16"],
                   "ret10": ex.get("ret10", 0.0),
                   "ret20": ex.get("ret20", 0.0),
                   "pos10": ex.get("pos10", 0.5),
                   "pos20": ex.get("pos20", 0.5),
                   "trq": trq, "posq": posq, "wday": wday,
                   "week": week, "year": year, "epxq": epxq,
                   "entry_px": r["entry_px"]}
            rows.append(row)
    return rows


def slot_scores(m15_bars, T, spec, tables, locked=(), extra=None,
                m5_bars=None):
    """Scored candidate rows for slot T: list of dicts in walk order
    (symbol order, BUY before SELL per symbol) with the blended score;
    symbols in `locked` are excluded (open-trade lock / account-open
    symbols). m15_bars: {sym: (ts, o, h, l, c)}. extra: optional
    {sym: {ret10, ret20, pos10, pos20}}; m5_bars: optional M5 bar
    tuples from which extra is computed (needed when the spec's third
    kind is pos10/pos20/mom10/mom20)."""
    _validate_spec(spec)
    if spec_needs_extra(spec) and extra is None and m5_bars is not None:
        extra = extra_features_from_m5(m5_bars, int(T))
    rows = _slot_rows(m15_bars, T, spec, tables, extra=extra)
    rows = [r for r in rows if r["sym"] not in set(locked)]
    # Admission gate (Batch-E G2): AFTER the lock, BEFORE scoring --
    # exactly walk_gated. Inactive for specs without _gate.
    rows, _gated_out = apply_gate(rows, spec, tables)
    if not rows:
        return []
    scores = score_rows(rows, spec, tables)
    out = []
    for r, sc in zip(rows, scores):
        # Full feature rows (not slim): the rule step in PcForm.step
        # needs the cell factors (wday/trq/posq/epxq/...) and the
        # replay section reads pos. Extra keys are inert for existing
        # readers (they index by key).
        d = dict(r)
        d["score"] = float(sc)
        out.append(d)
    return out


def score_slot_from_bars(m15_bars, T, spec, tables, locked=(),
                         extra=None, m5_bars=None):
    """Alias of slot_scores (same signature)."""
    return slot_scores(m15_bars, T, spec, tables, locked=locked,
                       extra=extra, m5_bars=m5_bars)


# ------------------------------------------------------------------- form
class PcForm:
    """The walked slot stream for one sub-cycle. Persisted: the
    open-trade lock state, the delivered ledger, the processed checks
    (stamps + floored epochs, so a re-step under any stamp format for
    the same slot returns the recorded pick instead of delivering
    twice), and prev_pick (the hard step's previous-slot pick).

    Ledger JSON shape is cycle94u's, plus `swapped` on each delivered
    row and `prev_pick` under `fill`:
      {"system": ..., "fill": {"open_until": {...},
       "processed_T": [...], "prev_pick": [sym, side01] | null},
       "delivered": [...], "processed": [...]}.
    Rule specs additionally persist `streak` under `fill`
    (StreakState.to_dict); specs without a streak rule carry no
    `streak` key and walk exactly as before.
    """

    def __init__(self, system_name, spec, tables_path, check_hour,
                 path=None, tables=None):
        self.system_name = system_name
        self.spec = spec
        self.tables_path = tables_path
        self.check_hour = check_hour
        self.path = path or default_state_path(system_name)
        self._tables = tables
        self.open_until = {}
        self.delivered = []
        self.processed = []
        self.processed_T = []
        self.prev_pick = None
        self._agg_cache = {}
        self._rule = _norm_rule(spec.get('rule'))
        self._streak = (StreakState() if _rule_needs_streak(spec)
                        else None)
        self._load()

    @property
    def tables(self):
        if self._tables is None:
            self._tables = load_tables(self.tables_path)
        return self._tables

    def _load(self):
        if not self.path or not os.path.exists(self.path):
            return
        try:
            with open(self.path) as fh:
                d = json.load(fh)
        except Exception:
            return
        fill = d.get("fill", {})
        self.open_until = {k: int(v)
                           for k, v in fill.get("open_until", {}).items()}
        self.processed = d.get("processed", [])
        self.processed_T = [int(x) for x in fill.get("processed_T", [])]
        pp = fill.get("prev_pick")
        self.prev_pick = (pp[0], int(pp[1])) if pp else None
        if self._streak is not None and fill.get("streak") is not None:
            self._streak = StreakState.from_dict(fill["streak"])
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
            fill = {"open_until": self.open_until,
                    "processed_T": self.processed_T,
                    "prev_pick": (list(self.prev_pick)
                                  if self.prev_pick else None)}
            if self._streak is not None:
                fill["streak"] = self._streak.to_dict()
            json.dump({"system": self.system_name,
                       "fill": fill,
                       "delivered": ser(self.delivered),
                       "processed": self.processed}, fh)

    def _settle(self, m15_bars):
        """Settle delivered picks whose outcome is determined by the
        bars in hand, then rebuild the open-trade lock from each
        symbol's latest pick: its true exit epoch once settled, else
        the far-future sentinel (still locked). Verbatim the 94u
        _settle semantics."""
        for r in self.delivered:
            if r.get("net_pips") is not None:
                continue
            bars = m15_bars.get(r["symbol"])
            if bars is None:
                continue
            entry_s = int(pd.Timestamp(r["entry_time"]).timestamp())
            side = 1 if r["direction"] == "BUY" else -1
            ex, net = _trade_outcome(bars, r["symbol"], entry_s, side)
            if ex is None:
                continue
            r["net_pips"] = float(net)
            r["exit_time"] = pd.Timestamp(
                _dt.datetime.utcfromtimestamp(ex))
        latest = {}
        for r in self.delivered:
            if r.get("net_pips") is not None:
                latest[r["symbol"]] = int(
                    pd.Timestamp(r["exit_time"]).timestamp())
            else:
                latest[r["symbol"]] = _FAR_FUTURE
        self.open_until = latest

    def step(self, frames, check_time_utc, m15_frames,
             open_symbols=(), m5_frames=None):
        """Walk one slot. WARNING: no hour guard here -- the caller
        (the combined router) must only step this form at its own
        check hour; a direct call at a non-own hour returns an
        off-design pick. (Same caveat as cycle94u_best._Form.)"""
        chk = pd.Timestamp(check_time_utc)
        T = int(chk.timestamp())
        T -= T % 3600  # entries fire at H:00 UTC
        if T in self.processed_T or str(chk) in self.processed:
            return [r for r in self.delivered
                    if int(pd.Timestamp(r["entry_time"])
                           .timestamp()) == T]
        if m15_frames is None:
            m15_frames = fetch_m15_frames()
        m15_bars = {}
        for sym in SYMBOLS:
            fr = m15_frames.get(sym) if m15_frames else None
            if fr is None:
                continue
            b = fr if isinstance(fr, tuple) else _bars_from_frame(fr)
            if b is not None:
                m15_bars[sym] = b
        m5_bars = None
        if m5_frames is not None and spec_needs_extra(self.spec):
            m5_bars = {}
            for sym in SYMBOLS:
                fr = m5_frames.get(sym) if m5_frames else None
                if fr is None:
                    continue
                b = fr if isinstance(fr, tuple) else _bars_from_frame(fr)
                if b is not None:
                    m5_bars[sym] = b
        # Snapshot unsettled picks BEFORE _settle, so the streak state
        # can be updated with exactly the newly settled ones below.
        _unsettled = [r for r in self.delivered
                      if r.get("net_pips") is None]
        self._settle(m15_bars)
        if self._streak is not None:
            # Newly settled picks update the streak state (delivery
            # order) BEFORE this slot is scored. In replay the full
            # bar series settles each pick by the next slot, matching
            # the programme walk's immediate outcome knowledge; live,
            # a still-open pick leaves the streak lagging until it
            # settles. win = 1 iff net_pips > 0 (master WIN, verbatim).
            for r in _unsettled:
                if r.get("net_pips") is not None:
                    _side01 = 1 if r["direction"] == "BUY" else 0
                    self._streak.update(
                        (r["symbol"], _side01),
                        1 if float(r["net_pips"]) > 0 else 0)
        locked = {s for s, ex in self.open_until.items() if ex > T}
        locked |= set(open_symbols or ())
        extra = None
        if m5_bars is not None:
            extra = extra_features_from_m5(m5_bars, T,
                                           agg_cache=self._agg_cache)
        cands = slot_scores(m15_bars, T, self.spec, self.tables,
                            locked=locked, extra=extra)
        out = []
        if cands:
            # pc_lib.walk order: descending score, stable (walk order
            # breaks ties). Hard step: argmax == prev_pick -> second.
            order = np.argsort(
                -np.array([c["score"] for c in cands], dtype=float),
                kind="stable")
            best_i = int(order[0])
            swapped = False
            if (self.prev_pick is not None and len(order) > 1
                    and (cands[best_i]["sym"],
                         cands[best_i]["side01"]) == self.prev_pick):
                best_i = int(order[1])
                swapped = True
            if self._rule is not None:
                # Rule step AFTER the hard 2-day step (programme walk
                # order). The delivered pick's score is the RULED
                # pick's score, as in the programme walk.
                best_i = apply_rule(cands, order, best_i, self.prev_pick,
                                    self._rule, self._streak, T)
            best = cands[best_i]
            entry_candle = pd.Timestamp(
                _dt.datetime.utcfromtimestamp(T))
            dd = {"check": chk, "symbol": best["sym"],
                  "direction": "BUY" if best["side"] > 0 else "SELL",
                  "entry_candle": entry_candle,
                  "entry_time": entry_candle,
                  "entry_px": float(best["entry_px"]),
                  "tp_pips": float(FIXED_TP),
                  "sl_pips": float(FIXED_SL),
                  "exit_time": entry_candle
                  + pd.Timedelta(hours=MAX_HOLD),
                  "dist": float(FIXED_SL),
                  "layer": "score:%s" % self.spec.get("name",
                                                      self.system_name),
                  "system": self.system_name,
                  "score": float(best["score"]),
                  "swapped": bool(swapped),
                  "net_pips": None}
            self.delivered.append(dd)
            self.open_until[best["sym"]] = T + MAX_HOLD * 3600
            self.prev_pick = (best["sym"], int(best["side01"]))
            out.append(dd)
        else:
            self.prev_pick = None
            if self._streak is not None:
                # Programme walk: a no-pick slot resets only the
                # global loss streak; pair/win streaks persist.
                self._streak.reset_none()
        self.processed.append(str(chk))
        self.processed_T.append(T)
        self.save()
        return out
