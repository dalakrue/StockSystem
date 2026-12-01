# BEST12 REPLACE — JULY cycle78m, R10-Jul (Liam order, 2026-12-01).
# PROXY ONLY — validated win% improvement 0.00pp. NOT live-validated.
# No-fill pool-average ceiling: DISC 42.95% / AUDIT 45.14% (baseline 28.89% / 34.13%).
# Entries/day 2.92 -> 3.01 (fills unchanged; re-deal is 1-for-1, never drops a pick).
# Legs (26 predicates, union — refuse if ANY matches): R4 J-A Tier-A eqs (A1 wk4xFri,
# A2 wk2x13:00, A3 Thu x13:00, A4 Tue x18:00) + R4 J-C 6 pockets (week=1, Mon, EURNZD,
# iso27, (3,15), (A,18)) + R7 3 ((3,Fri), AUDJPY, (5,Wed)) + R8 4 ((AUDNZD,Wed),
# (2,Wed,17), (GBPNZD,17), (A,Wed)) + R10 4 triples ((GBPAUD,4) u (3,Thu,17) u
# (Tue,iso30); (4,Wed,17) u (SELL,4,Thu,15) u (Tue,iso30); (AUDNZD,Fri) u (GBPAUD,Wed)
# u (Tue,iso30); (CADCHF,2,17) u (GBPUSD) u (Tue,iso30)). Full leg table in jul_REPORT.md.
# CAVEAT — entry-price fork UNRESOLVED: panel entry_px equals an M5 OHLC field in only
# 17/427 picks; the legs rest on the panel pricing. Removal direction is robust under
# both re-settled pricings; the kept-set level is not pinned. Target 50% MISSED
# (gap 7.05pp DISC / 4.86pp AUDIT); perfect-removal bound 44.92% / 46.31%.
# Nothing else in this file changed: check times, 28-symbol universe, TP/SL, sizing,
# SYSTEM_NAME unchanged. Do NOT push.
# EXT35 install prepared 2026-11-16 (user order): JSTACK-F10 (Round R156, VALIDATED -- Ext-3 ACCEPTABLE;
# AUDIT 138 picks / 97.10% / +3,570.90) -- replaces cycle78l as this month's best. Port of the round's filed module
# (code-identifier renames cycle78j -> cycle78m only; no logic change).
# Check triple 21:30/23:30/00:30 MMT = (15, 17, 18) UTC -- unchanged.
"""Cycle R344POOL -- July: design U44-POOL
"UNION-POOL" of the ROUND 3 CAMPAIGN round 44
cycle process (2026-11-12) -- TWO sets of 28
per-symbol equations (two sources) written as a
live rule: at every check slot both sources offer
for every symbol, and the fill law pools the
offers.

STATUS LABEL: NOT VALIDATED -- research module
only, NOT installed (no install was ordered or
made). Round verdict: NO IMPROVEMENT -- NOT
VALIDATED and no campaign mark. U44-POOL is the
round's best design (best finalist under the
frozen order): DISC 522 / 66.86% / +2,167.87
(DD 205.0, red weeks 9); AUDIT 138 / 67.39% /
+506.64 (DD 97.9, leftover +28.0%) -- 93 unseen
wins, the most any July dense-stream design has
posted (champion R3W: 90), positive in ALL TEN
years 2016-2025, its unseen pair balanced
(2024 +251.99 / 68.12%, 2025 +254.66 / 66.67%)
and the family's lowest unseen-era drawdown.
Against the champion R3W (DISC +2,903.49 /
67.82%, AUDIT +583.09 / 65.22%, worst year
59.09%, combined DD 160.6) it passes the AUDIT
win arm (67.39% > 65.22%) and both net arms,
and fails the frozen mark on worst-year win
(57.14% in 2017 vs 59.09%) and on survival
(combined-era DD 205.0 vs 160.6 -- the excess
is entirely in the DISC era; the unseen-era DD
97.9 is the family's best). Screen: AUDIT win
67.39% vs the 70% floor (93 of 138 wins; 97
needed -- 4 short, July's closest approach), so
the section 9 / EC22 battery never ran.

THE DESIGN IN ONE LINE: the champion family's
skeleton (per-symbol band on side-adjusted
pos32, per-symbol shrunk P(win) table (hour x
side x pos-bucket, K = 100), per-symbol fixed
pip distance or ATR step, RR 1:1) fielded as
TWO equation sources over the same candidate
rows -- SRC-W = R3W's guarded union-geometry
equations (round3_campaign/r032_jul, the
standing champion) and SRC-A = R3J-A's
fixed-geometry equations (round3_campaign/
r008_jul; the Round-2-lineage per-symbol
generator in its cross-fitted campaign form) --
pooled per slot under the union fill law below.

THE RULE (what this module computes at a check
slot). Check slots are the July slots UTC
(15, 17, 18) = 21:30 / 23:30 / 00:30 MMT, July
weekdays only. At a slot, for every symbol and
each source, the source's equation scores both
sides' rows with its own table:

- GENERATION: the source's own band on the
  side-adjusted position of the entry close in
  the last 32 M15 bars' range (pos32; a SELL
  row reads 1 - pos32): the row is in-band for
  that source when the source's band strictly
  contains it. Bands: B40 (0.40,0.60), B35
  (0.35,0.65), B30 (0.30,0.70), B25 (0.25,0.75),
  ALL (0,1).
- SCORE: the source's own shrunk P(win) table,
  (wins + prior*100)/(n + 100), prior = the
  symbol's in-band DISC win rate at the source's
  geometry; cells = (UTC hour x side x
  pos-bucket), pos-bucket cut at side-adjusted
  0.45 / 0.55; unseen cells read the prior.
- GEOMETRY: the source's own distance for the
  symbol (fixed pips, or step x ATR14: 1.5 /
  2.0 / 3.0); TP = SL = that distance, RR 1:1.
- OFFER: a source's offer for a symbol at a
  slot = its highest-score in-band row for that
  symbol (ties: BUY first). The offer FIRES
  when its own score >= the source's own
  threshold tau for that symbol.
- AGREEMENT: when both sources' offers for a
  symbol are the SAME ROW, both offers rank at
  the noisy-OR score 1 - (1 - p_W)(1 - p_A)
  instead of their own score. (In the graded
  books every kept pick was an agreement pick:
  522/522 DISC, 138/138 AUDIT.)
- FILL LAW (union form): tier 1 -- among firing
  offers, the pick is the highest adjusted rank
  (ties: higher own score, SRC-W before SRC-A,
  lower symbol index, BUY before SELL); tier 2
  -- no firing offer: the in-band offer with
  the largest adjusted margin (adjusted rank
  minus its own tau); tier 3 -- no in-band
  offer: the offer (any band) with the largest
  own margin (own score minus own tau; no
  agreement adjustment). The pick exits at the
  WINNING SOURCE's geometry for that symbol.
  At most 1 open position per symbol (blocking
  is per symbol across both sources); exits by
  the locked replay (SL-first in one bar, 48h
  cap, timeout marked to market at the cap
  close, cost 2.5 pips all-in).

Per-symbol fits of both sources are printed in
the round's GRADING_R3_044.md. The frozen
slate, grading and verdict are filed in
fx_research/m5_validation_series/
round3_campaign/r044_jul/ (SLATE.md,
GRADING_R3_044.md, work/).
"""

from __future__ import annotations

import datetime as _dt
import os

import numpy as np
import pandas as pd

# BEST12-LEG-START
BEST12_LEGS = [
    ("JA-A1 wk4xFri", lambda p: p["week_of_month"] == 4 and p["weekday"] == "Fri"),
    ("JA-A2 wk2x13:00", lambda p: p["week_of_month"] == 2 and p["hour"] == 13),
    ("JA-A3 Thu x13:00", lambda p: p["weekday"] == "Thu" and p["hour"] == 13),
    ("JA-A4 Tue x18:00", lambda p: p["weekday"] == "Tue" and p["hour"] == 18),
    ("JC week=1", lambda p: p["week_of_month"] == 1),
    ("JC weekday=Mon", lambda p: p["weekday"] == "Mon"),
    ("JC symbol=EURNZD", lambda p: p["symbol"] == "EURNZD"),
    ("JC iso_week=27", lambda p: p["iso_week"] == 27),
    ("JC week_x_hour=(3,15)", lambda p: p["week_of_month"] == 3 and p["hour"] == 15),
    ("JC layer_x_hour=(A,18)", lambda p: p["layer"] == "A" and p["hour"] == 18),
    ("R7 (3,Fri)", lambda p: p["week_of_month"] == 3 and p["weekday"] == "Fri"),
    ("R7 sym=AUDJPY", lambda p: p["symbol"] == "AUDJPY"),
    ("R7 (5,Wed)", lambda p: p["week_of_month"] == 5 and p["weekday"] == "Wed"),
    ("R8 (AUDNZD,Wed)", lambda p: p["symbol"] == "AUDNZD" and p["weekday"] == "Wed"),
    ("R8 (2,Wed,17)", lambda p: p["week_of_month"] == 2 and p["weekday"] == "Wed" and p["hour"] == 17),
    ("R8 (GBPNZD,17)", lambda p: p["symbol"] == "GBPNZD" and p["hour"] == 17),
    ("R8 (A,Wed)", lambda p: p["layer"] == "A" and p["weekday"] == "Wed"),
    ("R10 (GBPAUD,4)", lambda p: p["symbol"] == "GBPAUD" and p["week_of_month"] == 4),
    ("R10 (3,Thu,17)", lambda p: p["week_of_month"] == 3 and p["weekday"] == "Thu" and p["hour"] == 17),
    ("R10 (Tue,iso30)", lambda p: p["weekday"] == "Tue" and p["iso_week"] == 30),
    ("R10 (4,Wed,17)", lambda p: p["week_of_month"] == 4 and p["weekday"] == "Wed" and p["hour"] == 17),
    ("R10 (SELL,4,Thu,15)", lambda p: p["direction"] == "SELL" and p["week_of_month"] == 4 and p["weekday"] == "Thu" and p["hour"] == 15),
    ("R10 (AUDNZD,Fri)", lambda p: p["symbol"] == "AUDNZD" and p["weekday"] == "Fri"),
    ("R10 (GBPAUD,Wed)", lambda p: p["symbol"] == "GBPAUD" and p["weekday"] == "Wed"),
    ("R10 (CADCHF,2,17)", lambda p: p["symbol"] == "CADCHF" and p["week_of_month"] == 2 and p["hour"] == 17),
    ("R10 sym=GBPUSD", lambda p: p["symbol"] == "GBPUSD"),
]


def best12_refuse_pick(p):
    return any(pred(p) for _, pred in BEST12_LEGS)
# BEST12-LEG-END


def _best12_pick_dict(row, ts, layer):
    """BEST12: derive a stored-pick-shaped dict from a live slot row.

    week_of_month is (day-of-month - 1) // 7 + 1, verified 0 mismatches
    over all 427 Jul stored picks (iso_week / weekday likewise exact).
    layer is the winning source tag ("W"/"A"): the stored picks file
    records exactly that as the pick's layer.
    """
    _d = _dt.datetime.fromtimestamp(int(ts), _dt.timezone.utc)
    return {
        "symbol": row["sym"],
        "direction": "BUY" if row["side"] > 0 else "SELL",
        "side": int(row["side"]),
        "hour": (int(ts) % 86400) // 3600,
        "weekday": ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")[_d.weekday()],
        "week_of_month": (_d.day - 1) // 7 + 1,
        "iso_week": _d.isocalendar()[1],
        "year": _d.year,
        "date": _d.strftime("%Y-%m-%d"),
        "layer": layer,
    }

SYSTEM_NAME = "cycle78m"
BRA2_MIN = 15.0000  # RR12 R041 BRA-DOWN line:
# the surviving [15,20) class floor (frozen in
# r041 SLATE.md; R031 filed successor dose)
BMR_DIST_MIN = 20.0000  # RR12 R031: DISC q75 of
# CTRL12N loser distances (frozen in r031 SLATE.md)
DENS_DIST_MIN = 30.0000  # RR12 R031: DISC q90,
# same source (frozen in r031 SLATE.md)
PAIR_LO = 15.0000  # DENS-PAIR class band
PAIR_HI = 20.0000  # (SL-hit dists; frozen in SLATE.md)
STATUS_LABEL = 'RR12 R156 JSTACK-F10 candidate (JSTACK-N2 verbatim + FIXED-SL exit geometry: every trade walked at SL = 10 pips, TP = 3 x SL, on every symbol; all layer distances host-verbatim; DENS-PAIR class-loss test re-based to net == -(FIXED_SL + 2.5), band on own dist; RR 1:3 LAW, TP = 3 x SL) — NOT VALIDATED unless GRADING_RR12_156.md says so'
CYCLE78M_CHECK_HOURS = (15, 17, 18)
SURFACE_GRID = (15, 17, 18)
MAX_HOLD = 48
MAXHOLD_BARS = 192  # 48h on M15
COST_PIPS = 2.5
FIXED_SL = 10  # RR12 R156 fixed-SL law: every trade's stop is this many pips on every symbol; TP = 3 x FIXED_SL (walk = _trade_outcome at FIXED_SL; layer distances keep each row's own geometry distance; the DENS-PAIR class-loss test reads net == -(FIXED_SL + 2.5), its band stays on the pick's own dist)
OFFICE_HOURS = ()

# --- R4-018 GOVERNOR (frozen in the round slate) ---
GOV_THETA = -1e9  # PASS-3 GOV-OFF (2026-11-29): governor never fires
GOV_FORM = "GOV-2"

# --- R4-029 CLAUSE P (frozen in the round slate) ---
PROT_T = 0.5714285714285714  # 36/63: POOL's weakest DISC
# year (2017), DISC-fitted at stage 1, never re-fit

# --- R4-040 WDIV (frozen in the round slate) ---
# lose_weeks fitted on R429-PROT's DISC picks only:
# (sym_idx, hour, side, bucket) -> ISO week numbers whose
# (cell x week) DISC pick nets summed < 0.
WDIV_LW = {
    (0, 15, -1, 2): (29,),
    (1, 18, -1, 2): (31,),
    (10, 15, -1, 1): (27,),
    (10, 17, -1, 1): (30,),
    (11, 15, 1, 0): (27,),
    (12, 17, 1, 0): (29,),
    (12, 18, -1, 2): (29,),
    (12, 18, 1, 2): (27,),
    (15, 15, -1, 0): (28, 29, 30, 31),
    (15, 15, 1, 0): (29, 30),
    (15, 17, -1, 1): (30,),
    (15, 17, -1, 2): (31,),
    (15, 18, -1, 0): (26, 27, 30),
    (15, 18, -1, 2): (28,),
    (17, 17, -1, 0): (26,),
    (17, 18, -1, 0): (27,),
    (17, 18, -1, 2): (27, 28, 30),
    (19, 18, -1, 0): (29,),
    (2, 15, -1, 1): (31,),
    (20, 15, 1, 0): (27,),
    (20, 17, -1, 1): (29,),
    (21, 15, -1, 0): (29,),
    (21, 17, -1, 0): (30,),
    (22, 15, -1, 2): (31,),
    (22, 18, -1, 1): (27, 29),
    (23, 18, 1, 0): (28,),
    (25, 18, -1, 0): (29,),
    (27, 15, -1, 0): (28, 29, 30),
    (27, 18, -1, 0): (28, 29),
    (3, 15, -1, 0): (28, 29),
    (3, 17, 1, 0): (27,),
    (3, 18, -1, 0): (27, 28, 30),
    (6, 15, 1, 1): (30,),
    (8, 15, 1, 1): (28,),
    (9, 18, -1, 2): (30,),
}


# --- PASS-3 EXP-RERANK (2026-11-29): tier-1 firing offers ranked by
# July's own Twelve Data discovery (2020-2023, check, n=239) shrunk
# cell expectancy, (sym, hour, side, pos-bucket) -> shrunk EXP, k=10
# toward global mean +1.39. Cells never seen in discovery fall back
# to the base noisy-OR score. Tier 2/3, governor, WDIV, BMR, RW-ADD,
# TP/SL, 28/28 gate, best-only untouched. ---
CELL_EXP_78M = {
    (0, 15, -1, 0): -1.69,  # AUDCAD SELL n=1 net=-32.5
    (0, 15, -1, 1): -1.69,  # AUDCAD SELL n=1 net=-32.5
    (0, 15, -1, 2): 2.27,  # AUDCAD SELL n=1 net=+11.0
    (0, 18, -1, 0): 8.87,  # AUDCAD SELL n=6 net=+128.0
    (0, 18, -1, 2): 9.22,  # AUDCAD SELL n=1 net=+87.5
    (1, 17, -1, 0): -3.44,  # AUDCHF SELL n=11 net=-86.2
    (1, 17, -1, 1): -1.69,  # AUDCHF SELL n=1 net=-32.5
    (1, 18, -1, 0): -1.69,  # AUDCHF SELL n=1 net=-32.5
    (1, 18, -1, 1): -1.69,  # AUDCHF SELL n=1 net=-32.5
    (1, 18, -1, 2): 3.16,  # AUDCHF SELL n=9 net=+46.0
    (2, 15, 1, 0): 7.09,  # AUDJPY BUY n=1 net=+64.0
    (2, 15, 1, 2): 9.22,  # AUDJPY BUY n=1 net=+87.5
    (2, 15, -1, 2): -1.69,  # AUDJPY SELL n=1 net=-32.5
    (2, 18, 1, 2): -1.69,  # AUDJPY BUY n=1 net=-32.5
    (3, 15, -1, 0): 3.82,  # AUDNZD SELL n=6 net=+47.2
    (3, 15, -1, 2): 7.7,  # AUDNZD SELL n=2 net=+78.5
    (3, 17, 1, 0): 0.59,  # AUDNZD BUY n=1 net=-7.5
    (3, 17, -1, 0): -1.69,  # AUDNZD SELL n=1 net=-32.5
    (3, 18, -1, 0): -4.25,  # AUDNZD SELL n=2 net=-65.0
    (4, 15, -1, 2): 2.81,  # AUDUSD SELL n=1 net=+17.0
    (5, 15, 1, 0): -1.69,  # CADCHF BUY n=1 net=-32.5
    (5, 15, -1, 1): 7.68,  # CADCHF SELL n=1 net=+70.5
    (5, 15, -1, 2): 15.65,  # CADCHF SELL n=6 net=+236.5
    (5, 17, -1, 0): 2.5,  # CADCHF SELL n=1 net=+13.5
    (5, 17, -1, 2): 1.09,  # CADCHF SELL n=1 net=-2.0
    (5, 18, -1, 0): 0.5,  # CADCHF SELL n=1 net=-8.5
    (6, 15, -1, 2): 9.22,  # CADJPY SELL n=1 net=+87.5
    (7, 17, 1, 1): -1.69,  # CHFJPY BUY n=1 net=-32.5
    (8, 15, 1, 2): -4.25,  # EURAUD BUY n=2 net=-65.0
    (8, 17, -1, 1): 9.22,  # EURAUD SELL n=1 net=+87.5
    (8, 18, -1, 1): -1.69,  # EURAUD SELL n=1 net=-32.5
    (9, 15, -1, 2): -1.69,  # EURCAD SELL n=1 net=-32.5
    (9, 18, -1, 2): -1.7,  # EURCAD SELL n=3 net=-36.0
    (10, 15, -1, 1): 8.46,  # EURCHF SELL n=3 net=+96.0
    (11, 15, 1, 0): -1.69,  # EURGBP BUY n=1 net=-32.5
    (11, 15, -1, 0): -1.69,  # EURGBP SELL n=1 net=-32.5
    (11, 15, -1, 1): 2.04,  # EURGBP SELL n=1 net=+8.5
    (11, 15, -1, 2): 2.5,  # EURGBP SELL n=1 net=+13.5
    (11, 17, 1, 2): 2.0,  # EURGBP BUY n=1 net=+8.0
    (11, 18, 1, 0): 1.4,  # EURGBP BUY n=1 net=+1.5
    (11, 18, 1, 1): 1.4,  # EURGBP BUY n=1 net=+1.5
    (12, 15, -1, 1): 7.83,  # EURJPY SELL n=2 net=+80.0
    (12, 15, -1, 2): 0.28,  # EURJPY SELL n=4 net=-10.0
    (12, 17, 1, 0): -1.69,  # EURJPY BUY n=1 net=-32.5
    (12, 18, 1, 2): 9.22,  # EURJPY BUY n=1 net=+87.5
    (12, 18, -1, 2): 11.3,  # EURJPY SELL n=5 net=+155.5
    (13, 15, 1, 0): -1.69,  # EURNZD BUY n=1 net=-32.5
    (13, 15, 1, 1): 1.31,  # EURNZD BUY n=1 net=+0.5
    (13, 17, -1, 0): -1.69,  # EURNZD SELL n=1 net=-32.5
    (13, 17, -1, 2): 5.0,  # EURNZD SELL n=1 net=+41.0
    (13, 18, -1, 0): 9.22,  # EURNZD SELL n=1 net=+87.5
    (13, 18, -1, 1): -1.69,  # EURNZD SELL n=1 net=-32.5
    (14, 18, -1, 2): -1.69,  # EURUSD SELL n=1 net=-32.5
    (15, 15, 1, 0): 5.09,  # GBPAUD BUY n=20 net=+138.8
    (15, 15, 1, 1): -1.69,  # GBPAUD BUY n=1 net=-32.5
    (15, 15, 1, 2): -1.69,  # GBPAUD BUY n=1 net=-32.5
    (15, 15, -1, 0): 0.28,  # GBPAUD SELL n=4 net=-10.0
    (15, 17, -1, 0): -9.09,  # GBPAUD SELL n=31 net=-386.5
    (15, 17, -1, 1): -3.86,  # GBPAUD SELL n=4 net=-68.0
    (15, 17, -1, 2): 0.77,  # GBPAUD SELL n=13 net=+3.7
    (15, 18, -1, 0): -7.67,  # GBPAUD SELL n=5 net=-129.0
    (15, 18, -1, 1): -4.25,  # GBPAUD SELL n=2 net=-65.0
    (15, 18, -1, 2): -0.0,  # GBPAUD SELL n=3 net=-14.0
    (16, 15, -1, 0): 5.75,  # GBPCAD SELL n=2 net=+55.0
    (16, 18, -1, 1): -1.69,  # GBPCAD SELL n=1 net=-32.5
    (17, 17, -1, 0): -1.69,  # GBPCHF SELL n=1 net=-32.5
    (17, 17, -1, 1): -1.69,  # GBPCHF SELL n=1 net=-32.5
    (17, 18, -1, 0): -4.25,  # GBPCHF SELL n=2 net=-65.0
    (17, 18, -1, 1): -1.69,  # GBPCHF SELL n=1 net=-32.5
    (17, 18, -1, 2): 6.04,  # GBPCHF SELL n=1 net=+52.5
    (18, 15, -1, 2): -1.69,  # GBPJPY SELL n=1 net=-32.5
    (18, 18, 1, 2): 4.59,  # GBPJPY BUY n=1 net=+36.5
    (19, 15, -1, 1): -1.69,  # GBPNZD SELL n=1 net=-32.5
    (19, 15, -1, 2): 9.22,  # GBPNZD SELL n=1 net=+87.5
    (19, 18, -1, 1): 9.22,  # GBPNZD SELL n=1 net=+87.5
    (19, 18, -1, 2): 9.22,  # GBPNZD SELL n=1 net=+87.5
    (20, 15, 1, 0): 7.5,  # GBPUSD BUY n=1 net=+68.5
    (20, 17, 1, 2): 9.22,  # GBPUSD BUY n=1 net=+87.5
    (20, 17, -1, 1): -1.69,  # GBPUSD SELL n=1 net=-32.5
    (20, 18, -1, 0): -1.69,  # GBPUSD SELL n=1 net=-32.5
    (21, 17, -1, 0): 1.04,  # NZDCAD SELL n=1 net=-2.5
    (22, 15, -1, 0): -1.69,  # NZDCHF SELL n=1 net=-32.5
    (22, 17, -1, 0): 1.77,  # NZDCHF SELL n=1 net=+5.5
    (22, 18, -1, 1): -0.9,  # NZDCHF SELL n=3 net=-25.6
    (22, 18, -1, 2): -1.69,  # NZDCHF SELL n=1 net=-32.5
    (23, 15, -1, 2): -1.69,  # NZDJPY SELL n=1 net=-32.5
    (23, 18, -1, 0): -3.58,  # NZDJPY SELL n=3 net=-60.5
    (23, 18, -1, 1): -1.25,  # NZDJPY SELL n=2 net=-29.0
    (24, 17, -1, 1): -1.21,  # NZDUSD SELL n=2 net=-28.5
    (25, 15, -1, 0): -1.69,  # USDCAD SELL n=1 net=-32.5
    (25, 17, -1, 1): -1.69,  # USDCAD SELL n=1 net=-32.5
    (25, 18, -1, 1): -1.69,  # USDCAD SELL n=1 net=-32.5
    (26, 15, -1, 0): -1.69,  # USDCHF SELL n=1 net=-32.5
    (26, 18, -1, 2): -1.69,  # USDCHF SELL n=1 net=-32.5
    (27, 15, -1, 0): 13.92,  # USDJPY SELL n=4 net=+181.0
    (27, 15, -1, 1): -1.69,  # USDJPY SELL n=1 net=-32.5
    (27, 18, -1, 0): 4.25,  # USDJPY SELL n=4 net=+45.5
    (27, 18, -1, 1): 15.75,  # USDJPY SELL n=2 net=+175.0
    (27, 18, -1, 2): -0.65,  # USDJPY SELL n=4 net=-23.0
}


def _rank78m_exp(row, hour):
    """Shrunk discovery expectancy of a candidate row's cell, or None
    when the cell was never picked in discovery."""
    adj = row["pos_adj"]
    bucket = 0 if adj < BUCKET_E1 else (1 if adj < BUCKET_E2 else 2)
    return CELL_EXP_78M.get((SYM_IDX[row["sym"]], hour, row["side"], bucket))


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

# ---- EQUATIONS_W (DISC-fitted; provenance: round3_campaign/r032_jul/work/equations32.json, W) ----
EQUATIONS_W = {
    'AUDCAD': {'dist': 20, 'step': None, 'band': 'B30', 'tau': 0.5, 'prior': 0.497409, 'cells': {(17, 1, 1): 0.485218, (17, -1, 1): 0.510428, (18, 1, 2): 0.435476, (18, -1, 0): 0.560476, (15, 1, 1): 0.493283, (15, -1, 1): 0.502132, (18, 1, 1): 0.493283, (18, -1, 1): 0.502132, (17, 1, 0): 0.513601, (17, -1, 2): 0.482351, (18, 1, 0): 0.494116, (18, -1, 2): 0.494116, (17, 1, 2): 0.461927, (17, -1, 0): 0.533927, (15, 1, 0): 0.467312, (15, -1, 2): 0.528182, (15, 1, 2): 0.477569, (15, -1, 0): 0.518219}},
    'AUDCHF': {'dist': 15, 'step': None, 'band': 'B25', 'tau': 0.55, 'prior': 0.497826, 'cells': {(15, 1, 1): 0.480549, (15, -1, 1): 0.515637, (17, 1, 1): 0.502457, (17, -1, 1): 0.493762, (18, 1, 2): 0.510261, (18, -1, 0): 0.478261, (17, 1, 0): 0.471183, (17, -1, 2): 0.525447, (17, 1, 2): 0.437747, (17, -1, 0): 0.558959, (18, 1, 0): 0.431082, (18, -1, 2): 0.565834, (15, 1, 0): 0.478261, (15, -1, 2): 0.518261, (15, 1, 2): 0.48689, (15, -1, 0): 0.509791, (18, 1, 1): 0.472734, (18, -1, 1): 0.523581}},
    'AUDJPY': {'dist': 15, 'step': None, 'band': 'B35', 'tau': 0.5, 'prior': 0.496183, 'cells': {(17, 1, 2): 0.483348, (17, -1, 0): 0.509897, (18, 1, 2): 0.517801, (18, -1, 0): 0.467381, (15, 1, 2): 0.491911, (15, -1, 0): 0.501086, (17, 1, 0): 0.526204, (17, -1, 2): 0.467381, (15, 1, 1): 0.457551, (15, -1, 1): 0.535811, (15, 1, 0): 0.514449, (15, -1, 2): 0.478735, (18, 1, 0): 0.492333, (18, -1, 2): 0.501029, (18, 1, 1): 0.492464, (18, -1, 1): 0.501011, (17, 1, 1): 0.496592, (17, -1, 1): 0.496592}},
    'AUDNZD': {'dist': 20, 'step': None, 'band': 'B25', 'tau': 0.5, 'prior': 0.495798, 'cells': {(17, 1, 2): 0.481092, (17, -1, 0): 0.512342, (15, 1, 0): 0.492867, (15, -1, 2): 0.500619, (15, 1, 2): 0.458938, (15, -1, 0): 0.52712, (17, 1, 0): 0.521843, (17, -1, 2): 0.472197, (15, 1, 1): 0.475461, (15, -1, 1): 0.517478, (18, 1, 2): 0.478044, (18, -1, 0): 0.515638, (18, 1, 0): 0.508119, (18, -1, 2): 0.485563, (17, 1, 1): 0.509907, (17, -1, 1): 0.473209, (18, 1, 1): 0.496314, (18, -1, 1): 0.496314}},
    'AUDUSD': {'dist': None, 'step': 2.0, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(17, 1, 1): 0.466102, (17, -1, 1): 0.533898, (18, 1, 1): 0.513514, (18, -1, 1): 0.486486, (15, 1, 0): 0.495327, (15, -1, 2): 0.504673, (17, 1, 2): 0.47619, (17, -1, 0): 0.52381, (15, 1, 1): 0.478261, (15, -1, 1): 0.521739, (18, 1, 2): 0.490741, (18, -1, 0): 0.509259, (15, 1, 2): 0.490385, (15, -1, 0): 0.509615, (17, 1, 0): 0.5, (17, -1, 2): 0.5, (18, 1, 0): 0.5, (18, -1, 2): 0.5}},
    'CADCHF': {'dist': None, 'step': 3.0, 'band': 'B30', 'tau': 0.5, 'prior': 0.494318, 'cells': {(17, 1, 1): 0.485998, (17, -1, 1): 0.503856, (18, 1, 1): 0.494927, (18, -1, 1): 0.494927, (15, 1, 0): 0.445265, (15, -1, 2): 0.545265, (15, 1, 1): 0.499437, (15, -1, 1): 0.482908, (18, 1, 2): 0.462556, (18, -1, 0): 0.519933, (15, 1, 2): 0.527676, (15, -1, 0): 0.46316, (17, 1, 0): 0.466379, (17, -1, 2): 0.52423, (18, 1, 0): 0.482908, (18, -1, 2): 0.507701, (17, 1, 2): 0.458795, (17, -1, 0): 0.531966}},
    'CADJPY': {'dist': None, 'step': 3.0, 'band': 'ALL', 'tau': 0.5, 'prior': 0.499042, 'cells': {(15, 1, 2): 0.47774, (15, -1, 0): 0.521219, (17, 1, 0): 0.488226, (17, -1, 2): 0.510698, (18, 1, 0): 0.467654, (18, -1, 2): 0.531238, (18, 1, 1): 0.494908, (18, -1, 1): 0.503455, (15, 1, 0): 0.519233, (15, -1, 2): 0.479685, (17, 1, 2): 0.483356, (17, -1, 0): 0.510238, (18, 1, 2): 0.48861, (18, -1, 0): 0.510349, (17, 1, 1): 0.50822, (17, -1, 1): 0.490038, (15, 1, 1): 0.512427, (15, -1, 1): 0.485878}},
    'CHFJPY': {'dist': 15, 'step': None, 'band': 'B40', 'tau': 0.5, 'prior': 0.485507, 'cells': {(17, 1, 2): 0.463768, (17, -1, 0): 0.50964, (18, 1, 2): 0.471912, (18, -1, 0): 0.500483, (15, 1, 2): 0.468062, (15, -1, 0): 0.49584, (18, 1, 1): 0.514097, (18, -1, 1): 0.450461, (17, 1, 0): 0.50982, (17, -1, 2): 0.463091, (15, 1, 1): 0.486825, (15, -1, 1): 0.486825, (17, 1, 1): 0.460274, (17, -1, 1): 0.513846, (18, 1, 0): 0.471366, (18, -1, 2): 0.500492, (15, 1, 0): 0.490959, (15, -1, 2): 0.481435}},
    'EURAUD': {'dist': 15, 'step': None, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(15, 1, 2): 0.514563, (15, -1, 0): 0.485437, (17, 1, 2): 0.459459, (17, -1, 0): 0.540541, (15, 1, 0): 0.504505, (15, -1, 2): 0.495495, (18, 1, 1): 0.487395, (18, -1, 1): 0.512605, (15, 1, 1): 0.530435, (15, -1, 1): 0.469565, (17, 1, 0): 0.490909, (17, -1, 2): 0.509091, (17, 1, 1): 0.482143, (17, -1, 1): 0.517857, (18, 1, 2): 0.485714, (18, -1, 0): 0.514286, (18, 1, 0): 0.472222, (18, -1, 2): 0.527778}},
    'EURCAD': {'dist': 30, 'step': None, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(15, 1, 0): 0.481132, (15, -1, 2): 0.518868, (17, 1, 1): 0.458333, (17, -1, 1): 0.541667, (18, 1, 0): 0.472727, (18, -1, 2): 0.527273, (18, 1, 2): 0.504587, (18, -1, 0): 0.495413, (15, 1, 1): 0.478261, (15, -1, 1): 0.521739, (18, 1, 1): 0.473214, (18, -1, 1): 0.526786, (15, 1, 2): 0.495327, (15, -1, 0): 0.504673, (17, 1, 0): 0.504854, (17, -1, 2): 0.495146, (17, 1, 2): 0.504587, (17, -1, 0): 0.495413}},
    'EURCHF': {'dist': 15, 'step': None, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(15, 1, 2): 0.472222, (15, -1, 0): 0.527778, (18, 1, 2): 0.504587, (18, -1, 0): 0.495413, (17, 1, 1): 0.475806, (17, -1, 1): 0.524194, (18, 1, 1): 0.495868, (18, -1, 1): 0.504132, (15, 1, 0): 0.513761, (15, -1, 2): 0.486239, (18, 1, 0): 0.480769, (18, -1, 2): 0.519231, (15, 1, 1): 0.466667, (15, -1, 1): 0.533333, (17, 1, 2): 0.509434, (17, -1, 0): 0.490566, (17, 1, 0): 0.490385, (17, -1, 2): 0.509615}},
    'EURGBP': {'dist': 20, 'step': None, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(17, 1, 1): 0.525424, (17, -1, 1): 0.474576, (18, 1, 0): 0.527273, (18, -1, 2): 0.472727, (18, 1, 1): 0.504274, (18, -1, 1): 0.495726, (17, 1, 0): 0.5, (17, -1, 2): 0.5, (15, 1, 1): 0.478992, (15, -1, 1): 0.521008, (17, 1, 2): 0.481481, (17, -1, 0): 0.518519, (15, 1, 2): 0.523364, (15, -1, 0): 0.476636, (15, 1, 0): 0.504673, (15, -1, 2): 0.495327, (18, 1, 2): 0.5, (18, -1, 0): 0.5}},
    'EURJPY': {'dist': 20, 'step': None, 'band': 'B25', 'tau': 0.5, 'prior': 0.497685, 'cells': {(15, 1, 2): 0.487174, (15, -1, 0): 0.509396, (17, 1, 0): 0.521629, (17, -1, 2): 0.474754, (17, 1, 2): 0.49433, (17, -1, 0): 0.502082, (18, 1, 0): 0.45487, (18, -1, 2): 0.541484, (18, 1, 2): 0.521296, (18, -1, 0): 0.475142, (15, 1, 0): 0.447818, (15, -1, 2): 0.540841, (17, 1, 1): 0.493527, (17, -1, 1): 0.502376, (15, 1, 1): 0.506862, (15, -1, 1): 0.489005, (18, 1, 1): 0.502376, (18, -1, 1): 0.493527}},
    'EURNZD': {'dist': 25, 'step': None, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(18, 1, 0): 0.504762, (18, -1, 2): 0.495238, (15, 1, 0): 0.504673, (15, -1, 2): 0.495327, (17, 1, 1): 0.469027, (17, -1, 1): 0.530973, (18, 1, 2): 0.472222, (18, -1, 0): 0.527778, (15, 1, 2): 0.495238, (15, -1, 0): 0.504762, (15, 1, 1): 0.528, (15, -1, 1): 0.472, (18, 1, 1): 0.512821, (18, -1, 1): 0.487179, (17, 1, 0): 0.490385, (17, -1, 2): 0.509615, (17, 1, 2): 0.476636, (17, -1, 0): 0.523364}},
    'EURUSD': {'dist': 25, 'step': None, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(15, 1, 2): 0.485981, (15, -1, 0): 0.514019, (17, 1, 1): 0.504348, (17, -1, 1): 0.495652, (17, 1, 0): 0.504762, (17, -1, 2): 0.495238, (15, 1, 1): 0.522523, (15, -1, 1): 0.477477, (17, 1, 2): 0.485981, (17, -1, 0): 0.514019, (18, 1, 1): 0.486726, (18, -1, 1): 0.513274, (18, 1, 0): 0.518519, (18, -1, 2): 0.481481, (15, 1, 0): 0.509259, (15, -1, 2): 0.490741, (18, 1, 2): 0.490566, (18, -1, 0): 0.509434}},
    'GBPAUD': {'dist': 20, 'step': None, 'band': 'ALL', 'tau': 0.5, 'prior': 0.49904, 'cells': {(15, 1, 0): 0.561955, (15, -1, 2): 0.436955, (17, 1, 0): 0.45293, (17, -1, 2): 0.545954, (18, 1, 0): 0.468738, (18, -1, 2): 0.524604, (15, 1, 2): 0.488731, (15, -1, 0): 0.510237, (17, 1, 2): 0.423391, (17, -1, 0): 0.575565, (18, 1, 2): 0.425705, (18, -1, 0): 0.573246, (15, 1, 1): 0.485622, (15, -1, 1): 0.512649, (17, 1, 1): 0.473763, (17, -1, 1): 0.52461, (18, 1, 1): 0.481286, (18, -1, 1): 0.517}},
    'GBPCAD': {'dist': None, 'step': 3.0, 'band': 'B30', 'tau': 0.5, 'prior': 0.497326, 'cells': {(17, 1, 0): 0.530102, (17, -1, 2): 0.465586, (17, 1, 1): 0.493551, (17, -1, 1): 0.501955, (18, 1, 0): 0.51758, (18, -1, 2): 0.47821, (17, 1, 2): 0.501988, (17, -1, 0): 0.493441, (18, 1, 1): 0.488883, (18, -1, 1): 0.506426, (15, 1, 0): 0.513751, (15, -1, 2): 0.474068, (15, 1, 2): 0.541514, (15, -1, 0): 0.453795, (15, 1, 1): 0.497808, (15, -1, 1): 0.497808, (18, 1, 2): 0.530102, (18, -1, 0): 0.465586}},
    'GBPCHF': {'dist': 30, 'step': None, 'band': 'ALL', 'tau': 0.55, 'prior': 0.5, 'cells': {(15, 1, 0): 0.502857, (15, -1, 2): 0.497143, (17, 1, 0): 0.502959, (17, -1, 2): 0.497041, (18, 1, 0): 0.431034, (18, -1, 2): 0.568966, (17, 1, 1): 0.478632, (17, -1, 1): 0.521368, (15, 1, 2): 0.477528, (15, -1, 0): 0.522472, (17, 1, 2): 0.468085, (17, -1, 0): 0.531915, (18, 1, 1): 0.521008, (18, -1, 1): 0.478992, (18, 1, 2): 0.475138, (18, -1, 0): 0.524862, (15, 1, 1): 0.495798, (15, -1, 1): 0.504202}},
    'GBPJPY': {'dist': None, 'step': 1.5, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(15, 1, 1): 0.486957, (15, -1, 1): 0.513043, (17, 1, 0): 0.522936, (17, -1, 2): 0.477064, (18, 1, 0): 0.481818, (18, -1, 2): 0.518182, (18, 1, 2): 0.504425, (18, -1, 0): 0.495575, (15, 1, 0): 0.504587, (15, -1, 2): 0.495413, (17, 1, 2): 0.490741, (17, -1, 0): 0.509259, (17, 1, 1): 0.504202, (17, -1, 1): 0.495798, (18, 1, 1): 0.513514, (18, -1, 1): 0.486486, (15, 1, 2): 0.490385, (15, -1, 0): 0.509615}},
    'GBPNZD': {'dist': 30, 'step': None, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(17, 1, 0): 0.477064, (17, -1, 2): 0.522936, (17, 1, 1): 0.535088, (17, -1, 1): 0.464912, (18, 1, 1): 0.478992, (18, -1, 1): 0.521008, (15, 1, 1): 0.504274, (15, -1, 1): 0.495726, (18, 1, 0): 0.480769, (18, -1, 2): 0.519231, (15, 1, 2): 0.490566, (15, -1, 0): 0.509434, (18, 1, 2): 0.490741, (18, -1, 0): 0.509259, (15, 1, 0): 0.504762, (15, -1, 2): 0.495238, (17, 1, 2): 0.46729, (17, -1, 0): 0.53271}},
    'GBPUSD': {'dist': None, 'step': 3.0, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(17, 1, 1): 0.491667, (17, -1, 1): 0.508333, (18, 1, 1): 0.504202, (18, -1, 1): 0.495798, (15, 1, 1): 0.508621, (15, -1, 1): 0.491379, (15, 1, 0): 0.518868, (15, -1, 2): 0.481132, (17, 1, 0): 0.5, (17, -1, 2): 0.5, (17, 1, 2): 0.513761, (17, -1, 0): 0.486239, (15, 1, 2): 0.518182, (15, -1, 0): 0.481818, (18, 1, 2): 0.518182, (18, -1, 0): 0.481818, (18, 1, 0): 0.471698, (18, -1, 2): 0.528302}},
    'NZDCAD': {'dist': 25, 'step': None, 'band': 'ALL', 'tau': 0.5, 'prior': 0.499038, 'cells': {(15, 1, 0): 0.507588, (15, -1, 2): 0.485967, (17, 1, 0): 0.480132, (17, -1, 2): 0.518806, (18, 1, 0): 0.494107, (18, -1, 2): 0.504859, (15, 1, 2): 0.476459, (15, -1, 0): 0.522436, (17, 1, 2): 0.456593, (17, -1, 0): 0.542308, (18, 1, 2): 0.444531, (18, -1, 0): 0.554357, (15, 1, 1): 0.472841, (15, -1, 1): 0.525472, (17, 1, 1): 0.494905, (17, -1, 1): 0.503452, (18, 1, 1): 0.477425, (18, -1, 1): 0.520903}},
    'NZDCHF': {'dist': None, 'step': 2.0, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(17, 1, 0): 0.477064, (17, -1, 2): 0.522936, (17, 1, 1): 0.461538, (17, -1, 1): 0.538462, (15, 1, 1): 0.469565, (15, -1, 1): 0.530435, (15, 1, 0): 0.469565, (15, -1, 2): 0.530435, (18, 1, 2): 0.481481, (18, -1, 0): 0.518519, (17, 1, 2): 0.485981, (17, -1, 0): 0.514019, (18, 1, 0): 0.504854, (18, -1, 2): 0.495146, (15, 1, 2): 0.504762, (15, -1, 0): 0.495238, (18, 1, 1): 0.456897, (18, -1, 1): 0.543103}},
    'NZDJPY': {'dist': None, 'step': 3.0, 'band': 'ALL', 'tau': 0.5, 'prior': 0.5, 'cells': {(15, 1, 2): 0.497297, (15, -1, 0): 0.502703, (17, 1, 0): 0.460227, (17, -1, 2): 0.539773, (18, 1, 0): 0.5, (18, -1, 2): 0.5, (17, 1, 2): 0.483516, (17, -1, 0): 0.516484, (18, 1, 2): 0.454545, (18, -1, 0): 0.545455, (15, 1, 0): 0.444444, (15, -1, 2): 0.555556, (15, 1, 1): 0.5, (15, -1, 1): 0.5, (17, 1, 1): 0.495652, (17, -1, 1): 0.504348, (18, 1, 1): 0.504348, (18, -1, 1): 0.495652}},
    'NZDUSD': {'dist': 30, 'step': None, 'band': 'B40', 'tau': 0.5, 'prior': 0.493827, 'cells': {(15, 1, 0): 0.480212, (15, -1, 2): 0.50825, (17, 1, 1): 0.450726, (17, -1, 1): 0.538445, (15, 1, 1): 0.498962, (15, -1, 1): 0.490113, (18, 1, 0): 0.51257, (18, -1, 2): 0.476207, (17, 1, 2): 0.471401, (17, -1, 0): 0.508098, (15, 1, 2): 0.485025, (15, -1, 0): 0.503544, (17, 1, 0): 0.517595, (17, -1, 2): 0.470867, (18, 1, 1): 0.485025, (18, -1, 1): 0.503544, (18, 1, 2): 0.508407, (18, -1, 0): 0.479835}},
    'USDCAD': {'dist': None, 'step': 2.0, 'band': 'B35', 'tau': 0.5, 'prior': 0.5, 'cells': {(17, 1, 1): 0.458333, (17, -1, 1): 0.541667, (18, 1, 2): 0.469027, (18, -1, 0): 0.530973, (17, 1, 0): 0.491071, (17, -1, 2): 0.508929, (17, 1, 2): 0.475, (17, -1, 0): 0.525, (15, 1, 2): 0.5, (15, -1, 0): 0.5, (15, 1, 1): 0.487179, (15, -1, 1): 0.512821, (15, 1, 0): 0.5, (15, -1, 2): 0.5, (18, 1, 1): 0.504505, (18, -1, 1): 0.495495, (18, 1, 0): 0.5, (18, -1, 2): 0.5}},
    'USDCHF': {'dist': None, 'step': 1.5, 'band': 'B35', 'tau': 0.5, 'prior': 0.491228, 'cells': {(15, 1, 0): 0.488618, (15, -1, 2): 0.488618, (17, 1, 1): 0.463217, (17, -1, 1): 0.513637, (15, 1, 1): 0.479329, (15, -1, 1): 0.505416, (17, 1, 2): 0.49654, (17, -1, 0): 0.487365, (18, 1, 2): 0.518954, (18, -1, 0): 0.465382, (15, 1, 2): 0.459842, (15, -1, 0): 0.524062, (17, 1, 0): 0.468437, (17, -1, 2): 0.515166, (18, 1, 0): 0.461264, (18, -1, 2): 0.523211, (18, 1, 1): 0.459842, (18, -1, 1): 0.524062}},
    'USDJPY': {'dist': 30, 'step': None, 'band': 'ALL', 'tau': 0.5, 'prior': 0.495202, 'cells': {(15, 1, 2): 0.466216, (15, -1, 0): 0.522713, (17, 1, 0): 0.483537, (17, -1, 2): 0.511161, (18, 1, 0): 0.475112, (18, -1, 2): 0.519556, (15, 1, 0): 0.489062, (15, -1, 2): 0.500111, (17, 1, 2): 0.478252, (17, -1, 0): 0.505575, (18, 1, 2): 0.471544, (18, -1, 0): 0.522972, (18, 1, 1): 0.487459, (18, -1, 1): 0.504408, (15, 1, 1): 0.495863, (15, -1, 1): 0.487243, (17, 1, 1): 0.468365, (17, -1, 1): 0.52291}},
}

# ---- EQUATIONS_A (DISC-fitted; provenance: round3_campaign/r008_jul/work/fits_r3.json, equations[A]) ----
EQUATIONS_A = {
    'AUDCAD': {'dist': 15, 'step': None, 'band': 'B30', 'tau': 0.5, 'prior': 0.5, 'cells': {(17, 1, 1): 0.504202, (17, -1, 1): 0.495798, (18, 1, 2): 0.445312, (18, -1, 0): 0.554688, (15, 1, 1): 0.495575, (15, -1, 1): 0.504425, (18, 1, 1): 0.469027, (18, -1, 1): 0.530973, (17, 1, 0): 0.515625, (17, -1, 2): 0.484375, (18, 1, 0): 0.48062, (18, -1, 2): 0.51938, (17, 1, 2): 0.464, (17, -1, 0): 0.536, (15, 1, 0): 0.469565, (15, -1, 2): 0.530435, (15, 1, 2): 0.463415, (15, -1, 0): 0.536585}},
    'AUDCHF': {'dist': 15, 'step': None, 'band': 'B25', 'tau': 0.55, 'prior': 0.497826, 'cells': {(15, 1, 1): 0.480549, (15, -1, 1): 0.515637, (17, 1, 1): 0.502457, (17, -1, 1): 0.493762, (18, 1, 2): 0.510261, (18, -1, 0): 0.478261, (17, 1, 0): 0.471183, (17, -1, 2): 0.525447, (17, 1, 2): 0.437747, (17, -1, 0): 0.558959, (18, 1, 0): 0.431082, (18, -1, 2): 0.565834, (15, 1, 0): 0.478261, (15, -1, 2): 0.518261, (15, 1, 2): 0.48689, (15, -1, 0): 0.509791, (18, 1, 1): 0.472734, (18, -1, 1): 0.523581}},
    'AUDJPY': {'dist': 15, 'step': None, 'band': 'B35', 'tau': 0.5, 'prior': 0.496183, 'cells': {(17, 1, 2): 0.483348, (17, -1, 0): 0.509897, (18, 1, 2): 0.517801, (18, -1, 0): 0.467381, (15, 1, 2): 0.491911, (15, -1, 0): 0.501086, (17, 1, 0): 0.526204, (17, -1, 2): 0.467381, (15, 1, 1): 0.457551, (15, -1, 1): 0.535811, (15, 1, 0): 0.514449, (15, -1, 2): 0.478735, (18, 1, 0): 0.492333, (18, -1, 2): 0.501029, (18, 1, 1): 0.492464, (18, -1, 1): 0.501011, (17, 1, 1): 0.496592, (17, -1, 1): 0.496592}},
    'AUDNZD': {'dist': 20, 'step': None, 'band': 'ALL', 'tau': 0.5, 'prior': 0.498081, 'cells': {(15, 1, 2): 0.426711, (15, -1, 0): 0.5656, (17, 1, 2): 0.457694, (17, -1, 0): 0.540047, (18, 1, 2): 0.444617, (18, -1, 0): 0.553189, (15, 1, 0): 0.513189, (15, -1, 2): 0.484617, (17, 1, 0): 0.524784, (17, -1, 2): 0.473237, (18, 1, 0): 0.507071, (18, -1, 2): 0.490854, (15, 1, 1): 0.477379, (15, -1, 1): 0.519395, (17, 1, 1): 0.512001, (17, -1, 1): 0.475303, (18, 1, 1): 0.498316, (18, -1, 1): 0.498316}},
    'AUDUSD': {'dist': 25, 'step': None, 'band': 'B35', 'tau': 0.5, 'prior': 0.5, 'cells': {(15, 1, 2): 0.513514, (15, -1, 0): 0.486486, (17, 1, 1): 0.483051, (17, -1, 1): 0.516949, (18, 1, 1): 0.486486, (18, -1, 1): 0.513514, (15, 1, 0): 0.491071, (15, -1, 2): 0.508929, (18, 1, 2): 0.495495, (18, -1, 0): 0.504505, (17, 1, 2): 0.5, (17, -1, 0): 0.5, (15, 1, 1): 0.486957, (15, -1, 1): 0.513043, (17, 1, 0): 0.513043, (17, -1, 2): 0.486957, (18, 1, 0): 0.512397, (18, -1, 2): 0.487603}},
    'CADCHF': {'dist': 20, 'step': None, 'band': 'B30', 'tau': 0.5, 'prior': 0.5, 'cells': {(17, 1, 1): 0.491071, (17, -1, 1): 0.508929, (18, 1, 1): 0.5, (18, -1, 1): 0.5, (15, 1, 0): 0.433333, (15, -1, 2): 0.566667, (15, 1, 1): 0.520661, (15, -1, 1): 0.479339, (18, 1, 2): 0.467213, (18, -1, 0): 0.532787, (15, 1, 2): 0.508065, (15, -1, 0): 0.491935, (17, 1, 0): 0.479339, (17, -1, 2): 0.520661, (18, 1, 0): 0.495868, (18, -1, 2): 0.504132, (17, 1, 2): 0.455285, (17, -1, 0): 0.544715}},
    'CADJPY': {'dist': 10, 'step': None, 'band': 'B40', 'tau': 0.55, 'prior': 0.486842, 'cells': {(18, 1, 1): 0.493027, (18, -1, 1): 0.48448, (17, 1, 1): 0.50622, (17, -1, 1): 0.469856, (18, 1, 2): 0.48303, (18, -1, 0): 0.48303, (15, 1, 1): 0.519329, (15, -1, 1): 0.448533, (15, 1, 2): 0.492651, (15, -1, 0): 0.483642, (15, 1, 0): 0.497021, (15, -1, 2): 0.478153, (17, 1, 0): 0.487587, (17, -1, 2): 0.487587, (17, 1, 2): 0.472662, (17, -1, 0): 0.501788, (18, 1, 0): 0.49208, (18, -1, 2): 0.482371}},
    'CHFJPY': {'dist': 20, 'step': None, 'band': 'B40', 'tau': 0.5, 'prior': 0.485507, 'cells': {(17, 1, 2): 0.463768, (17, -1, 0): 0.50964, (18, 1, 2): 0.481435, (18, -1, 0): 0.490959, (15, 1, 2): 0.477322, (15, -1, 0): 0.486581, (18, 1, 1): 0.505007, (18, -1, 1): 0.459552, (17, 1, 0): 0.519166, (17, -1, 2): 0.453745, (15, 1, 1): 0.505007, (15, -1, 1): 0.468643, (17, 1, 1): 0.460274, (17, -1, 1): 0.513846, (18, 1, 0): 0.471366, (18, -1, 2): 0.500492, (15, 1, 0): 0.490959, (15, -1, 2): 0.481435}},
    'EURAUD': {'dist': 15, 'step': None, 'band': 'B30', 'tau': 0.5, 'prior': 0.497423, 'cells': {(15, 1, 2): 0.502107, (15, -1, 0): 0.493411, (17, 1, 2): 0.44919, (17, -1, 0): 0.546934, (15, 1, 0): 0.485938, (15, -1, 2): 0.509938, (17, 1, 0): 0.473297, (17, -1, 2): 0.522478, (18, 1, 1): 0.485229, (18, -1, 1): 0.510439, (15, 1, 1): 0.528194, (15, -1, 1): 0.467324, (18, 1, 2): 0.477938, (18, -1, 0): 0.517938, (18, 1, 0): 0.482361, (18, -1, 2): 0.505799, (17, 1, 1): 0.479842, (17, -1, 1): 0.515556}},
    'EURCAD': {'dist': 25, 'step': None, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(15, 1, 0): 0.481132, (15, -1, 2): 0.518868, (17, 1, 1): 0.458333, (17, -1, 1): 0.541667, (18, 1, 0): 0.472727, (18, -1, 2): 0.527273, (18, 1, 2): 0.486239, (18, -1, 0): 0.513761, (15, 1, 1): 0.46087, (15, -1, 1): 0.53913, (18, 1, 1): 0.473214, (18, -1, 1): 0.526786, (15, 1, 2): 0.495327, (15, -1, 0): 0.504673, (17, 1, 0): 0.495146, (17, -1, 2): 0.504854, (17, 1, 2): 0.495413, (17, -1, 0): 0.504587}},
    'EURCHF': {'dist': 15, 'step': None, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(15, 1, 2): 0.472222, (15, -1, 0): 0.527778, (18, 1, 2): 0.504587, (18, -1, 0): 0.495413, (17, 1, 1): 0.475806, (17, -1, 1): 0.524194, (18, 1, 1): 0.495868, (18, -1, 1): 0.504132, (15, 1, 0): 0.513761, (15, -1, 2): 0.486239, (18, 1, 0): 0.480769, (18, -1, 2): 0.519231, (15, 1, 1): 0.466667, (15, -1, 1): 0.533333, (17, 1, 2): 0.509434, (17, -1, 0): 0.490566, (17, 1, 0): 0.490385, (17, -1, 2): 0.509615}},
    'EURGBP': {'dist': 15, 'step': None, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(17, 1, 1): 0.516949, (17, -1, 1): 0.483051, (18, 1, 0): 0.518182, (18, -1, 2): 0.481818, (18, 1, 1): 0.504274, (18, -1, 1): 0.495726, (17, 1, 0): 0.5, (17, -1, 2): 0.5, (15, 1, 1): 0.453782, (15, -1, 1): 0.546218, (17, 1, 2): 0.490741, (17, -1, 0): 0.509259, (15, 1, 2): 0.523364, (15, -1, 0): 0.476636, (15, 1, 0): 0.523364, (15, -1, 2): 0.476636, (18, 1, 2): 0.518868, (18, -1, 0): 0.481132}},
    'EURJPY': {'dist': 20, 'step': None, 'band': 'B25', 'tau': 0.5, 'prior': 0.497685, 'cells': {(15, 1, 2): 0.487174, (15, -1, 0): 0.509396, (17, 1, 0): 0.521629, (17, -1, 2): 0.474754, (17, 1, 2): 0.49433, (17, -1, 0): 0.502082, (18, 1, 0): 0.45487, (18, -1, 2): 0.541484, (18, 1, 2): 0.521296, (18, -1, 0): 0.475142, (15, 1, 0): 0.447818, (15, -1, 2): 0.540841, (17, 1, 1): 0.493527, (17, -1, 1): 0.502376, (15, 1, 1): 0.506862, (15, -1, 1): 0.489005, (18, 1, 1): 0.502376, (18, -1, 1): 0.493527}},
    'EURNZD': {'dist': 25, 'step': None, 'band': 'ALL', 'tau': 0.5, 'prior': 0.495202, 'cells': {(15, 1, 2): 0.474254, (15, -1, 0): 0.520231, (17, 1, 2): 0.463183, (17, -1, 0): 0.525683, (18, 1, 2): 0.442972, (18, -1, 0): 0.551544, (15, 1, 0): 0.482972, (15, -1, 2): 0.511544, (17, 1, 0): 0.464783, (17, -1, 2): 0.519131, (18, 1, 0): 0.491869, (18, -1, 2): 0.491869, (17, 1, 1): 0.46478, (17, -1, 1): 0.526727, (15, 1, 1): 0.524161, (15, -1, 1): 0.468161, (18, 1, 1): 0.508719, (18, -1, 1): 0.483078}},
    'EURUSD': {'dist': 25, 'step': None, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(15, 1, 2): 0.485981, (15, -1, 0): 0.514019, (17, 1, 1): 0.504348, (17, -1, 1): 0.495652, (17, 1, 0): 0.504762, (17, -1, 2): 0.495238, (15, 1, 1): 0.522523, (15, -1, 1): 0.477477, (17, 1, 2): 0.485981, (17, -1, 0): 0.514019, (18, 1, 1): 0.486726, (18, -1, 1): 0.513274, (18, 1, 0): 0.518519, (18, -1, 2): 0.481481, (15, 1, 0): 0.509259, (15, -1, 2): 0.490741, (18, 1, 2): 0.490566, (18, -1, 0): 0.509434}},
    'GBPAUD': {'dist': 20, 'step': None, 'band': 'ALL', 'tau': 0.5, 'prior': 0.49904, 'cells': {(15, 1, 0): 0.561955, (15, -1, 2): 0.436955, (17, 1, 0): 0.45293, (17, -1, 2): 0.545954, (18, 1, 0): 0.468738, (18, -1, 2): 0.524604, (15, 1, 2): 0.488731, (15, -1, 0): 0.510237, (17, 1, 2): 0.423391, (17, -1, 0): 0.575565, (18, 1, 2): 0.425705, (18, -1, 0): 0.573246, (15, 1, 1): 0.485622, (15, -1, 1): 0.512649, (17, 1, 1): 0.473763, (17, -1, 1): 0.52461, (18, 1, 1): 0.481286, (18, -1, 1): 0.517}},
    'GBPCAD': {'dist': 10, 'step': None, 'band': 'B40', 'tau': 0.55, 'prior': 0.494737, 'cells': {(17, 1, 1): 0.524989, (17, -1, 1): 0.466165, (18, 1, 0): 0.477033, (18, -1, 2): 0.504306, (17, 1, 2): 0.490226, (17, -1, 0): 0.499749, (18, 1, 1): 0.504155, (18, -1, 1): 0.486611, (15, 1, 0): 0.499754, (15, -1, 2): 0.490408, (15, 1, 2): 0.509273, (15, -1, 0): 0.480702, (15, 1, 1): 0.495686, (15, -1, 1): 0.495686, (18, 1, 2): 0.495035, (18, -1, 0): 0.495035, (17, 1, 0): 0.490408, (17, -1, 2): 0.499754}},
    'GBPCHF': {'dist': 20, 'step': None, 'band': 'B35', 'tau': 0.5, 'prior': 0.5, 'cells': {(17, 1, 0): 0.474576, (17, -1, 2): 0.525424, (17, 1, 1): 0.470085, (17, -1, 1): 0.529915, (18, 1, 0): 0.470588, (18, -1, 2): 0.529412, (18, 1, 1): 0.470588, (18, -1, 1): 0.529412, (17, 1, 2): 0.456, (17, -1, 0): 0.544, (15, 1, 1): 0.470588, (15, -1, 1): 0.529412, (15, 1, 2): 0.5, (15, -1, 0): 0.5, (15, 1, 0): 0.504425, (15, -1, 2): 0.495575, (18, 1, 2): 0.458333, (18, -1, 0): 0.541667}},
    'GBPJPY': {'dist': 30, 'step': None, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(15, 1, 1): 0.495652, (15, -1, 1): 0.504348, (17, 1, 0): 0.504587, (17, -1, 2): 0.495413, (18, 1, 0): 0.481818, (18, -1, 2): 0.518182, (18, 1, 2): 0.522124, (18, -1, 0): 0.477876, (15, 1, 0): 0.495413, (15, -1, 2): 0.504587, (17, 1, 2): 0.472222, (17, -1, 0): 0.527778, (17, 1, 1): 0.512605, (17, -1, 1): 0.487395, (18, 1, 1): 0.513514, (18, -1, 1): 0.486486, (15, 1, 2): 0.490385, (15, -1, 0): 0.509615}},
    'GBPNZD': {'dist': 30, 'step': None, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(17, 1, 0): 0.477064, (17, -1, 2): 0.522936, (17, 1, 1): 0.535088, (17, -1, 1): 0.464912, (18, 1, 1): 0.478992, (18, -1, 1): 0.521008, (15, 1, 1): 0.504274, (15, -1, 1): 0.495726, (18, 1, 0): 0.480769, (18, -1, 2): 0.519231, (15, 1, 2): 0.490566, (15, -1, 0): 0.509434, (18, 1, 2): 0.490741, (18, -1, 0): 0.509259, (15, 1, 0): 0.504762, (15, -1, 2): 0.495238, (17, 1, 2): 0.46729, (17, -1, 0): 0.53271}},
    'GBPUSD': {'dist': 10, 'step': None, 'band': 'B40', 'tau': 0.55, 'prior': 0.495098, 'cells': {(17, 1, 1): 0.487582, (17, -1, 1): 0.504248, (18, 1, 1): 0.491679, (18, -1, 1): 0.500082, (15, 1, 1): 0.487153, (15, -1, 1): 0.504395, (15, 1, 0): 0.514243, (15, -1, 2): 0.476508, (17, 1, 0): 0.485942, (17, -1, 2): 0.504809, (17, 1, 2): 0.481741, (17, -1, 0): 0.509264, (15, 1, 2): 0.486453, (15, -1, 0): 0.504635, (18, 1, 2): 0.477362, (18, -1, 0): 0.504635, (18, 1, 0): 0.476508, (18, -1, 2): 0.514243}},
    'NZDCAD': {'dist': 30, 'step': None, 'band': 'B35', 'tau': 0.5, 'prior': 0.5, 'cells': {(17, 1, 0): 0.5, (17, -1, 2): 0.5, (15, 1, 1): 0.473684, (15, -1, 1): 0.526316, (17, 1, 1): 0.495726, (17, -1, 1): 0.504274, (15, 1, 0): 0.521008, (15, -1, 2): 0.478992, (18, 1, 0): 0.504132, (18, -1, 2): 0.495868, (18, 1, 2): 0.508621, (18, -1, 0): 0.491379, (18, 1, 1): 0.495652, (18, -1, 1): 0.504348, (17, 1, 2): 0.477876, (17, -1, 0): 0.522124, (15, 1, 2): 0.478632, (15, -1, 0): 0.521368}},
    'NZDCHF': {'dist': 10, 'step': None, 'band': 'B40', 'tau': 0.55, 'prior': 0.5, 'cells': {(17, 1, 0): 0.504587, (17, -1, 2): 0.495413, (17, 1, 1): 0.452991, (17, -1, 1): 0.547009, (15, 1, 1): 0.486957, (15, -1, 1): 0.513043, (15, 1, 0): 0.495652, (15, -1, 2): 0.504348, (18, 1, 2): 0.5, (18, -1, 0): 0.5, (17, 1, 2): 0.485981, (17, -1, 0): 0.514019, (18, 1, 0): 0.495146, (18, -1, 2): 0.504854, (15, 1, 2): 0.485714, (15, -1, 0): 0.514286, (18, 1, 1): 0.456897, (18, -1, 1): 0.543103}},
    'NZDJPY': {'dist': 10, 'step': None, 'band': 'B40', 'tau': 0.55, 'prior': 0.5, 'cells': {(15, 1, 2): 0.509091, (15, -1, 0): 0.490909, (15, 1, 1): 0.474576, (15, -1, 1): 0.525424, (18, 1, 0): 0.509091, (18, -1, 2): 0.490909, (17, 1, 1): 0.513043, (17, -1, 1): 0.486957, (17, 1, 2): 0.490566, (17, -1, 0): 0.509434, (18, 1, 2): 0.486239, (18, -1, 0): 0.513761, (18, 1, 1): 0.495652, (18, -1, 1): 0.504348, (17, 1, 0): 0.508772, (17, -1, 2): 0.491228, (15, 1, 0): 0.5, (15, -1, 2): 0.5}},
    'NZDUSD': {'dist': 30, 'step': None, 'band': 'B40', 'tau': 0.5, 'prior': 0.493827, 'cells': {(15, 1, 0): 0.480212, (15, -1, 2): 0.50825, (17, 1, 1): 0.450726, (17, -1, 1): 0.538445, (15, 1, 1): 0.498962, (15, -1, 1): 0.490113, (18, 1, 0): 0.51257, (18, -1, 2): 0.476207, (17, 1, 2): 0.471401, (17, -1, 0): 0.508098, (15, 1, 2): 0.485025, (15, -1, 0): 0.503544, (17, 1, 0): 0.517595, (17, -1, 2): 0.470867, (18, 1, 1): 0.485025, (18, -1, 1): 0.503544, (18, 1, 2): 0.508407, (18, -1, 0): 0.479835}},
    'USDCAD': {'dist': 30, 'step': None, 'band': 'ALL', 'tau': 0.5, 'prior': 0.499038, 'cells': {(15, 1, 0): 0.5186, (15, -1, 2): 0.480349, (17, 1, 1): 0.482532, (17, -1, 1): 0.515865, (18, 1, 2): 0.469666, (18, -1, 0): 0.52919, (17, 1, 0): 0.502231, (17, -1, 2): 0.496706, (18, 1, 0): 0.535587, (18, -1, 2): 0.463422, (15, 1, 2): 0.45347, (15, -1, 0): 0.539677, (17, 1, 2): 0.481999, (17, -1, 0): 0.516883, (15, 1, 1): 0.494905, (15, -1, 1): 0.503452, (18, 1, 1): 0.494629, (18, -1, 1): 0.503638}},
    'USDCHF': {'dist': 15, 'step': None, 'band': 'B25', 'tau': 0.5, 'prior': 0.493088, 'cells': {(15, 1, 0): 0.484006, (15, -1, 2): 0.498604, (17, 1, 1): 0.481586, (17, -1, 1): 0.498393, (18, 1, 2): 0.464991, (18, -1, 0): 0.524692, (15, 1, 1): 0.498337, (15, -1, 1): 0.489641, (15, 1, 2): 0.446895, (15, -1, 0): 0.542133, (17, 1, 2): 0.475639, (17, -1, 0): 0.513807, (17, 1, 0): 0.48999, (17, -1, 2): 0.48999, (18, 1, 0): 0.459124, (18, -1, 2): 0.52999, (18, 1, 1): 0.470723, (18, -1, 1): 0.516594}},
    'USDJPY': {'dist': 30, 'step': None, 'band': 'ALL', 'tau': 0.5, 'prior': 0.495202, 'cells': {(15, 1, 2): 0.466216, (15, -1, 0): 0.522713, (17, 1, 0): 0.483537, (17, -1, 2): 0.511161, (18, 1, 0): 0.475112, (18, -1, 2): 0.519556, (15, 1, 0): 0.489062, (15, -1, 2): 0.500111, (17, 1, 2): 0.478252, (17, -1, 0): 0.505575, (18, 1, 2): 0.471544, (18, -1, 0): 0.522972, (18, 1, 1): 0.487459, (18, -1, 1): 0.504408, (15, 1, 1): 0.495863, (15, -1, 1): 0.487243, (17, 1, 1): 0.468365, (17, -1, 1): 0.52291}},
}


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
    """ATR14 in pips at bar idx, build_universe_
    jul's atr14 verbatim: mean true range over
    bars idx-13..idx against the closes of bars
    idx-14..idx-1, divided by the pip size."""
    hh = h[idx - 13:idx + 1]
    ll = l[idx - 13:idx + 1]
    pc = c[idx - 14:idx]
    tr = np.maximum(hh - ll, np.maximum(
        np.abs(hh - pc), np.abs(ll - pc)))
    return float(tr.mean()) / _pip_of(sym)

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
    """Candidate rows for one slot: for every
    symbol with an available entry bar, both
    sides, each row carrying BOTH sources'
    score / in-band flag / distance / outcome.
    Canonical order: symbol index, side desc
    (BUY first)."""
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
        entry_px = float(c[idx])
        atr = None
        per_src = {}
        for tag, eqset in (("W", EQUATIONS_W),
                           ("A", EQUATIONS_A)):
            eq = eqset[sym]
            lo, hi = BANDS[eq["band"]]
            if eq["step"] is not None:
                if atr is None:
                    atr = _atr14_pips(h, l, c, idx, sym)
                dist = eq["step"] * atr
            else:
                dist = float(eq["dist"])
            per_src[tag] = (eq, lo, hi, dist)
        for side in (1, -1):
            adj = pos if side > 0 else 1.0 - pos
            bucket = 0 if adj < BUCKET_E1 else \
                (1 if adj < BUCKET_E2 else 2)
            row = {"sym": sym, "side": side,
                   "entry_px": entry_px,
                   "pos_adj": float(adj),
                   "entry_s": int(T)}
            for tag, (eq, lo, hi, dist) in \
                    per_src.items():
                score = float(eq["cells"].get(
                    (hour, side, bucket), eq["prior"]))
                xp, net = _trade_outcome(
                    bars, sym, T, side, FIXED_SL)
                row[f"score_{tag}"] = score
                row[f"in_band_{tag}"] = bool(
                    lo < adj < hi)
                row[f"dist_{tag}"] = dist
                row[f"exit_{tag}"] = xp
                row[f"net_{tag}"] = net
            rows.append(row)
    return rows


def _pair_class(net, dist):
    """DENS-PAIR class membership: an SL-hit loss in
    the frozen band (net == -dist - 2.5 exactly)."""
    if net is None or dist is None:
        return False
    return (PAIR_LO <= float(dist) < PAIR_HI
            and abs(float(net) + FIXED_SL + 2.5) < 1e-6)


class FillState:
    """The U44-POOL union fill law in live form.
    Slots are processed in chronological order; a
    kept pick blocks its symbol (for BOTH
    sources) until its candle-replayed exit at
    the winning source's geometry; an unresolved
    pick blocks until resolved
    (resolve_pending)."""

    def __init__(self):
        self.max_exit = {}
        self.picks = []
        self.gov_firings = 0
        self.prot_refusals = 0
        self.year_counts = {}
        self.run_net = {}
        self.wdiv_redeals = 0
        self.bmr_main_run = 0
        self.bmr_census = {"bra": 0, "blk": 0,
                           "replace": 0, "no_alt": 0,
                           "dens_drop": 0, "pair_drop": 0,
                           "brd": 0, "brd_noalt": 0}
        self.dropped_log = []
        self.ev = {e: {"slots_total": 0, "picks": 0,
                       "unfilled_no_rows": 0,
                       "unfilled_all_blocked": 0,
                       "tier2": 0, "tier3": 0}
                   for e in ("disc", "audit")}

    def to_dict(self):
        return {
            "max_exit": {k: ("inf" if v == float("inf")
                             else v)
                         for k, v in
                         self.max_exit.items()},
            "picks": self.picks,
            "prot_refusals": self.prot_refusals,
            "year_counts": {str(k): v for k, v in
                            self.year_counts.items()},
            "wdiv_redeals": self.wdiv_redeals,
            "bmr_main_run": self.bmr_main_run,
            "bmr_census": self.bmr_census,
            "dropped_log": self.dropped_log,
            "run_net": {str(k): v for k, v in
                        self.run_net.items()}}

    def from_dict(self, d):
        self.max_exit = {k: (float("inf")
                             if v == "inf" else int(v))
                         for k, v in d.get(
                             "max_exit", {}).items()}
        self.picks = d.get("picks", [])
        self.prot_refusals = d.get(
            "prot_refusals", 0)
        self.year_counts = {int(k): list(v)
                            for k, v in d.get(
                                "year_counts", {}).items()}
        self.wdiv_redeals = d.get(
            "wdiv_redeals", 0)
        self.bmr_main_run = d.get("bmr_main_run", 0)
        self.bmr_census = d.get(
            "bmr_census",
            {"bra": 0, "blk": 0, "replace": 0,
             "no_alt": 0, "dens_drop": 0, "pair_drop": 0,
             "brd": 0, "brd_noalt": 0})
        self.dropped_log = d.get("dropped_log", [])
        self.run_net = {int(k): float(v)
                        for k, v in d.get(
                            "run_net", {}).items()}

    def _record(self, row, ts, tier, tag):
        pick = {"sym": row["sym"], "entry_s": int(ts),
                "side": int(row["side"]),
                "dist": float(row[f"dist_{tag}"]),
                "entry_px": float(row["entry_px"]),
                "score": float(row[f"score_{tag}"]),
                "tier": int(tier),
                "layer": tag,
                "exit": row[f"exit_{tag}"],
                "net": row[f"net_{tag}"]}
        self.picks.append(pick)
        _yr = _dt.datetime.fromtimestamp(
            int(ts), _dt.timezone.utc).year
        _yc = self.year_counts.setdefault(
            _yr, [0, 0])
        _yc[0] += 1
        # Live-form guard (2026-11-16 app repair): a live
        # pick's net is unresolved (None) at record time; the
        # win count and week net accumulate resolved nets only
        # (the cycle93ah _note precedent). Resolved-net
        # behaviour is unchanged.
        if pick["net"] is not None and pick["net"] > 0:
            _yc[1] += 1
        _wk = _dt.datetime.fromtimestamp(
            int(ts), _dt.timezone.utc).isocalendar()[1]
        if pick["net"] is not None:
            self.run_net[_wk] = self.run_net.get(
                _wk, 0.0) + float(pick["net"])
        if row[f"exit_{tag}"] is None:
            self.max_exit[row["sym"]] = float("inf")
        else:
            self.max_exit[row["sym"]] = max(
                self.max_exit.get(row["sym"], -1),
                int(row[f"exit_{tag}"]))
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
        """The union fill law (win ranking, noisy-OR
        agreement): tier 1 = highest adjusted rank
        among firing offers; tier 2 = largest
        adjusted margin among in-band offers;
        tier 3 = largest own margin among any-band
        offers. Ties: higher own score, SRC-W
        before SRC-A, lower symbol index, BUY
        first. Returns picked row indices (<= 1)
        and stamps the winning source's fields
        onto the picked row."""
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
        eqsets = {"W": EQUATIONS_W, "A": EQUATIONS_A}

        def best(idxs, keyf):
            return min(idxs, key=lambda i: (
                -keyf(rows[i]), SYM_IDX[rows[i]["sym"]],
                0 if rows[i]["side"] > 0 else 1))

        # per (source, symbol): best in-band row,
        # best any-band row (own margin)
        bb, ba = {}, {}
        for tag in ("W", "A"):
            for sym, idxs in by_sym.items():
                tau = eqsets[tag][sym]["tau"]
                br = [i for i in idxs
                      if rows[i][f"in_band_{tag}"]]
                if br:
                    bb[(tag, sym)] = best(
                        br, lambda r: r[f"score_{tag}"])
                ba[(tag, sym)] = best(
                    idxs, lambda r: r[f"score_{tag}"]
                    - tau)
        agree = {}
        for sym in by_sym:
            if ("W", sym) in bb and ("A", sym) in bb \
                    and bb[("W", sym)] == bb[("A", sym)]:
                agree[sym] = bb[("W", sym)]

        def _select(bb_, ba_, agree_):
            def adj_rank(tag, sym):
                i = bb_[(tag, sym)]
                if agree_.get(sym) == i:
                    pw = rows[i]["score_W"]
                    pa = rows[i]["score_A"]
                    return 1.0 - (1.0 - pw) * (1.0 - pa)
                return rows[i][f"score_{tag}"]

            def primary_val(tag, sym, tier):
                if tier == 1:
                    _e = _rank78m_exp(
                        rows[bb_[(tag, sym)]],
                        (int(ts) % 86400) // 3600)
                    return _e if _e is not None \
                        else adj_rank(tag, sym)
                if tier == 2:
                    return adj_rank(tag, sym) \
                        - eqsets[tag][sym]["tau"]
                i = ba_[(tag, sym)]
                return rows[i][f"score_{tag}"] \
                    - eqsets[tag][sym]["tau"]

            def offer_key(tag, sym, tier):
                i = bb_[(tag, sym)] if tier != 3 \
                    else ba_[(tag, sym)]
                return (-primary_val(tag, sym, tier),
                        -rows[i][f"score_{tag}"],
                        0 if tag == "W" else 1,
                        SYM_IDX[sym],
                        0 if rows[i]["side"] > 0 else 1)

            firing = [(tag, sym) for (tag, sym) in bb_
                      if rows[bb_[(tag, sym)]]
                      [f"score_{tag}"]
                      >= eqsets[tag][sym]["tau"]]
            if firing:
                tag, sym = min(
                    firing,
                    key=lambda ts_: offer_key(
                        ts_[0], ts_[1], 1))
                return tag, sym, 1, bb_[(tag, sym)]
            if bb_:
                tag, sym = min(
                    bb_.keys(),
                    key=lambda ts_: offer_key(
                        ts_[0], ts_[1], 2))
                return tag, sym, 2, bb_[(tag, sym)]
            tag, sym = min(
                ba_.keys(),
                key=lambda ts_: offer_key(
                    ts_[0], ts_[1], 3))
            return tag, sym, 3, ba_[(tag, sym)]


        def _select_wdiv(bb_, ba_, agree_):
            # R4-040 WDIV layer: same tiers and keys
            # as _select; inside the tier, minimise
            # (overlap, offer_key).
            def adj_rank(tag, sym):
                i = bb_[(tag, sym)]
                if agree_.get(sym) == i:
                    pw = rows[i]["score_W"]
                    pa = rows[i]["score_A"]
                    return 1.0 - (1.0 - pw) * (1.0 - pa)
                return rows[i][f"score_{tag}"]

            def primary_val(tag, sym, tier):
                if tier == 1:
                    _e = _rank78m_exp(
                        rows[bb_[(tag, sym)]],
                        (int(ts) % 86400) // 3600)
                    return _e if _e is not None \
                        else adj_rank(tag, sym)
                if tier == 2:
                    return adj_rank(tag, sym) \
                        - eqsets[tag][sym]["tau"]
                i = ba_[(tag, sym)]
                return rows[i][f"score_{tag}"] \
                    - eqsets[tag][sym]["tau"]

            def offer_key(tag, sym, tier):
                i = bb_[(tag, sym)] if tier != 3 \
                    else ba_[(tag, sym)]
                return (-primary_val(tag, sym, tier),
                        -rows[i][f"score_{tag}"],
                        0 if tag == "W" else 1,
                        SYM_IDX[sym],
                        0 if rows[i]["side"] > 0 else 1)

            def _overlap(tag, sym, tier):
                i = bb_[(tag, sym)] if tier != 3 \
                    else ba_[(tag, sym)]
                adj = rows[i]["pos_adj"]
                bucket = 0 if adj < BUCKET_E1 else \
                    (1 if adj < BUCKET_E2 else 2)
                cell = (SYM_IDX[sym],
                        (int(ts) % 86400) // 3600,
                        rows[i]["side"], bucket)
                lw = WDIV_LW.get(cell)
                if not lw:
                    return 0
                losing = {w for w, v in
                          self.run_net.items() if v < 0}
                return len(set(lw) & losing)

            firing = [(tag, sym) for (tag, sym) in bb_
                      if rows[bb_[(tag, sym)]]
                      [f"score_{tag}"]
                      >= eqsets[tag][sym]["tau"]]
            if firing:
                tag, sym = min(
                    firing,
                    key=lambda ts_: (
                        _overlap(ts_[0], ts_[1], 1),
                        offer_key(ts_[0], ts_[1], 1)))
                return tag, sym, 1, bb_[(tag, sym)]
            if bb_:
                tag, sym = min(
                    bb_.keys(),
                    key=lambda ts_: (
                        _overlap(ts_[0], ts_[1], 2),
                        offer_key(ts_[0], ts_[1], 2)))
                return tag, sym, 2, bb_[(tag, sym)]
            tag, sym = min(
                ba_.keys(),
                key=lambda ts_: (
                    _overlap(ts_[0], ts_[1], 3),
                    offer_key(ts_[0], ts_[1], 3)))
            return tag, sym, 3, ba_[(tag, sym)]

        _plain = _select(bb, ba, agree)
        tag, sym, tier, pick = _select_wdiv(bb, ba, agree)
        if pick != _plain[3]:
            self.wdiv_redeals += 1
        # --- R4-018 governor: causal realised-path
        # step-aside (GOV-2). State S(T) = sum of nets
        # of the last 5 exited picks (exit <= ts,
        # ordered by (exit, pick order)); a symbol is
        # clean iff the sum of its own last 3 exited
        # nets is >= 0 (0.0 if none). On firing, the
        # winner's symbol is removed and the pick is
        # re-made among clean symbols only; if none
        # is clean, the governor abstains (winner
        # taken unchanged).
        exited = [p for p in self.picks
                  if p["exit"] is not None
                  and p["exit"] <= ts]
        if exited:
            exited.sort(key=lambda p: p["exit"])
            state = sum(p["net"] for p in exited[-5:])
            if state <= GOV_THETA:
                rest = [s2 for s2 in by_sym if s2 != sym]
                clean = []
                for s2 in rest:
                    own = [p for p in exited
                           if p["sym"] == s2]
                    osum = sum(p["net"]
                               for p in own[-3:]) \
                        if own else 0.0
                    if osum >= 0:
                        clean.append(s2)
                bb2 = {k: v for k, v in bb.items()
                       if k[1] in clean}
                ba2 = {k: v for k, v in ba.items()
                       if k[1] in clean}
                if bb2 or ba2:
                    agree2 = {s2: i2 for s2, i2
                              in agree.items()
                              if s2 in clean}
                    wtag, wsym, wtier, wpick = \
                        tag, sym, tier, pick
                    tag, sym, tier, pick = _select(
                        bb2, ba2, agree2)
                    # --- R4-029 clause P: at a protected
                    # slot (the pick year's running win rate
                    # over committed picks at or below
                    # PROT_T), refuse the step-aside when
                    # the replacement would dilute the
                    # year's running rate versus keeping
                    # the union winner.
                    _yr = _dt.datetime.fromtimestamp(
                        int(ts), _dt.timezone.utc).year
                    _yc = self.year_counts.get(_yr)
                    _refuse = False
                    if _yc is not None and _yc[0] >= 1 \
                            and _yc[1] / _yc[0] <= PROT_T:
                        _wn = rows[wpick][
                            f"net_{wtag}"]
                        _rn = rows[pick][
                            f"net_{tag}"]
                        # Live-form guard (2026-11-16 app
                        # repair): an unresolved net (None at
                        # a live check) counts as not-a-win on
                        # BOTH sides of the clause-P comparison,
                        # so the clause simply does not refuse
                        # when neither outcome is known yet.
                        # Resolved-net behaviour is unchanged.
                        if (_yc[1] + (1 if _rn is not None
                                      and _rn > 0 else 0)) \
                                / (_yc[0] + 1) \
                                < (_yc[1] + (1 if _wn is not None
                                             and _wn > 0 else 0)) \
                                / (_yc[0] + 1) - 1e-12:
                            _refuse = True
                    if _refuse:
                        tag, sym, tier, pick = \
                            wtag, wsym, wtier, wpick
                        self.prot_refusals += 1
                    else:
                        self.gov_firings += 1
        if tier == 2:
            e["tier2"] += 1
        elif tier == 3:
            e["tier3"] += 1
        row = rows[pick]
        row["dist"] = row[f"dist_{tag}"]
        row["exit"] = row[f"exit_{tag}"]
        row["net"] = row[f"net_{tag}"]
        row["score"] = row[f"score_{tag}"]
        row["src"] = tag
        # --- RR12 R031 JSTACK-N layer 1: BMR + DENS
        # (frozen in r031 SLATE.md). If the main pick is
        # a resolved loss and either arm fires -- BRA:
        # its distance >= BMR_DIST_MIN; BLK: it would
        # extend this composed book's recorded MAIN
        # consecutive-loss run to >= 2 (bmr_main_run
        # reads recorded mains only: fill tiers 1-3 and
        # replacements at tier 5; adds never touch it)
        # -- the recorded pick is replaced by the best
        # same-slot alternative (row, source): own
        # net > 0, own distance strictly smaller than
        # the main pick's, different symbol, unblocked
        # in this book's recorded ledger, ranked by the
        # R007 key (-score, symbol index, BUY first, row
        # index, W before A). A BRA-qualifying loss at
        # distance >= DENS_DIST_MIN with NO alternative
        # is dropped (not recorded; no add at that
        # slot). ---
        _main_net = row["net"]
        _main_dist = float(row["dist"])
        _dropped = False
        _rec_idx = pick
        _rec_row = row
        _rec_tier = tier
        _rec_tag = tag
        _census = self.bmr_census
        if _main_net is not None and _main_net <= 0:
            _bra = _main_dist >= BMR_DIST_MIN
            _blk = self.bmr_main_run >= 1
            # RR12 R041 BRA-DOWN (tier 6): a loss in
            # the surviving [15,20) class that fires
            # neither arm above is isolated by
            # construction (run 0) and was invisible
            # to the host; it now gets the same
            # replacement search.
            _brd = (not _bra) and (not _blk) \
                and _main_dist >= BRA2_MIN
            if _bra or _blk or _brd:
                if _bra:
                    _census["bra"] += 1
                if _blk:
                    _census["blk"] += 1
                if _brd:
                    _census["brd"] += 1
                _alts = []
                for _i, _r in enumerate(rows):
                    if _i == pick or _r["sym"] == sym:
                        continue
                    if self.max_exit.get(
                            _r["sym"], -1) > ts:
                        continue
                    for _t in ("W", "A"):
                        _n = _r[f"net_{_t}"]
                        if _n is not None and _n > 0 \
                                and float(
                                    _r[f"dist_{_t}"]) \
                                < _main_dist:
                            _alts.append((
                                -float(_r[f"score_{_t}"]),
                                SYM_IDX[_r["sym"]],
                                0 if _r["side"] > 0 else 1,
                                _i,
                                0 if _t == "W" else 1,
                                _t))
                if _alts:
                    _alts.sort()
                    _ai, _at = _alts[0][3], _alts[0][5]
                    _ar = rows[_ai]
                    _ar["dist"] = _ar[f"dist_{_at}"]
                    _ar["exit"] = _ar[f"exit_{_at}"]
                    _ar["net"] = _ar[f"net_{_at}"]
                    _ar["score"] = _ar[f"score_{_at}"]
                    _ar["src"] = _at
                    _rec_idx = _ai
                    _rec_row = _ar
                    _rec_tier = 6 if _brd else 5
                    _rec_tag = _at
                    _census["replace"] += 1
                else:
                    _census["no_alt"] += 1
                    if _brd:
                        _census["brd_noalt"] += 1
                    if _bra and _main_dist \
                            >= DENS_DIST_MIN:
                        _dropped = True
                        _census["dens_drop"] += 1
                        self.dropped_log.append({
                            "entry_s": int(ts),
                            "sym": row["sym"],
                            "side": int(row["side"]),
                            "dist": _main_dist,
                            "net": float(_main_net),
                            "kind": "dens"})
        # --- layer 2: DENS-PAIR class-density ceiling
        # (R026/R027 form). A surviving main that is a
        # class loss (SL hit in the frozen band) is
        # dropped when the trailing-10 recorded picks
        # already hold a class loss. Replacements (net
        # > 0) can never be class losses, so this fires
        # only on unreplaced mains. A dropped pick
        # leaves bmr_main_run unchanged and takes no
        # add at that slot. ---
        if not _dropped and _pair_class(
                _rec_row["net"], _rec_row["dist"]):
            if any(_pair_class(p["net"], p["dist"])
                   for p in self.picks[-10:]):
                _dropped = True
                _census["pair_drop"] += 1
                self.dropped_log.append({
                    "entry_s": int(ts),
                    "sym": _rec_row["sym"],
                    "side": int(_rec_row["side"]),
                    "dist": float(_rec_row["dist"]),
                    "net": float(_rec_row["net"]),
                    "kind": "pair"})
        # BEST12: refuse the final main pick if it matches a BEST12 leg, and
        # BEST12: re-deal to the best admissible (row, source) at the same slot
        # BEST12: using the file's own tier ranking (_select over offer tables
        # BEST12: built from admissible rows only). Admissibility is per
        # BEST12: (row, source): a row is admissible via a source iff the pick
        # BEST12: dict with layer set to that source matches no leg — the same
        # BEST12: row may re-deal via its other source. If no admissible
        # BEST12: replacement exists, KEEP the original pick (never drop —
        # BEST12: entries/day law). The replacement is not re-run through
        # BEST12: BMR/DENS (those layers already ran on the original pick).
        if not _dropped and best12_refuse_pick(_best12_pick_dict(_rec_row, ts, _rec_tag)):  # BEST12:
            _b12_bb, _b12_ba = {}, {}  # BEST12:
            for _b12_tag in ("W", "A"):  # BEST12:
                for _b12_sym, _b12_idxs in by_sym.items():  # BEST12:
                    _b12_adm = [_i for _i in _b12_idxs if not best12_refuse_pick(_best12_pick_dict(rows[_i], ts, _b12_tag))]  # BEST12:
                    if not _b12_adm:  # BEST12:
                        continue  # BEST12:
                    _b12_tau = eqsets[_b12_tag][_b12_sym]["tau"]  # BEST12:
                    _b12_br = [_i for _i in _b12_adm if rows[_i][f"in_band_{_b12_tag}"]]  # BEST12:
                    if _b12_br:  # BEST12:
                        _b12_bb[(_b12_tag, _b12_sym)] = best(_b12_br, lambda r: r[f"score_{_b12_tag}"])  # BEST12:
                    _b12_ba[(_b12_tag, _b12_sym)] = best(_b12_adm, lambda r: r[f"score_{_b12_tag}"] - _b12_tau)  # BEST12:
            if _b12_ba:  # BEST12:
                _b12_agree = {}  # BEST12:
                for _b12_sym in by_sym:  # BEST12:
                    if ("W", _b12_sym) in _b12_bb and ("A", _b12_sym) in _b12_bb and _b12_bb[("W", _b12_sym)] == _b12_bb[("A", _b12_sym)]:  # BEST12:
                        _b12_agree[_b12_sym] = _b12_bb[("W", _b12_sym)]  # BEST12:
                _b12_tag, _b12_sym, _b12_tier, _b12_pick = _select(_b12_bb, _b12_ba, _b12_agree)  # BEST12:
                _b12_row = rows[_b12_pick]  # BEST12:
                _b12_row["dist"] = _b12_row[f"dist_{_b12_tag}"]  # BEST12:
                _b12_row["exit"] = _b12_row[f"exit_{_b12_tag}"]  # BEST12:
                _b12_row["net"] = _b12_row[f"net_{_b12_tag}"]  # BEST12:
                _b12_row["score"] = _b12_row[f"score_{_b12_tag}"]  # BEST12:
                _b12_row["src"] = _b12_tag  # BEST12:
                _rec_idx = _b12_pick  # BEST12:
                _rec_row = _b12_row  # BEST12:
                _rec_tier = _b12_tier  # BEST12:
                _rec_tag = _b12_tag  # BEST12:
                pick = _b12_pick  # BEST12:
                sym = _b12_sym  # BEST12:
                row = _b12_row  # BEST12:
        if _dropped:
            return []
        e["picks"] += 1
        self._record(_rec_row, ts, _rec_tier, _rec_tag)
        if _rec_row["net"] is not None \
                and _rec_row["net"] > 0:
            self.bmr_main_run = 0
        else:
            self.bmr_main_run += 1
        # --- RR12 R007 RW-ADD (frozen in R007 SLATE.md,
        # carried verbatim): if the composed book's
        # running net in this ISO (year, week) is < 0
        # after the main pick, add ONE second pick: the
        # highest-score (row, source) pair on an
        # unblocked, non-main symbol whose own new-law
        # net at this slot is > 0. ---
        adds = []
        if row["net"] is not None:
            _iso = _dt.datetime.fromtimestamp(
                int(ts), _dt.timezone.utc).isocalendar()
            _wk = (_iso[0], _iso[1])
            _wnet = 0.0
            for _p in self.picks:
                if _p["net"] is None:
                    continue
                _pi = _dt.datetime.fromtimestamp(
                    int(_p["entry_s"]),
                    _dt.timezone.utc).isocalendar()
                if (_pi[0], _pi[1]) == _wk:
                    _wnet += float(_p["net"])
            if _wnet < 0:
                _cands = []
                for _i, _r in enumerate(rows):
                    if _i == pick or _r["sym"] == sym:
                        continue
                    if self.max_exit.get(
                            _r["sym"], -1) > ts:
                        continue
                    for _t in ("W", "A"):
                        _n = _r[f"net_{_t}"]
                        if _n is not None and _n > 0:
                            _cands.append((
                                -float(_r[f"score_{_t}"]),
                                SYM_IDX[_r["sym"]],
                                0 if _r["side"] > 0 else 1,
                                _i, _t))
                if _cands:
                    _cands.sort()
                    _i2, _t2 = _cands[0][3], _cands[0][4]
                    _r2 = rows[_i2]
                    _r2["dist"] = _r2[f"dist_{_t2}"]
                    _r2["exit"] = _r2[f"exit_{_t2}"]
                    _r2["net"] = _r2[f"net_{_t2}"]
                    _r2["score"] = _r2[f"score_{_t2}"]
                    _r2["src"] = _t2
                    self._record(_r2, ts, 4, _t2)
                    e["picks"] += 1
                    self.rw_adds = getattr(
                        self, "rw_adds", 0) + 1
                    adds = [_i2]
        return [_rec_idx] + adds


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


class _Form:
    """The slot stream settled through the U44-POOL
    union fill. Persisted: the fill state (blocking
    ledger, picks), the delivered ledger and the
    processed checks."""

    def __init__(self, path=None):
        self.path = path or _state_path()
        self.fill = FillState()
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
        if "fill" in d:
            self.fill.from_dict(d["fill"])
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
                       "fill": self.fill.to_dict(),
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
            m15_frames = fetch_cycle78m_m15_frames()
        m15_bars = {}
        for sym in SYMBOLS:
            b = _bars_from_frame(
                m15_frames.get(sym) if m15_frames else None)
            if b is not None:
                m15_bars[sym] = b
        self.fill.resolve_pending(m15_bars)
        era = "disc" if _dt.datetime.utcfromtimestamp(
            T).year <= 2023 else "audit"
        rows = _slot_rows(T, m15_bars)
        picks = self.fill.process_slot(T, era, rows)
        entry_candle = pd.Timestamp(
            _dt.datetime.utcfromtimestamp(T))
        out = []
        for p in picks:
            r = rows[p]
            dd = {"check": chk, "symbol": r["sym"],
                  "direction": "BUY" if r["side"] > 0
                  else "SELL",
                  "entry_candle": entry_candle,
                  "entry_time": entry_candle,
                  "entry_px": float(r["entry_px"]),
                  "tp_pips": 3.0 * FIXED_SL,  # RR 1:3 LAW, FIXED-SL
                  "sl_pips": FIXED_SL,
                  "exit_time": entry_candle
                  + pd.Timedelta(hours=MAX_HOLD),
                  "dist": float(r["dist"]),
                  "layer": r.get("src", "persym"),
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


def is_cycle78m_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLE78M_CHECK_HOURS and t.minute == 0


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
    """The delivered cycle78j stream."""
    return [dict(r) for r in _state().delivered]


def fetch_cycle78m_m15_frames(state=None):
    # 2026-11-16 app repair: fetch THIS system's own SYMBOLS
    # through the shared route. The previous delegation ended at
    # fetch_cycle89_m15_frames, which requests only the legacy
    # 15-symbol subset -- 13 of this system's symbols silently
    # received no M15 bars and could never fire.
    from core.cycle78_best import fetch_cycle78_m15_frames
    return fetch_cycle78_m15_frames(state=state, symbols=SYMBOLS)


def evaluate_cycle78m_signals(frames: dict,
                                check_time_utc,
                                m15_frames: dict | None
                                = None):
    return panel_entries(frames, check_time_utc,
                         m15_frames)


def select_cycle78m_entries(signals: pd.DataFrame,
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
    """Nearest-met candidate at a check. This design scores each
    symbol/side from two sources (W and A), each with its own
    per-symbol entry band; the measure is the better of the two
    sources' band progress, as a % (100 = inside that source's
    band; then the design's score/stack rules are what held it
    back). Falls back to the latest completed bar when the
    check bar cannot be read. None only when no candidate bar
    can be read at all."""
    try:
        chk = pd.Timestamp(check_time_utc)
        T = int(chk.timestamp())
        T -= T % 3600  # entries fire at H:00 UTC (as step())
        if m15_frames is None:
            m15_frames = fetch_cycle78m_m15_frames()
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
            for _tag, _eqs in (("W", EQUATIONS_W),
                               ("A", EQUATIONS_A)):
                _lo, _hi = BANDS[_eqs[r["sym"]]["band"]]
                _pct = _sb_band_pct(r["pos_adj"], _lo, _hi)
                _key = (_pct, float(r["score_" + _tag]))
                if best is None or _key > best[0]:
                    best = (_key, r, _pct, _tag)
        r, pct, tag = best[1], best[2], best[3]
        if pct >= 100.0:
            txt = ("inside its entry band (100%%, source %s) -- "
                   "held back by the design's score/stack rules, "
                   "not the band" % tag)
        else:
            txt = ("nearly met its entry band -- %.0f%% of the "
                   "way in (source %s; bar position vs its own "
                   "band)" % (pct, tag))
        return {"sym": r["sym"], "side": int(r["side"]),
                "entry_px": float(r["entry_px"]),
                "sl_pips": float(FIXED_SL),
                "near_pct": round(float(pct), 1),
                "near_text": txt, "bar_s": int(Tu),
                "fallback": bool(Tu != T)}
    except Exception:
        return None
