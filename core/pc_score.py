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
    ss_patx -> (si*2+s01)*24+pat8*3+comp3 (94x tab; pat8 = sign
    pattern of side-adjusted ret32/ret8/ret2, comp3 = tercile of
    rng_ratio on tables['comp3_edges']);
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
`spec['rule']` (modes 'cell' / 'streak_loss' / 'cell_w2' /
'cell_prevquote_0' / 'cell4u'; actions 'flip' / 'redeal' / 'redeal3' /
'ninth_flip'), applied in PcForm.step AFTER the hard 2-day step,
exactly as the phase walks do. Blends ('arith','geo','prod','max',
'min','pwprod','evpw','pwsum') and a second veto level ('veto2') are
supported. Streak rules keep realised-pick streak state, updated
when picks settle and persisted under `fill.streak`. Mode
'cell_prevquote_0' (Dec 94x install, AJ6 matrix_rule._mode_fire
'prevquote_0'): the cell must hit AND the top pick's quote currency
must differ from the previous slot's pick quote currency (never fires
with no previous pick); 'flip' is a TRUE flip — same symbol, opposite
side (side01 0/1, so 1-s01 is the opposite side) — verified pick-for-
pick against the AJ6 walk. The AJ6 H1 factor 'h1ret4q' is the
side-adjusted tercile of the 4-H1-bar return as of signal time, built
from M5 bars (H1 = 12xM5, bar [T-7200,T-3600)); a rule family needing
H1/M5 factors requires m5_bars (fail loudly without them). 'cell4u'
(Dec 6, 2026 — phase-19 94u install) is a multi-family union flip:
groups=[{family, factors, cells}, ...]; it fires when the top pick's
context matches ANY group's cell. Its factors are ported verbatim from
rules_AJ3.factor_value / tf_AJ3.compute_raw (calendar + row +
realised-pick ctx + M5/H1 tercile bins as of signal time T-600, cuts
from tables['tf_cuts']); PcForm threads the realised-pick ctx
(prev/prev2/prev3 + wins) from its delivered ledger and builds the TF
bins from the M5 bars passed to step() -- a cell4u rule with no M5 bars
FAILS LOUDLY, never walks rule-less. Specs without a rule walk exactly
as before.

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
         'ss_epxd': 560, 'ss_patx': 1344, 'base': 16, 'quote': 16,
         # 94w (Dec 7, 2026): 'posq_phase' = posq*3 + phase (posq 0..4,
         # phase 0..2, 15 cells), verbatim rounds_94w walk._build_codes.
         'posq_phase': 15}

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
#     'cell_w2' (plain cell match; new actions redeal15/ninth_flip),
#     'cell_prevquote_0' (cell match AND top pick's quote currency
#     differs from the previous slot's pick quote currency;
#     matrix_rule._mode_fire 'prevquote_0', verbatim).
#     'cell4u' (multi-family union: top pick matches ANY group's
#     cell; see _CELL4U_FAMILIES and the cell4u section below).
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
# not a bug. The cell4u ctx (prev/prev2/prev3 + wins) is the same
# realised-pick state, threaded from the delivered ledger instead.
_RULE_MODES = ('cell', 'streak_loss', 'cell_w2', 'cell_prevquote_0',
               'cell4u')
_RULE_ACTIONS = ('flip', 'redeal', 'redeal3', 'ninth_flip')
_BLENDS = ('arith', 'geo', 'prod', 'max', 'min', 'pwprod', 'evpw',
           'pwsum',
           # 94w (Dec 7, 2026): 'arith_raw' = wA*valsA + (1-wA)*valsB on
           # the RAW component values (no ranking) -- verbatim
           # rounds_94w walk._score_all for a blend spec. The
           # programme scores the blend on raw pw; the engine's
           # 'arith' ranks each component first, which can pick a
           # different top candidate. No existing spec uses it.
           'arith_raw')
_CELL_FACTORS = {
    'dir_epxq_wday': ('dir', 'epxq', 'wday'),
    'sym_dir_wday_isoband': ('sym', 'dir', 'wday', 'isoband'),
    'dir_posq_wday': ('dir', 'posq', 'wday'),
    'dir_trq': ('dir', 'trq'),
    'dir_trq_week': ('dir', 'trq', 'week'),
    'dir_dommod7': ('dir', 'dommod7'),
    'aj6_dir_h1ret4q_halfmonth': ('dir', 'h1ret4q', 'halfmonth'),
    # 94w (Dec 7, 2026): cj1_domband4_h1ret48q5 -- domband4 = (day-1)//4
    # of the slot date; h1ret48q5 = quintile bin (0..4, -1 missing) of
    # the RAW 48-H1-bar return in pips at the H1 bar closing at/before
    # signal time T-600 (feat_CJ.Provider._cj_bin, verbatim; NOT
    # side-adjusted, unlike the AJ6 h1ret4q). Cells [[7,1],[0,0],[4,4]].
    'cj1_domband4_h1ret48q5': ('domband4', 'h1ret48q5'),
    # mar16 install (Dec 9, 2026, minimal patch): dir_domband =
    # (dir, domband), domband = (day-1)//10 of the slot date
    # (rules12c._FAM_FACTORS L92, verbatim).
    'dir_domband': ('dir', 'domband'),
    # 94x install (Dec 10, 2026): jd27/jd31 loss-cell families.
    # m5sign12 = sign of the M5 12-bar return at signal time T
    # (overlays_r2.M5Features._ret, verbatim); h1sign3 = sign of the
    # H1 3-bar return at signal time T (H1FromM5._ret over H1 bars
    # built 12xM5, verbatim). Factor values live on the candidate row
    # (see _sign_features_from_m5); 0 = missing / zero return.
    'sym_dir_m5sign12': ('sym', 'dir', 'm5sign12'),
    'sym_h1sign3_wday': ('sym', 'h1sign3', 'wday'),
    'sym_dir_h1sign3_wday': ('sym', 'dir', 'h1sign3', 'wday'),
}
# Rule families whose factors are M5/H1 sign features (built from
# stored M5 bars at slot time, never live API).
_SIGN_FAMILIES = ('sym_dir_m5sign12', 'sym_h1sign3_wday',
                  'sym_dir_h1sign3_wday')
_RULE_NEEDS_EPXQ = ('dir_epxq_wday',)
# Rule families whose factors need M5 bars at slot time (H1/M5
# timeframe factors, built from stored M5 only, never live API).
_RULE_NEEDS_M5 = ('aj6_dir_h1ret4q_halfmonth',
                  'cj1_domband4_h1ret48q5')

# ------------------------------------------------------- cell4u (Dec 6)
# Multi-family union rules (phase-17 AJ3 / phase-18 BJ3, ported
# verbatim from rules_AJ3.py): one rule carries groups=[{family,
# factors, cells}, ...]; it fires when the top pick matches ANY
# group's cell. The family name encodes its ordered factor tuple --
# _validate_spec rejects any group whose factors differ from it.
_CELL4U_FAMILIES = {
    'bj3_dir_dommod3_dommod5_prevdir':
        ('dir', 'dommod3', 'dommod5', 'prevdir'),
    'bj3_base_m15_ret16_m5_pos96_prevwin2':
        ('base', 'm15_ret16', 'm5_pos96', 'prevwin2'),
    'bj3_base_isoparity_prevdir_prevquote2':
        ('base', 'isoparity', 'prevdir', 'prevquote2'),
    'bj3_h1_ret4_m5_pos32_m5_ret48_samesym3':
        ('h1_ret4', 'm5_pos32', 'm5_ret48', 'samesym3'),
    'bj3_h1_trq_prevbase_prevwin2_wday':
        ('h1_trq', 'prevbase', 'prevwin2', 'wday'),
    # The phase-17 AJ3 u8 base families (aj3_94u_union-fullclean_
    # flip-u8-r8, superseded by the phase-19 install): registered so
    # the engine still reproduces the superseded base walk exactly;
    # not for new installs.
    'aj3_dir_h1_trq_m15_ret16_m5_pos96':
        ('dir', 'h1_trq', 'm15_ret16', 'm5_pos96'),
    'aj3_h1_ret8_isoband_m15_trq_m5_pos32':
        ('h1_ret8', 'isoband', 'm15_trq', 'm5_pos32'),
    'aj3_h1_ret4_isoband_m5_ret12_wday':
        ('h1_ret4', 'isoband', 'm5_ret12', 'wday'),
    'aj3_dommod13_isoparity_jpy_m15_ret16':
        ('dommod13', 'isoparity', 'jpy', 'm15_ret16'),
    'aj3_dommod13_h1_trq_isoband_m15_pos':
        ('dommod13', 'h1_trq', 'isoband', 'm15_pos'),
    'aj3_jpy_m15_ret16_m5_ret48_wday':
        ('jpy', 'm15_ret16', 'm5_ret48', 'wday'),
    'aj3_h1_trq_isoparity_jpy_wday':
        ('h1_trq', 'isoparity', 'jpy', 'wday'),
    'aj3_dommod7_h1_ret8_isoband_m5_ret48':
        ('dommod7', 'h1_ret8', 'isoband', 'm5_ret48'),
}
# Timeframe tercile-bin factors (tf_AJ3.py): 2D [slot, symbol] bins,
# h1_posq is 3D [slot, symbol, side], h1_trq is per-slot.
_TF_BIN_2D = {'m5_ret12', 'm5_ret48', 'm5_ret96', 'm5_pos32', 'm5_pos96',
              'h1_ret4', 'h1_ret8', 'h1_pos8', 'h1_pos16',
              'm15_pos', 'm15_ret16', 'm15_pos32'}
_TF_BIN_3D = {'h1_posq'}
# Realised-pick ctx factors the engine threads in PcForm.step
# (rules_dp16._ctx_margin_disagree semantics). 'disagree' is NOT
# threaded (it needs per-component argmaxes the engine does not
# expose) and 'margin_bin'/'score_bin' have no cuts inside a cell4u
# group (rules_AJ3 excludes score_bin cells from every union) --
# groups using any of those three FAIL validation, loudly.
_CELL4U_CTX_FACTORS = {
    'prevdir', 'prevjpy', 'prevwin', 'prevbase', 'prevquote',
    'samesym', 'prevlosssym', 'prevdir2', 'prevjpy2', 'prevwin2',
    'prevbase2', 'prevquote2', 'prevdir3', 'prevjpy3', 'prevwin3',
    'prevbase3', 'prevquote3', 'samesym3', 'streak2', 'streak3',
    'streak4', 'streak5', 'swapped',
}
_CELL4U_MODS = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31)
_CELL4U_FACTORS = (
    {'dir', 'sym', 'base', 'quote', 'jpy', 'wday', 'week', 'iso',
     'isoband', 'domband', 'isoparity', 'trq', 'posq', 'epxq',
     'm15_trq', 'm15_posq'}
    | _TF_BIN_2D | _TF_BIN_3D | {'h1_trq'} | _CELL4U_CTX_FACTORS
    | {f'dommod{n}' for n in _CELL4U_MODS}
    | {f'isomod{n}' for n in _CELL4U_MODS})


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
    # Per-spec SL (94x install): RR 1:3 is enforced by the caller --
    # TP is always 3xSL -- but the engine must at least refuse a
    # non-positive or non-numeric SL rather than silently walking 30.
    if spec.get('sl_pips') is not None:
        try:
            _sl = float(spec['sl_pips'])
        except (TypeError, ValueError):
            raise ValueError("spec['sl_pips'] must be a number")
        if _sl <= 0:
            raise ValueError("spec['sl_pips'] must be > 0")
    if spec.get('dup_days') is not None:
        if (not isinstance(spec['dup_days'], int)
                or isinstance(spec['dup_days'], bool)
                or spec['dup_days'] < 0):
            raise ValueError("spec['dup_days'] must be an int >= 0")
    if spec.get('rules') is not None and not isinstance(
            spec['rules'], list):
        raise ValueError("spec['rules'] must be a list of rule dicts")
    for rule in _all_rules(spec):
        if not isinstance(rule, dict):
            raise ValueError("spec rule must be a dict")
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
        if mode in ('cell', 'cell_w2', 'cell_prevquote_0'):
            fam = rule.get('family')
            if fam not in _CELL_FACTORS:
                raise ValueError(f"rule family {fam!r}: not supported "
                                 "by this engine")
            for c in rule.get('cells', []):
                if len(c) != len(_CELL_FACTORS[fam]):
                    raise ValueError(f"rule cell {c!r} does not match "
                                     f"family {fam!r}")
        if mode == 'cell4u':
            groups = rule.get('groups')
            if not isinstance(groups, list) or not groups:
                raise ValueError("cell4u rule needs a non-empty "
                                 "'groups' list")
            for g in groups:
                if not isinstance(g, dict):
                    raise ValueError("cell4u group must be a dict")
                fam = g.get('family')
                if fam not in _CELL4U_FAMILIES:
                    raise ValueError(f"cell4u family {fam!r}: not "
                                     "supported by this engine")
                if tuple(g.get('factors', [])) != _CELL4U_FAMILIES[fam]:
                    raise ValueError(f"cell4u family {fam!r} factors "
                                     f"{g.get('factors')!r} do not match "
                                     f"{_CELL4U_FAMILIES[fam]!r}")
                for f in g['factors']:
                    if f not in _CELL4U_FACTORS:
                        raise ValueError(f"cell4u factor {f!r}: not "
                                         "supported by this engine")
                cells = g.get('cells')
                if not isinstance(cells, list) or not cells:
                    raise ValueError(f"cell4u family {fam!r} needs a "
                                     "non-empty 'cells' list")
                for c in cells:
                    if len(c) != len(g['factors']):
                        raise ValueError(f"rule cell {c!r} does not match "
                                         f"family {fam!r}")
                    for v in c:
                        if not isinstance(v, str):
                            raise ValueError(f"rule cell {c!r}: cell "
                                             "values must be strings")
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
    if level == 'ss_patx':
        return base * 24 + row['pat8'] * 3 + row['comp3']
    if level == 'posq_phase':
        # 94w (Dec 7, 2026): verbatim rounds_94w walk._build_codes.
        return row['posq'] * 3 + row['phase']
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
        if b == 'arith_raw':
            # 94w: raw-value weighted mean (no ranking), verbatim
            # rounds_94w walk._score_all. valsA/valsB are the
            # component values (pw for ssp comps).
            return wA * valsA + (1.0 - wA) * valsB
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
    if r['mode'] == 'cell4u':
        r['group_sets'] = [{tuple(c) for c in g.get('cells', [])}
                           for g in r.get('groups', [])]
    return r


def _all_rules(spec):
    """Every rule dict on a spec, in application order: spec['rules']
    (a sequential chain -- 94x install, Dec 10, 2026: each rule sees
    the pick left by the previous one, programme ChainOverlay) or
    the single spec['rule'] when no list is present."""
    rules = (spec or {}).get('rules')
    if rules:
        return list(rules)
    rule = (spec or {}).get('rule')
    return [rule] if rule else []


def _rule_needs_streak(spec):
    """True when the spec's rule needs realised-pick streak state."""
    return any(r.get('mode') == 'streak_loss'
               for r in _all_rules(spec))


def _rule_needs_m5(spec):
    """True when the spec's rule needs M5 bars at slot time: mode
    'cell4u' (M5/H1 tercile bins from M5 bars at signal time), a
    rule family in _RULE_NEEDS_M5 (H1/M5 timeframe factors, e.g.
    aj6_dir_h1ret4q_halfmonth), or a sign family in _SIGN_FAMILIES
    (m5sign12 / h1sign3, 94x install)."""
    return any(r.get('mode') == 'cell4u'
               or r.get('family') in _RULE_NEEDS_M5
               or r.get('family') in _SIGN_FAMILIES
               for r in _all_rules(spec))
def _slot_factors(T):
    """Calendar factors for slot epoch T (UTC date): ISO week/band and
    day-of-month mod 7 (rules12c._factors / fam_W3 cell_key_r), plus
    halfmonth (0 if day <= 15 else 1; AJ6 date_parts, verbatim), plus
    domband4 = (day-1)//4 (CJ calendar, feat_CJ._cal: 0..7)."""
    day = pd.Timestamp(T, unit="s", tz="UTC")
    iso = int(day.isocalendar()[1])
    return {'isoweek': iso, 'isoband': (iso - 1) // 13,
            'dommod7': int(day.day) % 7,
            'halfmonth': 0 if int(day.day) <= 15 else 1,
            'domband4': (int(day.day) - 1) // 4,
            # mar16 install (Dec 9, 2026, minimal patch): domband =
            # (day-1)//10 (rules12c._factors, verbatim).
            'domband': (int(day.day) - 1) // 10}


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
        'domband4': factors['domband4'],
        'domband': factors['domband'],
        'halfmonth': factors['halfmonth'],
        'h1ret4q': row['h1ret4q'],
        'h1ret48q5': row['h1ret48q5'],
        # 94x install: M5/H1 sign factors, carried on the row by
        # _slot_rows from _sign_features_from_m5 (0 when unavailable).
        'm5sign12': row.get('m5sign12', 0),
        'h1sign3': row.get('h1sign3', 0),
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


# ------------------------------------------------------- cell4u support
def _tf_bin(v, cuts):
    """Tercile bin of a raw TF value ('0'/'1'/'2'); None when the
    value is missing or no cuts exist (tf_AJ3.bin_array, scalar)."""
    if v is None or cuts is None:
        return None
    try:
        v = float(v)
    except (TypeError, ValueError):
        return None
    if not np.isfinite(v):
        return None
    t1, t2 = float(cuts[0]), float(cuts[1])
    return '0' if v <= t1 else ('1' if v <= t2 else '2')


def _tf_ip_closed(ts, t_sig, width):
    """Index of the last bar that CLOSED at or before signal time
    t_sig (tf_AJ3._ip_closed, verbatim). -1 when no such bar exists."""
    return int(np.searchsorted(ts, t_sig - width, side='right')) - 1


def _tf_ret(ts, c, t_sig, width, n, pip):
    """(close of last bar closing at/before t_sig - close n bars
    earlier) / pip (tf_AJ3._ret, verbatim); NaN when unavailable."""
    ip = _tf_ip_closed(ts, t_sig, width)
    if ip < n:
        return float('nan')
    return float((c[ip] - c[ip - n]) / pip)


def _tf_pos(h, l, c, ts, t_sig, width, n):
    """Position of the last closed bar's close inside the high/low
    range of the last n bars (tf_AJ3._pos, verbatim); NaN when
    unavailable."""
    ip = _tf_ip_closed(ts, t_sig, width)
    if ip < n - 1:
        return float('nan')
    hh = float(np.max(h[ip - n + 1:ip + 1]))
    ll = float(np.min(l[ip - n + 1:ip + 1]))
    if hh <= ll:
        return float('nan')
    return float((c[ip] - ll) / (hh - ll))


# TF symbol universe, verbatim from tf_AJ3.py SYMBOLS (Dec-push
# phase-17 batch AJ3). The filed walk's TF arrays cover ONLY these
# 25 symbols: USDCAD, USDCHF and USDJPY are absent, so their M5/H1
# factors are unavailable (-1) on every slot and h1_trq is the
# cross-symbol mean over these 25 only. See _tf_bins_for_slot.
_TF_SYMBOLS = ("AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD",
               "CADCHF", "CADJPY", "CHFJPY", "EURAUD", "EURCAD",
               "EURCHF", "EURGBP", "EURJPY", "EURNZD", "EURUSD",
               "GBPAUD", "GBPCAD", "GBPCHF", "GBPJPY", "GBPNZD",
               "GBPUSD", "NZDCAD", "NZDCHF", "NZDJPY", "NZDUSD")


def _tf_bins_for_slot(m5_bars, T, cuts, cache=None):
    """Tercile bins of the M5/H1 timeframe features for slot T
    (tf_AJ3.compute_raw, per-slot slice, verbatim conventions).
    m5_bars: {sym: (ts, o, h, l, c)} M5 tuples; T: slot epoch;
    cuts: {factor: [t1, t2]} from tables['tf_cuts']; cache: optional
    dict the caller keeps across slots, {sym: (id(m5 tuple), H1 bars
    tuple)} -- the H1 aggregation (12xM5, same partial-bucket
    convention as _aggregate_m5) is built once per symbol.
    Returns {'bins': {factor: {sym: str|None}}, 'h1_trq': str|None,
    'h1_posq': {(sym, s01): str|None}, 'cuts': cuts}. M15 master
    factors (m15_ret16/m15_pos) are NOT computed here -- they come
    from the candidate row (ret16/pos) at factor time. A missing
    factor (no bars, no cuts, NaN raw) bins to None and never matches
    a cell, exactly as the programme walk's -1 bins.

    TF SYMBOL UNIVERSE (verbatim tf_AJ3.SYMBOLS): the filed walk's
    TF arrays cover ONLY these 25 symbols. tf_AJ3.py's SYMBOLS list
    omits USDCAD, USDCHF, USDJPY, so TF_AJ3_94u.npz has -1 (factor
    unavailable) for those three pairs on EVERY slot, and h1_trq is
    the nanmean of h1_ret8 over these 25 only. The engine reproduces
    that universe exactly: the three USD-quoted pairs get NO M5/H1
    bins here (their cell4u keys are None, exactly as in the filed
    walk) and are excluded from the h1_ret8 mean. This is a port of
    the ground-truth computation as filed, NOT a data fix: re-grading
    with a 28-symbol TF build is a separate grading decision (it
    would change the filed walk's numbers). See
    ENGINE_PATCH_cell4u.md §TF-universe.
    """
    t_sig = int(T) - 600  # SIGNAL time = check-10 min
    bins = {f: {} for f in ('m5_ret12', 'm5_ret48', 'm5_ret96',
                            'm5_pos32', 'm5_pos96', 'h1_ret4',
                            'h1_ret8', 'h1_pos8', 'h1_pos16')}
    h1_posq = {}
    ret8 = {}
    for sym in _TF_SYMBOLS:
        m5 = (m5_bars or {}).get(sym)
        if m5 is None:
            continue
        ts, o, h, l, c = m5
        if cache is not None:
            ent = cache.get(sym)
            if ent is not None and ent[0] == id(m5):
                h1 = ent[1]
            else:
                h1 = _aggregate_m5(ts, o, h, l, c, 3600)
                cache[sym] = (id(m5), h1)
        else:
            h1 = _aggregate_m5(ts, o, h, l, c, 3600)
        hts, _ho, hh, hl, hc = h1
        pip = _pip_of(sym)
        raw = {
            'm5_ret12': _tf_ret(ts, c, t_sig, 300, 12, pip),
            'm5_ret48': _tf_ret(ts, c, t_sig, 300, 48, pip),
            'm5_ret96': _tf_ret(ts, c, t_sig, 300, 96, pip),
            'm5_pos32': _tf_pos(h, l, c, ts, t_sig, 300, 32),
            'm5_pos96': _tf_pos(h, l, c, ts, t_sig, 300, 96),
            'h1_ret4': _tf_ret(hts, hc, t_sig, 3600, 4, pip),
            'h1_ret8': _tf_ret(hts, hc, t_sig, 3600, 8, pip),
            'h1_pos8': _tf_pos(hh, hl, hc, hts, t_sig, 3600, 8),
            'h1_pos16': _tf_pos(hh, hl, hc, hts, t_sig, 3600, 16),
        }
        ret8[sym] = raw['h1_ret8']
        for f, v in raw.items():
            bins[f][sym] = _tf_bin(v, (cuts or {}).get(f))
        pos16 = raw['h1_pos16']
        for s01 in (0, 1):
            adj = pos16 if s01 == 1 else 1.0 - pos16
            h1_posq[(sym, s01)] = _tf_bin(adj, (cuts or {}).get('h1_posq'))
    # h1_trq: tercile bin of the cross-symbol mean h1_ret8
    # (tf_AJ3.compute_raw: nanmean over symbols).
    finite = [v for v in ret8.values() if np.isfinite(v)]
    mean_ret8 = float(np.mean(finite)) if finite else float('nan')
    return {'bins': bins,
            'h1_trq': _tf_bin(mean_ret8, (cuts or {}).get('h1_trq')),
            'h1_posq': h1_posq, 'cuts': cuts or {}}


def _cell4u_factor_value(name, row, T, ctx, tf):
    """Canonical STRING value of one cell4u factor for the top pick
    (rules_AJ3.factor_value, verbatim, for the factors the engine
    supports). Returns None when the factor is unavailable at this
    slot -- a None factor never matches a cell."""
    ctx = ctx or {}
    tf = tf or {}
    cuts = tf.get('cuts') or {}
    bins = tf.get('bins') or {}
    sym = row['sym']
    si = row['symi']
    s01 = row['side01']
    if name == 'dir':
        return 'BUY' if s01 == 1 else 'SELL'
    if name == 'sym':
        return sym
    if name == 'base':
        return sym[:3]
    if name == 'quote':
        return sym[3:]
    if name == 'jpy':
        return '1' if 'JPY' in sym else '0'
    day = pd.Timestamp(T, unit='s', tz='UTC')
    if name == 'wday':
        return str(int(row['wday']))
    if name == 'week':
        return str(int(row['week']))
    if name in ('iso', 'isoband', 'isoparity') or name.startswith('isomod'):
        iso = int(day.isocalendar()[1])
        if name == 'iso':
            return str(iso)
        if name == 'isoband':
            return str((iso - 1) // 13)
        if name == 'isoparity':
            return str(iso % 2)
        return str(iso % int(name[len('isomod'):]))
    if name == 'domband':
        return str((int(day.day) - 1) // 10)
    if name.startswith('dommod'):
        return str(int(day.day) % int(name[len('dommod'):]))
    if name == 'trq':
        return str(int(row['trq']))
    if name == 'posq':
        return str(int(row['posq']))
    if name == 'epxq':
        return None if row.get('epxq') is None else str(int(row['epxq']))
    # M15 master features (as-is bins / row values).
    if name == 'm15_trq':
        return str(int(row['trq']))
    if name == 'm15_posq':
        return str(int(row['posq']))
    if name == 'm15_ret16':
        return _tf_bin(row['ret16'], cuts.get('m15_ret16'))
    if name == 'm15_pos':
        return _tf_bin(row['pos'], cuts.get('m15_pos'))
    if name == 'm15_pos32':
        # No m15_pos32 cuts exist in the filed TF cuts (and no
        # bin_m15_pos32 array in TF_AJ3_94u.npz): unavailable, exactly
        # as in the programme walk (TFBIN_M15_POS32 never attached).
        return None
    # Timeframe tercile bins (built by _tf_bins_for_slot; a missing
    # symbol/factor bins to None and never matches).
    if name in _TF_BIN_2D:
        return bins.get(name, {}).get(sym)
    if name == 'h1_trq':
        return tf.get('h1_trq')
    if name in _TF_BIN_3D:
        return (tf.get('h1_posq') or {}).get((sym, s01))
    if name in _CELL4U_CTX_FACTORS:
        v = ctx.get(name)
        return None if v is None else str(int(v))
    raise ValueError(f'unknown cell4u factor {name!r}')


def _cell4u_key(row, T, factors, ctx, tf):
    """Factor-key tuple (strings) for the top pick, or None if any
    factor is unavailable (rules_AJ3.cell4_key, verbatim)."""
    vals = []
    for f in factors:
        v = _cell4u_factor_value(f, row, T, ctx, tf)
        if v is None:
            return None
        vals.append(v)
    return tuple(vals)


def apply_rule(rows, order, best_i, prev, rule, streak, T, ctx=None,
               tf=None):
    """Rule step after the hard 2-day step (rules12c._apply_rule /
    rules12d._apply_rule2 / rules_dp8._apply_rule2, for the supported
    modes/actions only). rows: candidate dicts in walk order; order:
    ranked indices (best first); best_i: post-hard-step pick index;
    prev: (sym, side01) of the previous slot's pick or None; streak:
    StreakState or None (required for streak_loss); T: slot epoch.
    ctx: realised-pick ctx dict (required for cell4u; see
    PcForm._rule_ctx). tf: TF-bin dict from _tf_bins_for_slot
    (required for cell4u). Returns the ruled pick index (may equal
    best_i)."""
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
    if mode == 'cell4u':
        # Multi-family union (rules_AJ3._apply_rule_aj3, verbatim):
        # fires when the top pick matches ANY group's cell. One rule
        # intervention total (single-step); the union IS the rule.
        if ctx is None or tf is None:
            raise ValueError("cell4u rule needs realised-pick ctx and "
                             "TF bins: pass ctx= and tf=")
        for g, gset in zip(rule.get('groups', []),
                           rule.get('group_sets', [])):
            key = _cell4u_key(rows[best_i], T, g['factors'], ctx, tf)
            if key is not None and key in gset:
                fire = True
                break
    elif mode == 'cell':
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
    elif mode == 'cell_prevquote_0':
        # AJ6 joint mode (matrix_rule._mode_fire 'prevquote_0',
        # verbatim): the cell must hit AND the top pick's quote
        # currency must differ from the previous slot's pick quote
        # currency (Hist.ctx prevquote == 0; None with no previous
        # pick never fires).
        if prev is None:
            fire = False
        else:
            fire = (_cell_key(rows[best_i], T, rule['family'])
                    in rule['cell_set']
                    and CURR.index(rows[best_i]['sym'][3:])
                    != CURR.index(prev[0][3:]))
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
def _build_h1(ts, o, h, l, c):
    """H1 bars from M5 (12xM5), pandas-resample convention (partial
    buckets allowed: a bucket with >=1 M5 bar yields a bar with
    o=first, h=max, l=min, c=last available bar) -- verbatim
    build_tf_features.build_h1."""
    b = ts - (ts % 3600)
    ub, start = np.unique(b, return_index=True)
    cnt = np.searchsorted(b, ub, side='right') - start
    mo = o[start]
    mh = np.array([h[s:s + n].max() for s, n in zip(start, cnt)],
                  dtype=np.float64)
    ml = np.array([l[s:s + n].min() for s, n in zip(start, cnt)],
                  dtype=np.float64)
    mc = c[start + cnt - 1]
    return ub.astype(np.int64), mo, mh, ml, mc


def _tf_features_from_m5(m5_bars, T, tables, h1_cache=None):
    """AJ6/CJ timeframe factors for slot T from M5 bar tuples
    {sym: (ts, o, h, l, c)}: {sym: {'h1ret4': float | None,
    'h1ret48': float | None}} where h1ret4 is the (unadjusted)
    4-H1-bar return in pips at the H1 bar [T-7200,T-3600) (last H1 bar
    closed at or before signal time T-600), float32, None = missing /
    short window (verbatim build_tf_features.py: j1 >= 16); and
    h1ret48 is the (unadjusted) 48-H1-bar return in pips at the last
    H1 bar closing at or before signal time T-600 (verbatim
    tf_CJ._ret: ip = last bar starting at or before T-4200, ip >= 48,
    NO float32 cast), None = missing / short window. The side
    adjustment and tercile/quintile digitisation happen per row in
    _slot_rows. h1_cache (optional dict) keeps per-symbol H1
    aggregations across slots. Each factor is computed only when its
    edges are in the tables (h1ret4q_edges / h1ret48q5_edges); a rule
    family needing H1 factors with NEITHER edges key raises."""
    out = {}
    need4 = 'h1ret4q_edges' in tables
    need48 = 'h1ret48q5_edges' in tables
    if not need4 and not need48:
        raise ValueError("rule family needs H1 factors but tables "
                         "have neither h1ret4q_edges nor h1ret48q5_edges")
    for sym, bars in (m5_bars or {}).items():
        if bars is None:
            continue
        if h1_cache is not None and sym in h1_cache:
            ub, _mo, _mh, _ml, mc = h1_cache[sym]
        else:
            ts, o, h, l, c = bars
            ub, _mo, _mh, _ml, mc = _build_h1(ts, o, h, l, c)
            if h1_cache is not None:
                h1_cache[sym] = (ub, _mo, _mh, _ml, mc)
        pip = _pip_of(sym)
        ret4 = None
        if need4:
            j1 = int(np.searchsorted(ub, T - 7200))
            if j1 < len(ub) and ub[j1] == T - 7200 and j1 >= 16:
                ret4 = float(np.float32((float(mc[j1])
                                         - float(mc[j1 - 4])) / pip))
        ret48 = None
        if need48:
            ip = int(np.searchsorted(ub, T - 4200, side='right')) - 1
            if ip >= 48:
                ret48 = float((float(mc[ip]) - float(mc[ip - 48])) / pip)
        out[sym] = {'h1ret4': ret4, 'h1ret48': ret48}
    return out


def _sign_features_from_m5(m5_bars, T, h1_cache=None):
    """Per-symbol M5/H1 sign factors for slot T (94x install, Dec 10,
    2026), verbatim from the job walker:
    - m5sign12: sign of close[last closed M5 bar, ts <= T] minus
      close[12 bars earlier] (overlays_r2.M5Features._ret /
      m5sign12); 0 when fewer than 12 bars or the return is 0.
    - h1sign3: sign of the H1 3-bar return at signal time T: H1 bars
      built 12xM5 (ENG._build_h1, the twin of the job's
      fast_build_h1), last H1 bar with ts <= T-3600 minus close 3
      H1 bars earlier (H1FromM5._ret / h1sign3); 0 when fewer than
      3 bars or the return is 0.
    Returns {sym: {'m5sign12': -1/0/1, 'h1sign3': -1/0/1}}."""
    out = {}
    for sym, bars in (m5_bars or {}).items():
        if bars is None:
            continue
        ts, _o, _h, _l, c = bars
        ip = int(np.searchsorted(ts, T, side='right')) - 1
        if ip < 12:
            m5sign12 = 0
        else:
            r = float(c[ip] - c[ip - 12])
            m5sign12 = 0 if r == 0 else (1 if r > 0 else -1)
        if h1_cache is not None and sym in h1_cache:
            hts, _ho, _hh, _hl, hc = h1_cache[sym]
        else:
            hts, _ho, _hh, _hl, hc = _build_h1(ts, _o, _h, _l, c)
            if h1_cache is not None:
                h1_cache[sym] = (hts, _ho, _hh, _hl, hc)
        jp = int(np.searchsorted(hts, T - 3600, side='right')) - 1
        if jp < 3:
            h1sign3 = 0
        else:
            r = float(hc[jp] - hc[jp - 3])
            h1sign3 = 0 if r == 0 else (1 if r > 0 else -1)
        out[sym] = {'m5sign12': m5sign12, 'h1sign3': h1sign3}
    return out


def _slot_rows(m15_bars, T, spec, tables, extra=None, tf=None,
               signs=None):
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
    for rule in _all_rules(spec):
        if rule.get('family') in _RULE_NEEDS_EPXQ:
            need_epxq = True
        if rule.get('mode') == 'cell4u':
            if any('epxq' in g.get('factors', [])
                   for g in rule.get('groups', [])):
                need_epxq = True
    if need_epxq and 'epxq_edges' not in tables:
        raise ValueError("spec needs ss_epxq but tables have no "
                         "epxq_edges")
    # ss_patx (94x tab): pat8 from side-adjusted ret32/ret8/ret2 and
    # comp3 = tercile of rng_ratio on tables['comp3_edges'] (verbatim
    # cycle94x_best._slot_rows / rounds_94x pc_lib.state_features).
    need_patx = 'ss_patx' in levels_used
    if need_patx and 'comp3_edges' not in tables:
        raise ValueError("spec needs ss_patx but tables have no "
                         "comp3_edges")
    # trq/posq are computed lazily: only specs whose levels or rule
    # family use them need the edges (a 94x-style tables file has
    # neither; previously _slot_rows KeyErrored on any such tables).
    rule_factors = set()
    for rule in _all_rules(spec):
        rule_factors |= set(_CELL_FACTORS.get(rule.get('family'), ()))
    need_trq = (any(lv in ('ss_trq', 'ss_trq_posq')
                    for lv in levels_used)
                or 'trq' in rule_factors)
    need_posq = (any(lv in ('ss_posq', 'ss_trq_posq', 'ss_posq_wday')
                     for lv in levels_used)
                 or 'posq' in rule_factors)
    if need_trq and 'trq_edges' not in tables:
        raise ValueError("spec needs trq but tables have no trq_edges")
    if need_posq and 'posq10_edges' not in tables:
        raise ValueError("spec needs posq but tables have no "
                         "posq10_edges")
    need_h1 = any(r.get('family') in _RULE_NEEDS_M5
                  for r in _all_rules(spec))
    if need_h1 and tf is None:
        raise ValueError("rule family "
                         "needs H1 factors "
                         "from M5 bars: pass m5_bars=")
    need_signs = any(r.get('family') in _SIGN_FAMILIES
                     for r in _all_rules(spec))
    if need_signs and signs is None:
        raise ValueError("rule family needs M5/H1 sign factors "
                         "from M5 bars: pass m5_bars=")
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
        ret2 = ret8 = ret32 = 0.0
        rng_ratio = 0.0
        if ip >= 96:
            pip = _pip_of(sym)
            ret16 = float(np.float32((c[ip] - c[ip - 16]) / pip))
            if need_patx:
                ret2 = float(np.float32((c[ip] - c[ip - 2]) / pip))
                ret8 = float(np.float32((c[ip] - c[ip - 8]) / pip))
                ret32 = float(np.float32((c[ip] - c[ip - 32]) / pip))
                rng8 = float(np.mean(h[ip - 7:ip + 1]
                                     - l[ip - 7:ip + 1])) / pip
                rng32 = float(np.mean(h[ip - 31:ip + 1]
                                      - l[ip - 31:ip + 1])) / pip
                rng_ratio = float(np.float32(
                    rng8 / rng32 if rng32 > 0 else 1.0))
        per_sym[sym] = {"sym": sym, "symi": SYM_IDX[sym],
                        "pos": round(float(pos), 4),
                        # Raw (unrounded) pos: the 94w programme
                        # digitises posq from the UNROUNDED pos, while
                        # the 12c/d + 94u programmes round pos to 4dp
                        # first. Specs that set "posq_unrounded" use
                        # pos_raw for the posq digitise below; all
                        # other specs keep the rounded pos (unchanged).
                        "pos_raw": float(pos),
                        "ret16": ret16,
                        "ret2": ret2, "ret8": ret8, "ret32": ret32,
                        "rng_ratio": rng_ratio,
                        "entry_px": float(c[ie])}
    present = [s for s in SYMBOLS if s in per_sym]
    if not present:
        return []
    bmom = float(np.mean([per_sym[s]["ret16"] for s in present]))
    trq = int(np.digitize(bmom, tables["trq_edges"])) if need_trq else 0
    day = pd.Timestamp(T, unit="s", tz="UTC")
    wday = int(day.weekday())
    week = (int(day.day) - 1) // 7 + 1
    year = int(day.year) - 2020
    # month-phase (verbatim rounds_94w build_master.phase_of):
    # day <= 10 -> 0, <= 20 -> 1, else 2.
    phase = 0 if int(day.day) <= 10 else (1 if int(day.day) <= 20 else 2)
    rows = []
    for sym in present:
        r = per_sym[sym]
        epxq = None
        if need_epxq:
            epxq = int(np.digitize(r["entry_px"],
                                  tables["epxq_edges"][sym]))
        comp3 = None
        if need_patx:
            comp3 = int(np.digitize(r["rng_ratio"],
                                    tables["comp3_edges"]))
        tf_sym = (tf or {}).get(sym) or {}
        sign_sym = (signs or {}).get(sym) or {}
        h1ret4 = tf_sym.get('h1ret4')
        h1ret48 = tf_sym.get('h1ret48')
        ex = (extra or {}).get(sym) or {}
        for side01 in (1, 0):
            adj = r["pos"] if side01 == 1 else 1.0 - r["pos"]
            if spec.get("posq_unrounded"):
                # 94w (Dec 7, 2026): digitise posq from the UNROUNDED
                # pos, verbatim rounds_94w build_master.py (its master
                # stores pos unrounded). The rounded pos flips posq on
                # rows whose adj pos sits within rounding distance of
                # a 0.2/0.4/0.6/0.8 edge (28 rows on 27 slots; the
                # first replay showed 22 score mismatches from this).
                adj = (r["pos_raw"] if side01 == 1
                       else 1.0 - r["pos_raw"])
            posq = (int(np.digitize(adj, tables["posq10_edges"]))
                    if need_posq else 0)
            # pat8: sign pattern of side-adjusted ret32/ret8/ret2
            # (verbatim rounds_94x build_master.py).
            sgn = 1 if side01 == 1 else -1
            pat8 = (((sgn * r["ret32"]) > 0) * 4
                    + ((sgn * r["ret8"]) > 0) * 2
                    + ((sgn * r["ret2"]) > 0)) if need_patx else 0
            # h1ret4q: side-adjusted tercile of the 4-H1-bar return
            # (verbatim build_tf_features.digitize_adj); -1 = missing.
            if h1ret4 is None:
                h1ret4q = -1
            else:
                adj4 = h1ret4 if side01 == 1 else -h1ret4
                h1ret4q = int(np.digitize(
                    adj4, tables["h1ret4q_edges"]))
            # h1ret48q5 (94w): RAW quintile of the 48-H1-bar return
            # (verbatim feat_CJ._cj_bin: bin of the unadjusted return
            # on the CJ quintile edges); NOT side-adjusted; -1 = missing
            # or tables without h1ret48q5_edges.
            if h1ret48 is None or "h1ret48q5_edges" not in tables:
                h1ret48q5 = -1
            else:
                h1ret48q5 = int(np.digitize(
                    h1ret48, tables["h1ret48q5_edges"]))
            row = {"sym": sym, "symi": r["symi"], "side01": side01,
                   "side": 1 if side01 == 1 else -1,
                   "pos": r["pos"], "ret16": r["ret16"],
                   "ret10": ex.get("ret10", 0.0),
                   "ret20": ex.get("ret20", 0.0),
                   "pos10": ex.get("pos10", 0.5),
                   "pos20": ex.get("pos20", 0.5),
                   "trq": trq, "posq": posq, "wday": wday,
                   "week": week, "year": year, "epxq": epxq,
                   "pat8": int(pat8), "comp3": comp3,
                   "h1ret4q": h1ret4q, "h1ret48q5": h1ret48q5,
                   "m5sign12": sign_sym.get('m5sign12', 0),
                   "h1sign3": sign_sym.get('h1sign3', 0),
                   "phase": phase,
                   "entry_px": r["entry_px"]}
            rows.append(row)
    return rows


def slot_scores(m15_bars, T, spec, tables, locked=(), extra=None,
                m5_bars=None, h1_cache=None):
    """Scored candidate rows for slot T: list of dicts in walk order
    (symbol order, BUY before SELL per symbol) with the blended score;
    symbols in `locked` are excluded (open-trade lock / account-open
    symbols). m15_bars: {sym: (ts, o, h, l, c)}. extra: optional
    {sym: {ret10, ret20, pos10, pos20}}; m5_bars: optional M5 bar
    tuples from which extra is computed (needed when the spec's third
    kind is pos10/pos20/mom10/mom20) and from which AJ6 H1 timeframe
    factors are computed (needed when the spec's rule family is in
    _RULE_NEEDS_M5). h1_cache: optional dict keeping per-symbol H1
    aggregations across slots."""
    _validate_spec(spec)
    if spec_needs_extra(spec) and extra is None and m5_bars is not None:
        extra = extra_features_from_m5(m5_bars, int(T))
    tf = None
    # Family-only check (NOT the merged _rule_needs_m5): a cell4u
    # spec's TF bins are built in PcForm.step via _tf_bins_for_slot;
    # only an AJ6-family rule needs the H1 factors computed here.
    if any(r.get('family') in _RULE_NEEDS_M5
           for r in _all_rules(spec)):
        if m5_bars is None:
            raise ValueError("rule family needs H1 "
                             "factors from M5 bars: pass m5_bars=")
        tf = _tf_features_from_m5(m5_bars, int(T), tables,
                                  h1_cache=h1_cache)
    signs = None
    # 94x install: sign families need M5/H1 sign factors from M5.
    if any(r.get('family') in _SIGN_FAMILIES
           for r in _all_rules(spec)):
        if m5_bars is None:
            raise ValueError("rule family needs M5/H1 sign factors "
                             "from M5 bars: pass m5_bars=")
        signs = _sign_features_from_m5(m5_bars, int(T),
                                       h1_cache=h1_cache)
    rows = _slot_rows(m15_bars, T, spec, tables, extra=extra, tf=tf,
                      signs=signs)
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
                         extra=None, m5_bars=None, h1_cache=None):
    """Alias of slot_scores (same signature)."""
    return slot_scores(m15_bars, T, spec, tables, locked=locked,
                       extra=extra, m5_bars=m5_bars, h1_cache=h1_cache)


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
    Cell4u rule specs additionally thread realised-pick ctx history
    (the last 5 delivered picks + the most recent losing symbol),
    rebuilt from the ledger on load; the TF bins are computed per
    slot from the M5 bars passed to step() and are not persisted.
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
        self._h1_cache = {}
        self._rule = _norm_rule(spec.get('rule'))
        # 94x install: sequential rule chain (spec['rules']) or the
        # single rule, normalised; per-spec SL (TP = 3xSL) and the
        # dup-days delivered-pick gate (programme DupWalker).
        self._rules_all = [_norm_rule(r) for r in _all_rules(spec)]
        self._sl_pips = float(spec.get('sl_pips', FIXED_SL))
        self._tp_pips = TP_FRAC * self._sl_pips
        self._dup_days = int(spec.get('dup_days', 0))
        self._streak = (StreakState() if _rule_needs_streak(spec)
                        else None)
        self._ctx_hist = []  # cell4u: last <=5 delivered row dicts
        self._ctx_loss_sym = None  # cell4u: most recent losing symbol
        self._tf_cache = {}  # cell4u: {sym: (id(m5 tuple), H1 bars)}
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
        self._rebuild_ctx_hist()

    def _rebuild_ctx_hist(self):
        """Rebuild the cell4u realised-pick ctx history from the
        persisted ledger: the last <=5 delivered picks of the trailing
        run of processed slots that each delivered a pick (a processed
        slot with no pick resets the history, as the programme walk
        resets prev/prev2/prev3 on a no-pick slot), plus the symbol of
        the most recent realised losing pick in that run. Entries are
        the delivered row dicts themselves, so a later _settle fills
        in their net_pips in place."""
        self._ctx_hist = []
        self._ctx_loss_sym = None
        by_epoch = {}
        for r in self.delivered:
            try:
                ep = int(pd.Timestamp(r["entry_time"]).timestamp())
            except Exception:
                continue
            by_epoch[ep] = r
        for T in sorted(self.processed_T):
            r = by_epoch.get(T)
            if r is None:
                self._ctx_hist = []
                self._ctx_loss_sym = None
                continue
            self._ctx_hist.append(r)
            self._ctx_hist = self._ctx_hist[-5:]
            net = r.get("net_pips")
            if net is not None and float(net) <= 0:
                self._ctx_loss_sym = r["symbol"]

    def _rule_ctx(self, top_row, T, swapped, best_i, order, cands):
        """Realised-pick ctx for a cell4u rule at slot T
        (rules_dp16._ctx_margin_disagree semantics, restricted to
        what the engine threads). prev/prev2/prev3 are the last three
        delivered picks (None until enough exist); a pick's win is 1
        iff its settled net is > 0, None while unsettled; base/quote
        comparisons are against the top pick's currencies; streak2..5
        are the prev-2..5 outcome codes (first element = oldest);
        margin/score come from this slot's ranked scores; disagree is
        None (the engine does not expose per-component argmaxes --
        groups using 'disagree' fail validation)."""
        hist = list(getattr(self, '_ctx_hist', []))

        def _win(r):
            net = r.get("net_pips")
            return None if net is None else (1 if float(net) > 0 else 0)

        def _side01(r):
            return 1 if r["direction"] == "BUY" else 0

        prev = prev2 = prev3 = None
        prev_win = prev2_win = prev3_win = prev4_win = prev5_win = None
        if len(hist) >= 1:
            prev = (hist[-1]["symbol"], _side01(hist[-1]))
            prev_win = _win(hist[-1])
        if len(hist) >= 2:
            prev2 = (hist[-2]["symbol"], _side01(hist[-2]))
            prev2_win = _win(hist[-2])
        if len(hist) >= 3:
            prev3 = (hist[-3]["symbol"], _side01(hist[-3]))
            prev3_win = _win(hist[-3])
        if len(hist) >= 4:
            prev4_win = _win(hist[-4])
        if len(hist) >= 5:
            prev5_win = _win(hist[-5])
        top_sym = top_row["sym"]
        ctx = {'prev_win': prev_win, 'prev_pair': prev}
        ctx['streak2'] = (None if prev2_win is None or prev_win is None
                          else 2 * int(prev2_win) + int(prev_win))
        ctx['streak3'] = (None if (prev3_win is None or prev2_win is None
                                   or prev_win is None)
                          else 4 * int(prev3_win) + 2 * int(prev2_win)
                          + int(prev_win))
        ctx['streak4'] = (None if (prev4_win is None or prev3_win is None
                                   or prev2_win is None
                                   or prev_win is None)
                          else 8 * int(prev4_win) + 4 * int(prev3_win)
                          + 2 * int(prev2_win) + int(prev_win))
        ctx['streak5'] = (None if (prev5_win is None or prev4_win is None
                                   or prev3_win is None
                                   or prev2_win is None
                                   or prev_win is None)
                          else 16 * int(prev5_win) + 8 * int(prev4_win)
                          + 4 * int(prev3_win) + 2 * int(prev2_win)
                          + int(prev_win))
        ctx['prevlosssym'] = (None if self._ctx_loss_sym is None
                              else (1 if top_sym == self._ctx_loss_sym
                                    else 0))
        ctx['samesym'] = (None if prev is None
                          else (1 if top_sym == prev[0] else 0))
        ctx['prevdir'] = None if prev is None else int(prev[1])
        ctx['prevbase'] = (None if prev is None
                           else (1 if top_sym[:3] == prev[0][:3] else 0))
        ctx['prevquote'] = (None if prev is None
                            else (1 if top_sym[3:] == prev[0][3:] else 0))
        ctx['prevjpy'] = (None if prev is None
                          else (1 if 'JPY' in prev[0] else 0))
        ctx['prevquote2'] = (None if prev2 is None
                             else (1 if top_sym[3:] == prev2[0][3:]
                                   else 0))
        ctx['prevbase2'] = (None if prev2 is None
                            else (1 if top_sym[:3] == prev2[0][:3] else 0))
        ctx['prevdir2'] = None if prev2 is None else int(prev2[1])
        ctx['prevjpy2'] = (None if prev2 is None
                           else (1 if 'JPY' in prev2[0] else 0))
        ctx['prevwin2'] = None if prev2_win is None else int(prev2_win)
        ctx['prevdir3'] = None if prev3 is None else int(prev3[1])
        ctx['prevjpy3'] = (None if prev3 is None
                           else (1 if 'JPY' in prev3[0] else 0))
        ctx['prevwin3'] = None if prev3_win is None else int(prev3_win)
        ctx['prevbase3'] = (None if prev3 is None
                            else (1 if top_sym[:3] == prev3[0][:3] else 0))
        ctx['prevquote3'] = (None if prev3 is None
                             else (1 if top_sym[3:] == prev3[0][3:]
                                   else 0))
        ctx['samesym3'] = (None if prev3 is None
                           else (1 if top_sym == prev3[0] else 0))
        ctx['disagree'] = None
        ctx['swapped'] = bool(swapped)
        sc = np.array([c["score"] for c in cands], dtype=float)
        fin = np.sort(sc[np.isfinite(sc)])[::-1]
        ctx['margin'] = (float(fin[0] - fin[1]) if len(fin) > 1
                         else float('inf'))
        ctx['score'] = float(sc[best_i]) if len(sc) else 0.0
        return ctx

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
            ex, net = _trade_outcome(bars, r["symbol"], entry_s, side,
                                     dist_pips=self._sl_pips)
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
        if _rule_needs_m5(self.spec) and m5_frames is None:
            raise ValueError("spec rule needs M5 bars for its TF "
                             "factors: pass m5_frames=")
        m5_bars = None
        if m5_frames is not None and (spec_needs_extra(self.spec)
                                      or _rule_needs_m5(self.spec)):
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
        if any(r.get('mode') == 'cell4u' for r in self._rules_all):
            # Newly settled picks refresh the most-recent-loser
            # symbol (delivery order), same settle timing as streak.
            for r in _unsettled:
                if (r.get("net_pips") is not None
                        and float(r["net_pips"]) <= 0):
                    self._ctx_loss_sym = r["symbol"]
        locked = {s for s, ex in self.open_until.items() if ex > T}
        locked |= set(open_symbols or ())
        extra = None
        if m5_bars is not None and spec_needs_extra(self.spec):
            extra = extra_features_from_m5(m5_bars, T,
                                           agg_cache=self._agg_cache)
        cands = slot_scores(m15_bars, T, self.spec, self.tables,
                            locked=locked, extra=extra, m5_bars=m5_bars,
                            h1_cache=self._h1_cache)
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
            if self._rules_all:
                # Rule step(s) AFTER the hard 2-day step (programme
                # walk order). A chain (spec['rules']) applies each
                # rule in order, each seeing the pick left by the
                # previous one (programme ChainOverlay). The
                # delivered pick's score is the RULED pick's score,
                # as in the programme walk. cell4u rules additionally
                # need the realised-pick ctx and the TF bins for this
                # slot (built here, from the delivered ledger and the
                # M5 bars).
                ctx = None
                tf = None
                if any(r.get('mode') == 'cell4u'
                       for r in self._rules_all):
                    if self.tables.get('tf_cuts') is None:
                        raise ValueError("cell4u rule needs 'tf_cuts' "
                                         "in the tables JSON")
                    ctx = self._rule_ctx(cands[best_i], T, swapped,
                                         best_i, order, cands)
                    tf = _tf_bins_for_slot(m5_bars, T,
                                           self.tables.get('tf_cuts'),
                                           cache=self._tf_cache)
                for _r in self._rules_all:
                    best_i = apply_rule(cands, order, best_i,
                                        self.prev_pick, _r, self._streak,
                                        T, ctx=ctx, tf=tf)
            if self._dup_days:
                # Dup gate AFTER the rules (programme DupWalker): if
                # the ruled pick repeats any of the last N delivered
                # picks, take the next-ranked candidate not in the
                # last N; if none exists, keep the ruled pick.
                lastn = {(r["symbol"],
                          1 if r["direction"] == "BUY" else 0)
                         for r in self.delivered[-self._dup_days:]}
                _pick = (cands[best_i]["sym"],
                         cands[best_i]["side01"])
                if _pick in lastn:
                    for _idx in order:
                        _ci = int(_idx)
                        if (cands[_ci]["sym"],
                                cands[_ci]["side01"]) not in lastn:
                            best_i = _ci
                            break
            best = cands[best_i]
            entry_candle = pd.Timestamp(
                _dt.datetime.utcfromtimestamp(T))
            dd = {"check": chk, "symbol": best["sym"],
                  "direction": "BUY" if best["side"] > 0 else "SELL",
                  "entry_candle": entry_candle,
                  "entry_time": entry_candle,
                  "entry_px": float(best["entry_px"]),
                  "tp_pips": float(self._tp_pips),
                  "sl_pips": float(self._sl_pips),
                  "exit_time": entry_candle
                  + pd.Timedelta(hours=MAX_HOLD),
                  "dist": float(self._sl_pips),
                  "layer": "score:%s" % self.spec.get("name",
                                                      self.system_name),
                  "system": self.system_name,
                  "score": float(best["score"]),
                  "swapped": bool(swapped),
                  "net_pips": None}
            self.delivered.append(dd)
            self.open_until[best["sym"]] = T + MAX_HOLD * 3600
            self.prev_pick = (best["sym"], int(best["side01"]))
            self._ctx_hist.append(dd)
            self._ctx_hist = self._ctx_hist[-5:]
            out.append(dd)
        else:
            self.prev_pick = None
            self._ctx_hist = []
            self._ctx_loss_sym = None
            if self._streak is not None:
                # Programme walk: a no-pick slot resets only the
                # global loss streak; pair/win streaks persist.
                self._streak.reset_none()
        self.processed.append(str(chk))
        self.processed_T.append(T)
        self.save()
        return out
