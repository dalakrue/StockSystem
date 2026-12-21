"""Ship20 live-cycle engine (Liam Dec 15, 2026, 1:26 PM Yangon).

Generic overlay-chain application for the 7 Ship85 + 3-loss<10% months
(Jan/Feb/Mar/Apr/May/Jun/Sep, broker-20, TP99/SL33 RR 1:3, dup3).
MONTH_SYSTEMS replace is GATED: a slot goes live only when its frozen
chain re-walks pick-for-pick exact vs the filed PICKS/CHECK_TABLE
(bit-for-bit law). LIVE_EXACT below is the gate record; slots not
exact keep their incumbent MONTH_SYSTEMS cycle, never a silent swap.
Proxy/unvalidated (Validation21 v2 still 0/12) -- not validated.
"""
from __future__ import annotations

BROKER20 = ["AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD", "CHFJPY",
            "EURAUD", "EURCAD", "EURCHF", "EURGBP", "EURJPY", "EURNZD",
            "EURUSD", "GBPJPY", "GBPUSD", "NZDCAD", "NZDUSD", "USDCAD",
            "USDCHF", "USDJPY"]
REMOVED8 = ["CADCHF", "CADJPY", "GBPAUD", "GBPCAD", "GBPCHF", "GBPNZD",
            "NZDCHF", "NZDJPY"]

# month -> (disc%, unseen%, loss3%, source round)
SHIP85_LOSS7 = {
    1: (83.33, 92.06, 2.74, "RL"), 2: (81.67, 90.00, 5.12, "RM"),
    3: (82.13, 89.39, 6.69, "RO"), 4: (81.48, 89.39, 9.43, "R10"),
    5: (81.42, 88.89, 7.28, "RO"), 6: (82.80, 89.39, 6.69, "RO"),
    9: (82.32, 87.88, 9.43, "RB"),
}
# Gate record Dec 15, 2026: pooled counts re-summed exact 7/7 from
# core/ship20/PICKS_*.json; pick-for-pick engine re-walk exact 0/21
# slots (replay-set data + raw feature formulas + Best-U base form
# not yet ported/frozen). Replace flips per slot only on exact.
# Dec best20 (Liam Dec 16, 2026 5:10 PM): RoundJ jd33 91.29/82.50,
# month 2-loss 88.22. Full bundle core/ship20/dec/ (jd76/jd77/jd99
# formulas, per-date RECORD_RJ picks, CHAINS/FREEZE_DEC). GATED:
# pick-for-pick exact 0/3 Dec slots, NOT in MONTH_SYSTEMS, live Dec
# stayed cycle94v then; live Dec is cycle94b500 B500 since 2026-12-21 explicit order (replaces cycle94r100 kept archived, HIGH LL/MC FAIL); was cycle94y Dec50B Round 4
# since the 2026-12-17 user install order (this bundle remains
# gated, NOT in MONTH_SYSTEMS).
DEC_BEST20 = {12: (91.29, 82.50, 88.22, "RJ-jd33",
                   "core/ship20/dec/DEC_BEST20_README.md")}
# Oct best20 bundle remains gated, NOT in MONTH_SYSTEMS; live Oct
# is cycle92y Oct50B Round 38 since the 2026-12-17 user install
# order (DISC 84.31 / UNSEEN 91.30 TARGET MET, app re-walk exact).
# Nov best20 bundle remains gated, NOT in MONTH_SYSTEMS; live Nov
# is cycle93y Nov50B Round 17 elite since the 2026-12-17 user
# install order (DISC 79.69 / UNSEEN 86.67, app re-walk exact).
# Aug best20 bundle remains gated, NOT in MONTH_SYSTEMS; live Aug
# is cycle67y Aug50B Round 50 elite since the 2026-12-17 user
# install order (DISC 78.38 / UNSEEN 85.71, app re-walk exact).
# Jun best20 bundle remains gated, NOT in MONTH_SYSTEMS; live Jun
# is cycle89y Jun100B Round 16 since the 2026-12-17 user
# install order (DISC 85.98 / UNSEEN 85.71, app re-walk exact).
# All-month best20 bundles (Liam Dec 16, 2026 5:13 PM): same full
# bundle as Dec for Jan-Nov in core/ship20/<mon>/ (README chain,
# driver/formula code, chains/freeze where extracted, per-date picks).
# GATED all: pick-for-pick exact 0 slots every month, NOT in
# MONTH_SYSTEMS, live cycles unchanged, proxy/unvalidated. Known
# pooled re-sum owed: Feb R11, Apr R11, May R19 (see READMEs).
BEST20_BUNDLES = {  # month: (disc%, unseen%, loss2%, source, readme)
    1: (83.85, 95.24, 12.60, "Z1-R1", "core/ship20/jan/JAN_BEST20_README.md"),
    2: (82.78, 93.33, 21.93, "R11", "core/ship20/feb/FEB_BEST20_README.md"),
    3: (82.13, 92.42, 29.52, "Z1-R1", "core/ship20/mar/MAR_BEST20_README.md"),
    4: (85.71, 93.94, 20.26, "R11", "core/ship20/apr/APR_BEST20_README.md"),
    5: (81.97, 92.06, 30.60, "R19", "core/ship20/may/MAY_BEST20_README.md"),
    6: (82.80, 90.91, 39.25, "R9", "core/ship20/jun/JUN_BEST20_README.md"),
    7: (81.77, 85.51, 72.26, "R9", "core/ship20/jul/JUL_BEST20_README.md"),
    8: (93.16, 85.71, 67.93, "RI", "core/ship20/aug/AUG_BEST20_README.md"),
    9: (82.87, 87.88, 58.06, "R3", "core/ship20/sep/SEP_BEST20_README.md"),
    10: (92.19, 78.79, 92.17, "R11-jd84", "core/ship20/oct/OCT_BEST20_README.md"),
    11: (91.51, 86.67, 61.25, "RP", "core/ship20/nov/NOV_BEST20_README.md"),
    12: (91.29, 82.50, 88.22, "RJ-jd33", "core/ship20/dec/DEC_BEST20_README.md"),
}
# Liam Dec 17, 2026 12:45 AM: uploads updated, cycle ONLY meet target.
# Only Jan-Apr meet UNSEEN>=90 + month-only 2-loss<30 (4/12). Other 8
# bundles stay in repo, NOT target-meet, gated exact 0, live unchanged.
TARGET_MEET_MONTHS = [1, 2, 3, 4]
TARGET_MEET_BUNDLES = {m: BEST20_BUNDLES[m] for m in TARGET_MEET_MONTHS}
LIVE_EXACT_SLOTS: dict[str, bool] = {}
LIVE_REPLACE_MONTHS: list[int] = []  # months fully exact, live in MONTH_SYSTEMS


def apply_layer(layer, pick, feats, candidates):
    """One overlay layer, machinery semantics verbatim: cell hit ->
    fixed_alt same/opp or flip; removed-8 alt is a guarded no-op;
    no hit -> pick unchanged. candidates: {(sym, side01): row}."""
    cell = layer.get("cell") or layer.get("new_cell")
    if cell:
        for term in str(cell).split("&"):
            if "=" not in term:
                continue
            name, _, val = term.partition("=")
            if str(feats.get(name.strip())) != val.strip():
                return pick
    sym, side01 = pick
    alt = layer.get("alt") or layer.get("fixed_alt")
    if alt:
        if alt in REMOVED8 or alt not in BROKER20:
            return pick  # guarded no-op, kept verbatim for exactness
        mode = layer.get("dir_mode") or layer.get("mode") or "same"
        new = (alt, side01 if mode == "same" else 1 - side01)
        return new if new in candidates else pick
    if layer.get("action") == "flip" or layer.get("flip"):
        new = (sym, 1 - side01)
        return new if new in candidates else pick
    return pick


def apply_chain(layers, pick, feats, candidates):
    cur = pick
    for layer in layers:
        cur = apply_layer(layer, cur, feats, candidates)
    return cur


def dup3_gate(pick, ranked, delivered_last3):
    """Rounds dup rule: pick in last 3 delivered (per slot) -> best
    ranked candidate not in window; none -> keep pick."""
    if pick not in delivered_last3:
        return pick
    for cand in ranked:
        if cand not in delivered_last3:
            return cand
    return pick


def live_cycle_for(month):
    """Ship20 cycle name only when the month is fully exact-live."""
    if int(month) in LIVE_REPLACE_MONTHS:
        return f"ship20_m{int(month):02d}"
    return None


def _self_test():
    cands = {(s, d): {} for s in BROKER20 for d in (0, 1)}
    assert apply_layer({"cell": "x=1", "alt": "GBPUSD", "dir_mode": "opp"},
                       ("AUDCAD", 1), {"x": 1}, cands) == ("GBPUSD", 0)
    assert apply_layer({"cell": "x=1", "alt": "GBPUSD", "dir_mode": "opp"},
                       ("AUDCAD", 1), {"x": 0}, cands) == ("AUDCAD", 1)
    assert apply_layer({"cell": "x=1", "alt": "NZDJPY", "dir_mode": "same"},
                       ("AUDCAD", 1), {"x": 1}, cands) == ("AUDCAD", 1)
    assert apply_layer({"action": "flip"}, ("EURUSD", 1), {}, cands) == ("EURUSD", 0)
    assert dup3_gate(("EURUSD", 1), [("EURUSD", 1), ("GBPUSD", 1)],
                     [("EURUSD", 1)]) == ("GBPUSD", 1)
    assert all(v[0] >= 80 and v[1] >= 85 and v[2] < 10
               for v in SHIP85_LOSS7.values()) and len(SHIP85_LOSS7) == 7
    print("ship20_live self-test PASS: chain/fixed_alt/flip/removed8/dup3, "
          "7 months Ship85+loss, live replace gated exact-only")


if __name__ == "__main__":
    _self_test()
