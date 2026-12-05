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
  * Combine (arith only): base = wA*rank(valA) + (1-wA)*rank(valB);
    single comp -> rank of that comp; no comps -> rank of third (or 0).
    _rank(v) = argsort(argsort(v)) / (len-1), SAME argsort semantics as
    pc_lib._rank (default kind -- do NOT make it stable).
  * Third: mom -> signed RET16; pos -> adj POS (pos BUY, 1-pos SELL);
    mom10/mom20 -> signed RET10/RET20; pos10/pos20 -> adj POS10/POS20.
    score = (1-wT)*base + wT*rank(third) when wT > 0.
  * Veto: level fitted on DISC with K=5 board EV; mode veto -> score -inf
    where EV < thr, only if at least one candidate keeps; mode boost ->
    +delta where EV > thr.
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

Specs the engine REFUSES (fail loudly, never fudge): kind 'net'/'tpsl'
comps, 'hl' recency-weighted tables, 'veto2', any blend other than
arith/None, third kinds settle_*/tpsl*, levels ss_epxr/ss_epxd (their
keys need rolling history, not static edges). None of the 33 filed
specs uses any of these.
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
        raise ValueError("spec uses 'veto2': not convertible by this engine")
    blend = spec.get('blend')
    if blend is not None and blend != 'arith':
        raise ValueError(f"spec uses blend {blend!r}: only 'arith' "
                         "is convertible by this engine")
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
    for comp_name in ('A', 'B'):
        comp = spec.get('comp' + comp_name)
        if not comp:
            continue
        vals[comp_name] = np.array(
            [_comp_value(comp, groups, pw0, r) for r in rows], dtype=float)
    third = spec.get('third') or {'kind': 'none', 'weight': 0.0}
    valT = None
    if third.get('kind') not in (None, 'none'):
        valT = np.array([_third_value(third['kind'], r) for r in rows],
                        dtype=float)
    wA = spec.get('wA', 0.5)
    wT = third.get('weight', 0.0)
    if 'A' in vals and 'B' in vals:
        base = wA * _rank(vals['A']) + (1.0 - wA) * _rank(vals['B'])
    elif 'A' in vals:
        base = _rank(vals['A'])
    elif 'B' in vals:
        base = _rank(vals['B'])
    elif valT is not None:
        base = _rank(valT)
    else:
        base = np.zeros(n, dtype=float)
    if valT is not None and wT > 0.0:
        score = (1.0 - wT) * base + wT * _rank(valT)
    else:
        score = base
    veto = spec.get('veto')
    if veto:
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
    need_epxq = 'ss_epxq' in levels_used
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
        out.append({"sym": r["sym"], "symi": r["symi"],
                    "side": r["side"], "side01": r["side01"],
                    "entry_px": r["entry_px"], "score": float(sc)})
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
            json.dump({"system": self.system_name,
                       "fill": {"open_until": self.open_until,
                                "processed_T": self.processed_T,
                                "prev_pick": (list(self.prev_pick)
                                              if self.prev_pick else None)},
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
        self._settle(m15_bars)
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
        self.processed.append(str(chk))
        self.processed_T.append(T)
        self.save()
        return out
