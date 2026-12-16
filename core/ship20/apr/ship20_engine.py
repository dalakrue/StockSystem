#!/usr/bin/env python3
"""ship20_engine.py -- minimal engine-extension skeleton for the
Jul/Aug/Nov/Dec ship overlay chains (audit B, Dec 14). NOT installed,
NOT pushed. Design target: core/pc_score.py on dalakrue/StockSystem
main (signal_mode MONTH_SYSTEMS Jul=cycle78v Aug=cycle67v
Nov=cycle93v Dec=cycle94v; pc_score SHA 5d7cd972).

What pc_score already has (no change needed):
  * spec['rules'] sequential chain, each rule sees previous pick
    (PcForm.step, after hard step, before dup gate) -- same order as
    machinery DupWalker: hard step -> spec rule -> overlay chain ->
    dup3 gate -> deliver.
  * spec['sl_pips'] per-slot (TP=3*SL), spec['dup_days'] gate
    (next-ranked not in last N delivered, else keep ruled pick).
  * _redeal_target(rows_idx, order, best_i, prev, skip=0) verbatim.
  * outcome _trade_outcome(dist_pips=sl): M15 192-bar 48h cap,
    SL-first, cost 2.5 -- machinery grading law (cap exits counted).
  * symi = index in 28-symbol SYMBOLS (cells' sym values portable).

Minimal extension (this file prototypes it standalone):
  1. spec['universe']='broker20': filter candidate symbols BEFORE
     bmom/trq in _slot_rows (machinery present-set = 20; app 28
     changes trq and ranks). Caller-side equivalent: pass only the
     20 symbols' M15 bars -- but PcForm.step builds bars for all 28,
     so the filter must live in pc_score (step + _slot_rows).
  2. Rule mode 'fixed_alt' {alt, dir_mode same|opp, family, factors,
     cells}: on cell hit, deliver (alt, side01 or 1-side01) if that
     candidate exists, else keep current pick. NOTE machinery does
     NOT check alt != prev_pick and does NOT fall back to redeal.
  3. Rule mode 'cell' with explicit factors[] (not only the 12
     hard-coded _CELL_FACTORS families): factors resolved through
     FACTOR_REGISTRY below; unknown factor fails loudly.
  4. Frozen cells: rule['cells'] must be a list of tuples in the
     spec JSON. cells=None (unfrozen, as in chains_*.json today)
     raises in exact mode -- never walk rule-less silently.
  5. Sign factors (m5sign*/h1sign*) need M5 bars in step(): lag
     table SIGN_LAGS; _ret conventions verbatim (M5: last bar
     ts<=T; H1 12xM5 partial buckets, ip at T-3600).
  6. dup3 ledger: PcForm.delivered already persists; dup_days=3 in
     spec. Live caveat: ledger must be seeded/continuous across
     days per slot (own sub-cycle ledger), else first 3 live picks
     differ from re-walk.

Exactness blockers NOT solved by this skeleton (see AUDIT_B.md):
  base SPEC+tables per slot (Best-U, not all installed), jd53-jd69
  rh_base chain below jd70, frozen cells for every rule, M15
  partial-vs-complete bar variant per slot, float32 machinery bars.
"""
import datetime as _dt
import math

BROKER20 = ["AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD", "CHFJPY",
            "EURAUD", "EURCAD", "EURCHF", "EURGBP", "EURJPY", "EURNZD",
            "EURUSD", "GBPJPY", "GBPUSD", "NZDCAD", "NZDUSD", "USDCAD",
            "USDCHF", "USDJPY"]
SYMBOLS28 = ["AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD", "CADCHF",
             "CADJPY", "CHFJPY", "EURAUD", "EURCAD", "EURCHF", "EURGBP",
             "EURJPY", "EURNZD", "EURUSD", "GBPAUD", "GBPCAD", "GBPCHF",
             "GBPJPY", "GBPNZD", "GBPUSD", "NZDCAD", "NZDCHF", "NZDJPY",
             "NZDUSD", "USDCAD", "USDCHF", "USDJPY"]
SYM_IDX28 = {s: i for i, s in enumerate(SYMBOLS28)}

# --- factor registry: jd70-jd79 definitions extracted from
# overlays_rh.py / overlays_r1.py / overlays_jd72..79.py.
# epx: int(round(entry_px*10000)) % MOD (name != mod for jd78/79!)
EPX_MOD = {"epx5_70": 5, "epx7_71": 7, "epx11_72": 11, "epx13_73": 13,
           "epx17_74": 17, "epx19_75": 19, "epx23_76": 23,
           "epx29_77": 29, "epx29_78": 31, "epx29_79": 37,
           "epx7_74": 7, "epx11_75": 11, "epx13_76": 13,
           "epx17_77": 17, "epx17_78": 19, "epx17_79": 23}
# ret16s bins: edges e -> 0..6 via _r16 < e (row ret16, pips)
RET16S_EDGES = {
    "ret16s70": [-50, -20, -5, 0, 5, 20, 50],
    "ret16s71": [-40, -15, -3, 3, 15, 40],
    "ret16s72": [-60, -25, -8, 8, 25, 60],
    "ret16s73": [-80, -35, -12, 12, 35, 80],
    "ret16s74": [-95, -45, -18, 18, 45, 95],
    "ret16s75": [-110, -55, -22, 22, 55, 110],
    "ret16s76": [-95, -45, -18, 18, 45, 95],
    "ret16s77": [-110, -55, -22, 22, 55, 110],
    "ret16s78": [-130, -65, -26, 26, 65, 130],
    "ret16s79": [-150, -75, -30, 30, 75, 150],
}
# pos bins: min(cap, int(pos*mult)), pos None -> 0 (row pos, rounded 4dp)
POS_BIN = {"pos70": (4, 5), "pos71": (2, 3), "pos72": (3, 4),
           "pos73": (4, 5), "pos74": (5, 6), "pos75": (6, 7),
           "pos76": (7, 8), "pos77": (8, 9), "pos78": (9, 10),
           "pos79": (7, 8)}
# calendar: dom=(day-1)//d ; pent=(day-1)%m ; qtr=(day-1)//d ;
# mod=day%m ; doyN_XX = dayofyear % MOD (name != mod jd77+)
DOM_DIV = {"dom70": 6, "dom71": 5, "dom72": 7, "dom73": 6, "dom74": 5,
           "dom75": 4, "dom76": 3, "dom77": 2, "dom78": 3, "dom79": 2}
PENT_MOD = {"pent75": 5, "pent76": 6, "pent77": 5, "pent78": 6,
            "pent79": 7}
DOY_MOD = {"doy3_70": 3, "doy4_71": 4, "doy5_72": 5, "doy6_73": 6,
           "doy7_74": 7, "doy8_75": 8, "doy9_76": 9, "doy11_77": 11,
           "doy11_78": 13, "doy11_79": 17}
# currency groups for curXX (base ccy) / qcurXX (quote ccy)
CUR_GRP = {
    70: {"USD": 0, "EUR": 1, "GBP": 1, "AUD": 2, "NZD": 2, "JPY": 3,
         "CAD": 4, "CHF": 4},
    71: {"USD": 0, "JPY": 0, "EUR": 1, "CHF": 1, "GBP": 2, "AUD": 3,
         "NZD": 3, "CAD": 4},
    72: {"EUR": 0, "GBP": 0, "AUD": 1, "NZD": 1, "USD": 2, "CAD": 2,
         "JPY": 3, "CHF": 3},
    73: {"GBP": 0, "AUD": 0, "EUR": 1, "NZD": 1, "CHF": 2, "USD": 2,
         "CAD": 3, "JPY": 3},
    74: {"EUR": 0, "CHF": 0, "GBP": 1, "JPY": 1, "AUD": 2, "CAD": 2,
         "NZD": 3, "USD": 3},
    75: {"AUD": 0, "USD": 0, "EUR": 1, "CAD": 1, "GBP": 2, "NZD": 2,
         "CHF": 3, "JPY": 3},
    76: {"AUD": 1, "USD": 2, "EUR": 0, "CAD": 3, "GBP": 3, "NZD": 0,
         "CHF": 1, "JPY": 2},
    77: {"AUD": 1, "USD": 2, "EUR": 0, "CAD": 3, "GBP": 3, "NZD": 0,
         "CHF": 1, "JPY": 2},
    78: {"AUD": 2, "USD": 0, "EUR": 1, "CAD": 1, "GBP": 0, "NZD": 3,
         "CHF": 3, "JPY": 2},
    79: {"AUD": 3, "USD": 1, "EUR": 0, "CAD": 2, "GBP": 1, "NZD": 0,
         "CHF": 2, "JPY": 3},
}
# sign lags actually used by the 12 ship slots' top chain (+jd70/71 sets)
SIGN_LAGS = {  # factor -> (kind, lag bars)
    "m5sign2226": ("m5", 678), "m5sign2326": ("m5", 582),
    "h1sign301": ("h1", 149), "h1sign403": ("h1", 163),
    "h1sign729": ("h1", 311),
}


def factor_value(name, row, T, sign_fn=None):
    """row: pc_score candidate row (sym/symi/side01/wday/week/trq/
    posq/phase/entry_px/ret16/pos/score). sign_fn(name,sym,T)->-1/0/1
    required for m5sign*/h1sign* (M5 bars, conventions in docstring).
    Unknown factor -> ValueError (fail loudly, never 0-fill)."""
    if name == "sym":
        return row["symi"]
    if name == "dir":
        return row["side01"]
    if name in ("wday", "week", "trq", "posq", "phase"):
        return row[name]
    if name in EPX_MOD:
        epx = row.get("entry_px")
        return int(round(epx * 10000)) % EPX_MOD[name] if epx else 0
    if name in RET16S_EDGES:
        r = row.get("ret16") or 0.0
        for i, e in enumerate(RET16S_EDGES[name]):
            if r < e:
                return i
        return len(RET16S_EDGES[name])
    if name in POS_BIN:
        cap, mult = POS_BIN[name]
        pos = row.get("pos")
        return min(cap, int(pos * mult)) if pos is not None else 0
    day = _dt.datetime.utcfromtimestamp(int(T))
    if name in DOM_DIV:
        return (day.day - 1) // DOM_DIV[name]
    if name in PENT_MOD:
        return (day.day - 1) % PENT_MOD[name]
    if name in DOY_MOD:
        return int(day.strftime("%j")) % DOY_MOD[name]
    if name == "parity73":
        return day.day % 2
    if name.startswith(("cur", "qcur")):
        jd = int(name[-2:])
        ccy = row["sym"][:3] if name.startswith("cur") else row["sym"][3:]
        return CUR_GRP[jd].get(ccy, 0)
    if name in SIGN_LAGS or name.startswith(("m5sign", "h1sign")):
        if sign_fn is None:
            raise ValueError(f"factor {name} needs M5 bars (sign_fn)")
        return sign_fn(name, row["sym"], T)
    raise ValueError(f"unknown factor {name!r}: not in registry")


def redeal_target(rows_idx, order, best_i, prev, skip=0):
    """pc_score._redeal_target verbatim."""
    cands = [int(i) for i in order
             if int(i) != best_i and rows_idx[int(i)] != prev]
    if not cands:
        return best_i
    return cands[skip] if len(cands) > skip else cands[0]


def validate_rule(rule, exact=True):
    if rule.get("mode") not in ("cell", "fixed_alt"):
        raise ValueError(f"rule mode {rule.get('mode')!r} unsupported")
    if not rule.get("factors"):
        raise ValueError(f"rule {rule.get('family')} missing factors")
    if exact and rule.get("cells") is None:
        raise ValueError(
            f"rule {rule.get('family')} cells not frozen (cells=None): "
            "refusing exact walk")
    if rule["mode"] == "cell" and rule.get("action") not in (
            "flip", "redeal"):
        raise ValueError(f"cell action {rule.get('action')!r}")
    if rule["mode"] == "fixed_alt":
        if rule.get("alt") not in BROKER20:
            raise ValueError(f"fixed_alt alt {rule.get('alt')} not in "
                             "broker20 (dead layer must be dropped "
                             "explicitly, not walked)")
        if rule.get("dir_mode") not in ("same", "opp"):
            raise ValueError("fixed_alt dir_mode must be same|opp")
    for c in rule.get("cells") or []:
        if len(c) != len(rule["factors"]):
            raise ValueError(f"cell {c} arity != factors {rule['factors']}")


def apply_rule(rule, cands, order, best_i, prev, T, sign_fn=None):
    """Machinery LossCellOverlay/FixedAltOverlay apply() verbatim."""
    validate_rule(rule, exact=True)
    row = cands[best_i]
    key = tuple(factor_value(f, row, T, sign_fn) for f in rule["factors"])
    if key not in {tuple(c) for c in rule["cells"]}:
        return best_i
    rows_idx = [(r["sym"], r["side01"]) for r in cands]
    if rule["mode"] == "fixed_alt":
        side01 = row["side01"] if rule["dir_mode"] == "same" \
            else 1 - row["side01"]
        for i, c in enumerate(cands):
            if c["sym"] == rule["alt"] and c["side01"] == side01:
                return i
        return best_i
    if rule["action"] == "flip":
        alt = (row["sym"], 1 - row["side01"])
        if alt in rows_idx and alt != prev:
            return rows_idx.index(alt)
    return redeal_target(rows_idx, order, best_i, prev, skip=0)


def apply_chain(rules, cands, order, best_i, prev, T, sign_fn=None):
    """ChainOverlay: sequential, each sees previous pick. prev is the
    walker's prev_pick (previous slot), unchanged through the chain."""
    cur = best_i
    for rule in rules:
        cur = apply_rule(rule, cands, order, cur, prev, T, sign_fn)
    return cur


def dup_gate(best_i, cands, order, delivered, dup_days=3):
    """PcForm dup gate verbatim: ruled pick in last N delivered ->
    next-ranked candidate not in last N; none -> keep ruled pick.
    delivered: [(sym, side01), ...] in delivery order (per slot)."""
    if not dup_days:
        return best_i
    lastn = set(delivered[-dup_days:])
    if (cands[best_i]["sym"], cands[best_i]["side01"]) in lastn:
        for idx in order:
            ci = int(idx)
            if (cands[ci]["sym"], cands[ci]["side01"]) not in lastn:
                return ci
    return best_i


def _self_test():
    import json
    import os
    # synthetic candidates: SYMBOLS28 order filtered to broker20, BUY first
    cands = []
    for s in SYMBOLS28:
        if s not in BROKER20:
            continue
        for side01 in (1, 0):
            cands.append({"sym": s, "symi": SYM_IDX28[s], "side01": side01,
                          "wday": 2, "week": 3, "trq": 1, "posq": 4,
                          "phase": 1, "entry_px": 1.0850, "ret16": -20.0,
                          "pos": 0.5, "score": 0.5})
    assert len(cands) == 40
    order = list(range(40))
    T = 1767225600  # 2026-01-01 00:00 UTC (Thursday)
    # factor checks: epx29_79 mod37, ret16s71 bin, sym index
    assert factor_value("epx29_79", cands[0], T) == \
        int(round(1.0850 * 10000)) % 37
    assert factor_value("ret16s71", cands[0], T) == 1  # -40<=-20<-15
    assert factor_value("sym", cands[0], T) == 0  # AUDCAD
    # cell flip: AUDCAD BUY cell (sym=0,dir=1) -> AUDCAD SELL
    rule = {"mode": "cell", "action": "flip", "family": "t",
            "factors": ["sym", "dir"], "cells": [[0, 1]]}
    assert apply_rule(rule, cands, order, 0, None, T) == 1
    # flip blocked when alt == prev -> redeal next-ranked != prev
    assert apply_rule(rule, cands, order, 0, ("AUDCAD", 0), T) == 2
    # fixed_alt opp: AUDCAD BUY -> GBPUSD SELL
    fa = {"mode": "fixed_alt", "alt": "GBPUSD", "dir_mode": "opp",
          "family": "t", "factors": ["sym", "dir"], "cells": [[0, 1]]}
    gi = apply_rule(fa, cands, order, 0, None, T)
    assert (cands[gi]["sym"], cands[gi]["side01"]) == ("GBPUSD", 0)
    # unfrozen cells refuse exact walk
    try:
        apply_rule(dict(rule, cells=None), cands, order, 0, None, T)
        raise AssertionError("cells=None not refused")
    except ValueError:
        pass
    # dup3 gate
    assert dup_gate(0, cands, order, [("AUDCAD", 1)], 3) == 1
    assert dup_gate(0, cands, order, [("GBPUSD", 1)], 3) == 0
    # chains json: structure + every factor known or sign
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "chains_jul_aug_nov_dec.json")
    d = json.load(open(path))
    n = 0
    for m in d["months"].values():
        for slot in m["slots"].values():
            assert slot["dup_days"] == 3
            for r in slot["rules"]:
                n += 1
                assert r["factors"], r
                for f in r["factors"]:
                    factor_value(f, cands[0], T,
                                 sign_fn=lambda *a: 0)
                # exact validation must refuse unfrozen cells
                try:
                    validate_rule(r, exact=True)
                    raise AssertionError("unfrozen rule passed exact")
                except ValueError:
                    pass
    assert n == 102, n
    assert not math.isnan(factor_value("pos79", cands[0], T))
    print("ship20_engine self-test PASS: 40 cands, flip/redeal/"
          "fixed_alt/dup3, 102 chain rules factor-checked, "
          "unfrozen cells refused")


if __name__ == "__main__":
    _self_test()
