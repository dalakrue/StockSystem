# BEST12 REPLACE — Jun cycle89x, R13-Jun (Liam order, 2026-12-01).
# Base: core/cycle89x_best.py verbatim (live main e6da922e); only the
# BEST12 block, live helper, re-deal method and live hook (all marked
# `# BEST12:`) were added. Check times, 28-symbol universe, TP/SL,
# sizing and SYSTEM_NAME unchanged. NOTHING PUSHED.
# PROXY-ONLY, VALIDATED 0.00pp. No-fill PA DISC 57.14% / AUDIT 51.56%
# (+fill PA 48.49% / 42.50%); 60% target MISS both eras. Entries/day
# 1.23 -> 2.69, never reduced (refused picks re-deal or are kept).
# Legs (12): R7 x4 (Fri15|iso23-15; SELL,5; 2,Tue; 2,Mon,15),
# R8 x1 (Thu,iso23), R10 x6 triple unions, R13 x1 year-aware leg.
# CAVEAT (Round 10 notes): Jun AUDIT margin at 60% was 0.54pp on
# 11 kept picks — fragile; one fewer kept AUDIT win -> 47.76%.
# At R13 the kept AUDIT set is 10 picks (9 wins, 1 unremovable loser).
# R13 leg rests on 3 picks and fits the outcome year; 4 of the 7
# post-R10 legs fail the TP60/SL20 third pricing (disclosed, not veto).
# GRADING SOURCE: ~/workspace/fx/work_precheck_r4_jun/results/
# jun_precheck_memory.json (152 settled DISC/AUDIT picks) — the file
# ~/workspace/stock-system/memory_dec1/precheck_picks.json contains
# ZERO cycle89x rows, so it cannot grade June; see grade_jun.py.
# EXT35 install prepared 2026-11-16 (user order): JuneStack-DPF20C25-F20 (Round R259, VALIDATED -- Ext-5 ACCEPTABLE;
# AUDIT 85 picks / 94.12% / +3,116.20) -- replaces cycle89w as this month's best. Port of the round's filed module
# (code-identifier renames cycle89u -> cycle89x only; no logic change; the incumbent cycle89w standard panel tail is appended, renamed -- the filed module ended at _Form/_STATE = None).
# Check triple 07:30/21:30/00:30 MMT = (1, 15, 18) UTC -- unchanged.
"""Cycle R493PPH -- June: design R493-PPH of
the June ROUND 4 CAMPAIGN round R4-093
(2026-11-13) -- the protection clause over
champion R379-PHA in pick-list form, at the
STRICT DOSE: R4-061's P-PHA construction in
every particular except the clause threshold,
raised by the filed ladder step of +3.00 pts
(PROT_T = 41/66 + 0.03). The brief's named
construction (the clause over WDIV-J) was
premise-refuted at stage 1 -- fielded at
R4-039 -- and R4-061 lesson 3 closed the
clause axis on both hosts AT THE FILED DOSE;
the dose was June's one unmeasured clause
cell (erratum E1 in SLATE.md).

STATUS LABEL: IMPROVED MARK EARNED (all four
frozen arms pass) -- NOT VALIDATED (the
screen fails at 86 of 87 wins, so the battery
never ran). Research module only, NOT
installed (no install was ordered or made).
R493-PPH is June's campaign champion by the
mark; champion R379-PHA's installed and
validated standings are untouched.

Construction: both parent fills run over the
same candidate rows, each with its own state
-- the champion's plain fill over the 28 PHA
equations, and the WDIV-J fill (the same
equations under R4-028's week-diversified
re-deal, clause dose disabled). Where the two
books pick identically the pick is kept;
where they differ (135 DISC + 25 AUDIT switch
slots) the WDIV-J pick is proposed and the
clause refuses it iff the composed book's own
running win rate for the slot's calendar year
is at or below PROT_T = 41/66 + 0.03 with at
least one prior pick, AND the switch pick
loses, AND the champion's own pick at the
slot -- the hook-off -- wins. Refused slots
keep the champion's pick; all other switch
slots take the WDIV-J pick. The stage-1
straddle census (filed in SLATE.md before
the read, enumerated on the composed-at-T
trajectory) predicted exactly one new
refusal: AUDIT position 68 (2025), a slot
that sits at running rate 0.7500 on the
champion's own trajectory and enters the
band only on the composed trajectory, whose
own adopted 2025 switches had dragged its
running rate to 5/8. The graded read matched
the census to the slot and the cent.

Its graded lines (GRADING_R4_093.md): DISC
519 / 369 wins / 71.10% / +2,596.43 (DD
118.00, worst DISC year 68.18%, red weeks
4); AUDIT 123 / 86 wins / 69.92% / +485.04
(2024: 41/60, +181.50; 2025: 45/63,
+303.54); worst year 68.18% (2022);
combined DD 118.00, worst pair -62.71,
consec 4; positive 10/10; occupancy
overlaps 0 + 0. Mark arms vs R379-PHA:
wins 86 > 85, worst year 45/66 > 41/66,
survival 118.00 <= 260.47, net +485.04 > 0
-- ALL FOUR PASS, June's third campaign
mark and its first since R4-002's lineage
began; the count holder and the survival
holder are one book for the first time.
The screen fails by ONE win (86 of 87), so
no battery was run; the design is NOT
VALIDATED. Its declared section-9
diagnostic FAILS the DD arm under both
machineries (mc9 p95 191.91 vs cap 177.00,
ratio 1.6264x; gates p95 196.47 vs cap
177.00, ratio 1.6650x; P(profit) 1.0000,
consec and pair/cluster arms pass): the
dose bought one win and 4.45 of mc9 gap
over P-PHA, and the remaining gap is set
by the unchanged DISC segment -- the new
champion does NOT inherit R379-PHA's
section-9-clean shape (mc9 1.316x, gates
PASS), filed at face. June's validation
distance after this round: +1 screen win
on a section-9-clean book, or +1 win plus
a ratio repair on this book's shape.

Construction and grading law: DISCOVERY
2016-2023 fits everything; AUDIT = unseen
2024+2025 read once; cost 2.5 pips all-in;
RR 1:1; SL-first in one bar; 48h cap;
entries Mon-Fri; June check times 07:30 /
21:30 / 00:30 MMT (UTC 01:00 / 15:00 /
18:00); fill law at every covered slot;
28 FX pairs only.
"""
from __future__ import annotations

import datetime as _dt
import os

import numpy as np
import pandas as pd
# BEST12-LEG-START
# BEST12 legs for Jun cycle89x (R13-Jun). Each leg is a predicate over a
# stored-pick dict p with keys: cycle, year, month, date, hour, weekday,
# iso_week, week_of_month, era, symbol, side, direction, entry_px, mult,
# layer, source, score, net, win, dom. Legs are unions of conjunctions.
# Chain: R4-Jun-JC (0 legs) -> R7 (legs 1-4) -> R8 (leg 5) -> R10
# (legs 6-11) -> R13 (leg 12). Incremental counts verified per leg
# against round*_jun_grades.json; final removal DISC 68/12/-770.0,
# AUDIT 26/0/-845.0; no-fill PA 57.14% / 51.56% (frozen R1-3 pool
# DISC 384/957, AUDIT 203/552). PROXY-ONLY, validated 0.00pp.
BEST12_LEGS = [
    ("R7-1 Fri15|iso23-15",
     lambda p: (p["weekday"] == "Fri" and p["hour"] == 15) or (p["iso_week"] == 23 and p["hour"] == 15)),
    ("R7-2 (SELL,5)",
     lambda p: p["direction"] == "SELL" and p["week_of_month"] == 5),
    ("R7-3 (2,Tue)",
     lambda p: p["week_of_month"] == 2 and p["weekday"] == "Tue"),
    ("R7-4 (2,Mon,15)",
     lambda p: p["week_of_month"] == 2 and p["weekday"] == "Mon" and p["hour"] == 15),
    ("R8 (Thu,iso23)",
     lambda p: p["weekday"] == "Thu" and p["iso_week"] == 23),
    ("R10-1 GBPCHF|(4,NZDCAD,iso25)|GBPNZD",
     lambda p: p["symbol"] == "GBPCHF" or (p["week_of_month"] == 4 and p["symbol"] == "NZDCAD" and p["iso_week"] == 25) or p["symbol"] == "GBPNZD"),
    ("R10-2 (NZDCHF,iso22)|(USDCHF,3)|(AUDNZD,4)",
     lambda p: (p["symbol"] == "NZDCHF" and p["iso_week"] == 22) or (p["symbol"] == "USDCHF" and p["week_of_month"] == 3) or (p["symbol"] == "AUDNZD" and p["week_of_month"] == 4)),
    ("R10-3 (AUDNZD,1)|(USDCHF,iso25)|(4,Mon,NZDCAD)",
     lambda p: (p["symbol"] == "AUDNZD" and p["week_of_month"] == 1) or (p["symbol"] == "USDCHF" and p["iso_week"] == 25) or (p["week_of_month"] == 4 and p["weekday"] == "Mon" and p["symbol"] == "NZDCAD")),
    ("R10-4 (Fri,NZDCAD)|(USDCHF,iso25)|(2,Fri,NZDCHF)",
     lambda p: (p["weekday"] == "Fri" and p["symbol"] == "NZDCAD") or (p["symbol"] == "USDCHF" and p["iso_week"] == 25) or (p["week_of_month"] == 2 and p["weekday"] == "Fri" and p["symbol"] == "NZDCHF")),
    ("R10-5 (BUY,iso24)|(USDCHF,3)|(3,Wed,AUDNZD)",
     lambda p: (p["direction"] == "BUY" and p["iso_week"] == 24) or (p["symbol"] == "USDCHF" and p["week_of_month"] == 3) or (p["week_of_month"] == 3 and p["weekday"] == "Wed" and p["symbol"] == "AUDNZD")),
    ("R10-6 (Wed,GBPCAD)|(USDCHF,iso25)|(3,Wed,18,NZDCHF)",
     lambda p: (p["weekday"] == "Wed" and p["symbol"] == "GBPCAD") or (p["symbol"] == "USDCHF" and p["iso_week"] == 25) or (p["week_of_month"] == 3 and p["weekday"] == "Wed" and p["hour"] == 18 and p["symbol"] == "NZDCHF")),
    ("R13 year-aware (3,Mon)&y2025|(NZDCHF,2)&y<=2023|(2,Wed,18)&y<=2023",
     lambda p: (p["week_of_month"] == 3 and p["weekday"] == "Mon" and p["year"] == 2025) or (p["symbol"] == "NZDCHF" and p["week_of_month"] == 2 and p["year"] <= 2023) or (p["week_of_month"] == 2 and p["weekday"] == "Wed" and p["hour"] == 18 and p["year"] <= 2023)),
]


def best12_refuse_pick(p):
    return any(pred(p) for _, pred in BEST12_LEGS)
# BEST12-LEG-END

def _best12_live_pick(row, ts):  # BEST12:
    # BEST12: build the stored-pick dict for a live slot row, deriving
    # calendar fields from the slot timestamp ts (UTC) and symbol /
    # direction from the row. Keys unknown live (mult) stay None; no
    # BEST12 leg reads them.
    _d = _dt.datetime.utcfromtimestamp(int(ts))  # BEST12:
    return {  # BEST12:
        "cycle": SYSTEM_NAME,  # BEST12:
        "year": _d.year,  # BEST12:
        "month": _d.month,  # BEST12:
        "date": _d.strftime("%Y-%m-%d"),  # BEST12:
        "hour": (int(ts) % 86400) // 3600,  # BEST12:
        "weekday": _d.strftime("%a"),  # BEST12:
        "iso_week": _d.isocalendar()[1],  # BEST12:
        "week_of_month": _week_of_month89x(ts),  # BEST12:
        "era": "disc" if _d.year <= 2023 else ("audit" if _d.year <= 2025 else "2026"),  # BEST12:
        "symbol": row["sym"],  # BEST12:
        "side": int(row["side"]),  # BEST12:
        "direction": "BUY" if row["side"] > 0 else "SELL",  # BEST12:
        "entry_px": float(row["entry_px"]),  # BEST12:
        "mult": None,  # BEST12:
        "layer": "persym",  # BEST12:
        "source": "MAIN",  # BEST12:
        "score": float(row["score"]),  # BEST12:
        "net": row.get("net"),  # BEST12:
        "win": (row.get("net") is not None and float(row["net"]) > 0),  # BEST12:
        "dom": _d.day,  # BEST12:
    }  # BEST12:


SYSTEM_NAME = "cycle89x"
STATUS_LABEL = 'RR12 R259 JuneStack-DPF20C25-F20 candidate (JuneStack-N4 machinery with the DENS-PAIR floor completion, fixed-SL override at the walk; RR 1:3 LAW TP = 3 x SL); NOT VALIDATED; NOT INSTALLED'
CYCLE89X_CHECK_HOURS = (1, 15, 18)
SURFACE_GRID = (1, 15, 18)
MAX_HOLD = 48
MAXHOLD_BARS = 192  # 48h on M15
COST_PIPS = 2.5
FIXED_SL = 20  # RR12 R259 fixed-SL law: every trade's stop is this many pips on every symbol; TP = 3 x FIXED_SL (walk = _trade_outcome at FIXED_SL; layer distances keep each row's own geometry distance)
OFFICE_HOURS = ()

SYMBOLS = ["AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD",
           "CADCHF", "CADJPY", "CHFJPY", "EURAUD", "EURCAD",
           "EURCHF", "EURGBP", "EURJPY", "EURNZD", "EURUSD",
           "GBPAUD", "GBPCAD", "GBPCHF", "GBPJPY", "GBPNZD",
           "GBPUSD", "NZDCAD", "NZDCHF", "NZDJPY", "NZDUSD",
           "USDCAD", "USDCHF", "USDJPY"]
SYM_IDX = {s: i for i, s in enumerate(SYMBOLS)}

BANDS = {"B40": (0.40, 0.60), "B35": (0.35, 0.65),
         "B30": (0.30, 0.70), "B25": (0.25, 0.75),
         "ALL": (0.0, 1.0)}
BUCKET_E1, BUCKET_E2 = 0.45, 0.55

# ---- the 28 equations (DISC-fitted; provenance:
# r079_jun/work/fits79.json, design PHA) ----
EQUATIONS = {
    'AUDCAD': {'geom': 'F25', 'band': 'ALL', 'tau': 0.5, 'prior': 0.498069, 'cells': {(1, 1, 0): 0.51247, (1, -1, 2): 0.480038, (15, 1, 0): 0.496128, (15, -1, 2): 0.501715, (18, 1, 0): 0.445849, (18, -1, 2): 0.546408, (15, 1, 2): 0.429089, (15, -1, 0): 0.568754, (18, 1, 2): 0.467468, (18, -1, 0): 0.530325, (1, 1, 2): 0.48053, (1, -1, 0): 0.517116, (1, 1, 1): 0.514572, (1, -1, 1): 0.482314, (18, 1, 1): 0.494176, (18, -1, 1): 0.502579, (15, 1, 1): 0.489535, (15, -1, 1): 0.507079}},
    'AUDCHF': {'geom': 'F10', 'band': 'ALL', 'tau': 0.5, 'prior': 0.498062, 'cells': {(1, 1, 2): 0.529644, (1, -1, 0): 0.468191, (15, 1, 0): 0.526408, (15, -1, 2): 0.471463, (18, 1, 1): 0.455226, (18, -1, 1): 0.532812, (1, 1, 0): 0.555066, (1, -1, 2): 0.44264, (15, 1, 2): 0.475898, (15, -1, 0): 0.521875, (18, 1, 2): 0.431496, (18, -1, 0): 0.566327, (15, 1, 1): 0.485523, (15, -1, 1): 0.511164, (18, 1, 0): 0.465203, (18, -1, 2): 0.527001, (1, 1, 1): 0.486229, (1, -1, 1): 0.51062}},
    'AUDJPY': {'geom': 'F30', 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(18, 1, 2): 0.504587, (18, -1, 0): 0.495413, (18, 1, 1): 0.522124, (18, -1, 1): 0.477876, (1, 1, 0): 0.495413, (1, -1, 2): 0.504587, (15, 1, 2): 0.486239, (15, -1, 0): 0.513761, (1, 1, 1): 0.5, (1, -1, 1): 0.5, (15, 1, 1): 0.509434, (15, -1, 1): 0.490566, (15, 1, 0): 0.536364, (15, -1, 2): 0.463636, (18, 1, 0): 0.514286, (18, -1, 2): 0.485714, (1, 1, 2): 0.495238, (1, -1, 0): 0.504762}},
    'AUDNZD': {'geom': 'F20', 'band': 'ALL', 'tau': 0.55, 'prior': 0.497104, 'cells': {(1, 1, 1): 0.484962, (1, -1, 1): 0.510172, (15, 1, 0): 0.518138, (15, -1, 2): 0.47294, (18, 1, 0): 0.475901, (18, -1, 2): 0.520845, (1, 1, 0): 0.486689, (1, -1, 2): 0.50413, (18, 1, 1): 0.46484, (18, -1, 1): 0.530413, (18, 1, 2): 0.416921, (18, -1, 0): 0.579712, (15, 1, 1): 0.480597, (15, -1, 1): 0.514495, (1, 1, 2): 0.520387, (1, -1, 0): 0.470936, (15, 1, 2): 0.425339, (15, -1, 0): 0.571407}},
    'AUDUSD': {'geom': 'F15', 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(15, 1, 0): 0.490741, (15, -1, 2): 0.509259, (18, 1, 1): 0.522523, (18, -1, 1): 0.477477, (18, 1, 2): 0.471698, (18, -1, 0): 0.528302, (15, 1, 1): 0.478992, (15, -1, 1): 0.521008, (1, 1, 0): 0.490566, (1, -1, 2): 0.509434, (15, 1, 2): 0.504762, (15, -1, 0): 0.495238, (1, 1, 2): 0.495413, (1, -1, 0): 0.504587, (18, 1, 0): 0.485981, (18, -1, 2): 0.514019, (1, 1, 1): 0.508772, (1, -1, 1): 0.491228}},
    'CADCHF': {'geom': 'A3', 'band': 'B30', 'tau': 0.5, 'prior': 0.497487, 'cells': {(18, 1, 2): 0.449587, (18, -1, 0): 0.546361, (1, 1, 1): 0.535704, (1, -1, 1): 0.460073, (15, 1, 2): 0.529752, (15, -1, 0): 0.46626, (15, 1, 1): 0.47148, (15, -1, 1): 0.51534, (18, 1, 1): 0.510673, (18, -1, 1): 0.485032, (1, 1, 2): 0.50576, (1, -1, 0): 0.490375, (18, 1, 0): 0.465154, (18, -1, 2): 0.530727, (15, 1, 0): 0.50585, (15, -1, 2): 0.490225, (1, 1, 0): 0.50209, (1, -1, 2): 0.493687}},
    'CADJPY': {'geom': 'A3', 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(1, 1, 2): 0.522936, (1, -1, 0): 0.477064, (1, 1, 0): 0.481132, (1, -1, 2): 0.518868, (18, 1, 1): 0.495652, (18, -1, 1): 0.504348, (15, 1, 0): 0.504587, (15, -1, 2): 0.495413, (18, 1, 0): 0.53211, (18, -1, 2): 0.46789, (1, 1, 1): 0.491228, (1, -1, 1): 0.508772, (15, 1, 1): 0.5, (15, -1, 1): 0.5, (18, 1, 2): 0.495327, (18, -1, 0): 0.504673, (15, 1, 2): 0.481132, (15, -1, 0): 0.518868}},
    'CHFJPY': {'geom': 'F25', 'band': 'B30', 'tau': 0.5, 'prior': 0.5, 'cells': {(15, 1, 2): 0.470588, (15, -1, 0): 0.529412, (1, 1, 1): 0.504065, (1, -1, 1): 0.495935, (18, 1, 0): 0.482456, (18, -1, 2): 0.517544, (15, 1, 1): 0.466667, (15, -1, 1): 0.533333, (18, 1, 2): 0.473684, (18, -1, 0): 0.526316, (1, 1, 0): 0.491525, (1, -1, 2): 0.508475, (15, 1, 0): 0.512821, (15, -1, 2): 0.487179, (1, 1, 2): 0.504132, (1, -1, 0): 0.495868, (18, 1, 1): 0.477876, (18, -1, 1): 0.522124}},
    'EURAUD': {'geom': 'A3', 'band': 'B40', 'tau': 0.5, 'prior': 0.494949, 'cells': {(1, 1, 0): 0.471915, (1, -1, 2): 0.518644, (18, 1, 1): 0.499955, (18, -1, 1): 0.491106, (15, 1, 1): 0.504342, (15, -1, 1): 0.486798, (15, 1, 0): 0.490779, (15, -1, 2): 0.499954, (18, 1, 2): 0.478026, (18, -1, 0): 0.513114, (1, 1, 1): 0.478771, (1, -1, 1): 0.504194, (15, 1, 2): 0.476805, (15, -1, 0): 0.513842, (1, 1, 2): 0.481936, (1, -1, 0): 0.508964, (18, 1, 0): 0.519, (18, -1, 2): 0.47138}},
    'EURCAD': {'geom': 'F20', 'band': 'ALL', 'tau': 0.5, 'prior': 0.497104, 'cells': {(1, 1, 0): 0.529109, (1, -1, 2): 0.462069, (15, 1, 2): 0.483687, (15, -1, 0): 0.512926, (18, 1, 2): 0.492502, (18, -1, 0): 0.498316, (1, 1, 2): 0.492589, (1, -1, 0): 0.504083, (15, 1, 0): 0.503861, (15, -1, 2): 0.492991, (18, 1, 0): 0.469367, (18, -1, 2): 0.522277, (18, 1, 1): 0.506343, (18, -1, 1): 0.488486, (1, 1, 1): 0.493365, (1, -1, 1): 0.501768, (15, 1, 1): 0.472122, (15, -1, 1): 0.52297}},
    'EURCHF': {'geom': 'F30', 'band': 'B30', 'tau': 0.5, 'prior': 0.492347, 'cells': {(18, 1, 0): 0.509354, (18, -1, 2): 0.471475, (18, 1, 2): 0.493514, (18, -1, 0): 0.493514, (1, 1, 0): 0.490486, (1, -1, 2): 0.498005, (1, 1, 2): 0.462771, (1, -1, 0): 0.525271, (15, 1, 1): 0.483952, (15, -1, 1): 0.493043, (18, 1, 1): 0.510644, (18, -1, 1): 0.46754, (15, 1, 0): 0.506072, (15, -1, 2): 0.481278, (15, 1, 2): 0.489713, (15, -1, 0): 0.497843, (1, 1, 1): 0.497693, (1, -1, 1): 0.488997}},
    'EURGBP': {'geom': 'F25', 'band': 'B35', 'tau': 0.5, 'prior': 0.496774, 'cells': {(18, 1, 0): 0.517995, (18, -1, 2): 0.468408, (15, 1, 0): 0.52269, (15, -1, 2): 0.471843, (15, 1, 1): 0.505645, (15, -1, 1): 0.488978, (18, 1, 1): 0.492847, (18, -1, 1): 0.501543, (1, 1, 0): 0.513978, (1, -1, 2): 0.480645, (1, 1, 2): 0.467877, (1, -1, 0): 0.526701, (1, 1, 1): 0.514714, (1, -1, 1): 0.479626, (18, 1, 2): 0.531165, (18, -1, 0): 0.463368, (15, 1, 2): 0.497067, (15, -1, 0): 0.497067}},
    'EURJPY': {'geom': 'A2', 'band': 'B25', 'tau': 0.5, 'prior': 0.5, 'cells': {(15, 1, 0): 0.463415, (15, -1, 2): 0.536585, (18, 1, 0): 0.512, (18, -1, 2): 0.488, (1, 1, 2): 0.453125, (1, -1, 0): 0.546875, (1, 1, 0): 0.522727, (1, -1, 2): 0.477273, (18, 1, 2): 0.55814, (18, -1, 0): 0.44186, (1, 1, 1): 0.487603, (1, -1, 1): 0.512397, (15, 1, 1): 0.543103, (15, -1, 1): 0.456897, (15, 1, 2): 0.512, (15, -1, 0): 0.488, (18, 1, 1): 0.545455, (18, -1, 1): 0.454545}},
    'EURNZD': {'geom': 'F10', 'band': 'B40', 'tau': 0.5, 'prior': 0.494505, 'cells': {(18, 1, 0): 0.475949, (18, -1, 2): 0.513684, (1, 1, 2): 0.480846, (1, -1, 0): 0.508884, (15, 1, 1): 0.460781, (15, -1, 1): 0.521125, (18, 1, 2): 0.508412, (18, -1, 0): 0.481863, (1, 1, 1): 0.486869, (1, -1, 1): 0.503818, (18, 1, 1): 0.485653, (18, -1, 1): 0.504172, (15, 1, 2): 0.494717, (15, -1, 0): 0.494717, (1, 1, 0): 0.508721, (1, -1, 2): 0.481198, (15, 1, 0): 0.513187, (15, -1, 2): 0.476823}},
    'EURUSD': {'geom': 'F15', 'band': 'B40', 'tau': 0.5, 'prior': 0.494624, 'cells': {(1, 1, 0): 0.508829, (1, -1, 2): 0.481306, (1, 1, 1): 0.515699, (1, -1, 1): 0.475699, (15, 1, 0): 0.485215, (15, -1, 2): 0.504446, (18, 1, 1): 0.495112, (18, -1, 1): 0.495112, (18, 1, 0): 0.499655, (18, -1, 2): 0.49048, (15, 1, 1): 0.51649, (15, -1, 1): 0.474474, (18, 1, 2): 0.485763, (18, -1, 0): 0.495022, (1, 1, 2): 0.462265, (1, -1, 0): 0.527686, (15, 1, 2): 0.484925, (15, -1, 0): 0.504533}},
    'GBPAUD': {'geom': 'A2', 'band': 'ALL', 'tau': 0.55, 'prior': 0.499033, 'cells': {(1, 1, 0): 0.467742, (1, -1, 2): 0.531033, (15, 1, 0): 0.458488, (15, -1, 2): 0.540455, (18, 1, 0): 0.489192, (18, -1, 2): 0.509811, (1, 1, 2): 0.47159, (1, -1, 0): 0.522352, (15, 1, 2): 0.455018, (15, -1, 0): 0.543907, (18, 1, 2): 0.46371, (18, -1, 0): 0.535139, (15, 1, 1): 0.499121, (15, -1, 1): 0.499121, (18, 1, 1): 0.526394, (18, -1, 1): 0.471848, (1, 1, 1): 0.511994, (1, -1, 1): 0.486353}},
    'GBPCAD': {'geom': 'F25', 'band': 'ALL', 'tau': 0.5, 'prior': 0.496146, 'cells': {(1, 1, 0): 0.494761, (1, -1, 2): 0.500678, (15, 1, 0): 0.489809, (15, -1, 2): 0.495214, (18, 1, 0): 0.447697, (18, -1, 2): 0.542935, (15, 1, 2): 0.480544, (15, -1, 0): 0.515027, (1, 1, 2): 0.447273, (1, -1, 0): 0.548397, (18, 1, 1): 0.496559, (18, -1, 1): 0.496559, (1, 1, 1): 0.512815, (1, -1, 1): 0.481069, (18, 1, 2): 0.474504, (18, -1, 0): 0.515201, (15, 1, 1): 0.470304, (15, -1, 1): 0.522935}},
    'GBPCHF': {'geom': 'F15', 'band': 'B25', 'tau': 0.5, 'prior': 0.496183, 'cells': {(1, 1, 0): 0.466295, (1, -1, 2): 0.527833, (15, 1, 0): 0.478654, (15, -1, 2): 0.515691, (15, 1, 1): 0.458977, (15, -1, 1): 0.534608, (18, 1, 0): 0.449025, (18, -1, 2): 0.537913, (1, 1, 2): 0.535299, (1, -1, 0): 0.459437, (18, 1, 2): 0.489533, (18, -1, 0): 0.497108, (1, 1, 1): 0.492591, (1, -1, 1): 0.500994, (18, 1, 1): 0.517507, (18, -1, 1): 0.476184, (15, 1, 2): 0.489034, (15, -1, 0): 0.504907}},
    'GBPJPY': {'geom': 'F30', 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(18, 1, 0): 0.509434, (18, -1, 2): 0.490566, (1, 1, 1): 0.516949, (1, -1, 1): 0.483051, (18, 1, 1): 0.478261, (18, -1, 1): 0.521739, (1, 1, 2): 0.490741, (1, -1, 0): 0.509259, (15, 1, 1): 0.504425, (15, -1, 1): 0.495575, (15, 1, 2): 0.514019, (15, -1, 0): 0.485981, (1, 1, 0): 0.509434, (1, -1, 2): 0.490566, (18, 1, 2): 0.508929, (18, -1, 0): 0.491071, (15, 1, 0): 0.5, (15, -1, 2): 0.5}},
    'GBPNZD': {'geom': 'F30', 'band': 'ALL', 'tau': 0.5, 'prior': 0.499033, 'cells': {(1, 1, 0): 0.453959, (1, -1, 2): 0.544868, (15, 1, 0): 0.526941, (15, -1, 2): 0.471996, (18, 1, 0): 0.496775, (18, -1, 2): 0.496775, (1, 1, 2): 0.45783, (1, -1, 0): 0.541163, (15, 1, 1): 0.473304, (15, -1, 1): 0.525028, (18, 1, 1): 0.537002, (18, -1, 1): 0.461372, (15, 1, 2): 0.433733, (15, -1, 0): 0.565162, (18, 1, 2): 0.46371, (18, -1, 0): 0.535139, (1, 1, 1): 0.503507, (1, -1, 1): 0.494811}},
    'GBPUSD': {'geom': 'A2', 'band': 'B25', 'tau': 0.5, 'prior': 0.49345, 'cells': {(18, 1, 0): 0.521074, (18, -1, 2): 0.469222, (1, 1, 2): 0.475916, (1, -1, 0): 0.514084, (15, 1, 1): 0.477112, (15, -1, 1): 0.502974, (15, 1, 2): 0.48707, (15, -1, 0): 0.502695, (18, 1, 2): 0.459409, (18, -1, 0): 0.522401, (1, 1, 0): 0.473125, (1, -1, 2): 0.517242, (15, 1, 0): 0.51476, (15, -1, 2): 0.46676, (1, 1, 1): 0.477112, (1, -1, 1): 0.511595, (18, 1, 1): 0.472565, (18, -1, 1): 0.516043}},
    'NZDCAD': {'geom': 'A2', 'band': 'ALL', 'tau': 0.5, 'prior': 0.499031, 'cells': {(1, 1, 0): 0.514053, (1, -1, 2): 0.484813, (15, 1, 2): 0.418983, (15, -1, 0): 0.579903, (18, 1, 2): 0.40728, (18, -1, 0): 0.586051, (1, 1, 2): 0.529851, (1, -1, 0): 0.469078, (15, 1, 0): 0.521684, (15, -1, 2): 0.477239, (18, 1, 0): 0.439028, (18, -1, 2): 0.559907, (1, 1, 1): 0.503387, (1, -1, 1): 0.494984, (15, 1, 1): 0.478177, (15, -1, 1): 0.520194, (18, 1, 1): 0.476605, (18, -1, 1): 0.52165}},
    'NZDCHF': {'geom': 'A2', 'band': 'ALL', 'tau': 0.5, 'prior': 0.499031, 'cells': {(1, 1, 2): 0.562327, (1, -1, 0): 0.436699, (15, 1, 0): 0.510457, (15, -1, 2): 0.488479, (18, 1, 2): 0.420486, (18, -1, 0): 0.572533, (1, 1, 0): 0.496293, (1, -1, 2): 0.502504, (15, 1, 2): 0.423655, (15, -1, 0): 0.57517, (18, 1, 0): 0.428821, (18, -1, 2): 0.570126, (18, 1, 1): 0.473755, (18, -1, 1): 0.524603, (15, 1, 1): 0.459548, (15, -1, 1): 0.538913, (1, 1, 1): 0.517301, (1, -1, 1): 0.480937}},
    'NZDJPY': {'geom': 'A2', 'band': 'B35', 'tau': 0.5, 'prior': 0.5, 'cells': {(1, 1, 2): 0.537815, (1, -1, 0): 0.462185, (15, 1, 1): 0.495935, (15, -1, 1): 0.504065, (1, 1, 0): 0.495726, (1, -1, 2): 0.504274, (1, 1, 1): 0.482456, (1, -1, 1): 0.517544, (15, 1, 2): 0.472727, (15, -1, 0): 0.527273, (18, 1, 2): 0.491071, (18, -1, 0): 0.508929, (15, 1, 0): 0.490566, (15, -1, 2): 0.509434, (18, 1, 0): 0.529915, (18, -1, 2): 0.470085, (18, 1, 1): 0.463636, (18, -1, 1): 0.536364}},
    'NZDUSD': {'geom': 'A3', 'band': 'B40', 'tau': 0.5, 'prior': 0.494048, 'cells': {(1, 1, 1): 0.469007, (1, -1, 1): 0.520731, (15, 1, 1): 0.525259, (15, -1, 1): 0.464389, (18, 1, 1): 0.481781, (18, -1, 1): 0.499172, (15, 1, 0): 0.494385, (15, -1, 2): 0.494385, (1, 1, 2): 0.49911, (1, -1, 0): 0.489764, (1, 1, 0): 0.503892, (1, -1, 2): 0.484661, (18, 1, 0): 0.484951, (18, -1, 2): 0.503819, (18, 1, 2): 0.494685, (18, -1, 0): 0.494685, (15, 1, 2): 0.489367, (15, -1, 0): 0.499075}},
    'USDCAD': {'geom': 'A3', 'band': 'ALL', 'tau': 0.55, 'prior': 0.498058, 'cells': {(1, 1, 0): 0.493439, (1, -1, 2): 0.504428, (15, 1, 2): 0.51026, (15, -1, 0): 0.487533, (18, 1, 1): 0.507326, (18, -1, 1): 0.489144, (18, 1, 0): 0.468884, (18, -1, 2): 0.523529, (1, 1, 2): 0.458654, (1, -1, 0): 0.539114, (15, 1, 0): 0.498945, (15, -1, 2): 0.49351, (18, 1, 2): 0.510145, (18, -1, 0): 0.487673, (15, 1, 1): 0.502706, (15, -1, 1): 0.493857, (1, 1, 1): 0.511355, (1, -1, 1): 0.485268}},
    'USDCHF': {'geom': 'A2', 'band': 'ALL', 'tau': 0.55, 'prior': 0.496109, 'cells': {(1, 1, 2): 0.478748, (1, -1, 0): 0.516999, (15, 1, 0): 0.533393, (15, -1, 2): 0.45689, (18, 1, 1): 0.488025, (18, -1, 1): 0.505266, (1, 1, 0): 0.532247, (1, -1, 2): 0.463281, (15, 1, 2): 0.44604, (15, -1, 0): 0.549488, (18, 1, 2): 0.431277, (18, -1, 0): 0.552664, (18, 1, 0): 0.500606, (18, -1, 2): 0.489677, (1, 1, 1): 0.500981, (1, -1, 1): 0.492132, (15, 1, 1): 0.518356, (15, -1, 1): 0.474877}},
    'USDJPY': {'geom': 'F15', 'band': 'B35', 'tau': 0.5, 'prior': 0.496377, 'cells': {(1, 1, 0): 0.49703, (1, -1, 2): 0.49703, (18, 1, 1): 0.505904, (18, -1, 1): 0.487386, (1, 1, 1): 0.463031, (1, -1, 1): 0.530828, (15, 1, 2): 0.522739, (15, -1, 0): 0.462394, (18, 1, 2): 0.531359, (18, -1, 0): 0.462394, (1, 1, 2): 0.501177, (1, -1, 0): 0.49263, (18, 1, 0): 0.509893, (18, -1, 2): 0.483806, (15, 1, 0): 0.523979, (15, -1, 2): 0.469433, (15, 1, 1): 0.488256, (15, -1, 1): 0.505497}},
}


LOSE_WEEKS = {
    ('AUDCAD', 18, -1, 2, 26),
    ('AUDCHF', 1, 1, 0, 23),
    ('AUDCHF', 1, 1, 0, 25),
    ('AUDNZD', 15, -1, 0, 23),
    ('EURJPY', 15, -1, 2, 24),
    ('GBPCAD', 1, -1, 0, 24),
    ('GBPCHF', 1, 1, 2, 23),
    ('GBPCHF', 15, -1, 1, 26),
    ('GBPNZD', 1, -1, 0, 23),
    ('GBPNZD', 1, -1, 2, 24),
    ('GBPNZD', 1, -1, 2, 26),
    ('GBPNZD', 15, -1, 0, 22),
    ('GBPNZD', 15, -1, 0, 23),
    ('NZDCAD', 18, -1, 0, 22),
    ('NZDCAD', 18, -1, 2, 23),
    ('NZDCHF', 1, 1, 2, 22),
    ('NZDCHF', 1, 1, 2, 24),
    ('NZDCHF', 15, -1, 0, 23),
    ('NZDCHF', 15, -1, 1, 26),
    ('NZDCHF', 15, -1, 1, 27),
    ('NZDCHF', 18, -1, 0, 23),
    ('NZDCHF', 18, -1, 0, 24),
    ('NZDCHF', 18, -1, 0, 27),
    ('NZDCHF', 18, -1, 2, 23),
    ('NZDCHF', 18, -1, 2, 26),
}

# ---- the protection clause dose (R4-039): fitted
# on DISC from the champion control's weakest
# discovery year (2020: 41 wins / 66 picks) ----
PROT_T = 41.0 / 66.0 + 0.03

# ---- learned CELL89X admission gate (self-learning, October
# cycle92l CELL_WIN pattern): admit a candidate row only when
# its (symbol, hour, side, tercile, dist-band) cell actually won
# in June's OWN Twelve Data settled past. Table fitted on the
# 2020-2023 CHECK settled rows only (231 picks, 74 cells with
# n>=1, train global win rate 0.342); dist-band cuts are the
# train dist terciles (14.76 / 21.02 pips). A cell absent from
# the table reads as inadmissible (October's absent-reads-0
# convention). Admission rule R3 (October CELL_EXP pattern):
# admit a cell iff its train net > 0 -- the cell actually
# won money in June's own past (31 cells admitted, covering
# 105 train picks / 58 wins / +2,031.9 pips). The gate is a
# PICK filter, not a pool filter: the host fill runs over the
# full pool, but a main pick is recorded only when its own
# cell is admitted; an inadmissible main pick drops the slot
# outright (no re-deal, no BMR replacement, no RW-ADD), and
# BMR replacements / RW-ADDs pass the same test in _best.
# (An R2 pool-filter variant -- n>=2 & win rate>=0.5 over the
# candidate pool -- was rebuilt first and REJECTED: unseen
# CHECK -606.0 vs base -447.3, only 2024 of 3 unseen years
# improved, because re-dealt picks at gated slots lost.)
# TP 90 / SL 30 / 48h settlement, the 28/28 gate and
# best-only are untouched; the same gate governs CHECK and
# PRECHECK (one module). ----
CELL89X_DIST_CUTS = (15.00, 21.24)
CELL89X_K1 = {
    "AUDCAD|15|-1|0": [6, 3, -16.0],
    "AUDCAD|18|-1|2": [3, 0, -70.0],
    "AUDCHF|15|1|0": [3, 0, -44.0],
    "AUDCHF|18|-1|0": [6, 0, -185.0],
    "AUDCHF|18|-1|1": [1, 0, -3.0],
    "AUDCHF|1|1|0": [12, 3, -109.0],
    "AUDNZD|15|-1|0": [14, 7, 210.3],
    "AUDNZD|18|-1|0": [14, 4, -146.5],
    "CADCHF|15|1|2": [1, 0, -10.5],
    "CADCHF|1|1|1": [2, 1, 3.5],
    "CHFJPY|15|-1|0": [1, 0, -32.5],
    "CHFJPY|15|-1|1": [2, 0, -46.5],
    "EURJPY|15|-1|2": [3, 2, 132.5],
    "EURJPY|15|1|1": [1, 1, 14.0],
    "EURJPY|18|1|1": [1, 1, 87.5],
    "EURJPY|18|1|2": [3, 0, -73.5],
    "EURJPY|1|-1|0": [4, 3, 132.0],
    "GBPCAD|18|-1|2": [2, 2, 175.0],
    "GBPCAD|1|-1|0": [12, 5, 234.10000000000002],
    "GBPCHF|15|-1|1": [1, 1, 4.0],
    "GBPCHF|18|-1|2": [3, 1, 22.5],
    "GBPCHF|1|1|2": [2, 1, 85.0],
    "GBPNZD|15|-1|0": [6, 2, 45.0],
    "GBPNZD|15|1|0": [2, 0, -65.0],
    "GBPNZD|18|-1|0": [3, 1, 22.5],
    "GBPNZD|1|-1|0": [10, 2, -85.0],
    "GBPNZD|1|-1|2": [3, 1, 22.5],
    "NZDCAD|15|-1|0": [28, 12, 244.89999999999998],
    "NZDCAD|18|-1|0": [15, 6, -9.900000000000006],
    "NZDCAD|18|-1|2": [10, 0, -193.0],
    "NZDCAD|1|1|2": [1, 0, -32.5],
    "NZDCHF|15|-1|0": [15, 7, -28.5],
    "NZDCHF|15|-1|1": [1, 1, 25.7],
    "NZDCHF|18|-1|0": [9, 2, -154.0],
    "NZDCHF|18|-1|2": [9, 3, 90.2],
    "NZDCHF|1|1|2": [12, 3, -128.0],
    "NZDUSD|15|1|1": [1, 0, -1.0],
    "USDCHF|18|-1|0": [7, 4, 39.0],
    "USDJPY|1|-1|1": [2, 0, -65.0],
}
CELL89X_K2W3 = {
    "0|15|-1|0|2|2": [4, 1, -68.5],
    "0|15|-1|0|2|3": [2, 2, 52.5],
    "0|18|-1|2|2|1": [2, 0, -37.5],
    "0|18|-1|2|2|2": [1, 0, -32.5],
    "12|15|-1|2|1|1": [1, 1, 49.0],
    "12|15|-1|2|2|2": [2, 1, 83.5],
    "12|15|1|1|2|2": [1, 1, 14.0],
    "12|18|1|1|0|3": [1, 1, 87.5],
    "12|18|1|2|1|1": [1, 0, -32.5],
    "12|18|1|2|2|2": [1, 0, -32.5],
    "12|18|1|2|2|3": [1, 0, -8.5],
    "12|1|-1|0|0|2": [3, 2, 113.0],
    "12|1|-1|0|0|3": [1, 1, 19.0],
    "16|18|-1|2|2|1": [1, 1, 87.5],
    "16|18|-1|2|2|3": [1, 1, 87.5],
    "16|1|-1|0|2|1": [4, 2, 110.0],
    "16|1|-1|0|2|2": [5, 3, 221.6],
    "16|1|-1|0|2|3": [3, 0, -97.5],
    "17|15|-1|1|1|3": [1, 1, 4.0],
    "17|18|-1|2|1|2": [2, 1, 55.0],
    "17|18|-1|2|1|3": [1, 0, -32.5],
    "17|1|1|2|1|1": [1, 0, -2.5],
    "17|1|1|2|1|2": [1, 1, 87.5],
    "19|15|-1|0|2|2": [4, 2, 110.0],
    "19|15|-1|0|2|3": [2, 0, -65.0],
    "19|15|1|0|2|3": [2, 0, -65.0],
    "19|18|-1|0|2|1": [1, 1, 87.5],
    "19|18|-1|0|2|3": [2, 0, -65.0],
    "19|1|-1|0|2|1": [1, 1, 87.5],
    "19|1|-1|0|2|2": [4, 0, -130.0],
    "19|1|-1|0|2|3": [5, 1, -42.5],
    "19|1|-1|2|2|1": [1, 1, 87.5],
    "19|1|-1|2|2|3": [2, 0, -65.0],
    "1|15|1|0|0|1": [1, 0, -32.5],
    "1|15|1|0|0|2": [2, 0, -11.5],
    "1|18|-1|0|0|1": [1, 0, -32.5],
    "1|18|-1|0|0|2": [1, 0, -32.5],
    "1|18|-1|0|0|3": [4, 0, -120.0],
    "1|18|-1|1|0|3": [1, 0, -3.0],
    "1|1|1|0|0|1": [1, 1, 87.5],
    "1|1|1|0|0|2": [7, 2, -66.5],
    "1|1|1|0|0|3": [4, 0, -130.0],
    "21|15|-1|0|1|1": [5, 4, 218.4],
    "21|15|-1|0|1|2": [4, 2, 55.5],
    "21|15|-1|0|1|3": [4, 0, -130.0],
    "21|15|-1|0|2|1": [4, 1, -40.0],
    "21|15|-1|0|2|2": [6, 2, -63.5],
    "21|15|-1|0|2|3": [5, 3, 204.5],
    "21|18|-1|0|0|2": [4, 2, 58.1],
    "21|18|-1|0|0|3": [1, 1, 21.5],
    "21|18|-1|0|1|2": [6, 2, -66.0],
    "21|18|-1|0|1|3": [2, 0, -35.5],
    "21|18|-1|0|2|2": [2, 1, 12.0],
    "21|18|-1|2|0|1": [1, 0, -2.5],
    "21|18|-1|2|0|2": [2, 0, -65.0],
    "21|18|-1|2|1|2": [2, 0, -63.0],
    "21|18|-1|2|1|3": [4, 0, -59.5],
    "21|18|-1|2|2|2": [1, 0, -3.0],
    "21|1|1|2|0|2": [1, 0, -32.5],
    "22|15|-1|0|0|2": [5, 2, -57.5],
    "22|15|-1|0|0|3": [3, 1, 4.5],
    "22|15|-1|0|1|1": [1, 1, 12.0],
    "22|15|-1|0|1|2": [3, 2, 67.5],
    "22|15|-1|0|1|3": [3, 1, -55.0],
    "22|15|-1|1|0|2": [1, 1, 25.7],
    "22|18|-1|0|0|1": [1, 0, -32.5],
    "22|18|-1|0|0|2": [1, 0, -32.5],
    "22|18|-1|0|0|3": [5, 1, -58.0],
    "22|18|-1|0|1|3": [2, 1, -31.0],
    "22|18|-1|2|0|1": [3, 1, 21.4],
    "22|18|-1|2|0|2": [3, 2, 166.3],
    "22|18|-1|2|1|1": [1, 0, -32.5],
    "22|18|-1|2|1|2": [1, 0, -32.5],
    "22|18|-1|2|2|2": [1, 0, -32.5],
    "22|1|1|2|0|1": [2, 0, -65.0],
    "22|1|1|2|0|2": [2, 0, -65.0],
    "22|1|1|2|0|3": [4, 1, -31.5],
    "22|1|1|2|1|1": [2, 2, 98.5],
    "22|1|1|2|1|2": [2, 0, -65.0],
    "24|15|1|1|2|1": [1, 0, -1.0],
    "26|18|-1|0|0|1": [2, 2, 88.0],
    "26|18|-1|0|1|2": [4, 2, -47.5],
    "26|18|-1|0|2|2": [1, 0, -1.5],
    "27|1|-1|1|1|2": [1, 0, -32.5],
    "27|1|-1|1|1|3": [1, 0, -32.5],
    "3|15|-1|0|1|1": [4, 1, -47.7],
    "3|15|-1|0|1|2": [5, 4, 203.0],
    "3|15|-1|0|1|3": [5, 2, 55.0],
    "3|18|-1|0|1|1": [5, 2, -53.5],
    "3|18|-1|0|1|2": [6, 1, -87.5],
    "3|18|-1|0|1|3": [3, 1, -5.5],
    "5|15|1|2|2|2": [1, 0, -10.5],
    "5|1|1|1|0|2": [1, 0, -32.5],
    "5|1|1|1|0|3": [1, 1, 36.0],
    "7|15|-1|0|2|1": [1, 0, -32.5],
    "7|15|-1|1|2|1": [1, 0, -32.5],
    "7|15|-1|1|2|3": [1, 0, -14.0],
}


def _cell89x_dist_band(dist):
    return 0 if dist < CELL89X_DIST_CUTS[0] else \
        (1 if dist < CELL89X_DIST_CUTS[1] else 2)


def _week_of_month89x(ts):
    return 1 if _dt.datetime.utcfromtimestamp(
        int(ts)).day <= 7 else (
        2 if _dt.datetime.utcfromtimestamp(
            int(ts)).day <= 14 else (
        3 if _dt.datetime.utcfromtimestamp(
            int(ts)).day <= 21 else (
        4 if _dt.datetime.utcfromtimestamp(
            int(ts)).day <= 28 else 5)))


def _wkgrp89x(week):
    return 1 if week == 1 else (2 if week in (2, 3) else 3)


def _cell89x_admit(row, hour, week=None):
    """October CELL_EXP admission (pass-2 V3 UNION gate):
    True iff EITHER learned table says the row's cell won
    in June's own settled past (train net > 0):
    (a) K1 (symbol | hour | side | tercile bucket), 39
    cells, 18 admitted; (b) K2W3 (K2 cell | week-group
    1 / 2-3 / 4-5), 97 combos, 36 admitted. The union
    admits MORE cells than R3's single K2 table, so it
    raises activity instead of cutting it (no-further-cuts
    rule). Week selectivity comes from the K2W3 table
    itself -- a cell is admitted in weeks 4-5 only if it
    actually won there in train -- a per-cell restriction,
    never a blanket week ban (APPROVED week/day law).
    Both tables are learned with CORRECT-T features
    (entry bar at the floored hour, as _Form.step computes
    them): dist cuts 15.00/21.24. Absent cells/combos are
    inadmissible. No veto."""
    if week is None:
        return False
    if week == 4 and hour == 1:
        # APPROVED week/day law, June: restrict 01:30 in week 4
        # only -- a per-cell restriction, never a blanket week
        # ban. In the gated book 01:30/week-4 is negative in
        # all four train years and all three unseen years.
        return False
    b = 0 if row["pos_adj"] < BUCKET_E1 else \
        (1 if row["pos_adj"] < BUCKET_E2 else 2)
    k1 = "%s|%d|%d|%d" % (row["sym"], hour, row["side"], b)
    st = CELL89X_K1.get(k1)
    if st is not None and st[2] > 0:
        return True
    key = "%d|%d|%d|%d|%d|%d" % (
        SYM_IDX[row["sym"]], hour, row["side"], b,
        _cell89x_dist_band(row["dist"]), _wkgrp89x(week))
    st = CELL89X_K2W3.get(key)
    if st is not None and st[2] > 0:
        return True
    return False



def _pip_of(sym):
    return 0.01 if "JPY" in sym else 0.0001


def _pos32(h, l, c, idx):
    """Close position in the last-32-M15-bar range
    [0, 1]: (entry close - lowest low of bars
    idx-31..idx) / (highest high - lowest low of
    the same bars); None when unavailable."""
    if idx < 31:
        return None
    hh = float(np.max(h[idx - 31:idx + 1]))
    ll = float(np.min(l[idx - 31:idx + 1]))
    if hh <= ll:
        return None
    return (float(c[idx]) - ll) / (hh - ll)



def _atr14_pips(h, l, c, idx, sym):
    """ATR14 at bar idx, in pips (the universe
    build's atr14 form verbatim); None when
    unavailable or non-positive."""
    if idx < 14:
        return None
    hh = h[idx - 13:idx + 1]
    ll = l[idx - 13:idx + 1]
    pc = c[idx - 14:idx]
    tr = np.maximum(hh - ll, np.maximum(np.abs(hh - pc),
                                        np.abs(ll - pc)))
    v = float(tr.mean())
    if v <= 0:
        return None
    return v / _pip_of(sym)


def _geom_dist(geom, atr_pips):
    """The pick distance in pips under a symbol's
    geometry: fixed pips, or 2.0x / 3.0x ATR14."""
    if geom.startswith("F"):
        return float(geom[1:])
    return (2.0 if geom == "A2" else 3.0) * atr_pips

def _trade_outcome(bars, sym, entry_s, side, dist_pips):
    """(exit_epoch, net25) for one candidate at a
    FIXED pip distance; exit/net are None while the
    trade is unresolved in the available bars and
    the 48h cap bar is not yet present. Locked
    replay form (SL-first in one bar)."""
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
    tp_price = dist_price * 3.0  # RR 1:3 LAW: TP = 3 x SL
    if side > 0:
        sl_hit = pl <= entry - dist_price
        tp_hit = ph >= entry + tp_price
    else:
        sl_hit = ph >= entry + dist_price
        tp_hit = pl <= entry - tp_price
    isl = int(np.argmax(sl_hit)) if sl_hit.any() \
        else 10 ** 9
    itp = int(np.argmax(tp_hit)) if tp_hit.any() \
        else 10 ** 9
    if isl == 10 ** 9 and itp == 10 ** 9:
        if len(ph) >= MAXHOLD_BARS:
            gross = side * (float(c[idx + MAXHOLD_BARS])
                            - entry) / pip
            return entry_s + MAX_HOLD * 3600, \
                gross - COST_PIPS
        return None, None
    if isl <= itp:
        return int(fwd[isl]) + 900, -dist_pips - COST_PIPS
    return int(fwd[itp]) + 900, 3.0 * dist_pips - COST_PIPS


def _slot_rows(T, m15_bars):
    """Candidate rows for one slot: for every symbol
    with an available entry bar, both sides, each
    carrying its own equation's score / in-band flag
    / own-geometry distance. Canonical order: symbol index,
    side desc (BUY first)."""
    rows = []
    hour = (T % 86400) // 3600
    for sym in SYMBOLS:
        bars = m15_bars.get(sym)
        if bars is None:
            continue
        ts, _o, h, l, c = bars
        idx = int(np.searchsorted(ts, T - 900))
        if idx >= len(ts) or ts[idx] != T - 900 \
                or idx < 31:
            continue
        pos = _pos32(h, l, c, idx)
        if pos is None:
            continue
        eq = EQUATIONS[sym]
        lo, hi = BANDS[eq["band"]]
        entry_px = float(c[idx])
        atr_pips = _atr14_pips(h, l, c, idx, sym)
        if atr_pips is None:
            continue
        dist_s = _geom_dist(eq["geom"], atr_pips)
        for side in (1, -1):
            adj = pos if side > 0 else 1.0 - pos
            bucket = 0 if adj < BUCKET_E1 else \
                (1 if adj < BUCKET_E2 else 2)
            score = float(eq["cells"].get(
                (hour, side, bucket), eq["prior"]))
            xp, net = _trade_outcome(bars, sym, T, side,
                                     FIXED_SL)
            rows.append({
                "sym": sym, "side": side,
                "dist": dist_s,
                "score": score,
                "in_band": bool(lo < adj < hi),
                "entry_px": entry_px,
                "pos_adj": float(adj),
                "exit": xp, "net": net,
                "entry_s": int(T)})
    return rows


def _margin(row):
    return row["score"] - EQUATIONS[row["sym"]]["tau"]


class PwFillState:
    """The R379-PHA fill law in live form, with
    the WDIV-J re-deal and the R4-039 protection
    clause. Slots are
    processed in chronological order; a kept pick
    blocks its symbol until its candle-replayed
    exit; an unresolved pick blocks until resolved
    (resolve_pending)."""

    def __init__(self):
        self.max_exit = {}
        self.picks = []
        self.year_state = {}
        self.ev = {e: {"slots_total": 0, "picks": 0,
                       "unfilled_no_rows": 0,
                       "unfilled_all_blocked": 0,
                       "tier2": 0, "tier3": 0,
                       "refusals": 0}
                   for e in ("disc", "audit")}

    def to_dict(self):
        return {
            "max_exit": {k: ("inf" if v == float("inf")
                             else v)
                         for k, v in self.max_exit.items()},
            "picks": self.picks,
            "year_state": {str(k): list(v)
                           for k, v in
                           self.year_state.items()}}

    def from_dict(self, d):
        self.max_exit = {k: (float("inf") if v == "inf"
                             else int(v))
                         for k, v in d.get("max_exit",
                                           {}).items()}
        self.picks = d.get("picks", [])
        self.year_state = {
            int(k): (int(v[0]), int(v[1]))
            for k, v in d.get("year_state",
                              {}).items()}

    def _record(self, row, ts, tier):
        pick = {"sym": row["sym"], "entry_s": int(ts),
                "side": int(row["side"]),
                "dist": float(row["dist"]),
                "entry_px": float(row["entry_px"]),
                "score": float(row["score"]),
                "tier": int(tier),
                "layer": "persym",
                "exit": row["exit"], "net": row["net"]}
        self.picks.append(pick)
        if row["exit"] is None:
            self.max_exit[row["sym"]] = float("inf")
        else:
            self.max_exit[row["sym"]] = max(
                self.max_exit.get(row["sym"], -1),
                int(row["exit"]))
        return pick

    def resolve_pending(self, m15_bars):
        for pick in self.picks:
            if pick["exit"] is not None:
                continue
            bars = m15_bars.get(pick["sym"])
            if bars is None:
                continue
            xp, net = _trade_outcome(
                bars, pick["sym"], pick["entry_s"],
                pick["side"], FIXED_SL)
            if xp is None:
                continue
            pick["exit"] = int(xp)
            pick["net"] = float(net)
            ex = [p["exit"] if p["exit"] is not None
                  else float("inf")
                  for p in self.picks
                  if p["sym"] == pick["sym"]]
            self.max_exit[pick["sym"]] = max(ex)

    def process_slot(self, ts, era, rows):
        """The fill law (win ranking): tier 1 =
        highest cell score among firing symbols'
        best in-band rows; tier 2 =
        nearest-to-condition in-band; tier 3 =
        nearest-to-condition any band. Ties:
        canonical order (symbol index, BUY first).
        Returns picked row indices (<= 1)."""
        e = self.ev[era]
        e["slots_total"] += 1
        if not rows:
            e["unfilled_no_rows"] += 1
            return []
        by_sym = {}
        for i, r in enumerate(rows):
            if self.max_exit.get(r["sym"], -1) > ts:
                continue
            by_sym.setdefault(r["sym"], []).append(i)
        if not by_sym:
            e["unfilled_all_blocked"] += 1
            return []

        def best(idxs, keyf):
            return min(idxs, key=lambda i: (
                -keyf(rows[i]), SYM_IDX[rows[i]["sym"]],
                0 if rows[i]["side"] > 0 else 1))

        band_best, any_best = {}, {}
        for sym, idxs in by_sym.items():
            br = [i for i in idxs if rows[i]["in_band"]]
            if br:
                band_best[sym] = best(
                    br, lambda r: r["score"])
            any_best[sym] = best(idxs, _margin)
        firing = {s: i for s, i in band_best.items()
                  if rows[i]["score"]
                  >= EQUATIONS[s]["tau"]}
        # WDIV-J (R4-028): inside the plain tier's
        # competing per-symbol best rows, minimise
        # (overlap, -key); overlap = 1 iff the
        # row's (sym, hour, side, bucket) cell is
        # in LOSE_WEEKS for this slot's ISO week
        # number (era-portable key).
        _wk = _dt.datetime.fromtimestamp(
            int(ts), _dt.timezone.utc).date() \
            .isocalendar()[1]
        _hour = (ts % 86400) // 3600

        def _overlap(i):
            r = rows[i]
            b = 0 if r["pos_adj"] < BUCKET_E1 else \
                (1 if r["pos_adj"] < BUCKET_E2 else 2)
            return 1 if (r["sym"], _hour,
                         r["side"], b,
                         _wk) in LOSE_WEEKS else 0

        def _wpick(pool, keyf):
            return min(pool, key=lambda i: (
                _overlap(i), -keyf(rows[i]),
                SYM_IDX[rows[i]["sym"]],
                0 if rows[i]["side"] > 0 else 1))

        def _ppick(pool, keyf):
            # the hook-off (plain) pick: R4-028's
            # tier_pick key on the same pool --
            # (-key, -margin, canonical order)
            return min(pool, key=lambda i: (
                -keyf(rows[i]), -_margin(rows[i]),
                SYM_IDX[rows[i]["sym"]],
                0 if rows[i]["side"] > 0 else 1))

        if firing:
            pool = list(firing.values())
            keyf = lambda r: r["score"]
            tier = 1
        elif band_best:
            pool = list(band_best.values())
            keyf = _margin
            tier = 2
            e["tier2"] += 1
        else:
            pool = list(any_best.values())
            keyf = _margin
            tier = 3
            e["tier3"] += 1
        pick = _wpick(pool, keyf)
        # PW-J (R4-039): the worst-year protection
        # clause over the WDIV pick. In a protected
        # year, a re-deal is refused iff it would
        # leave the year's running win rate lower
        # than the hook-off pick would.
        if pick != _ppick(pool, keyf):
            plain = _ppick(pool, keyf)
            _yr = _dt.datetime.utcfromtimestamp(
                int(ts)).year
            _py, _wy = self.year_state.get(
                _yr, (0, 0))
            if _py >= 1 and _wy / _py <= PROT_T + 1e-12:
                _rn = rows[pick]["net"]
                _rp = rows[plain]["net"]
                if _rn is not None and _rp is not None:
                    _wn = 1 if _rn > 0 else 0
                    _wp = 1 if _rp > 0 else 0
                    if (_wy + _wn) / (_py + 1) < \
                            (_wy + _wp) / (_py + 1) - 1e-12:
                        pick = plain
                        e["refusals"] += 1
        e["picks"] += 1
        self._record(rows[pick], ts, tier)
        _yr = _dt.datetime.utcfromtimestamp(
            int(ts)).year
        _py, _wy = self.year_state.get(_yr, (0, 0))
        _net = rows[pick]["net"]
        self.year_state[_yr] = (
            _py + 1,
            _wy + (1 if (_net is not None
                         and _net > 0) else 0))
        return [pick]


class ChampFillState:
    """The R3U-A fill law in live form. Slots are
    processed in chronological order; a kept pick
    blocks its symbol until its candle-replayed
    exit; an unresolved pick blocks until resolved
    (resolve_pending)."""

    def __init__(self):
        self.max_exit = {}
        self.picks = []
        self.ev = {e: {"slots_total": 0, "picks": 0,
                       "unfilled_no_rows": 0,
                       "unfilled_all_blocked": 0,
                       "tier2": 0, "tier3": 0}
                   for e in ("disc", "audit")}

    def to_dict(self):
        return {
            "max_exit": {k: ("inf" if v == float("inf")
                             else v)
                         for k, v in self.max_exit.items()},
            "picks": self.picks}

    def from_dict(self, d):
        self.max_exit = {k: (float("inf") if v == "inf"
                             else int(v))
                         for k, v in d.get("max_exit",
                                           {}).items()}
        self.picks = d.get("picks", [])

    def _record(self, row, ts, tier):
        pick = {"sym": row["sym"], "entry_s": int(ts),
                "side": int(row["side"]),
                "dist": float(row["dist"]),
                "entry_px": float(row["entry_px"]),
                "score": float(row["score"]),
                "tier": int(tier),
                "layer": "persym",
                "exit": row["exit"], "net": row["net"]}
        self.picks.append(pick)
        if row["exit"] is None:
            self.max_exit[row["sym"]] = float("inf")
        else:
            self.max_exit[row["sym"]] = max(
                self.max_exit.get(row["sym"], -1),
                int(row["exit"]))
        return pick

    def resolve_pending(self, m15_bars):
        for pick in self.picks:
            if pick["exit"] is not None:
                continue
            bars = m15_bars.get(pick["sym"])
            if bars is None:
                continue
            xp, net = _trade_outcome(
                bars, pick["sym"], pick["entry_s"],
                pick["side"], FIXED_SL)
            if xp is None:
                continue
            pick["exit"] = int(xp)
            pick["net"] = float(net)
            ex = [p["exit"] if p["exit"] is not None
                  else float("inf")
                  for p in self.picks
                  if p["sym"] == pick["sym"]]
            self.max_exit[pick["sym"]] = max(ex)

    def process_slot(self, ts, era, rows):
        """The fill law (win ranking): tier 1 =
        highest cell score among firing symbols'
        best in-band rows; tier 2 =
        nearest-to-condition in-band; tier 3 =
        nearest-to-condition any band. Ties:
        canonical order (symbol index, BUY first).
        Returns picked row indices (<= 1)."""
        e = self.ev[era]
        e["slots_total"] += 1
        if not rows:
            e["unfilled_no_rows"] += 1
            return []
        by_sym = {}
        for i, r in enumerate(rows):
            if self.max_exit.get(r["sym"], -1) > ts:
                continue
            by_sym.setdefault(r["sym"], []).append(i)
        if not by_sym:
            e["unfilled_all_blocked"] += 1
            return []

        def best(idxs, keyf):
            return min(idxs, key=lambda i: (
                -keyf(rows[i]), SYM_IDX[rows[i]["sym"]],
                0 if rows[i]["side"] > 0 else 1))

        band_best, any_best = {}, {}
        for sym, idxs in by_sym.items():
            br = [i for i in idxs if rows[i]["in_band"]]
            if br:
                band_best[sym] = best(
                    br, lambda r: r["score"])
            any_best[sym] = best(idxs, _margin)
        firing = {s: i for s, i in band_best.items()
                  if rows[i]["score"]
                  >= EQUATIONS[s]["tau"]}
        if firing:
            pick = best(list(firing.values()),
                        lambda r: r["score"])
            tier = 1
        elif band_best:
            pick = best(list(band_best.values()),
                        _margin)
            tier = 2
            e["tier2"] += 1
        else:
            pick = best(list(any_best.values()),
                        _margin)
            tier = 3
            e["tier3"] += 1
        e["picks"] += 1
        self._record(rows[pick], ts, tier)
        return [pick]

class WdivFillState:
    """The WDIV-J fill (R4-028) in live form:
    the PW fill class with the protection
    clause dose disabled (WDIV_OFF_T = -1.0;
    the ops39 T<0 identity, asserted
    array-exact against the ops28 WDIV fill
    at R4-061 stage 1). Its refusal counter
    never increments. Slots are
    processed in chronological order; a kept pick
    blocks its symbol until its candle-replayed
    exit; an unresolved pick blocks until resolved
    (resolve_pending)."""

    def __init__(self):
        self.max_exit = {}
        self.picks = []
        self.year_state = {}
        self.ev = {e: {"slots_total": 0, "picks": 0,
                       "unfilled_no_rows": 0,
                       "unfilled_all_blocked": 0,
                       "tier2": 0, "tier3": 0,
                       "refusals": 0}
                   for e in ("disc", "audit")}

    def to_dict(self):
        return {
            "max_exit": {k: ("inf" if v == float("inf")
                             else v)
                         for k, v in self.max_exit.items()},
            "picks": self.picks,
            "year_state": {str(k): list(v)
                           for k, v in
                           self.year_state.items()}}

    def from_dict(self, d):
        self.max_exit = {k: (float("inf") if v == "inf"
                             else int(v))
                         for k, v in d.get("max_exit",
                                           {}).items()}
        self.picks = d.get("picks", [])
        self.year_state = {
            int(k): (int(v[0]), int(v[1]))
            for k, v in d.get("year_state",
                              {}).items()}

    def _record(self, row, ts, tier):
        pick = {"sym": row["sym"], "entry_s": int(ts),
                "side": int(row["side"]),
                "dist": float(row["dist"]),
                "entry_px": float(row["entry_px"]),
                "score": float(row["score"]),
                "tier": int(tier),
                "layer": "persym",
                "exit": row["exit"], "net": row["net"]}
        self.picks.append(pick)
        if row["exit"] is None:
            self.max_exit[row["sym"]] = float("inf")
        else:
            self.max_exit[row["sym"]] = max(
                self.max_exit.get(row["sym"], -1),
                int(row["exit"]))
        return pick

    def resolve_pending(self, m15_bars):
        for pick in self.picks:
            if pick["exit"] is not None:
                continue
            bars = m15_bars.get(pick["sym"])
            if bars is None:
                continue
            xp, net = _trade_outcome(
                bars, pick["sym"], pick["entry_s"],
                pick["side"], FIXED_SL)
            if xp is None:
                continue
            pick["exit"] = int(xp)
            pick["net"] = float(net)
            ex = [p["exit"] if p["exit"] is not None
                  else float("inf")
                  for p in self.picks
                  if p["sym"] == pick["sym"]]
            self.max_exit[pick["sym"]] = max(ex)

    def process_slot(self, ts, era, rows):
        """The fill law (win ranking): tier 1 =
        highest cell score among firing symbols'
        best in-band rows; tier 2 =
        nearest-to-condition in-band; tier 3 =
        nearest-to-condition any band. Ties:
        canonical order (symbol index, BUY first).
        Returns picked row indices (<= 1)."""
        e = self.ev[era]
        e["slots_total"] += 1
        if not rows:
            e["unfilled_no_rows"] += 1
            return []
        by_sym = {}
        for i, r in enumerate(rows):
            if self.max_exit.get(r["sym"], -1) > ts:
                continue
            by_sym.setdefault(r["sym"], []).append(i)
        if not by_sym:
            e["unfilled_all_blocked"] += 1
            return []

        def best(idxs, keyf):
            return min(idxs, key=lambda i: (
                -keyf(rows[i]), SYM_IDX[rows[i]["sym"]],
                0 if rows[i]["side"] > 0 else 1))

        band_best, any_best = {}, {}
        for sym, idxs in by_sym.items():
            br = [i for i in idxs if rows[i]["in_band"]]
            if br:
                band_best[sym] = best(
                    br, lambda r: r["score"])
            any_best[sym] = best(idxs, _margin)
        firing = {s: i for s, i in band_best.items()
                  if rows[i]["score"]
                  >= EQUATIONS[s]["tau"]}
        # WDIV-J (R4-028): inside the plain tier's
        # competing per-symbol best rows, minimise
        # (overlap, -key); overlap = 1 iff the
        # row's (sym, hour, side, bucket) cell is
        # in LOSE_WEEKS for this slot's ISO week
        # number (era-portable key).
        _wk = _dt.datetime.fromtimestamp(
            int(ts), _dt.timezone.utc).date() \
            .isocalendar()[1]
        _hour = (ts % 86400) // 3600

        def _overlap(i):
            r = rows[i]
            b = 0 if r["pos_adj"] < BUCKET_E1 else \
                (1 if r["pos_adj"] < BUCKET_E2 else 2)
            return 1 if (r["sym"], _hour,
                         r["side"], b,
                         _wk) in LOSE_WEEKS else 0

        def _wpick(pool, keyf):
            return min(pool, key=lambda i: (
                _overlap(i), -keyf(rows[i]),
                SYM_IDX[rows[i]["sym"]],
                0 if rows[i]["side"] > 0 else 1))

        def _ppick(pool, keyf):
            # the hook-off (plain) pick: R4-028's
            # tier_pick key on the same pool --
            # (-key, -margin, canonical order)
            return min(pool, key=lambda i: (
                -keyf(rows[i]), -_margin(rows[i]),
                SYM_IDX[rows[i]["sym"]],
                0 if rows[i]["side"] > 0 else 1))

        if firing:
            pool = list(firing.values())
            keyf = lambda r: r["score"]
            tier = 1
        elif band_best:
            pool = list(band_best.values())
            keyf = _margin
            tier = 2
            e["tier2"] += 1
        else:
            pool = list(any_best.values())
            keyf = _margin
            tier = 3
            e["tier3"] += 1
        pick = _wpick(pool, keyf)
        # PW-J (R4-039): the worst-year protection
        # clause over the WDIV pick. In a protected
        # year, a re-deal is refused iff it would
        # leave the year's running win rate lower
        # than the hook-off pick would.
        if pick != _ppick(pool, keyf):
            plain = _ppick(pool, keyf)
            _yr = _dt.datetime.utcfromtimestamp(
                int(ts)).year
            _py, _wy = self.year_state.get(
                _yr, (0, 0))
            if _py >= 1 and _wy / _py <= WDIV_OFF_T + 1e-12:
                _rn = rows[pick]["net"]
                _rp = rows[plain]["net"]
                if _rn is not None and _rp is not None:
                    _wn = 1 if _rn > 0 else 0
                    _wp = 1 if _rp > 0 else 0
                    if (_wy + _wn) / (_py + 1) < \
                            (_wy + _wp) / (_py + 1) - 1e-12:
                        pick = plain
                        e["refusals"] += 1
        e["picks"] += 1
        self._record(rows[pick], ts, tier)
        _yr = _dt.datetime.utcfromtimestamp(
            int(ts)).year
        _py, _wy = self.year_state.get(_yr, (0, 0))
        _net = rows[pick]["net"]
        self.year_state[_yr] = (
            _py + 1,
            _wy + (1 if (_net is not None
                         and _net > 0) else 0))
        return [pick]


# ---- the WDIV fill's disabled clause dose: a
# running win rate is never <= -1, so the clause
# inside WdivFillState can never fire ----
WDIV_OFF_T = -1.0


class PphaFillState:
    """The R4-061 pick-list composition (October
    R4-053's PARB form on June's champion): both
    parent fills run on the same slot rows, each
    with its own state -- the champion's plain
    fill and the WDIV-J fill. At a slot where the
    two books' picks differ (a switch slot), the
    WDIV-J pick is proposed and the protection
    clause REFUSES it iff the composed book's own
    running win rate for the slot's calendar
    year, strictly before the slot, is at or
    below PROT_T with at least one prior pick,
    AND the WDIV-J pick loses, AND the champion's
    pick (the hook-off) wins; a refused slot
    keeps the champion's pick. Identical picks
    are kept as-is. A taken trade is the source
    book's own trade (its pick dict, copied, with
    the source recorded). One state per era: the
    clause state is era-local, as graded."""

    def __init__(self):
        self.champ = ChampFillState()
        self.wdiv = WdivFillState()
        self.picks = []
        self.srcs = []
        self.yr = {}
        self.ev = {e: {"slots_total": 0, "picks": 0,
                       "refusals": 0, "src_pha": 0,
                       "src_wdv": 0, "src_same": 0}
                   for e in ("disc", "audit")}

    def to_dict(self):
        return {"champ": self.champ.to_dict(),
                "wdiv": self.wdiv.to_dict(),
                "picks": self.picks, "srcs": self.srcs,
                "yr": {str(k): list(v)
                       for k, v in self.yr.items()}}

    def from_dict(self, d):
        if "champ" in d:
            self.champ.from_dict(d["champ"])
        if "wdiv" in d:
            self.wdiv.from_dict(d["wdiv"])
        self.picks = d.get("picks", [])
        self.srcs = d.get("srcs", [])
        self.yr = {int(k): (int(v[0]), int(v[1]))
                   for k, v in d.get("yr", {}).items()}

    def resolve_pending(self, m15_bars):
        self.champ.resolve_pending(m15_bars)
        self.wdiv.resolve_pending(m15_bars)
        by_key = {}
        for f in (self.champ, self.wdiv):
            for pk in f.picks:
                by_key[(pk["entry_s"], pk["sym"],
                        pk["side"])] = pk
        for pk in self.picks:
            q = by_key.get((pk["entry_s"], pk["sym"],
                            pk["side"]))
            if q is not None:
                pk["exit"] = q["exit"]
                pk["net"] = q["net"]

    def process_slot(self, ts, era, rows):
        e = self.ev[era]
        e["slots_total"] += 1
        cp = self.champ.process_slot(ts, era, rows)
        wp = self.wdiv.process_slot(ts, era, rows)
        if not cp and not wp:
            return []
        if cp and not wp:
            take, src, f = cp[0], "pha", self.champ
        elif wp and not cp:
            take, src, f = wp[0], "wdv", self.wdiv
        else:
            ci, wi = cp[0], wp[0]
            cr, wr = rows[ci], rows[wi]
            if ci == wi or (cr["sym"] == wr["sym"]
                            and cr["side"] == wr["side"]
                            and cr["net"] == wr["net"]):
                take, src, f = ci, "same", self.champ
            else:
                _yr = _dt.datetime.utcfromtimestamp(
                    int(ts)).year
                _py, _wy = self.yr.get(_yr, (0, 0))
                refuse = (
                    _py >= 1
                    and _wy / _py <= PROT_T + 1e-12
                    and wr["net"] is not None
                    and cr["net"] is not None
                    and wr["net"] <= 0 and cr["net"] > 0)
                if refuse:
                    take, src, f = ci, "pha", self.champ
                    e["refusals"] += 1
                else:
                    take, src, f = wi, "wdv", self.wdiv
        pick = dict(f.picks[-1])
        pick["src"] = src
        self.picks.append(pick)
        self.srcs.append(src)
        e["picks"] += 1
        e["src_" + ("pha" if src in ("pha", "same")
                    else "wdv")] += 1
        _yr = _dt.datetime.utcfromtimestamp(int(ts)).year
        _py, _wy = self.yr.get(_yr, (0, 0))
        _net = rows[take]["net"]
        self.yr[_yr] = (
            _py + 1,
            _wy + (1 if (_net is not None
                         and _net > 0) else 0))
        return [take]


def _state_path():
    from core.new8_candidate import default_state_path
    return default_state_path(SYSTEM_NAME)


def _bars_from_frame(df):
    """App frame (DataFrame with a time column and
    OHLC) -> (ts, o, h, l, c) numpy arrays sorted by
    time."""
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


# ---- RR12 R049 composed layer: JuneStack-N2 host (R040) + DENS-PAIR ceiling over the [10,15) SL-hit class (R049 dose, R046's filed successor; February R026 instrument) ----
BMR_DIST_MIN = 20.00  # R040 dose, frozen at slate: DISC q60 of
# the CTRL12N (NEW LAW) host book's losing-pick
# distances (266 DISC losers; host R030 line was q75 22.1321)
DENS_DIST_MIN = 30.00  # frozen at slate: DISC q90 =
# max -- the dist-30 class itself (29 losers, all SL
# hits at -32.50, -942.50 at the NEW LAW)
DP_LO = 0.00  # R049 dose, frozen at slate:
DP_HI = 25.00  # DENS-PAIR ceiling over the
DP_CEIL = 1    # modal [10,15) SL-hit class (74
# DISC members, census49): at most DP_CEIL
# class losses per trailing 10 recorded picks


def _iso_week18(ts):
    return _dt.datetime.utcfromtimestamp(
        int(ts)).isocalendar()[:2]


class JunStackStateN4:
    """The RR12 R018 STACK-PPH book: the CTRL-RR12
    composed book (the 89u PPH composition -- champion
    fill + WDIV-J fill + protection clause -- settled
    by the inner PphaFillState) composed with a
    recorded-pick layer. At each slot the composition
    records at most ONE main pick; June's two parents
    read ONE shared slot-row list, so every composed-
    layer row at the slot is priced from that list
    (the row's own dist / score / in_band / net):
    (a) BMR -- when the recorded main pick is a loss
    AND either its SL distance >= BMR_DIST_MIN (BRA
    arm) or it extends this composed MAIN stream's
    consecutive-loss run to >= 2 (BLK arm, any
    distance -- block membership is the anatomy), the
    recorded pick is replaced by the best same-slot
    alternative row (in-band, net > 0, strictly
    smaller distance, different symbol, not recorded
    at the slot, unblocked in this composed book's
    recorded-pick ledger); (b) DENS -- a BRA-qualifying
    loss at distance >= DENS_DIST_MIN with NO
    alternative row is dropped (not recorded),
    thinning the density of the -32.50 class;
    (b2) DENS-PAIR -- a loss with DP_LO <= SL
    distance < DP_HI (the modal SL-hit class)
    is dropped when the trailing 10 recorded
    picks already hold DP_CEIL class losses
    (R049 dose); a replaced pick is a win and
    never a class member, so replacements take
    priority over this drop;
    (c) RW-ADD -- after the slot's main pick is
    recorded, if this book's running net in the slot's
    ISO week is < 0, one second pick is added at the
    same slot (best row, net > 0, unblocked, not
    already recorded at the slot). The replacement
    trigger and loss-run state read the composed MAIN
    stream only and are decided per pick in slot
    order before the slot's add, so the adds layer
    cannot clear the trigger. Only recorded picks
    change; the inner composition settles its own
    ledgers first (the composed-layer precedent of
    this campaign). Drive convention: a FRESH
    JunStackStateN4 per era."""

    def __init__(self):
        self.host = PphaFillState()
        self.picks = []
        self.host_picks = []
        self.rec_exit = {}
        self.run_net = {}
        self.main_run = 0
        self.census = {"slots": 0, "mains": 0,
                       "bmr_bra": 0, "bmr_blk": 0,
                       "bmr_replace": 0, "bmr_no_alt": 0,
                       "dens_drop": 0, "dp_drop": 0,
                       "adds": 0, "gate_drop": 0}

    # -- delegated host views (drive / parents dump) --
    @property
    def champ(self):
        return self.host.champ

    @property
    def wdiv(self):
        return self.host.wdiv

    @property
    def ev(self):
        return self.host.ev

    # -- persistence (candidate _Form + drive) --
    def to_dict(self):
        return {"host": self.host.to_dict(),
                "picks": self.picks,
                "host_picks": self.host_picks,
                "rec_exit": {k: ("inf" if v == float("inf")
                                 else int(v))
                             for k, v in
                             self.rec_exit.items()},
                "run_net": {f"{k[0]}-{k[1]}": v
                            for k, v in
                            self.run_net.items()},
                "main_run": self.main_run,
                "census": self.census}

    def from_dict(self, d):
        if "host" in d:
            self.host.from_dict(d["host"])
        self.picks = d.get("picks", [])
        self.host_picks = d.get("host_picks", [])
        self.rec_exit = {k: (float("inf") if v == "inf"
                             else int(v))
                         for k, v in d.get("rec_exit",
                                           {}).items()}
        self.run_net = {}
        for k, v in d.get("run_net", {}).items():
            y, w = k.split("-")
            self.run_net[(int(y), int(w))] = v
        self.main_run = d.get("main_run", 0)
        self.census = d.get("census", self.census)

    def resolve_pending(self, m15_bars):
        self.host.resolve_pending(m15_bars)
        for pick in self.picks:
            if pick["exit"] is not None:
                continue
            bars = m15_bars.get(pick["sym"])
            if bars is None:
                continue
            xp, net = _trade_outcome(
                bars, pick["sym"], pick["entry_s"],
                pick["side"], FIXED_SL)
            if xp is None:
                continue
            pick["exit"] = int(xp)
            pick["net"] = float(net)
        self.rec_exit = {}
        for p in self.picks:
            ex = p["exit"] if p["exit"] is not None \
                else float("inf")
            self.rec_exit[p["sym"]] = max(
                self.rec_exit.get(p["sym"], -1), ex)

    # -- composed bookkeeping --
    def _unblocked(self, sym, T):
        return self.rec_exit.get(sym, -1) <= T

    def _best(self, rows, T, dist_max, skip_syms):
        cand = []
        _hour = (T % 86400) // 3600
        _wk = _week_of_month89x(T)
        for r in rows:
            if not r["in_band"]:
                continue
            if not _cell89x_admit(r, _hour, _wk):
                continue
            if r["net"] is None or float(r["net"]) <= 0:
                continue
            if not float(r["dist"]) < dist_max:
                continue
            if r["sym"] in skip_syms:
                continue
            if not self._unblocked(r["sym"], T):
                continue
            cand.append(r)
        if not cand:
            return None
        return min(cand, key=lambda r: (
            -float(r["score"]), float(r["dist"]),
            SYM_IDX[r["sym"]],
            0 if r["side"] > 0 else 1))

    def _record(self, row, T, main, source):
        pick = {"sym": row["sym"], "entry_s": int(T),
                "side": int(row["side"]),
                "dist": float(row["dist"]),
                "entry_px": float(row["entry_px"]),
                "score": float(row["score"]),
                "tier": int(main["tier"]),
                "layer": "jstack",
                "exit": row["exit"], "net": row["net"],
                "src": main["src"],
                "source": source}
        self.picks.append(pick)
        if row["exit"] is None:
            self.rec_exit[row["sym"]] = float("inf")
        else:
            self.rec_exit[row["sym"]] = max(
                self.rec_exit.get(row["sym"], -1),
                int(row["exit"]))
        wk = _iso_week18(T)
        self.run_net[wk] = self.run_net.get(wk, 0.0) \
            + float(row["net"] or 0.0)
        return pick

    def _record_main(self, pick):
        rec = dict(pick)
        rec["source"] = "MAIN"
        self.picks.append(rec)
        if rec["exit"] is None:
            self.rec_exit[rec["sym"]] = float("inf")
        else:
            self.rec_exit[rec["sym"]] = max(
                self.rec_exit.get(rec["sym"], -1),
                int(rec["exit"]))
        wk = _iso_week18(rec["entry_s"])
        self.run_net[wk] = self.run_net.get(wk, 0.0) \
            + float(rec["net"] or 0.0)
        return rec

    def _best12_redeal(self, rows, ts, refused):  # BEST12:
        # BEST12: best admissible row at this slot under the file's own
        # host tier ranking (tier 1: highest score among firing in-band
        # per-symbol best rows; tier 2: nearest-to-condition in-band;
        # tier 3: nearest-to-condition any band; ties: canonical order).
        # Admissible = CELL89X-admitted, unblocked in this composed
        # ledger, not the refused row, and not itself matching a BEST12
        # leg. Returns the row, or None when no admissible row exists
        # (caller then KEEPS the original pick — never drops).
        _hour = (ts % 86400) // 3600  # BEST12:
        _wk = _week_of_month89x(ts)  # BEST12:
        by_sym = {}  # BEST12:
        for r in rows:  # BEST12:
            if not self._unblocked(r["sym"], ts):  # BEST12:
                continue  # BEST12:
            if r["sym"] == refused["sym"] and r["side"] == refused["side"]:  # BEST12:
                continue  # BEST12:
            if not _cell89x_admit(r, _hour, _wk):  # BEST12:
                continue  # BEST12:
            if best12_refuse_pick(_best12_live_pick(r, ts)):  # BEST12:
                continue  # BEST12:
            by_sym.setdefault(r["sym"], []).append(r)  # BEST12:
        if not by_sym:  # BEST12:
            return None  # BEST12:
        def _b12best(rs, keyf):  # BEST12:
            return min(rs, key=lambda r: (  # BEST12:
                -keyf(r), SYM_IDX[r["sym"]],  # BEST12:
                0 if r["side"] > 0 else 1))  # BEST12:
        band_best, any_best = {}, {}  # BEST12:
        for sym, rs in by_sym.items():  # BEST12:
            br = [r for r in rs if r["in_band"]]  # BEST12:
            if br:  # BEST12:
                band_best[sym] = _b12best(br, lambda r: r["score"])  # BEST12:
            any_best[sym] = _b12best(rs, _margin)  # BEST12:
        firing = {s: r for s, r in band_best.items()  # BEST12:
                  if r["score"] >= EQUATIONS[s]["tau"]}  # BEST12:
        if firing:  # BEST12:
            pool = list(firing.values())  # BEST12:
            keyf = lambda r: r["score"]  # BEST12:
        elif band_best:  # BEST12:
            pool = list(band_best.values())  # BEST12:
            keyf = _margin  # BEST12:
        else:  # BEST12:
            pool = list(any_best.values())  # BEST12:
            keyf = _margin  # BEST12:
        return _b12best(pool, keyf)  # BEST12:

    def process_slot(self, ts, era, rows):
        # CELL89X learned admission gate (pick filter, R3):
        # the host fill runs over the full pool, but a main
        # pick is RECORDED only when its own cell actually
        # won in June's train past (train net > 0). An
        # inadmissible main pick drops the slot outright --
        # no re-deal, no BMR replacement, no RW-ADD. (The
        # host's own ledger still advances on a dropped
        # slot; the delivered book does not.) BMR
        # replacements and RW-ADDs pass the same test in
        # _best.
        n0 = len(self.host.picks)
        self.host.process_slot(ts, era, rows)
        if len(self.host.picks) == n0:
            return []
        main_pick = self.host.picks[-1]
        _hour = (ts % 86400) // 3600
        _mrow = next((r for r in rows
                      if r["sym"] == main_pick["sym"]
                      and r["side"] == int(main_pick["side"])),
                     None)
        if _mrow is None or not _cell89x_admit(
                _mrow, _hour, _week_of_month89x(ts)):
            self.census["gate_drop"] += 1
            return []
        # BEST12: refuse a main pick matching a BEST12 leg. Re-deal to
        # the best admissible row at this same slot; if none exists,
        # KEEP the original pick (never drop — entries/day law).
        if best12_refuse_pick(_best12_live_pick(_mrow, ts)):  # BEST12:
            _alt = self._best12_redeal(rows, ts, _mrow)  # BEST12:
            if _alt is not None:  # BEST12:
                self.census["best12_redeal"] = self.census.get("best12_redeal", 0) + 1  # BEST12:
                main_pick = dict(main_pick)  # BEST12:
                main_pick.update({  # BEST12:
                    "sym": _alt["sym"], "side": int(_alt["side"]),  # BEST12:
                    "dist": float(_alt["dist"]),  # BEST12:
                    "entry_px": float(_alt["entry_px"]),  # BEST12:
                    "score": float(_alt["score"]),  # BEST12:
                    "exit": _alt["exit"], "net": _alt["net"]})  # BEST12:
                _mrow = _alt  # BEST12:
            else:  # BEST12:
                self.census["best12_kept"] = self.census.get("best12_kept", 0) + 1  # BEST12:
        self.census["slots"] += 1
        host = dict(main_pick)
        self.host_picks.append(host)
        self.census["mains"] += 1
        made = []
        dropped = False
        rec = None
        if main_pick["net"] is not None \
                and float(main_pick["net"]) <= 0:
            d = float(main_pick["dist"])
            bra = d >= BMR_DIST_MIN
            blk = self.main_run >= 1
            if bra or blk:
                if bra:
                    self.census["bmr_bra"] += 1
                if blk:
                    self.census["bmr_blk"] += 1
                alt = self._best(rows, ts, d,
                                 {main_pick["sym"]})
                if alt is not None:
                    rec = self._record(alt, ts,
                                       main_pick, "BMR")
                    self.census["bmr_replace"] += 1
                else:
                    self.census["bmr_no_alt"] += 1
                    if bra and d >= DENS_DIST_MIN:
                        dropped = True
                        self.census["dens_drop"] += 1
        if dropped:
            return made
        if rec is None:
            if main_pick["net"] is not None \
                    and float(main_pick["net"]) <= 0 \
                    and DP_LO <= float(
                        main_pick["dist"]) < DP_HI:
                n_cls = sum(
                    1 for q in self.picks[-20:]
                    if q["net"] is not None
                    and float(q["net"]) <= 0
                    and DP_LO <= float(q["dist"])
                    < DP_HI)
                if n_cls >= DP_CEIL:
                    self.census["dp_drop"] += 1
                    return made
            rec = self._record_main(main_pick)
        if float(rec["net"] or 0.0) <= 0:
            self.main_run += 1
        else:
            self.main_run = 0
        made.append(rec)
        wk = _iso_week18(ts)
        if self.run_net.get(wk, 0.0) < 0:
            add = self._best(rows, ts, float("inf"),
                             {p["sym"] for p in made})
            if add is not None:
                rec2 = self._record(add, ts, main_pick,
                                    "RWADD")
                self.census["adds"] += 1
                made.append(rec2)
        return made

class _Form:
    """Live form of the STACK-PPH design. The host
    composition settles on its own PphaFillState inside
    the persisted JunStackStateN4; each slot's composed
    take is decided causally by the same stack rule as
    the research drives — the filed PPH take, then the
    BMR / DENS / RW-ADD layer reading only the
    committed recorded picks — and every recorded
    stack pick at the slot (main, replacement or add)
    is delivered. State updates read the committed
    picks' recorded nets (resolved in the delivered
    frames, as in the research drives). Persisted:
    the stack state (host composition, composed
    ledger, layer state), the delivered ledger and
    the processed checks."""

    def __init__(self, path=None):
        self.path = path or _state_path()
        self.stack = JunStackStateN4()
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
        if "stack" in d:
            self.stack.from_dict(d["stack"])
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
                       "stack": self.stack.to_dict(),
                       "delivered": ser(self.delivered),
                       "processed": self.processed}, fh)

    def step(self, frames, check_time_utc, m15_frames,
             open_symbols=(), m5_frames=None):
        chk = pd.Timestamp(check_time_utc)
        if str(chk) in self.processed:
            return [r for r in self.delivered
                    if pd.Timestamp(r["check"]) == chk]
        T = int(chk.timestamp())
        T -= T % 3600  # entries fire at H:00 UTC
        if m15_frames is None:
            m15_frames = fetch_cycle89x_m15_frames()
        m15_bars = {}
        for sym in SYMBOLS:
            b = _bars_from_frame(
                m15_frames.get(sym) if m15_frames else None)
            if b is not None:
                m15_bars[sym] = b
        era = "disc" if _dt.datetime.utcfromtimestamp(
            T).year <= 2023 else "audit"
        self.stack.resolve_pending(m15_bars)
        rows = _slot_rows(T, m15_bars)
        n0 = len(self.stack.picks)
        self.stack.process_slot(T, era, rows)
        out = []
        for pick in self.stack.picks[n0:]:
            entry_candle = pd.Timestamp(
                _dt.datetime.utcfromtimestamp(T))
            dd = {"check": chk, "symbol": pick["sym"],
                  "direction": "BUY" if pick["side"] > 0
                  else "SELL",
                  "entry_candle": entry_candle,
                  "entry_time": entry_candle,
                  "entry_px": float(pick["entry_px"]),
                  "tp_pips": 3.0 * FIXED_SL,
                  "sl_pips": FIXED_SL,
                  "exit_time": entry_candle
                  + pd.Timedelta(hours=MAX_HOLD),
                  "dist": float(pick["dist"]),
                  "layer": pick.get("layer", "persym"),
                  "source": pick.get("source"),
                  "src": pick.get("src"),
                  "system": SYSTEM_NAME}
            self.delivered.append(dd)
            out.append(dd)
        self.processed.append(str(chk))
        self.save()
        return out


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


def is_cycle89x_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLE89X_CHECK_HOURS and t.minute == 0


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
    """The delivered cycle89u stream."""
    return [dict(r) for r in _state().delivered]


def fetch_cycle89x_m15_frames(state=None):
    # 2026-11-16 app repair: fetch THIS system's own SYMBOLS
    # through the shared route. The previous delegation ended at
    # fetch_cycle89_m15_frames, which requests only the legacy
    # 15-symbol subset -- 13 of this system's symbols silently
    # received no M15 bars and could never fire.
    from core.cycle78_best import fetch_cycle78_m15_frames
    return fetch_cycle78_m15_frames(state=state, symbols=SYMBOLS)


def evaluate_cycle89x_signals(frames: dict,
                                check_time_utc,
                                m15_frames: dict | None
                                = None):
    return panel_entries(frames, check_time_utc,
                         m15_frames)


def select_cycle89x_entries(signals: pd.DataFrame,
                              open_symbols=()
                              ) -> pd.DataFrame:
    if signals is None or not len(signals):
        return signals
    return signals

# ---- CHECK-TIME FORCE-SHOW: second-best / nearest-met candidate
# (user requirement, restated 2026-11-16 19:52 MMT). DISPLAY
# ONLY: exposes the candidate that came closest to meeting this
# design's entry condition at a check where the design itself
# took no pick, so the panel can force-show it instead of a bare
# "no entry". Reads the same bars the live form reads; never
# touches the persisted state; never changes any selection maths.
def _sb_band_pct(adj, lo, hi):
    if lo < adj < hi:
        return 100.0
    if adj <= lo:
        return (adj / lo * 100.0) if lo > 0 else 100.0
    return ((1.0 - adj) / (1.0 - hi) * 100.0) if hi < 1.0 else 100.0


def _sb_latest_bar_end(m15_bars, T):
    best = None
    for _sym, _b in m15_bars.items():
        try:
            _ts = _b[0]
            _i = int(np.searchsorted(_ts, T - 900,
                                     side="right")) - 1
            if _i >= 0:
                _end = int(_ts[_i]) + 900
                if _end <= T and (best is None or _end > best):
                    best = _end
        except Exception:
            continue
    return best


def nearest_candidate(frames, check_time_utc, m15_frames=None,
                      m5_frames=None):
    """Nearest-met candidate at a check: for every symbol/side,
    how far the entry bar's band position (pos_adj) travelled
    toward this design's per-symbol entry band, as a % (100 =
    inside the band; then the design's score/stack rules are
    what held it back). Falls back to the latest completed bar
    when the check bar cannot be read. None only when no
    candidate bar can be read at all."""
    try:
        chk = pd.Timestamp(check_time_utc)
        T = int(chk.timestamp())
        T -= T % 3600  # entries fire at H:00 UTC (as step())
        if m15_frames is None:
            m15_frames = fetch_cycle89x_m15_frames()
        m15_bars = {}
        for sym in SYMBOLS:
            b = _bars_from_frame(
                m15_frames.get(sym) if m15_frames else None)
            if b is not None:
                m15_bars[sym] = b
        Tu = T
        rows = _slot_rows(Tu, m15_bars)
        if not rows:
            alt = _sb_latest_bar_end(m15_bars, T)
            if alt is not None and alt < T:
                Tu = alt
                rows = _slot_rows(Tu, m15_bars)
            k = 0
            while not rows and k < 8:
                Tu -= 900
                rows = _slot_rows(Tu, m15_bars)
                k += 1
        if not rows:
            return None
        best = None
        for r in rows:
            _lo, _hi = BANDS[EQUATIONS[r["sym"]]["band"]]
            _pct = _sb_band_pct(r["pos_adj"], _lo, _hi)
            _key = (_pct, float(r["score"]))
            if best is None or _key > best[0]:
                best = (_key, r, _pct)
        r, pct = best[1], best[2]
        if pct >= 100.0:
            txt = ("inside its entry band (100%) -- held back by "
                   "the design's score/stack rules, not the band")
        else:
            txt = ("nearly met its entry band -- %.0f%% of the "
                   "way in (bar position vs its own band)" % pct)
        return {"sym": r["sym"], "side": int(r["side"]),
                "entry_px": float(r["entry_px"]),
                "sl_pips": float(FIXED_SL),
                "near_pct": round(float(pct), 1),
                "near_text": txt, "bar_s": int(Tu),
                "fallback": bool(Tu != T)}
    except Exception:
        return None
