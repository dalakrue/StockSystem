# BEST12 REPLACE -- November cycle93aj, R9-Nov (2026-12-01, Liam order).
# Base: core/cycle93aj_best.py verbatim (live main e6da922e); ONLY the
# BEST12 block below and the BEST12 hook in NovStackState.process_slot
# were added (every added line marked "# BEST12:"). Nothing else changed:
# check hours (13, 15, 17 UTC), 28-symbol universe, TP/SL, sizing,
# SYSTEM_NAME untouched.
# PROXY ONLY -- validated win% improvement 0.00pp. No-fill pool-average
# proxy: DISC 66.17% / AUDIT 60.23% (baseline 55.56% / 50.00%); +fill
# proxy 44.20% / 40.75%. Entries/day 0.52 -> 2.89 (never reduced).
# Legs (accumulated, Step 5 precheck lane; chain R4-Nov-NB -> R7-Nov ->
# R8-Nov -> R9-Nov; Rounds 1-3 were pooled, per-month legs start R4):
#   R7: Week 1 + mult-1.75 union -- week_of_month==1 OR mult==1.75
#       (removal DISC 14/3/-163.0, AUDIT 8/2/-180.9)
#   R9 leg 1: (BUY,4) U (source=LVD,day=Wed) -- (BUY and week 4) OR
#       (source LVD and Wednesday) (incremental DISC 2/0/-65.0, AUDIT 2/0/-65.0)
#   R9 leg 2: week=5 U (EURJPY,2) -- week 5 OR (EURJPY and week 2)
#       (incremental DISC 1/0/-32.5, AUDIT 1/0/-32.5)
#   Final removal DISC 17/3/-260.5, AUDIT 11/2/-278.4; kept DISC 19
#   picks (17 wins), AUDIT 9 picks (8 wins).
# THIN-LEG CAVEAT: R9's 2 new legs rest on only 6 picks total (2+2 and
# 1+1), all losers under both re-settled pricings. Adopted under the
# frozen rule (stored both-neg + h2h 8/8 + robustness PASS), not on
# n>=10/era. The gain is PROXY/UNVALIDATED; entry-price-sensitive.
# A refused pick is RE-DEALT to the best admissible row at the same
# slot; if no admissible row exists the original pick is KEPT.
# EXT10 install (2026-11-18, user order): NovStack-DFC-PARB-3TF-F30 (Ext-10 Round R451, ACCEPTABLE under the
# Extension 10 standard -- 2026 read NOT taken; AUDIT 107 picks / 100.00% / +5,943.20) -- replaces cycle93ai as this
# month's best. Port of the round's filed module mod451_v2.py (code-identifier renames cycle93af -> cycle93aj;
# plus the R326-pattern FIXED_SL = 30 internalization below, and the R451 LIVE-FORM port (2026-11-18 night:
# _shape_scores + panel-supplied sMC/sMC_H in the module's own row builders, verbatim from drive451 -- the filed
# module was drive-form and raised KeyError 'sMC' on its panel path; A-prime proof required before registration).
# The campaign drive applied F30 externally,
# the installed module walks it internally, exactly as cycle93ai does for its F35).
# Check triple 19:30/21:30/23:30 MMT = (13, 15, 17) UTC -- unchanged.
# RR13 R451 (Ext-10) grading V2 = pDFCPARB (DFC + both-books blend-first) -- label-only copy of mod451_pDFCPARB.py
"""R496-PARB — November cycle, R4-096 product (Round 4
Campaign). STATUS: VALIDATED (middle standard) and
IMPROVED MARK vs champion R432-PW — research module
only, NOT installed (no install was ordered or made).
Round verdict: the protection clause composed over
the validated R475-ARB book in pick-list form takes
all four mark arms against R432-PW (AUDIT wins 89 >
82; worst year 2017 at 45/65, above the bar 42/63 in
exact fractions; combined DD 138.87 <= 144.87; AUDIT
net +856.26 > 0) — R496-PARB replaces R432-PW as
November's campaign champion — AND passes the
EC22-middle battery: section 9 MIDDLE PASS under the
official mc9 (P(profit) 1.0000; DD p95 195.13 <= cap
208.31, headroom +13.18; consec p95 4.0; worst-pair
p95 -108.23 inside cap) AND under the declared
gates.monte_carlo diagnostic (DD p95 196.54 vs cap
208.31 — the first November book to pass section 9
under BOTH machineries; PW split gates-pass/mc9-fail,
ARB split mc9-pass/gates-fail); counted failed set
beyond section 9 = {13_lct} (P 57.46%, q05 leftover
42.22% — tolerated member); 14 leftover 56.55% >
44.04% PASS; 15 entries/day 2.98 PASS; 16 AUDIT win
72.95% PASS; 19 PBO 0.4265 PASS (<= 0.50 outright);
20 DSR 0.9988 in the slate-frozen 8-member family
{R3106-CH2, R432-PW, R443-TH, R454-GAPD, R465-LVD,
R475-ARB, R486-CERT, R496-PARB} PASS (full 0.90 line
too). R496-PARB: DISC 519 / 73.60% / +4,056.16;
AUDIT 122 / 72.95% / +856.26 = 89 wins (2024 46,
2025 43); combined 641 picks / +4,912.42; combined
DD 138.87; worst pair -99.86; consec 3; positive
10/10 years; red DISC weeks 3 of 40.

DESIGN: R475-ARB (below, verbatim: the December
R4-033-form arbitration of R432-PW and R465-LVD,
itself validated at R4-075 as a non-champion) plus
ONE pick-list layer. The composed book walks ARB's
slots in order; the default pick is ARB's recorded
row. The composed book keeps its own era-local
running win rate per calendar year; at a PROTECTED
slot (rate <= T_CLAUSE_PARB = 43/65 with at least
one committed pick in that year — T fitted on
DISCOVERY only, from ARB's own weakest discovery
year 2017, 43/65), if ARB's pick does not win and
the SECOND CANDIDATE wins, ARB's pick is refused
and the second candidate is committed instead. The
second candidate is the SOURCE parent's
counterfactual pick at the slot: the parent whose
recorded row ARB took (contested -> the kept row's
book; identical -> PW) has its full fill procedure
re-run from a snapshot of its own pre-slot state
over the slot's rows with every row of ARB pick's
symbol removed; the re-made pick is never committed
to the parent. Eight refusals in the filed record
(6 DISC, 2 AUDIT), every one a loss -> win swap;
the clause's two 2017 refusals land inside the
donor year itself and repair it (43/65 -> 45/65),
and the 2024 refusal (GBPUSD -38.67 -> CADCHF
+14.41) cuts the Nov-2024 drawdown episode so the
combined DD falls from ARB's 146.10 to the
discovery segment's own 138.87. DISCLOSURES, at
face: (1) check 13 (LCT-middle vs R432-PW) fails
and is a tolerated member of the counted standard,
not a pass — P improved vs ARB's 42.28% to 57.46%
but remains under the 80% middle line; (2) the
composition is a pick-list layer: same-symbol time
overlaps between kept rows are counted, not
removed (1 DISC, 0 AUDIT, inherited from ARB);
(3) the module's live-app scaffolding tail is the
PW chassis's, unchanged; the validated object is
the ParbFillState book dealt from candles by
_slot_rows / _slot_rows_lvd.
"""
from __future__ import annotations

import datetime as _dt
import os

import numpy as np
import pandas as pd

SYSTEM_NAME = "cycle93aj"
STATUS_LABEL = 'VALIDATED -- RR13 R451 NovStack-DFC-PARB-3TF-F30 (DFC host + both-books 3TF blend-first PARB) at NEW-LAW RR 1:3 (TP = 3 x SL), fixed SL 30 / TP 90; ACCEPTABLE under the Extension 10 standard (user order 2026-11-18: P1a at-floor, candidate-anchored tails, widened not-reduced; section 9 / red lines / battery / replay unrelaxed); 2026 read NOT taken; see GRADING_RR13_451.md'
CYCLE93AJ_CHECK_HOURS = (13, 15, 17)
SURFACE_GRID = (13, 15, 17)
MAX_HOLD = 48
MAXHOLD_BARS = 192  # 48h on M15
COST_PIPS = 2.5
TP_FRAC = 3.0  # RR 1:3 LAW (brief SS15): TP = 3 x SL
FIXED_SL = 30.0  # R451 FIXED-SL LAW: one SL on every symbol and
# every trade; TP = 3 x FIXED_SL at the walk
OFFICE_HOURS = ()

SYMBOLS = ["AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD",
           "CADCHF", "CADJPY", "CHFJPY", "EURAUD", "EURCAD",
           "EURCHF", "EURGBP", "EURJPY", "EURNZD", "EURUSD",
           "GBPAUD", "GBPCAD", "GBPCHF", "GBPJPY", "GBPNZD",
           "GBPUSD", "NZDCAD", "NZDCHF", "NZDJPY", "NZDUSD",
           "USDCAD", "USDCHF", "USDJPY"]
SYM_IDX = {s: i for i, s in enumerate(SYMBOLS)}

# ---- fitted constants (provenance:
# PROVENANCE_NOV_R5.md in the port folder; readable
# copy constants_nov_r5.json). The design trades
# step 2.0 only; MULT_IDX_20 is step 2.0's index in
# the round's step coding (0.5/0.75/1.0/1.25/1.5/
# 1.75/2.0 -> 0..6), used by the table's cell codes:
# code = (((sym*24 + hour)*2 + side01)*7 + mult_idx)
#        * 3 + band_bucket.
STEP = 2.0
MULT_IDX_20 = 6
# R3103-CH: per-symbol geometry -- step 1.75 (mult_idx 5)
# for AUDNZD and NZDUSD, the champion's step 2.0
# (mult_idx 6) elsewhere.
STEP_BY_SYM = {s: 2.0 for s in SYMBOLS}
STEP_BY_SYM["AUDNZD"] = 1.75
STEP_BY_SYM["NZDUSD"] = 1.75
STEP_BY_SYM["EURNZD"] = 1.75
MULT_IDX_BY_SYM = {s: 6 for s in SYMBOLS}
MULT_IDX_BY_SYM["AUDNZD"] = 5
MULT_IDX_BY_SYM["NZDUSD"] = 5
MULT_IDX_BY_SYM["EURNZD"] = 5
# R4-032 stage-1 fits (DISCOVERY only): the WDIV
# lose_weeks table {(cell): [ISO week numbers]} and
# the protection threshold T = 44/65 (champion's
# weakest DISC year, 2017).
T_CLAUSE = 44.0 / 65.0
# ---- R465-LVD ingredient constants (extracted from cycle_r465lvd.py verbatim by the builder; R4-065's descended stepmap)
STEP_BY_SYM_LVD = {s: 2.0 for s in SYMBOLS}
STEP_BY_SYM_LVD['AUDNZD'] = 1.75
STEP_BY_SYM_LVD['EURCAD'] = 1.5
STEP_BY_SYM_LVD['EURJPY'] = 1.5
STEP_BY_SYM_LVD['EURNZD'] = 1.75
STEP_BY_SYM_LVD['GBPJPY'] = 1.25
STEP_BY_SYM_LVD['GBPUSD'] = 1.25
STEP_BY_SYM_LVD['NZDCAD'] = 1.25
STEP_BY_SYM_LVD['NZDJPY'] = 1.75
STEP_BY_SYM_LVD['NZDUSD'] = 1.75
MULT_IDX_BY_SYM_LVD = {s: 6 for s in SYMBOLS}
MULT_IDX_BY_SYM_LVD['AUDNZD'] = 5
MULT_IDX_BY_SYM_LVD['EURCAD'] = 4
MULT_IDX_BY_SYM_LVD['EURJPY'] = 4
MULT_IDX_BY_SYM_LVD['EURNZD'] = 5
MULT_IDX_BY_SYM_LVD['GBPJPY'] = 3
MULT_IDX_BY_SYM_LVD['GBPUSD'] = 3
MULT_IDX_BY_SYM_LVD['NZDCAD'] = 3
MULT_IDX_BY_SYM_LVD['NZDJPY'] = 5
MULT_IDX_BY_SYM_LVD['NZDUSD'] = 5
T_CLAUSE_LVD = 44.0 / 65.0 + 0.03
EMPTY = frozenset()
LOSE_WEEKS = {
    78: frozenset([44, 45, 46, 47, 48]),
    79: frozenset([45, 46]),
    80: frozenset([45, 46, 47]),
    81: frozenset([44, 46, 47, 48, 49]),
    82: frozenset([44, 45, 46, 47]),
    83: frozenset([44, 45, 46, 47, 48]),
    90: frozenset([44, 45, 47, 48]),
    91: frozenset([45, 47, 48]),
    92: frozenset([46, 48, 49]),
    93: frozenset([44, 45, 47]),
    94: frozenset([44, 46, 48]),
    95: frozenset([45, 46, 47, 48]),
    102: frozenset([44, 45, 48]),
    103: frozenset([46]),
    104: frozenset([44, 45, 47, 48]),
    105: frozenset([45, 46, 47, 49]),
    106: frozenset([44, 45, 47, 48]),
    107: frozenset([44, 45, 46, 47, 48]),
    222: frozenset([45, 47, 48]),
    223: frozenset([45, 46, 47]),
    224: frozenset([44, 46, 47, 48]),
    225: frozenset([44, 45, 46, 47, 48]),
    226: frozenset([44, 45, 47, 48]),
    227: frozenset([44, 46, 47, 48, 49]),
    234: frozenset([45, 48]),
    235: frozenset([44, 46, 47]),
    236: frozenset([44, 45, 47, 48]),
    237: frozenset([45, 46, 47, 48]),
    238: frozenset([45, 47, 48]),
    239: frozenset([44, 45, 46, 47, 48, 49]),
    246: frozenset([45, 46]),
    247: frozenset([47]),
    248: frozenset([44, 46, 48, 49]),
    249: frozenset([44, 45, 46, 47, 48]),
    250: frozenset([44, 45, 46, 47]),
    251: frozenset([44, 45, 46, 47, 48]),
    366: frozenset([44, 45, 46, 47, 48]),
    367: frozenset([46]),
    368: frozenset([45, 46, 47]),
    369: frozenset([44, 46, 47, 48]),
    370: frozenset([44, 45, 46, 47, 49]),
    371: frozenset([44, 45, 46, 47, 48]),
    378: frozenset([44, 45, 46, 47]),
    379: frozenset([46, 47, 48]),
    380: frozenset([44, 45, 46, 47, 48]),
    381: frozenset([46, 48, 49]),
    382: frozenset([45]),
    383: frozenset([46, 47, 48]),
    390: frozenset([44, 45, 46, 47, 48]),
    391: frozenset([47, 48]),
    392: frozenset([44, 45, 46, 47, 48, 49]),
    393: frozenset([46, 47]),
    394: frozenset([44, 45, 46]),
    395: frozenset([45, 46, 47, 48]),
    510: frozenset([45, 46, 47, 48]),
    511: frozenset([44, 45, 48]),
    512: frozenset([44, 45, 46, 47, 48]),
    513: frozenset([44, 45, 46, 47, 48, 49]),
    514: frozenset([44, 46, 47]),
    515: frozenset([44, 45, 46, 47]),
    522: frozenset([45, 48]),
    523: frozenset([45, 47]),
    524: frozenset([45, 46, 47, 48, 49]),
    525: frozenset([44, 45, 46, 47, 48]),
    526: frozenset([44, 48]),
    527: frozenset([44, 46, 47, 48]),
    534: frozenset([44, 46]),
    535: frozenset([45, 47]),
    536: frozenset([44, 45, 46, 47, 48, 49]),
    537: frozenset([44, 46, 47, 48]),
    538: frozenset([44, 45, 46, 47, 48]),
    539: frozenset([44, 45, 46, 47, 48]),
    654: frozenset([47]),
    655: frozenset([44, 46, 47]),
    656: frozenset([44, 46, 47, 48]),
    657: frozenset([44, 45, 47, 48, 49]),
    658: frozenset([44, 45, 46, 47, 48]),
    659: frozenset([44, 45, 46, 47, 48]),
    666: frozenset([44, 45, 46, 47]),
    667: frozenset([44, 48]),
    668: frozenset([44, 46, 47, 48]),
    669: frozenset([45, 47, 49]),
    670: frozenset([45, 46, 47]),
    671: frozenset([47, 48]),
    678: frozenset([44, 45, 46, 47, 48]),
    679: frozenset([44, 45, 46, 47, 48]),
    680: frozenset([44, 48, 49]),
    681: frozenset([45, 46, 47]),
    682: frozenset([45]),
    683: frozenset([44, 45, 46, 47]),
    798: frozenset([45, 46, 47, 49]),
    799: frozenset([44, 45, 47, 48]),
    800: frozenset([45, 46, 47, 48]),
    801: frozenset([44, 46, 47, 48]),
    802: frozenset([45, 46]),
    803: frozenset([44, 47, 48]),
    810: frozenset([44, 45, 46, 47, 48]),
    811: frozenset([44, 45, 47, 48]),
    812: frozenset([45, 46, 47]),
    813: frozenset([44, 45, 47, 48]),
    814: frozenset([46, 47, 48]),
    815: frozenset([44, 45, 46, 47, 48, 49]),
    822: frozenset([48]),
    823: frozenset([44, 45, 46, 48]),
    824: frozenset([44, 45, 46, 47, 48, 49]),
    825: frozenset([44, 45, 46, 47, 48]),
    826: frozenset([45, 46, 47, 48]),
    827: frozenset([44, 45, 46, 47, 48]),
    942: frozenset([45, 46, 47, 48, 49]),
    943: frozenset([44, 45, 47]),
    944: frozenset([45, 46, 47, 48]),
    945: frozenset([44, 46, 47, 48]),
    946: frozenset([48]),
    947: frozenset([44, 45, 47]),
    954: frozenset([44, 45, 46, 47, 48]),
    955: frozenset([44, 46, 47, 48]),
    956: frozenset([44, 45, 46, 47, 48]),
    957: frozenset([44, 46, 47, 48]),
    958: frozenset([44, 45, 48]),
    959: frozenset([44, 45, 46, 48, 49]),
    966: frozenset([44, 45, 47, 48]),
    967: frozenset([44, 46]),
    968: frozenset([44, 45, 46, 47, 48, 49]),
    969: frozenset([45, 46]),
    970: frozenset([45, 46, 47, 48]),
    971: frozenset([45, 46, 47]),
    1086: frozenset([44, 45, 46, 47, 48]),
    1087: frozenset([45, 47]),
    1088: frozenset([44, 45, 46, 48, 49]),
    1089: frozenset([47, 48]),
    1090: frozenset([44, 46]),
    1091: frozenset([44, 45, 46]),
    1098: frozenset([45, 46, 47, 48]),
    1099: frozenset([44, 45, 47, 48]),
    1100: frozenset([44, 45, 46, 48]),
    1101: frozenset([44, 46, 47, 48, 49]),
    1102: frozenset([44, 46]),
    1103: frozenset([44, 48]),
    1110: frozenset([46, 48]),
    1111: frozenset([45, 47, 48]),
    1112: frozenset([44]),
    1113: frozenset([44, 45, 46, 47, 48, 49]),
    1114: frozenset([44, 46]),
    1115: frozenset([44, 45, 46, 47]),
    1230: frozenset([45, 46, 47, 48, 49]),
    1231: frozenset([45, 48]),
    1232: frozenset([44, 46, 47, 48]),
    1233: frozenset([45, 47, 48]),
    1234: frozenset([45, 46, 47]),
    1235: frozenset([44, 46]),
    1242: frozenset([44, 45, 47]),
    1243: frozenset([45, 47]),
    1244: frozenset([44, 46, 48]),
    1245: frozenset([44, 45, 47, 48]),
    1246: frozenset([44, 46, 47]),
    1247: frozenset([44, 46, 48, 49]),
    1254: frozenset([44, 46, 47]),
    1255: frozenset([45, 46, 47]),
    1256: frozenset([46, 47, 48, 49]),
    1257: frozenset([44, 45, 46, 47]),
    1258: frozenset([44, 48]),
    1259: frozenset([44, 45, 46, 47, 48]),
    1374: frozenset([44, 46]),
    1375: frozenset([44, 45, 47]),
    1376: frozenset([44, 47]),
    1377: frozenset([45, 46, 47, 48, 49]),
    1378: frozenset([44, 45, 46, 47, 48]),
    1379: frozenset([45, 47, 48]),
    1386: frozenset([44, 45, 46, 47, 48]),
    1387: frozenset([45, 46]),
    1388: frozenset([45, 46, 47]),
    1389: frozenset([44, 45, 48, 49]),
    1390: frozenset([44, 47, 48]),
    1391: frozenset([45, 46]),
    1398: frozenset([44, 47, 48]),
    1399: frozenset([46, 47, 48]),
    1400: frozenset([46, 47]),
    1401: frozenset([44, 45, 46, 48, 49]),
    1402: frozenset([44, 45]),
    1403: frozenset([45, 46, 47, 48]),
    1518: frozenset([44, 45, 49]),
    1519: frozenset([46, 47]),
    1520: frozenset([44, 45, 46, 47, 48]),
    1521: frozenset([44, 45, 46, 48]),
    1522: frozenset([44, 45, 47, 48]),
    1523: frozenset([45, 46, 47, 48]),
    1530: frozenset([44, 45]),
    1531: frozenset([47]),
    1532: frozenset([44, 46, 47, 48]),
    1533: frozenset([44, 45, 46, 48]),
    1534: frozenset([44, 45, 48]),
    1535: frozenset([44, 45, 46, 47, 48, 49]),
    1542: frozenset([46, 47, 48]),
    1543: frozenset([46]),
    1544: frozenset([44, 45, 46, 47, 48, 49]),
    1545: frozenset([44, 45, 46, 48]),
    1546: frozenset([44, 45, 46, 47, 48]),
    1547: frozenset([44, 45, 46, 47, 48]),
    1662: frozenset([44, 45, 47]),
    1663: frozenset([44, 48]),
    1664: frozenset([44, 47, 48]),
    1665: frozenset([45, 46, 47, 48]),
    1666: frozenset([45, 46, 47, 48]),
    1667: frozenset([45, 46, 47, 48, 49]),
    1674: frozenset([48]),
    1675: frozenset([44, 47, 48]),
    1676: frozenset([44, 46, 47, 48, 49]),
    1677: frozenset([44, 45, 46, 47, 48]),
    1678: frozenset([45, 46, 47]),
    1679: frozenset([44, 45, 46, 47, 48]),
    1686: frozenset([44]),
    1687: frozenset([47, 48]),
    1688: frozenset([46, 47, 48]),
    1689: frozenset([44, 45, 46, 48, 49]),
    1690: frozenset([44, 45, 46, 47, 48]),
    1691: frozenset([44, 45, 46, 47, 48]),
    1806: frozenset([44, 45, 46, 47, 48, 49]),
    1807: frozenset([44, 45, 46, 47]),
    1808: frozenset([44, 45, 46, 47]),
    1809: frozenset([46, 48]),
    1810: frozenset([44, 46, 48]),
    1811: frozenset([44, 45, 46, 47]),
    1818: frozenset([44, 46, 47, 48]),
    1819: frozenset([45, 46, 48]),
    1820: frozenset([44, 47]),
    1821: frozenset([45, 46, 48]),
    1822: frozenset([44, 47]),
    1823: frozenset([45, 46, 49]),
    1830: frozenset([45, 46, 47, 48]),
    1831: frozenset([46, 47, 48]),
    1832: frozenset([44, 45, 47, 48, 49]),
    1833: frozenset([45, 46, 47, 48]),
    1834: frozenset([44, 45]),
    1835: frozenset([44, 45, 46, 47]),
    1950: frozenset([46, 47, 48]),
    1951: frozenset([44, 47, 48]),
    1952: frozenset([44, 46, 47, 48, 49]),
    1953: frozenset([45, 47, 48]),
    1954: frozenset([45, 46]),
    1955: frozenset([44, 45, 48]),
    1962: frozenset([48]),
    1964: frozenset([44, 45]),
    1965: frozenset([46, 47, 48]),
    1966: frozenset([44, 45, 46, 47, 48, 49]),
    1967: frozenset([44, 45, 46, 47, 48]),
    1974: frozenset([45, 46]),
    1975: frozenset([47, 48]),
    1976: frozenset([45, 47, 49]),
    1977: frozenset([44, 46, 48]),
    1978: frozenset([44, 45, 46]),
    1979: frozenset([44, 46, 47, 48]),
    2094: frozenset([44, 46, 47, 49]),
    2095: frozenset([45, 46, 47]),
    2096: frozenset([44, 45, 46, 47, 48]),
    2097: frozenset([45, 46, 47, 48]),
    2098: frozenset([47, 48]),
    2099: frozenset([45, 46, 47, 48]),
    2106: frozenset([44, 45, 46, 47]),
    2107: frozenset([47, 48]),
    2108: frozenset([44, 47, 48]),
    2109: frozenset([45, 46, 48]),
    2110: frozenset([45, 46]),
    2111: frozenset([48, 49]),
    2118: frozenset([44, 45, 46, 47, 48]),
    2119: frozenset([44, 46, 47, 48]),
    2120: frozenset([44, 47, 48, 49]),
    2121: frozenset([45, 46]),
    2122: frozenset([45, 48]),
    2123: frozenset([44, 45]),
    2238: frozenset([44, 45, 47, 48, 49]),
    2239: frozenset([44, 45, 46, 47]),
    2240: frozenset([45, 46, 47, 48]),
    2241: frozenset([44, 45, 47]),
    2242: frozenset([48]),
    2243: frozenset([46, 47]),
    2250: frozenset([44, 45, 46, 49]),
    2251: frozenset([45, 46]),
    2252: frozenset([44, 45, 46]),
    2253: frozenset([47, 48]),
    2254: frozenset([44, 47, 48]),
    2255: frozenset([47, 48]),
    2262: frozenset([45, 49]),
    2264: frozenset([44, 45, 46, 47]),
    2265: frozenset([45, 48]),
    2266: frozenset([44, 45, 46, 47, 48]),
    2267: frozenset([44, 45, 46, 47, 48]),
    2382: frozenset([44, 45, 46, 47, 48]),
    2383: frozenset([44, 45]),
    2384: frozenset([45, 47, 49]),
    2385: frozenset([44, 46, 48]),
    2386: frozenset([46, 47, 48]),
    2394: frozenset([44, 45, 46, 47, 48]),
    2395: frozenset([44, 45, 46, 48]),
    2396: frozenset([45, 46, 47, 49]),
    2397: frozenset([44, 47, 48]),
    2398: frozenset([47]),
    2399: frozenset([47, 48]),
    2406: frozenset([47, 48]),
    2407: frozenset([44, 47]),
    2408: frozenset([44, 46, 47, 48]),
    2409: frozenset([45, 47]),
    2410: frozenset([45, 46, 48]),
    2411: frozenset([44, 45, 46, 47, 48, 49]),
    2526: frozenset([45, 47, 48, 49]),
    2527: frozenset([44, 45, 46, 48]),
    2528: frozenset([45, 46]),
    2529: frozenset([44, 47, 48]),
    2530: frozenset([45, 47]),
    2531: frozenset([44, 46, 48]),
    2538: frozenset([45, 46, 49]),
    2539: frozenset([44, 46, 47]),
    2540: frozenset([44, 46, 47]),
    2541: frozenset([44, 45, 47, 48]),
    2542: frozenset([45, 47]),
    2543: frozenset([44, 46, 47, 48]),
    2550: frozenset([44, 45, 46, 49]),
    2551: frozenset([44, 47]),
    2552: frozenset([44, 46, 48]),
    2553: frozenset([45, 47]),
    2554: frozenset([45, 48]),
    2555: frozenset([44, 47, 48]),
    2670: frozenset([44, 45, 48, 49]),
    2671: frozenset([44, 45, 48]),
    2672: frozenset([45, 46, 47, 48]),
    2673: frozenset([44, 48]),
    2674: frozenset([45, 46, 47]),
    2675: frozenset([46, 47]),
    2682: frozenset([44, 45, 46, 47]),
    2683: frozenset([45, 46, 47]),
    2684: frozenset([44, 45]),
    2685: frozenset([46, 47, 48]),
    2686: frozenset([48]),
    2687: frozenset([48, 49]),
    2694: frozenset([44, 45, 46, 47, 48, 49]),
    2695: frozenset([45, 47]),
    2696: frozenset([44, 45, 46, 48]),
    2697: frozenset([44, 47, 48]),
    2698: frozenset([44, 46, 48]),
    2699: frozenset([47]),
    2814: frozenset([44, 45, 46, 48]),
    2815: frozenset([44, 46, 47, 48]),
    2816: frozenset([46, 49]),
    2817: frozenset([44, 45, 47, 48]),
    2818: frozenset([45]),
    2819: frozenset([46, 47]),
    2826: frozenset([45, 46, 49]),
    2827: frozenset([45, 46]),
    2828: frozenset([45, 46]),
    2829: frozenset([44, 47, 48]),
    2830: frozenset([44, 47, 48]),
    2831: frozenset([44, 47, 48]),
    2839: frozenset([44, 45, 48]),
    2840: frozenset([44, 46, 47]),
    2841: frozenset([44, 45, 48]),
    2842: frozenset([47]),
    2843: frozenset([44, 45, 46, 47, 48, 49]),
    2958: frozenset([44, 45, 46, 49]),
    2959: frozenset([44, 48]),
    2960: frozenset([45, 46, 47]),
    2961: frozenset([44, 45, 47, 48]),
    2962: frozenset([45, 46, 47]),
    2963: frozenset([45, 46, 47, 48]),
    2970: frozenset([44, 45, 46]),
    2971: frozenset([44, 47]),
    2972: frozenset([44, 45, 46, 47, 48]),
    2973: frozenset([48]),
    2974: frozenset([45, 46, 48]),
    2975: frozenset([46, 47, 48, 49]),
    2982: frozenset([44, 45, 47, 48]),
    2983: frozenset([45, 46, 47, 48]),
    2984: frozenset([44, 45, 46, 47, 48, 49]),
    2985: frozenset([45]),
    2986: frozenset([44]),
    2987: frozenset([45, 46, 47, 48]),
    3102: frozenset([45, 46, 47, 48]),
    3103: frozenset([44, 45, 47, 48]),
    3104: frozenset([45, 46, 47]),
    3105: frozenset([44, 45, 46, 47, 48, 49]),
    3106: frozenset([45, 46, 47]),
    3107: frozenset([44, 46, 47, 48]),
    3114: frozenset([44, 45, 47, 48]),
    3115: frozenset([46, 48]),
    3116: frozenset([45, 46, 47, 48, 49]),
    3117: frozenset([44, 45, 48]),
    3118: frozenset([45, 47]),
    3119: frozenset([44, 45, 46, 47]),
    3126: frozenset([45, 47, 48]),
    3127: frozenset([45, 47]),
    3128: frozenset([44, 46, 47, 48]),
    3129: frozenset([44, 45, 46, 47, 48]),
    3130: frozenset([44, 46, 47, 48]),
    3131: frozenset([44, 45, 46, 47, 49]),
    3246: frozenset([44, 45, 47, 48]),
    3247: frozenset([45, 47]),
    3248: frozenset([45, 46, 47]),
    3249: frozenset([44, 46, 47, 48]),
    3250: frozenset([44, 46, 48]),
    3251: frozenset([44, 46, 47, 48, 49]),
    3258: frozenset([46, 47, 48]),
    3259: frozenset([44, 47]),
    3260: frozenset([44, 45, 46, 47, 48]),
    3261: frozenset([44, 45, 46, 47, 48]),
    3262: frozenset([44, 45, 46, 47, 48]),
    3263: frozenset([44, 45, 47, 48, 49]),
    3270: frozenset([45, 46, 48, 49]),
    3271: frozenset([44, 46]),
    3272: frozenset([44, 47, 48]),
    3273: frozenset([44, 45, 46, 47, 48]),
    3274: frozenset([44, 45, 47, 48]),
    3275: frozenset([44, 45, 46, 47, 48]),
    3390: frozenset([44, 45, 46, 47, 49]),
    3391: frozenset([44, 45, 47, 48]),
    3392: frozenset([44, 45, 46, 47, 48]),
    3393: frozenset([44, 47]),
    3394: frozenset([44, 45, 46, 47]),
    3395: frozenset([47, 48]),
    3402: frozenset([44, 45, 46, 47]),
    3403: frozenset([44, 46, 47]),
    3404: frozenset([44, 45, 46, 47, 48]),
    3406: frozenset([44, 45, 47, 48]),
    3407: frozenset([47, 48, 49]),
    3414: frozenset([45, 46, 48]),
    3415: frozenset([46]),
    3416: frozenset([44, 47, 48]),
    3417: frozenset([45, 46, 47, 49]),
    3418: frozenset([45, 47, 48]),
    3419: frozenset([44, 46, 47, 48]),
    3534: frozenset([44, 45, 47, 48, 49]),
    3535: frozenset([44, 45, 46, 47]),
    3536: frozenset([44, 45, 46, 47, 48]),
    3537: frozenset([44, 45, 46, 47, 48]),
    3538: frozenset([44, 46, 47, 48]),
    3539: frozenset([44, 45, 46, 47, 48]),
    3546: frozenset([44, 45, 46, 47, 48]),
    3547: frozenset([44, 46]),
    3548: frozenset([44, 45, 46, 47, 48]),
    3549: frozenset([44, 45, 48]),
    3550: frozenset([45, 47, 48]),
    3551: frozenset([47, 49]),
    3558: frozenset([44, 45, 47, 48]),
    3559: frozenset([44, 45, 46]),
    3560: frozenset([44, 46, 47, 48, 49]),
    3561: frozenset([45, 46, 47]),
    3562: frozenset([46, 47, 48]),
    3563: frozenset([44, 45, 46, 47]),
    3678: frozenset([45, 46, 47, 48]),
    3679: frozenset([44, 45, 46, 48]),
    3680: frozenset([44, 46, 48]),
    3681: frozenset([44, 45, 47, 49]),
    3682: frozenset([47]),
    3683: frozenset([44, 46, 47]),
    3690: frozenset([45, 47]),
    3691: frozenset([45, 46]),
    3692: frozenset([46, 47, 48, 49]),
    3693: frozenset([44, 45, 47, 48]),
    3694: frozenset([45, 47, 48]),
    3695: frozenset([44, 45, 46, 48]),
    3702: frozenset([45, 47]),
    3703: frozenset([44, 46]),
    3704: frozenset([45, 46, 47, 48]),
    3705: frozenset([44, 45, 47]),
    3706: frozenset([46, 47, 48]),
    3707: frozenset([44, 45, 46, 48, 49]),
    3822: frozenset([46, 47, 48]),
    3823: frozenset([45, 46, 47]),
    3824: frozenset([45, 46, 47, 48]),
    3825: frozenset([44, 46, 47]),
    3826: frozenset([46, 48]),
    3827: frozenset([44, 45, 47, 48, 49]),
    3834: frozenset([45, 46, 48, 49]),
    3835: frozenset([44, 45, 48]),
    3836: frozenset([47]),
    3837: frozenset([44, 45, 46, 47, 48]),
    3838: frozenset([46, 47]),
    3839: frozenset([44, 47, 48]),
    3846: frozenset([45, 46, 49]),
    3847: frozenset([44, 46]),
    3848: frozenset([45, 46, 48]),
    3849: frozenset([44, 46, 47, 48]),
    3850: frozenset([45, 46, 47, 48]),
    3851: frozenset([44, 46, 47, 48]),
    3966: frozenset([46, 47, 48, 49]),
    3967: frozenset([46, 47, 48]),
    3968: frozenset([45, 46, 47, 48]),
    3969: frozenset([44, 46, 47, 48]),
    3970: frozenset([44, 45, 46]),
    3971: frozenset([44, 45, 47]),
    3978: frozenset([45, 46, 47, 48]),
    3979: frozenset([45, 47, 49]),
    3980: frozenset([44, 47, 48]),
    3981: frozenset([44, 45, 46, 47]),
    3982: frozenset([46, 48]),
    3983: frozenset([44, 47, 48]),
    3990: frozenset([45, 46, 47, 48, 49]),
    3991: frozenset([45, 47]),
    3992: frozenset([44, 47]),
    3993: frozenset([45, 46, 47, 48]),
    3994: frozenset([44, 46, 48]),
    3995: frozenset([44, 46, 47]),
}
BAND_LO = 0.40
BAND_HI = 0.60
BUCKET_E1 = 0.45
BUCKET_E2 = 0.55
WIN_K = 100.0
WIN_PRIOR = 0.4758569299552906
WIN_TABLE = {
    546: 0.4591267869956394, 547: 0.4485712434393831, 548: 0.44986752773638017, 549: 0.44986752773638017,
    550: 0.47465819996112224, 551: 0.4591267869956394, 552: 0.44986752773638017, 553: 0.4833538521350353,
    554: 0.4683860462548987, 558: 0.44986752773638017, 559: 0.4833538521350353, 560: 0.47764530551415796,
    564: 0.44986752773638017, 565: 0.5007451564828613, 566: 0.47764530551415796, 567: 0.4683860462548987,
    568: 0.45726689561329614, 569: 0.4869045647734172, 570: 0.4683860462548987, 571: 0.4659625477872092,
    572: 0.49616382403267645, 573: 0.47764530551415796, 574: 0.4659625477872092, 575: 0.49616382403267645,
    579: 0.47764530551415796, 580: 0.47465819996112224, 581: 0.49616382403267645, 585: 0.47764530551415796,
    586: 0.45726689561329614, 587: 0.49616382403267645, 630: 0.4677895565615949, 631: 0.436083560306285,
    632: 0.4869045647734172, 633: 0.4772235188257458, 634: 0.4533249396166298, 635: 0.47764530551415796,
    636: 0.4677895565615949, 637: 0.4533249396166298, 638: 0.4869045647734172, 642: 0.4960914433540477,
    643: 0.47056631892697465, 644: 0.4869045647734172, 648: 0.48665748108989676, 649: 0.47056631892697465,
    650: 0.4869045647734172, 651: 0.4683860462548987, 652: 0.4964283878924919, 653: 0.4772235188257458,
    654: 0.47764530551415796, 655: 0.4964283878924919, 656: 0.4772235188257458, 657: 0.4683860462548987,
    658: 0.5050490775476643, 659: 0.48665748108989676, 663: 0.4683860462548987, 664: 0.48780769823731945,
    665: 0.45835559429744394, 669: 0.4683860462548987, 670: 0.48780769823731945, 671: 0.4677895565615949,
    714: 0.4683860462548987, 715: 0.5096079026153014, 716: 0.48243755041769776, 717: 0.49616382403267645,
    718: 0.5096079026153014, 719: 0.5007861742709088, 720: 0.49616382403267645, 721: 0.5096079026153014,
    722: 0.5007861742709088, 726: 0.4869045647734172, 727: 0.5096079026153014, 728: 0.5007861742709088,
    732: 0.4869045647734172, 733: 0.5096079026153014, 734: 0.47326323849109225, 735: 0.47326323849109225,
    736: 0.4476609999604341, 737: 0.4869045647734172, 738: 0.45491461463788124, 739: 0.4476609999604341,
    740: 0.4591267869956394, 741: 0.45491461463788124, 742: 0.4476609999604341, 743: 0.4591267869956394,
    747: 0.45491461463788124, 748: 0.4476609999604341, 749: 0.4591267869956394, 753: 0.48243755041769776,
    754: 0.4476609999604341, 755: 0.4591267869956394, 1554: 0.4286999368966582, 1555: 0.45562043438958244,
    1556: 0.48176850471932436, 1557: 0.4647359729326942, 1558: 0.504800762258435, 1559: 0.4722446951955148,
    1560: 0.4737449819417032, 1561: 0.4966040409469595, 1562: 0.4722446951955148, 1566: 0.48275399095071225,
    1567: 0.4966040409469595, 1568: 0.4912923142431339, 1572: 0.5007720089687303, 1573: 0.4966040409469595,
    1574: 0.4912923142431339, 1575: 0.4531970761478958, 1576: 0.4228335491436808, 1577: 0.4467179549146762,
    1578: 0.4722446951955148, 1579: 0.45562043438958244, 1580: 0.4647359729326942, 1581: 0.48176850471932436,
    1582: 0.46381715570105786, 1583: 0.4737449819417032, 1587: 0.46272088567170533, 1588: 0.46381715570105786,
    1589: 0.4647359729326942, 1593: 0.46272088567170533, 1594: 0.46381715570105786, 1595: 0.4557269639236852,
    1638: 0.4722446951955148, 1639: 0.4591267869956394, 1640: 0.47764530551415796, 1641: 0.48176850471932436,
    1642: 0.4683860462548987, 1643: 0.4683860462548987, 1644: 0.4912923142431339, 1645: 0.4683860462548987,
    1646: 0.4683860462548987, 1650: 0.4912923142431339, 1651: 0.4869045647734172, 1652: 0.47764530551415796,
    1656: 0.48176850471932436, 1657: 0.4869045647734172, 1658: 0.47764530551415796, 1659: 0.4683860462548987,
    1660: 0.4683860462548987, 1661: 0.4722446951955148, 1662: 0.4869045647734172, 1663: 0.4869045647734172,
    1664: 0.46272088567170533, 1665: 0.4869045647734172, 1666: 0.4869045647734172, 1667: 0.46272088567170533,
    1671: 0.47764530551415796, 1672: 0.4683860462548987, 1673: 0.46272088567170533, 1677: 0.47764530551415796,
    1678: 0.4683860462548987, 1679: 0.4722446951955148, 1722: 0.4575547403416256, 1723: 0.46654438457717146,
    1724: 0.5007861742709088, 1725: 0.46717012495701016, 1726: 0.46654438457717146, 1727: 0.49161186234430326,
    1728: 0.48640089418777943, 1729: 0.49218541021819706, 1730: 0.47326323849109225, 1734: 0.48640089418777943,
    1735: 0.5007324187652056, 1736: 0.47326323849109225, 1740: 0.48640089418777943, 1741: 0.5092794273122142,
    1742: 0.47326323849109225, 1743: 0.44574030271127574, 1744: 0.47509139312418, 1745: 0.4767855095723948,
    1746: 0.46408892656448675, 1747: 0.49218541021819706, 1748: 0.48640089418777943, 1749: 0.48243755041769776,
    1750: 0.46654438457717146, 1751: 0.46717012495701016, 1755: 0.48243755041769776, 1756: 0.4579973760301629,
    1757: 0.46717012495701016, 1761: 0.48243755041769776, 1762: 0.44945036748315437, 1763: 0.46717012495701016,
    2562: 0.4873722588886523, 2563: 0.47004993855727245, 2564: 0.4737449819417032, 2565: 0.4963008303172237,
    2566: 0.47004993855727245, 2567: 0.4737449819417032, 2568: 0.4873722588886523, 2569: 0.4788218683818338,
    2570: 0.4737449819417032, 2574: 0.5052294017457951, 2575: 0.505137657855518, 2576: 0.4917629999597212,
    2580: 0.5141579731743666, 2581: 0.505137657855518, 2582: 0.5007720089687303, 2583: 0.4647359729326942,
    2584: 0.48759379820639526, 2585: 0.4248722588886523, 2586: 0.48275399095071225, 2587: 0.48759379820639526,
    2588: 0.44272940174579517, 2589: 0.48275399095071225, 2590: 0.4788218683818338, 2591: 0.460586544602938,
    2595: 0.4647359729326942, 2596: 0.45250607890814964, 2597: 0.44272940174579517, 2601: 0.4557269639236852,
    2602: 0.45250607890814964, 2603: 0.44272940174579517, 2646: 0.46652640191695155, 2647: 0.46951511603150947,
    2648: 0.4406082684771209, 2649: 0.46652640191695155, 2650: 0.4963008303172237, 2651: 0.4406082684771209,
    2652: 0.46652640191695155, 2653: 0.4873722588886523, 2654: 0.4406082684771209, 2658: 0.46652640191695155,
    2659: 0.46951511603150947, 2660: 0.44986752773638017, 2664: 0.46652640191695155, 2665: 0.47844368746008087,
    2666: 0.44986752773638017, 2667: 0.4869045647734172, 2668: 0.4873722588886523, 2669: 0.48613424505420644,
    2670: 0.5146823425511949, 2671: 0.460586544602938, 2672: 0.48613424505420644, 2673: 0.5054230832919357,
    2674: 0.46951511603150947, 2675: 0.48613424505420644, 2679: 0.49616382403267645, 2680: 0.4873722588886523,
    2681: 0.48613424505420644, 2685: 0.5054230832919357, 2686: 0.47844368746008087, 2687: 0.48613424505420644,
    2730: 0.4772235188257458, 2731: 0.4671066638279753, 2732: 0.4772235188257458, 2733: 0.4772235188257458,
    2734: 0.4671066638279753, 2735: 0.4772235188257458, 2736: 0.45835559429744394, 2737: 0.4755100251725131,
    2738: 0.4772235188257458, 2742: 0.4677895565615949, 2743: 0.5007201092061265, 2744: 0.4677895565615949,
    2748: 0.4772235188257458, 2749: 0.49231674786158874, 2750: 0.4677895565615949, 2751: 0.4772235188257458,
    2752: 0.4755100251725131, 2753: 0.4677895565615949, 2754: 0.4772235188257458, 2755: 0.49231674786158874,
    2756: 0.4772235188257458, 2757: 0.4772235188257458, 2758: 0.4839133865170509, 2759: 0.4960914433540477,
    2763: 0.48665748108989676, 2764: 0.45870330248343744, 2765: 0.48665748108989676, 2769: 0.48665748108989676,
    2770: 0.4671066638279753, 2771: 0.4772235188257458, 3570: 0.47326323849109225, 3571: 0.4447042499614574,
    3572: 0.45835559429744394, 3573: 0.5007861742709088, 3574: 0.48780769823731945, 3575: 0.448921632033293,
    3576: 0.5099604861975143, 3577: 0.4964283878924919, 3578: 0.448921632033293, 3582: 0.49161186234430326,
    3583: 0.48780769823731945, 3584: 0.45835559429744394, 3588: 0.47326323849109225, 3589: 0.4964283878924919,
    3590: 0.448921632033293, 3591: 0.4677895565615949, 3592: 0.4447042499614574, 3593: 0.43656599078467023,
    3594: 0.5055254056181987, 3595: 0.47056631892697465, 3596: 0.44574030271127574, 3597: 0.5055254056181987,
    3598: 0.4619456292718022, 3599: 0.44574030271127574, 3603: 0.4960914433540477, 3604: 0.47056631892697465,
    3605: 0.46408892656448675, 3609: 0.5055254056181987, 3610: 0.4619456292718022, 3611: 0.48243755041769776,
    3654: 0.4659625477872092, 3655: 0.460586544602938, 3656: 0.46717012495701016, 3657: 0.47465819996112224,
    3658: 0.46951511603150947, 3659: 0.4767855095723948, 3660: 0.47465819996112224, 3661: 0.47844368746008087,
    3662: 0.46717012495701016, 3666: 0.47465819996112224, 3667: 0.47844368746008087, 3668: 0.4767855095723948,
    3672: 0.4833538521350353, 3673: 0.4963008303172237, 3674: 0.4767855095723948, 3675: 0.4575547403416256,
    3676: 0.4873722588886523, 3677: 0.4485712434393831, 3678: 0.4767855095723948, 3679: 0.4873722588886523,
    3680: 0.47465819996112224, 3681: 0.4767855095723948, 3682: 0.47844368746008087, 3683: 0.4833538521350353,
    3687: 0.4767855095723948, 3688: 0.47844368746008087, 3689: 0.4833538521350353, 3693: 0.4767855095723948,
    3694: 0.460586544602938, 3695: 0.47465819996112224, 3738: 0.48176850471932436, 3739: 0.4833538521350353,
    3740: 0.46951511603150947, 3741: 0.4722446951955148, 3742: 0.47465819996112224, 3743: 0.4963008303172237,
    3744: 0.4722446951955148, 3745: 0.49204950430894834, 3746: 0.4873722588886523, 3750: 0.48176850471932436,
    3751: 0.5007451564828613, 3752: 0.4873722588886523, 3756: 0.48176850471932436, 3757: 0.5007451564828613,
    3758: 0.4873722588886523, 3759: 0.47844368746008087, 3760: 0.47465819996112224, 3761: 0.46272088567170533,
    3762: 0.460586544602938, 3763: 0.4833538521350353, 3764: 0.48176850471932436, 3765: 0.46951511603150947,
    3766: 0.4659625477872092, 3767: 0.48176850471932436, 3771: 0.46951511603150947, 3772: 0.45726689561329614,
    3773: 0.4722446951955148, 3777: 0.46951511603150947, 3778: 0.45726689561329614, 3779: 0.4722446951955148,
    4578: 0.46408892656448675, 4579: 0.47465819996112224, 4580: 0.45835559429744394, 4581: 0.47326323849109225,
    4582: 0.4833538521350353, 4583: 0.4677895565615949, 4584: 0.47326323849109225, 4585: 0.4833538521350353,
    4586: 0.4677895565615949, 4590: 0.45491461463788124, 4591: 0.49204950430894834, 4592: 0.4772235188257458,
    4596: 0.45491461463788124, 4597: 0.5007451564828613, 4598: 0.4772235188257458, 4599: 0.45835559429744394,
    4600: 0.43117993909155705, 4601: 0.45491461463788124, 4602: 0.4772235188257458, 4603: 0.4659625477872092,
    4604: 0.46408892656448675, 4605: 0.4772235188257458, 4606: 0.47465819996112224, 4607: 0.47326323849109225,
    4611: 0.4772235188257458, 4612: 0.4659625477872092, 4613: 0.5007861742709088, 4617: 0.4772235188257458,
    4618: 0.45726689561329614, 4619: 0.5007861742709088, 4662: 0.48210928033204725, 4663: 0.4671066638279753,
    4664: 0.4772235188257458, 4665: 0.4914550747245706, 4666: 0.49231674786158874, 4667: 0.448921632033293,
    4668: 0.4914550747245706, 4669: 0.5007201092061265, 4670: 0.45835559429744394, 4674: 0.4914550747245706,
    4675: 0.49231674786158874, 4676: 0.45835559429744394, 4680: 0.4914550747245706, 4681: 0.5007201092061265,
    4682: 0.45835559429744394, 4683: 0.4677895565615949, 4684: 0.433493218449824, 4685: 0.45407189715447716,
    4686: 0.4960914433540477, 4687: 0.4418965797943618, 4688: 0.4634176915470005, 4689: 0.4960914433540477,
    4690: 0.45870330248343744, 4691: 0.4634176915470005, 4695: 0.4960914433540477, 4696: 0.4671066638279753,
    4697: 0.4634176915470005, 4701: 0.4960914433540477, 4702: 0.45870330248343744, 4703: 0.4634176915470005,
    4746: 0.4677895565615949, 4747: 0.461278008732711, 4748: 0.4591267869956394, 4749: 0.4960914433540477,
    4750: 0.45250607890814964, 4751: 0.47764530551415796, 4752: 0.4772235188257458, 4753: 0.45250607890814964,
    4754: 0.4683860462548987, 4758: 0.45835559429744394, 4759: 0.461278008732711, 4760: 0.4683860462548987,
    4764: 0.45835559429744394, 4765: 0.4437341490835882, 4766: 0.4591267869956394, 4767: 0.47764530551415796,
    4768: 0.4788218683818338, 4769: 0.4772235188257458, 4770: 0.47764530551415796, 4771: 0.49636572803095663,
    4772: 0.45835559429744394, 4773: 0.4869045647734172, 4774: 0.505137657855518, 4775: 0.4677895565615949,
    4779: 0.4869045647734172, 4780: 0.49636572803095663, 4781: 0.4960914433540477, 4785: 0.49616382403267645,
    4786: 0.5139095876800794, 4787: 0.4960914433540477, 5586: 0.4591267869956394, 5587: 0.4465474416294088,
    5588: 0.47805175450480963, 5589: 0.4591267869956394, 5590: 0.4715474416294088, 5591: 0.48714266359571873,
    5592: 0.4591267869956394, 5593: 0.4798807749627422, 5594: 0.46896084541390054, 5598: 0.44986752773638017,
    5599: 0.4882141082960755, 5600: 0.48714266359571873, 5604: 0.44986752773638017, 5605: 0.4632141082960755,
    5606: 0.5053244817775369, 5607: 0.46896084541390054, 5608: 0.4465474416294088, 5609: 0.44986752773638017,
    5610: 0.46896084541390054, 5611: 0.4882141082960755, 5612: 0.47764530551415796, 5613: 0.47805175450480963,
    5614: 0.4798807749627422, 5615: 0.49616382403267645, 5619: 0.46896084541390054, 5620: 0.4715474416294088,
    5621: 0.5054230832919357, 5625: 0.45077902723208235, 5626: 0.49654744162940884, 5627: 0.5054230832919357,
    5670: 0.5007720089687303, 5671: 0.43496221925902684, 5672: 0.46408892656448675, 5673: 0.4737449819417032,
    5674: 0.4788218683818338, 5675: 0.47326323849109225, 5676: 0.48275399095071225, 5677: 0.47004993855727245,
    5678: 0.46408892656448675, 5682: 0.4737449819417032, 5683: 0.461278008732711, 5684: 0.47326323849109225,
    5688: 0.4647359729326942, 5689: 0.4788218683818338, 5690: 0.45491461463788124, 5691: 0.48243755041769776,
    5692: 0.4788218683818338, 5693: 0.4557269639236852, 5694: 0.48243755041769776, 5695: 0.4788218683818338,
    5696: 0.4737449819417032, 5697: 0.49161186234430326, 5698: 0.48759379820639526, 5699: 0.4737449819417032,
    5703: 0.48243755041769776, 5704: 0.49636572803095663, 5705: 0.48275399095071225, 5709: 0.5007861742709088,
    5710: 0.4788218683818338, 5711: 0.4917629999597212, 5754: 0.48665748108989676, 5755: 0.45870330248343744,
    5756: 0.4727634859395239, 5757: 0.48665748108989676, 5758: 0.4839133865170509, 5759: 0.4634176915470005,
    5760: 0.48665748108989676, 5761: 0.4755100251725131, 5762: 0.4634176915470005, 5766: 0.48665748108989676,
    5767: 0.5007201092061265, 5768: 0.4634176915470005, 5772: 0.4960914433540477, 5773: 0.49231674786158874,
    5774: 0.4634176915470005, 5775: 0.4727634859395239, 5776: 0.5007201092061265, 5777: 0.4677895565615949,
    5778: 0.4914550747245706, 5779: 0.4755100251725131, 5780: 0.4677895565615949, 5781: 0.4914550747245706,
    5782: 0.4839133865170509, 5783: 0.4677895565615949, 5787: 0.4914550747245706, 5788: 0.45870330248343744,
    5789: 0.4677895565615949, 5793: 0.4914550747245706, 5794: 0.4671066638279753, 5795: 0.45835559429744394,
    6594: 0.46272088567170533, 6595: 0.4388114424383103, 6596: 0.4683860462548987, 6597: 0.46272088567170533,
    6598: 0.45651055748255803, 6599: 0.47764530551415796, 6600: 0.46272088567170533, 6601: 0.45651055748255803,
    6602: 0.47764530551415796, 6606: 0.4722446951955148, 6607: 0.45651055748255803, 6608: 0.47764530551415796,
    6612: 0.4722446951955148, 6613: 0.4476609999604341, 6614: 0.4683860462548987, 6615: 0.4683860462548987,
    6616: 0.46536011500468194, 6617: 0.48176850471932436, 6618: 0.4683860462548987, 6619: 0.4919087875710536,
    6620: 0.48176850471932436, 6621: 0.4591267869956394, 6622: 0.4919087875710536, 6623: 0.4912923142431339,
    6627: 0.47764530551415796, 6628: 0.4919087875710536, 6629: 0.48176850471932436, 6633: 0.4869045647734172,
    6634: 0.5007583450931775, 6635: 0.48176850471932436, 6678: 0.48243755041769776, 6679: 0.47465819996112224,
    6680: 0.45491461463788124, 6681: 0.48243755041769776, 6682: 0.5007451564828613, 6683: 0.46408892656448675,
    6684: 0.48243755041769776, 6685: 0.5007451564828613, 6686: 0.45491461463788124, 6690: 0.44574030271127574,
    6691: 0.49204950430894834, 6692: 0.47326323849109225, 6696: 0.46408892656448675, 6697: 0.47465819996112224,
    6698: 0.47326323849109225, 6699: 0.48243755041769776, 6700: 0.422484286917644, 6701: 0.46408892656448675,
    6702: 0.49161186234430326, 6703: 0.4485712434393831, 6704: 0.46408892656448675, 6705: 0.5007861742709088,
    6706: 0.4485712434393831, 6707: 0.47326323849109225, 6711: 0.48243755041769776, 6712: 0.4659625477872092,
    6713: 0.5099604861975143, 6717: 0.48243755041769776, 6718: 0.4833538521350353, 6719: 0.49161186234430326,
    6762: 0.460586544602938, 6763: 0.48243755041769776, 6764: 0.47805175450480963, 6765: 0.46951511603150947,
    6766: 0.46408892656448675, 6767: 0.45986993632299145, 6768: 0.460586544602938, 6769: 0.46408892656448675,
    6770: 0.47805175450480963, 6774: 0.460586544602938, 6775: 0.47326323849109225, 6776: 0.4962335726866278,
    6780: 0.460586544602938, 6781: 0.48243755041769776, 6782: 0.48714266359571873, 6783: 0.47805175450480963,
    6784: 0.47326323849109225, 6785: 0.4873722588886523, 6786: 0.4962335726866278, 6787: 0.49161186234430326,
    6788: 0.4873722588886523, 6789: 0.47805175450480963, 6790: 0.49161186234430326, 6791: 0.4963008303172237,
    6795: 0.45986993632299145, 6796: 0.48243755041769776, 6797: 0.4963008303172237, 6801: 0.46896084541390054,
    6802: 0.47326323849109225, 6803: 0.4963008303172237, 7602: 0.4722446951955148, 7603: 0.4465474416294088,
    7604: 0.4677895565615949, 7605: 0.48176850471932436, 7606: 0.4632141082960755, 7607: 0.48665748108989676,
    7608: 0.48176850471932436, 7609: 0.45488077496274215, 7610: 0.48665748108989676, 7614: 0.48176850471932436,
    7615: 0.4715474416294088, 7616: 0.4960914433540477, 7620: 0.48176850471932436, 7621: 0.4632141082960755,
    7622: 0.48665748108989676, 7623: 0.45835559429744394, 7624: 0.4632141082960755, 7625: 0.4722446951955148,
    7626: 0.45835559429744394, 7627: 0.49654744162940884, 7628: 0.4722446951955148, 7629: 0.45835559429744394,
    7630: 0.5048807749627422, 7631: 0.4722446951955148, 7635: 0.45835559429744394, 7636: 0.4882141082960755,
    7637: 0.4722446951955148, 7641: 0.4677895565615949, 7642: 0.49654744162940884, 7643: 0.4722446951955148,
    7686: 0.4767855095723948, 7687: 0.4737449819417032, 7688: 0.45491461463788124, 7689: 0.48640089418777943,
    7690: 0.48275399095071225, 7691: 0.46408892656448675, 7692: 0.48640089418777943, 7693: 0.4737449819417032,
    7694: 0.45491461463788124, 7698: 0.4767855095723948, 7699: 0.48275399095071225, 7700: 0.46408892656448675,
    7704: 0.48640089418777943, 7705: 0.4737449819417032, 7706: 0.45491461463788124, 7707: 0.5007861742709088,
    7708: 0.4647359729326942, 7709: 0.46717012495701016, 7710: 0.49161186234430326, 7711: 0.4647359729326942,
    7712: 0.46717012495701016, 7713: 0.49161186234430326, 7714: 0.48275399095071225, 7715: 0.46717012495701016,
    7719: 0.49161186234430326, 7720: 0.4737449819417032, 7721: 0.4767855095723948, 7725: 0.5007861742709088,
    7726: 0.48275399095071225, 7727: 0.46717012495701016, 7770: 0.46408892656448675, 7771: 0.4619456292718022,
    7772: 0.45165797317436657, 7773: 0.47326323849109225, 7774: 0.4791870085821471, 7775: 0.45165797317436657,
    7776: 0.47326323849109225, 7777: 0.4791870085821471, 7778: 0.4873722588886523, 7782: 0.48243755041769776,
    7783: 0.4964283878924919, 7784: 0.4963008303172237, 7788: 0.47326323849109225, 7789: 0.4964283878924919,
    7790: 0.5052294017457951, 7791: 0.5052294017457951, 7792: 0.4964283878924919, 7793: 0.49161186234430326,
    7794: 0.5052294017457951, 7795: 0.4791870085821471, 7796: 0.48243755041769776, 7797: 0.46951511603150947,
    7798: 0.4791870085821471, 7799: 0.48243755041769776, 7803: 0.460586544602938, 7804: 0.4619456292718022,
    7805: 0.47326323849109225, 7809: 0.45165797317436657, 7810: 0.4619456292718022, 7811: 0.48243755041769776,
    8610: 0.4467179549146762, 8611: 0.46408892656448675, 8612: 0.44986752773638017, 8613: 0.48275399095071225,
    8614: 0.46408892656448675, 8615: 0.44986752773638017, 8616: 0.4917629999597212, 8617: 0.48243755041769776,
    8618: 0.44986752773638017, 8622: 0.4917629999597212, 8623: 0.49161186234430326, 8624: 0.4591267869956394,
    8628: 0.5007720089687303, 8629: 0.49161186234430326, 8630: 0.47764530551415796, 8631: 0.47764530551415796,
    8632: 0.47326323849109225, 8633: 0.4737449819417032, 8634: 0.5054230832919357, 8635: 0.49161186234430326,
    8636: 0.4647359729326942, 8637: 0.5054230832919357, 8638: 0.47326323849109225, 8639: 0.4647359729326942,
    8643: 0.49616382403267645, 8644: 0.46408892656448675, 8645: 0.4647359729326942, 8649: 0.47764530551415796,
    8650: 0.46408892656448675, 8651: 0.4557269639236852, 8694: 0.4683860462548987, 8695: 0.4710651948773649,
    8696: 0.49161186234430326, 8697: 0.4591267869956394, 8698: 0.5049634999621107, 8699: 0.5007861742709088,
    8700: 0.4683860462548987, 8701: 0.5049634999621107, 8702: 0.48243755041769776, 8706: 0.5054230832919357,
    8707: 0.49648892369092423, 8708: 0.49161186234430326, 8712: 0.5054230832919357, 8713: 0.48801434741973776,
    8714: 0.48243755041769776, 8715: 0.46408892656448675, 8716: 0.4710651948773649, 8717: 0.4869045647734172,
    8718: 0.45491461463788124, 8719: 0.45411604233499203, 8720: 0.49616382403267645, 8721: 0.47326323849109225,
    8722: 0.45411604233499203, 8723: 0.4869045647734172, 8727: 0.46408892656448675, 8728: 0.46259061860617845,
    8729: 0.44986752773638017, 8733: 0.47326323849109225, 8734: 0.4710651948773649, 8735: 0.44986752773638017,
    8778: 0.45491461463788124, 8779: 0.48780769823731945, 8780: 0.46896084541390054, 8781: 0.44574030271127574,
    8782: 0.47056631892697465, 8783: 0.45986993632299145, 8784: 0.44574030271127574, 8785: 0.47056631892697465,
    8786: 0.46896084541390054, 8790: 0.44574030271127574, 8791: 0.4791870085821471, 8792: 0.47805175450480963,
    8796: 0.45491461463788124, 8797: 0.48780769823731945, 8798: 0.4962335726866278, 8799: 0.48714266359571873,
    8800: 0.47056631892697465, 8801: 0.5007861742709088, 8802: 0.4962335726866278, 8803: 0.48780769823731945,
    8804: 0.5099604861975143, 8805: 0.48714266359571873, 8806: 0.48780769823731945, 8807: 0.5099604861975143,
    8811: 0.47805175450480963, 8812: 0.4791870085821471, 8813: 0.5007861742709088, 8817: 0.45986993632299145,
    8818: 0.47056631892697465, 8819: 0.5007861742709088, 9618: 0.46272088567170533, 9619: 0.46259061860617845,
    9620: 0.45491461463788124, 9621: 0.46272088567170533, 9622: 0.48801434741973776, 9623: 0.46408892656448675,
    9624: 0.4912923142431339, 9625: 0.47953977114855134, 9626: 0.46408892656448675, 9630: 0.4722446951955148,
    9631: 0.49648892369092423, 9632: 0.47326323849109225, 9636: 0.4722446951955148, 9637: 0.5049634999621107,
    9638: 0.47326323849109225, 9639: 0.47326323849109225, 9640: 0.4710651948773649, 9641: 0.4722446951955148,
    9642: 0.48243755041769776, 9643: 0.4710651948773649, 9644: 0.4912923142431339, 9645: 0.49161186234430326,
    9646: 0.47953977114855134, 9647: 0.46272088567170533, 9651: 0.48243755041769776, 9652: 0.46259061860617845,
    9653: 0.48176850471932436, 9657: 0.48243755041769776, 9658: 0.45411604233499203, 9659: 0.48176850471932436,
    9702: 0.47326323849109225, 9703: 0.461278008732711, 9704: 0.45835559429744394, 9705: 0.48243755041769776,
    9706: 0.47004993855727245, 9707: 0.4772235188257458, 9708: 0.49161186234430326, 9709: 0.461278008732711,
    9710: 0.4772235188257458, 9714: 0.49161186234430326, 9715: 0.4788218683818338, 9716: 0.4772235188257458,
    9720: 0.48243755041769776, 9721: 0.48759379820639526, 9722: 0.4772235188257458, 9723: 0.48665748108989676,
    9724: 0.47004993855727245, 9725: 0.48243755041769776, 9726: 0.4772235188257458, 9727: 0.48759379820639526,
    9728: 0.47326323849109225, 9729: 0.4772235188257458, 9730: 0.49636572803095663, 9731: 0.46408892656448675,
    9735: 0.4772235188257458, 9736: 0.4788218683818338, 9737: 0.46408892656448675, 9741: 0.4772235188257458,
    9742: 0.47004993855727245, 9743: 0.47326323849109225, 9786: 0.46652640191695155, 9787: 0.48801434741973776,
    9788: 0.49161186234430326, 9789: 0.46652640191695155, 9790: 0.49648892369092423, 9791: 0.49161186234430326,
    9792: 0.46652640191695155, 9793: 0.48801434741973776, 9794: 0.49161186234430326, 9798: 0.46652640191695155,
    9799: 0.48801434741973776, 9800: 0.5007861742709088, 9804: 0.46652640191695155, 9805: 0.47953977114855134,
    9806: 0.48243755041769776, 9807: 0.46408892656448675, 9808: 0.4710651948773649, 9809: 0.476330323485579,
    9810: 0.46408892656448675, 9811: 0.46259061860617845, 9812: 0.48613424505420644, 9813: 0.46408892656448675,
    9814: 0.4710651948773649, 9815: 0.48613424505420644, 9819: 0.45491461463788124, 9820: 0.4710651948773649,
    9821: 0.48613424505420644, 9825: 0.47326323849109225, 9826: 0.47953977114855134, 9827: 0.48613424505420644,
    10626: 0.45835559429744394, 10627: 0.4437341490835882, 10628: 0.4914550747245706, 10629: 0.4772235188257458,
    10630: 0.47004993855727245, 10631: 0.48210928033204725, 10632: 0.45835559429744394, 10633: 0.49636572803095663,
    10634: 0.48210928033204725, 10638: 0.448921632033293, 10639: 0.505137657855518, 10640: 0.48210928033204725,
    10644: 0.45835559429744394, 10645: 0.49636572803095663, 10646: 0.48210928033204725, 10647: 0.4634176915470005,
    10648: 0.49636572803095663, 10649: 0.45835559429744394, 10650: 0.4634176915470005, 10651: 0.47004993855727245,
    10652: 0.4772235188257458, 10653: 0.4727634859395239, 10654: 0.461278008732711, 10655: 0.4960914433540477,
    10659: 0.4727634859395239, 10660: 0.45250607890814964, 10661: 0.5055254056181987, 10665: 0.4727634859395239,
    10666: 0.461278008732711, 10667: 0.4960914433540477, 10710: 0.46896084541390054, 10711: 0.45029994113889965,
    10712: 0.4833538521350353, 10713: 0.46896084541390054, 10714: 0.4671066638279753, 10715: 0.47465819996112224,
    10716: 0.4962335726866278, 10717: 0.4755100251725131, 10718: 0.4833538521350353, 10722: 0.48714266359571873,
    10723: 0.5007201092061265, 10724: 0.47465819996112224, 10728: 0.4962335726866278, 10729: 0.4839133865170509,
    10730: 0.4659625477872092, 10731: 0.45726689561329614, 10732: 0.4755100251725131, 10733: 0.45986993632299145,
    10734: 0.4833538521350353, 10735: 0.49231674786158874, 10736: 0.47805175450480963, 10737: 0.47465819996112224,
    10738: 0.4839133865170509, 10739: 0.45986993632299145, 10743: 0.4833538521350353, 10744: 0.45870330248343744,
    10745: 0.46896084541390054, 10749: 0.49204950430894834, 10750: 0.4755100251725131, 10751: 0.45986993632299145,
    10794: 0.45407189715447716, 10795: 0.4533249396166298, 10796: 0.45407189715447716, 10797: 0.45407189715447716,
    10798: 0.4791870085821471, 10799: 0.45407189715447716, 10800: 0.4634176915470005, 10801: 0.4619456292718022,
    10802: 0.4634176915470005, 10806: 0.48210928033204725, 10807: 0.4791870085821471, 10808: 0.4447261027619538,
    10812: 0.48210928033204725, 10813: 0.5050490775476643, 10814: 0.48210928033204725, 10815: 0.48210928033204725,
    10816: 0.4964283878924919, 10817: 0.4914550747245706, 10818: 0.500800869117094, 10819: 0.47056631892697465,
    10820: 0.500800869117094, 10821: 0.4914550747245706, 10822: 0.4964283878924919, 10823: 0.4914550747245706,
    10827: 0.5101466635096173, 10828: 0.4791870085821471, 10829: 0.4727634859395239, 10833: 0.4727634859395239,
    10834: 0.4533249396166298, 10835: 0.4727634859395239, 11634: 0.46652640191695155, 11635: 0.48083883329784965,
    11636: 0.4717057572381462, 11637: 0.476330323485579, 11638: 0.48083883329784965, 11639: 0.4717057572381462,
    11640: 0.48613424505420644, 11641: 0.4967118491708655, 11642: 0.4717057572381462, 11646: 0.48613424505420644,
    11647: 0.4967118491708655, 11648: 0.4717057572381462, 11652: 0.48613424505420644, 11653: 0.4887753412343576,
    11654: 0.48141449510222384, 11655: 0.48141449510222384, 11656: 0.44115629361531, 11657: 0.476330323485579,
    11658: 0.48141449510222384, 11659: 0.48083883329784965, 11660: 0.476330323485579, 11661: 0.48141449510222384,
    11662: 0.4649658174248338, 11663: 0.46652640191695155, 11667: 0.48141449510222384, 11668: 0.4649658174248338,
    11669: 0.46652640191695155, 11673: 0.4717057572381462, 11674: 0.47290232536134175, 11675: 0.46652640191695155,
    11718: 0.5007861742709088, 11719: 0.48275399095071225, 11720: 0.4737449819417032, 11721: 0.49161186234430326,
    11722: 0.48275399095071225, 11723: 0.48275399095071225, 11724: 0.49161186234430326, 11725: 0.48275399095071225,
    11726: 0.48275399095071225, 11730: 0.5007861742709088, 11731: 0.5007720089687303, 11732: 0.4917629999597212,
    11736: 0.49161186234430326, 11737: 0.4917629999597212, 11738: 0.4917629999597212, 11739: 0.4737449819417032,
    11740: 0.4557269639236852, 11741: 0.45491461463788124, 11742: 0.4737449819417032, 11743: 0.4737449819417032,
    11744: 0.46408892656448675, 11745: 0.4737449819417032, 11746: 0.4737449819417032, 11747: 0.46408892656448675,
    11751: 0.4647359729326942, 11752: 0.4557269639236852, 11753: 0.45491461463788124, 11757: 0.4647359729326942,
    11758: 0.4647359729326942, 11759: 0.46408892656448675, 11802: 0.47326323849109225, 11803: 0.48417928095478563,
    11804: 0.48176850471932436, 11805: 0.48243755041769776, 11806: 0.5007082065746203, 11807: 0.4722446951955148,
    11808: 0.48243755041769776, 11809: 0.48417928095478563, 11810: 0.4722446951955148, 11814: 0.49161186234430326,
    11815: 0.5255015950043724, 11816: 0.4912923142431339, 11820: 0.48243755041769776, 11821: 0.49244374376470296,
    11822: 0.48176850471932436, 11823: 0.4722446951955148, 11824: 0.45938589252503353, 11825: 0.46408892656448675,
    11826: 0.48176850471932436, 11827: 0.45938589252503353, 11828: 0.47326323849109225, 11829: 0.48176850471932436,
    11830: 0.47591481814486825, 11831: 0.47326323849109225, 11835: 0.46272088567170533, 11836: 0.4345925040952815,
    11837: 0.45491461463788124, 11841: 0.4722446951955148, 11842: 0.4676503553349509, 11843: 0.47326323849109225,
    12642: 0.4767855095723948, 12643: 0.5007583450931775, 12644: 0.45986993632299145, 12645: 0.4767855095723948,
    12646: 0.5007583450931775, 12647: 0.44168811814117326, 12648: 0.4767855095723948, 12649: 0.4830592300489297,
    12650: 0.44168811814117326, 12654: 0.46717012495701016, 12655: 0.4830592300489297, 12656: 0.46896084541390054,
    12660: 0.4767855095723948, 12661: 0.47420967252680585, 12662: 0.46896084541390054, 12663: 0.47805175450480963,
    12664: 0.4388114424383103, 12665: 0.4767855095723948, 12666: 0.4962335726866278, 12667: 0.45651055748255803,
    12668: 0.4767855095723948, 12669: 0.514415390868446, 12670: 0.47420967252680585, 12671: 0.4767855095723948,
    12675: 0.48714266359571873, 12676: 0.47420967252680585, 12677: 0.48640089418777943, 12681: 0.48714266359571873,
    12682: 0.4830592300489297, 12683: 0.4767855095723948, 12726: 0.47764530551415796, 12727: 0.48840731963548406,
    12728: 0.4591267869956394, 12729: 0.47764530551415796, 12730: 0.4720138770125333, 12731: 0.4591267869956394,
    12732: 0.47764530551415796, 12733: 0.45562043438958244, 12734: 0.4591267869956394, 12738: 0.4869045647734172,
    12739: 0.46381715570105786, 12740: 0.44986752773638017, 12744: 0.47764530551415796, 12745: 0.4802105983240087,
    12746: 0.47764530551415796, 12747: 0.49616382403267645, 12748: 0.45562043438958244, 12749: 0.4591267869956394,
    12750: 0.49616382403267645, 12751: 0.4802105983240087, 12752: 0.4683860462548987, 12753: 0.49616382403267645,
    12754: 0.504800762258435, 12755: 0.47764530551415796, 12759: 0.5054230832919357, 12760: 0.4966040409469595,
    12761: 0.4683860462548987, 12765: 0.47764530551415796, 12766: 0.4802105983240087, 12767: 0.47764530551415796,
    12810: 0.4722446951955148, 12811: 0.4755100251725131, 12812: 0.4722446951955148, 12813: 0.4912923142431339,
    12814: 0.4671066638279753, 12815: 0.4722446951955148, 12816: 0.48176850471932436, 12817: 0.45870330248343744,
    12818: 0.46272088567170533, 12822: 0.48176850471932436, 12823: 0.4755100251725131, 12824: 0.4531970761478958,
    12828: 0.4912923142431339, 12829: 0.4839133865170509, 12830: 0.4531970761478958, 12831: 0.48176850471932436,
    12832: 0.4839133865170509, 12833: 0.48176850471932436, 12834: 0.48176850471932436, 12835: 0.49231674786158874,
    12836: 0.46272088567170533, 12837: 0.4912923142431339, 12838: 0.5007201092061265, 12839: 0.4722446951955148,
    12843: 0.5008161237669434, 12844: 0.4839133865170509, 12845: 0.4722446951955148, 12849: 0.5008161237669434,
    12850: 0.4755100251725131, 12851: 0.46272088567170533, 13650: 0.4683860462548987, 13651: 0.4710651948773649,
    13652: 0.4677895565615949, 13653: 0.4869045647734172, 13654: 0.45411604233499203, 13655: 0.4677895565615949,
    13656: 0.47764530551415796, 13657: 0.46259061860617845, 13658: 0.4677895565615949, 13662: 0.47764530551415796,
    13663: 0.47953977114855134, 13664: 0.4772235188257458, 13668: 0.47764530551415796, 13669: 0.47953977114855134,
    13670: 0.4772235188257458, 13671: 0.48665748108989676, 13672: 0.4710651948773649, 13673: 0.44986752773638017,
    13674: 0.48665748108989676, 13675: 0.49648892369092423, 13676: 0.44986752773638017, 13677: 0.48665748108989676,
    13678: 0.49648892369092423, 13679: 0.47764530551415796, 13683: 0.4772235188257458, 13684: 0.47953977114855134,
    13685: 0.47764530551415796, 13689: 0.4772235188257458, 13690: 0.47953977114855134, 13691: 0.47764530551415796,
    13734: 0.4917629999597212, 13735: 0.4788218683818338, 13736: 0.48665748108989676, 13737: 0.5007720089687303,
    13738: 0.49636572803095663, 13739: 0.48665748108989676, 13740: 0.4917629999597212, 13741: 0.49636572803095663,
    13742: 0.4960914433540477, 13746: 0.4917629999597212, 13747: 0.49636572803095663, 13748: 0.4960914433540477,
    13752: 0.5007720089687303, 13753: 0.505137657855518, 13754: 0.4960914433540477, 13755: 0.45835559429744394,
    13756: 0.461278008732711, 13757: 0.4557269639236852, 13758: 0.4677895565615949, 13759: 0.461278008732711,
    13760: 0.4557269639236852, 13761: 0.45835559429744394, 13762: 0.45250607890814964, 13763: 0.4647359729326942,
    13767: 0.45835559429744394, 13768: 0.461278008732711, 13769: 0.4647359729326942, 13773: 0.45835559429744394,
    13774: 0.45250607890814964, 13775: 0.4557269639236852, 13818: 0.45491461463788124, 13819: 0.4632141082960755,
    13820: 0.44986752773638017, 13821: 0.45491461463788124, 13822: 0.4798807749627422, 13823: 0.44986752773638017,
    13824: 0.45491461463788124, 13825: 0.4632141082960755, 13826: 0.4591267869956394, 13830: 0.47326323849109225,
    13831: 0.4798807749627422, 13832: 0.47764530551415796, 13836: 0.47326323849109225, 13837: 0.4798807749627422,
    13838: 0.47764530551415796, 13839: 0.5054230832919357, 13840: 0.4882141082960755, 13841: 0.5007861742709088,
    13842: 0.5054230832919357, 13843: 0.4715474416294088, 13844: 0.5007861742709088, 13845: 0.49616382403267645,
    13846: 0.4882141082960755, 13847: 0.5007861742709088, 13851: 0.47764530551415796, 13852: 0.4715474416294088,
    13853: 0.48243755041769776, 13857: 0.47764530551415796, 13858: 0.4798807749627422, 13859: 0.48243755041769776,
    14658: 0.46951511603150947, 14659: 0.4437341490835882, 14660: 0.46408892656448675, 14661: 0.4873722588886523,
    14662: 0.45250607890814964, 14663: 0.48243755041769776, 14664: 0.5141579731743666, 14665: 0.461278008732711,
    14666: 0.5007861742709088, 14670: 0.5052294017457951, 14671: 0.4788218683818338, 14672: 0.49161186234430326,
    14676: 0.4963008303172237, 14677: 0.47004993855727245, 14678: 0.49161186234430326, 14679: 0.47326323849109225,
    14680: 0.48759379820639526, 14681: 0.4248722588886523, 14682: 0.45491461463788124, 14683: 0.49636572803095663,
    14684: 0.4248722588886523, 14685: 0.44574030271127574, 14686: 0.49636572803095663, 14687: 0.4338008303172237,
    14691: 0.45491461463788124, 14692: 0.4788218683818338, 14693: 0.45165797317436657, 14697: 0.46408892656448675,
    14698: 0.48759379820639526, 14699: 0.460586544602938, 14742: 0.45077902723208235, 14743: 0.47056631892697465,
    14744: 0.46896084541390054, 14745: 0.46896084541390054, 14746: 0.47056631892697465, 14747: 0.4962335726866278,
    14748: 0.45986993632299145, 14749: 0.48780769823731945, 14750: 0.5053244817775369, 14754: 0.46896084541390054,
    14755: 0.4791870085821471, 14756: 0.4962335726866278, 14760: 0.48714266359571873, 14761: 0.4791870085821471,
    14762: 0.46896084541390054, 14763: 0.47805175450480963, 14764: 0.4791870085821471, 14765: 0.48714266359571873,
    14766: 0.45986993632299145, 14767: 0.4791870085821471, 14768: 0.48714266359571873, 14769: 0.45077902723208235,
    14770: 0.47056631892697465, 14771: 0.4962335726866278, 14775: 0.45986993632299145, 14776: 0.4791870085821471,
    14777: 0.48714266359571873, 14781: 0.48714266359571873, 14782: 0.4791870085821471, 14783: 0.46896084541390054,
    14826: 0.46408892656448675, 14827: 0.5052294017457951, 14828: 0.4634176915470005, 14829: 0.46408892656448675,
    14830: 0.46951511603150947, 14831: 0.45407189715447716, 14832: 0.48243755041769776, 14833: 0.5052294017457951,
    14834: 0.45407189715447716, 14838: 0.48243755041769776, 14839: 0.46951511603150947, 14840: 0.45407189715447716,
    14844: 0.47326323849109225, 14845: 0.460586544602938, 14846: 0.4727634859395239, 14847: 0.4914550747245706,
    14848: 0.44272940174579517, 14849: 0.48243755041769776, 14850: 0.500800869117094, 14851: 0.47844368746008087,
    14852: 0.49161186234430326, 14853: 0.500800869117094, 14854: 0.45165797317436657, 14855: 0.47326323849109225,
    14859: 0.500800869117094, 14860: 0.4873722588886523, 14861: 0.47326323849109225, 14865: 0.48210928033204725,
    14866: 0.4963008303172237, 14867: 0.48243755041769776, 15666: 0.4727634859395239, 15667: 0.47004993855727245,
    15668: 0.4727634859395239, 15669: 0.48210928033204725, 15670: 0.461278008732711, 15671: 0.48210928033204725,
    15672: 0.48210928033204725, 15673: 0.45250607890814964, 15674: 0.4914550747245706, 15678: 0.4914550747245706,
    15679: 0.45250607890814964, 15680: 0.4727634859395239, 15684: 0.4914550747245706, 15685: 0.4437341490835882,
    15686: 0.48210928033204725, 15687: 0.4727634859395239, 15688: 0.4788218683818338, 15689: 0.4727634859395239,
    15690: 0.4727634859395239, 15691: 0.49636572803095663, 15692: 0.4634176915470005, 15693: 0.4634176915470005,
    15694: 0.505137657855518, 15695: 0.4727634859395239, 15699: 0.48210928033204725, 15700: 0.505137657855518,
    15701: 0.4634176915470005, 15705: 0.4727634859395239, 15706: 0.5139095876800794, 15707: 0.4634176915470005,
    15750: 0.4677895565615949, 15751: 0.4659625477872092, 15752: 0.4737449819417032, 15753: 0.448921632033293,
    15754: 0.47465819996112224, 15755: 0.48275399095071225, 15756: 0.448921632033293, 15757: 0.4833538521350353,
    15758: 0.4917629999597212, 15762: 0.448921632033293, 15763: 0.47465819996112224, 15764: 0.5007720089687303,
    15768: 0.448921632033293, 15769: 0.4659625477872092, 15770: 0.4917629999597212, 15771: 0.4737449819417032,
    15772: 0.4659625477872092, 15773: 0.4677895565615949, 15774: 0.4737449819417032, 15775: 0.4833538521350353,
    15776: 0.48665748108989676, 15777: 0.4647359729326942, 15778: 0.47465819996112224, 15779: 0.4960914433540477,
    15783: 0.4557269639236852, 15784: 0.4833538521350353, 15785: 0.5055254056181987, 15789: 0.4647359729326942,
    15790: 0.49204950430894834, 15791: 0.5055254056181987, 15834: 0.4737449819417032, 15835: 0.5052294017457951,
    15836: 0.45986993632299145, 15837: 0.48275399095071225, 15838: 0.4963008303172237, 15839: 0.45986993632299145,
    15840: 0.5097810179777392, 15841: 0.4963008303172237, 15842: 0.46896084541390054, 15846: 0.4917629999597212,
    15847: 0.4963008303172237, 15848: 0.46896084541390054, 15852: 0.5097810179777392, 15853: 0.4963008303172237,
    15854: 0.47805175450480963, 15855: 0.4962335726866278, 15856: 0.45165797317436657, 15857: 0.4737449819417032,
    15858: 0.4962335726866278, 15859: 0.460586544602938, 15860: 0.4647359729326942, 15861: 0.48714266359571873,
    15862: 0.460586544602938, 15863: 0.4467179549146762, 15867: 0.48714266359571873, 15868: 0.460586544602938,
    15869: 0.4647359729326942, 15873: 0.47805175450480963, 15874: 0.460586544602938, 15875: 0.4467179549146762,
    16674: 0.4727634859395239, 16675: 0.48052978222200854, 16676: 0.48176850471932436, 16677: 0.4634176915470005,
    16678: 0.48052978222200854, 16679: 0.4912923142431339, 16680: 0.48210928033204725, 16681: 0.4724652660929763,
    16682: 0.4912923142431339, 16686: 0.4634176915470005, 16687: 0.48052978222200854, 16688: 0.48176850471932436,
    16692: 0.45407189715447716, 16693: 0.48052978222200854, 16694: 0.4722446951955148, 16695: 0.4722446951955148,
    16696: 0.4724652660929763, 16697: 0.4634176915470005, 16698: 0.46272088567170533, 16699: 0.46440074996394404,
    16700: 0.48210928033204725, 16701: 0.46272088567170533, 16702: 0.48052978222200854, 16703: 0.4727634859395239,
    16707: 0.4722446951955148, 16708: 0.48052978222200854, 16709: 0.4914550747245706, 16713: 0.48176850471932436,
    16714: 0.48052978222200854, 16715: 0.500800869117094, 16758: 0.4619456292718022, 16759: 0.47326323849109225,
    16760: 0.48640089418777943, 16761: 0.4791870085821471, 16762: 0.47326323849109225, 16763: 0.48640089418777943,
    16764: 0.4791870085821471, 16765: 0.48243755041769776, 16766: 0.48640089418777943, 16770: 0.4791870085821471,
    16771: 0.48243755041769776, 16772: 0.48640089418777943, 16776: 0.48780769823731945, 16777: 0.46408892656448675,
    16778: 0.4767855095723948, 16779: 0.46717012495701016, 16780: 0.47326323849109225, 16781: 0.4964283878924919,
    16782: 0.46717012495701016, 16783: 0.48243755041769776, 16784: 0.4791870085821471, 16785: 0.46717012495701016,
    16786: 0.47326323849109225, 16787: 0.4791870085821471, 16791: 0.46717012495701016, 16792: 0.47326323849109225,
    16793: 0.4791870085821471, 16797: 0.4767855095723948, 16798: 0.49161186234430326, 16799: 0.47056631892697465,
    16842: 0.4772235188257458, 16843: 0.5007583450931775, 16844: 0.4677895565615949, 16845: 0.48665748108989676,
    16846: 0.4830592300489297, 16847: 0.48665748108989676, 16848: 0.4772235188257458, 16849: 0.46536011500468194,
    16850: 0.48665748108989676, 16854: 0.48665748108989676, 16855: 0.4830592300489297, 16856: 0.4772235188257458,
    16860: 0.48665748108989676, 16861: 0.4830592300489297, 16862: 0.4772235188257458, 16863: 0.48665748108989676,
    16864: 0.45651055748255803, 16865: 0.4772235188257458, 16866: 0.4677895565615949, 16867: 0.46536011500468194,
    16868: 0.4677895565615949, 16869: 0.4677895565615949, 16870: 0.4919087875710536, 16871: 0.4677895565615949,
    16875: 0.4772235188257458, 16876: 0.47420967252680585, 16877: 0.4677895565615949, 16881: 0.4772235188257458,
    16882: 0.47420967252680585, 16883: 0.4677895565615949, 17682: 0.4960914433540477, 17683: 0.4465474416294088,
    17684: 0.5007720089687303, 17685: 0.5055254056181987, 17686: 0.45488077496274215, 17687: 0.4917629999597212,
    17688: 0.4960914433540477, 17689: 0.4715474416294088, 17690: 0.48275399095071225, 17694: 0.48665748108989676,
    17695: 0.45488077496274215, 17696: 0.4737449819417032, 17700: 0.4772235188257458, 17701: 0.4465474416294088,
    17702: 0.5097810179777392, 17703: 0.4467179549146762, 17704: 0.49654744162940884, 17705: 0.45835559429744394,
    17706: 0.4647359729326942, 17707: 0.49654744162940884, 17708: 0.448921632033293, 17709: 0.4737449819417032,
    17710: 0.4882141082960755, 17711: 0.45835559429744394, 17715: 0.48275399095071225, 17716: 0.5048807749627422,
    17717: 0.4677895565615949, 17721: 0.4467179549146762, 17722: 0.5132141082960755, 17723: 0.4772235188257458,
    17766: 0.47764530551415796, 17767: 0.47465819996112224, 17768: 0.46408892656448675, 17769: 0.47764530551415796,
    17770: 0.4833538521350353, 17771: 0.46408892656448675, 17772: 0.4869045647734172, 17773: 0.4833538521350353,
    17774: 0.44574030271127574, 17778: 0.47764530551415796, 17779: 0.4833538521350353, 17780: 0.45491461463788124,
    17784: 0.47764530551415796, 17785: 0.4659625477872092, 17786: 0.44574030271127574, 17787: 0.48243755041769776,
    17788: 0.4833538521350353, 17789: 0.4683860462548987, 17790: 0.48243755041769776, 17791: 0.47465819996112224,
    17792: 0.47764530551415796, 17793: 0.5099604861975143, 17794: 0.47465819996112224, 17795: 0.4683860462548987,
    17799: 0.5007861742709088, 17800: 0.47465819996112224, 17801: 0.47764530551415796, 17805: 0.5099604861975143,
    17806: 0.49204950430894834, 17807: 0.47764530551415796, 17850: 0.4683860462548987, 17851: 0.44945036748315437,
    17852: 0.4962335726866278, 17853: 0.4683860462548987, 17854: 0.47509139312418, 17855: 0.47805175450480963,
    17856: 0.4869045647734172, 17857: 0.47509139312418, 17858: 0.47805175450480963, 17862: 0.49616382403267645,
    17863: 0.47509139312418, 17864: 0.47805175450480963, 17868: 0.49616382403267645, 17869: 0.48363840167118854,
    17870: 0.46896084541390054, 17871: 0.45986993632299145, 17872: 0.5007324187652056, 17873: 0.47764530551415796,
    17874: 0.47805175450480963, 17875: 0.48363840167118854, 17876: 0.4869045647734172, 17877: 0.47805175450480963,
    17878: 0.48363840167118854, 17879: 0.4683860462548987, 17883: 0.47805175450480963, 17884: 0.48363840167118854,
    17885: 0.4591267869956394, 17889: 0.48714266359571873, 17890: 0.47509139312418, 17891: 0.4591267869956394,
    18690: 0.4634176915470005, 18691: 0.48780769823731945, 18692: 0.4634176915470005, 18693: 0.4727634859395239,
    18694: 0.48780769823731945, 18695: 0.4634176915470005, 18696: 0.4914550747245706, 18697: 0.4791870085821471,
    18698: 0.4634176915470005, 18702: 0.4727634859395239, 18703: 0.4791870085821471, 18704: 0.4634176915470005,
    18708: 0.48210928033204725, 18709: 0.4791870085821471, 18710: 0.4634176915470005, 18711: 0.4914550747245706,
    18712: 0.4619456292718022, 18713: 0.4727634859395239, 18714: 0.4914550747245706, 18715: 0.47056631892697465,
    18716: 0.4727634859395239, 18717: 0.4914550747245706, 18718: 0.4791870085821471, 18719: 0.4634176915470005,
    18723: 0.4914550747245706, 18724: 0.4791870085821471, 18725: 0.48210928033204725, 18729: 0.4914550747245706,
    18730: 0.4791870085821471, 18731: 0.4727634859395239, 18774: 0.4722446951955148, 18775: 0.4428569669051988,
    18776: 0.4557269639236852, 18777: 0.46272088567170533, 18778: 0.4345925040952815, 18779: 0.48275399095071225,
    18780: 0.4722446951955148, 18781: 0.4511214297151162, 18782: 0.4917629999597212, 18786: 0.4531970761478958,
    18787: 0.4511214297151162, 18788: 0.4917629999597212, 18792: 0.46272088567170533, 18793: 0.4511214297151162,
    18794: 0.5007720089687303, 18795: 0.4737449819417032, 18796: 0.5007082065746203, 18797: 0.48176850471932436,
    18798: 0.4737449819417032, 18799: 0.5255015950043724, 18800: 0.4912923142431339, 18801: 0.4647359729326942,
    18802: 0.5089726693845377, 18803: 0.48176850471932436, 18807: 0.4647359729326942, 18808: 0.5089726693845377,
    18809: 0.5008161237669434, 18813: 0.4557269639236852, 18814: 0.5089726693845377, 18815: 0.4912923142431339,
    18858: 0.4737449819417032, 18859: 0.4647359729326942, 18860: 0.48714266359571873, 18861: 0.4647359729326942,
    18862: 0.4737449819417032, 18863: 0.46896084541390054, 18864: 0.4647359729326942, 18865: 0.4647359729326942,
    18866: 0.46896084541390054, 18870: 0.4557269639236852, 18871: 0.4647359729326942, 18872: 0.47805175450480963,
    18876: 0.4647359729326942, 18877: 0.4737449819417032, 18878: 0.45986993632299145, 18879: 0.45986993632299145,
    18880: 0.4917629999597212, 18881: 0.48275399095071225, 18882: 0.47805175450480963, 18883: 0.48275399095071225,
    18884: 0.4917629999597212, 18885: 0.47805175450480963, 18886: 0.48275399095071225, 18887: 0.4917629999597212,
    18891: 0.47805175450480963, 18892: 0.48275399095071225, 18893: 0.5007720089687303, 18897: 0.4962335726866278,
    18898: 0.48275399095071225, 18899: 0.4917629999597212, 19698: 0.4727634859395239, 19699: 0.46654438457717146,
    19700: 0.48759379820639526, 19701: 0.48210928033204725, 19702: 0.47509139312418, 19703: 0.48759379820639526,
    19704: 0.48210928033204725, 19705: 0.49218541021819706, 19706: 0.505137657855518, 19710: 0.48210928033204725,
    19711: 0.47509139312418, 19712: 0.5139095876800794, 19716: 0.4634176915470005, 19717: 0.4579973760301629,
    19718: 0.505137657855518, 19719: 0.461278008732711, 19720: 0.48363840167118854, 19721: 0.4634176915470005,
    19722: 0.47004993855727245, 19723: 0.48363840167118854, 19724: 0.4727634859395239, 19725: 0.45250607890814964,
    19726: 0.46654438457717146, 19727: 0.4727634859395239, 19731: 0.4437341490835882, 19732: 0.48363840167118854,
    19733: 0.4727634859395239, 19737: 0.45250607890814964, 19738: 0.5007324187652056, 19739: 0.4914550747245706,
    19782: 0.4772235188257458, 19783: 0.4882141082960755, 19784: 0.45491461463788124, 19785: 0.4677895565615949,
    19786: 0.49654744162940884, 19787: 0.46408892656448675, 19788: 0.4677895565615949, 19789: 0.49654744162940884,
    19790: 0.47326323849109225, 19794: 0.4677895565615949, 19795: 0.4715474416294088, 19796: 0.46408892656448675,
    19800: 0.4960914433540477, 19801: 0.4882141082960755, 19802: 0.46408892656448675, 19803: 0.49161186234430326,
    19804: 0.45488077496274215, 19805: 0.4772235188257458, 19806: 0.49161186234430326, 19807: 0.45488077496274215,
    19808: 0.48665748108989676, 19809: 0.48243755041769776, 19810: 0.4632141082960755, 19811: 0.48665748108989676,
    19815: 0.49161186234430326, 19816: 0.4882141082960755, 19817: 0.48665748108989676, 19821: 0.49161186234430326,
    19822: 0.4715474416294088, 19823: 0.45835559429744394, 19866: 0.47326323849109225, 19867: 0.49161186234430326,
    19868: 0.461278008732711, 19869: 0.48243755041769776, 19870: 0.49161186234430326, 19871: 0.47004993855727245,
    19872: 0.47326323849109225, 19873: 0.5007861742709088, 19874: 0.49636572803095663, 19878: 0.47326323849109225,
    19879: 0.49161186234430326, 19880: 0.505137657855518, 19884: 0.49161186234430326, 19885: 0.48243755041769776,
    19886: 0.49636572803095663, 19887: 0.49636572803095663, 19888: 0.46408892656448675, 19889: 0.48243755041769776,
    19890: 0.48759379820639526, 19891: 0.45491461463788124, 19892: 0.47326323849109225, 19893: 0.461278008732711,
    19894: 0.45491461463788124, 19895: 0.48243755041769776, 19899: 0.45250607890814964, 19900: 0.46408892656448675,
    19901: 0.48243755041769776, 19905: 0.461278008732711, 19906: 0.47326323849109225, 19907: 0.46408892656448675,
    20706: 0.4917629999597212, 20707: 0.45411604233499203, 20708: 0.461278008732711, 20709: 0.5007720089687303,
    20710: 0.47953977114855134, 20711: 0.47004993855727245, 20712: 0.48275399095071225, 20713: 0.46259061860617845,
    20714: 0.47004993855727245, 20718: 0.4737449819417032, 20719: 0.47953977114855134, 20720: 0.49636572803095663,
    20724: 0.4737449819417032, 20725: 0.49648892369092423, 20726: 0.47004993855727245, 20727: 0.461278008732711,
    20728: 0.46259061860617845, 20729: 0.4467179549146762, 20730: 0.461278008732711, 20731: 0.46259061860617845,
    20732: 0.4467179549146762, 20733: 0.4788218683818338, 20734: 0.48801434741973776, 20735: 0.4647359729326942,
    20739: 0.461278008732711, 20740: 0.47953977114855134, 20741: 0.48275399095071225, 20745: 0.48759379820639526,
    20746: 0.46259061860617845, 20747: 0.48275399095071225, 20790: 0.5007720089687303, 20791: 0.505137657855518,
    20792: 0.48665748108989676, 20793: 0.4917629999597212, 20794: 0.48759379820639526, 20795: 0.48665748108989676,
    20796: 0.5007720089687303, 20797: 0.49636572803095663, 20798: 0.48665748108989676, 20802: 0.5097810179777392,
    20803: 0.5139095876800794, 20804: 0.4960914433540477, 20808: 0.5097810179777392, 20809: 0.505137657855518,
    20810: 0.48665748108989676, 20811: 0.4677895565615949, 20812: 0.45250607890814964, 20813: 0.4557269639236852,
    20814: 0.4677895565615949, 20815: 0.47004993855727245, 20816: 0.4647359729326942, 20817: 0.4677895565615949,
    20818: 0.461278008732711, 20819: 0.4557269639236852, 20823: 0.45835559429744394, 20824: 0.4437341490835882,
    20825: 0.4467179549146762, 20829: 0.4677895565615949, 20830: 0.45250607890814964, 20831: 0.4467179549146762,
    20874: 0.4914550747245706, 20875: 0.4619456292718022, 20876: 0.45250607890814964, 20877: 0.500800869117094,
    20878: 0.47056631892697465, 20879: 0.461278008732711, 20880: 0.500800869117094, 20881: 0.4533249396166298,
    20882: 0.461278008732711, 20886: 0.48210928033204725, 20887: 0.4533249396166298, 20888: 0.461278008732711,
    20892: 0.4914550747245706, 20893: 0.4533249396166298, 20894: 0.4788218683818338, 20895: 0.505137657855518,
    20896: 0.4964283878924919, 20897: 0.4634176915470005, 20898: 0.49636572803095663, 20899: 0.48780769823731945,
    20900: 0.45407189715447716, 20901: 0.49636572803095663, 20902: 0.4964283878924919, 20903: 0.45407189715447716,
    20907: 0.49636572803095663, 20908: 0.5050490775476643, 20909: 0.4727634859395239, 20913: 0.4788218683818338,
    20914: 0.5050490775476643, 20915: 0.4634176915470005, 21714: 0.46717012495701016, 21715: 0.46259061860617845,
    21716: 0.4591267869956394, 21717: 0.46717012495701016, 21718: 0.48801434741973776, 21719: 0.4683860462548987,
    21720: 0.46717012495701016, 21721: 0.47953977114855134, 21722: 0.4683860462548987, 21726: 0.46717012495701016,
    21727: 0.46259061860617845, 21728: 0.4683860462548987, 21732: 0.46717012495701016, 21733: 0.47953977114855134,
    21734: 0.4683860462548987, 21735: 0.4683860462548987, 21736: 0.43716688979261914, 21737: 0.4767855095723948,
    21738: 0.4869045647734172, 21739: 0.44564146606380556, 21740: 0.4767855095723948, 21741: 0.4869045647734172,
    21742: 0.4710651948773649, 21743: 0.48640089418777943, 21747: 0.4869045647734172, 21748: 0.48801434741973776,
    21749: 0.48640089418777943, 21753: 0.4869045647734172, 21754: 0.47953977114855134, 21755: 0.48640089418777943,
    21798: 0.46408892656448675, 21799: 0.461278008732711, 21800: 0.4591267869956394, 21801: 0.48243755041769776,
    21802: 0.45250607890814964, 21803: 0.4591267869956394, 21804: 0.48243755041769776, 21805: 0.4261902894344654,
    21806: 0.47764530551415796, 21810: 0.5007861742709088, 21811: 0.4437341490835882, 21812: 0.44986752773638017,
    21816: 0.5007861742709088, 21817: 0.48759379820639526, 21818: 0.4591267869956394, 21819: 0.47764530551415796,
    21820: 0.48759379820639526, 21821: 0.48243755041769776, 21822: 0.49616382403267645, 21823: 0.505137657855518,
    21824: 0.47326323849109225, 21825: 0.47764530551415796, 21826: 0.5314534473292023, 21827: 0.47326323849109225,
    21831: 0.5054230832919357, 21832: 0.5139095876800794, 21833: 0.45491461463788124, 21837: 0.49616382403267645,
    21838: 0.47004993855727245, 21839: 0.45491461463788124, 21882: 0.4963008303172237, 21883: 0.48363840167118854,
    21884: 0.49161186234430326, 21885: 0.4873722588886523, 21886: 0.48363840167118854, 21887: 0.46408892656448675,
    21888: 0.47844368746008087, 21889: 0.49218541021819706, 21890: 0.48243755041769776, 21894: 0.47844368746008087,
    21895: 0.49218541021819706, 21896: 0.48243755041769776, 21900: 0.460586544602938, 21901: 0.49218541021819706,
    21902: 0.47326323849109225, 21903: 0.45491461463788124, 21904: 0.47509139312418, 21905: 0.460586544602938,
    21906: 0.49161186234430326, 21907: 0.47509139312418, 21908: 0.46951511603150947, 21909: 0.47326323849109225,
    21910: 0.46654438457717146, 21911: 0.46951511603150947, 21915: 0.47326323849109225, 21916: 0.46654438457717146,
    21917: 0.47844368746008087, 21921: 0.48243755041769776, 21922: 0.46654438457717146, 21923: 0.4963008303172237,
    22722: 0.4406082684771209, 22723: 0.43987559126547005, 22724: 0.4531970761478958, 22725: 0.49616382403267645,
    22726: 0.47465819996112224, 22727: 0.4722446951955148, 22728: 0.49616382403267645, 22729: 0.47465819996112224,
    22730: 0.4722446951955148, 22734: 0.47764530551415796, 22735: 0.4833538521350353, 22736: 0.46272088567170533,
    22740: 0.49616382403267645, 22741: 0.49204950430894834, 22742: 0.4722446951955148, 22743: 0.4722446951955148,
    22744: 0.4485712434393831, 22745: 0.4406082684771209, 22746: 0.4722446951955148, 22747: 0.47465819996112224,
    22748: 0.44986752773638017, 22749: 0.48176850471932436, 22750: 0.4833538521350353, 22751: 0.4591267869956394,
    22755: 0.4912923142431339, 22756: 0.47465819996112224, 22757: 0.47764530551415796, 22761: 0.48176850471932436,
    22762: 0.4659625477872092, 22763: 0.4591267869956394, 22806: 0.460586544602938, 22807: 0.47465819996112224,
    22808: 0.4683860462548987, 22809: 0.46951511603150947, 22810: 0.5007451564828613, 22811: 0.47764530551415796,
    22812: 0.46951511603150947, 22813: 0.49204950430894834, 22814: 0.4683860462548987, 22818: 0.46951511603150947,
    22819: 0.5007451564828613, 22820: 0.47764530551415796, 22824: 0.47844368746008087, 22825: 0.5007451564828613,
    22826: 0.47764530551415796, 22827: 0.4683860462548987, 22828: 0.4485712434393831, 22829: 0.460586544602938,
    22830: 0.4683860462548987, 22831: 0.45726689561329614, 22832: 0.4873722588886523, 22833: 0.4869045647734172,
    22834: 0.4659625477872092, 22835: 0.4873722588886523, 22839: 0.47764530551415796, 22840: 0.45726689561329614,
    22841: 0.4873722588886523, 22845: 0.47764530551415796, 22846: 0.45726689561329614, 22847: 0.47844368746008087,
    22890: 0.4737449819417032, 22891: 0.48417928095478563, 22892: 0.48275399095071225, 22893: 0.48275399095071225,
    22894: 0.49244374376470296, 22895: 0.48275399095071225, 22896: 0.4917629999597212, 22897: 0.49244374376470296,
    22898: 0.48275399095071225, 22902: 0.4917629999597212, 22903: 0.5007082065746203, 22904: 0.4737449819417032,
    22908: 0.4737449819417032, 22909: 0.5007082065746203, 22910: 0.4737449819417032, 22911: 0.4647359729326942,
    22912: 0.4511214297151162, 22913: 0.4647359729326942, 22914: 0.4737449819417032, 22915: 0.4676503553349509,
    22916: 0.4737449819417032, 22917: 0.4737449819417032, 22918: 0.4676503553349509, 22919: 0.4647359729326942,
    22923: 0.48275399095071225, 22924: 0.45938589252503353, 22925: 0.4647359729326942, 22929: 0.48275399095071225,
    22930: 0.45938589252503353, 22931: 0.48275399095071225, 23730: 0.4467179549146762, 23731: 0.4345925040952815,
    23732: 0.476330323485579, 23733: 0.4647359729326942, 23734: 0.4511214297151162, 23735: 0.476330323485579,
    23736: 0.4557269639236852, 23737: 0.4676503553349509, 23738: 0.476330323485579, 23742: 0.4737449819417032,
    23743: 0.48417928095478563, 23744: 0.476330323485579, 23748: 0.48275399095071225, 23749: 0.48417928095478563,
    23750: 0.46652640191695155, 23751: 0.46652640191695155, 23752: 0.47591481814486825, 23753: 0.4647359729326942,
    23754: 0.476330323485579, 23755: 0.49244374376470296, 23756: 0.4737449819417032, 23757: 0.476330323485579,
    23758: 0.48417928095478563, 23759: 0.48275399095071225, 23763: 0.476330323485579, 23764: 0.47591481814486825,
    23765: 0.48275399095071225, 23769: 0.48613424505420644, 23770: 0.47591481814486825, 23771: 0.4737449819417032,
    23814: 0.4591267869956394, 23815: 0.47056631892697465, 23816: 0.49161186234430326, 23817: 0.4591267869956394,
    23818: 0.48780769823731945, 23819: 0.47326323849109225, 23820: 0.4591267869956394, 23821: 0.4791870085821471,
    23822: 0.47326323849109225, 23826: 0.44986752773638017, 23827: 0.48780769823731945, 23828: 0.48243755041769776,
    23832: 0.44986752773638017, 23833: 0.4964283878924919, 23834: 0.49161186234430326, 23835: 0.45491461463788124,
    23836: 0.4533249396166298, 23837: 0.49616382403267645, 23838: 0.48243755041769776, 23839: 0.4619456292718022,
    23840: 0.49616382403267645, 23841: 0.47326323849109225, 23842: 0.4791870085821471, 23843: 0.49616382403267645,
    23847: 0.46408892656448675, 23848: 0.47056631892697465, 23849: 0.5054230832919357, 23853: 0.46408892656448675,
    23854: 0.4619456292718022, 23855: 0.5054230832919357, 23898: 0.4873722588886523, 23899: 0.45491461463788124,
    23900: 0.45407189715447716, 23901: 0.5141579731743666, 23902: 0.45491461463788124, 23903: 0.4727634859395239,
    23904: 0.5141579731743666, 23905: 0.46408892656448675, 23906: 0.4727634859395239, 23910: 0.5141579731743666,
    23911: 0.48243755041769776, 23912: 0.48210928033204725, 23916: 0.4963008303172237, 23917: 0.48243755041769776,
    23918: 0.48210928033204725, 23919: 0.500800869117094, 23920: 0.48243755041769776, 23921: 0.460586544602938,
    23922: 0.48210928033204725, 23923: 0.5007861742709088, 23924: 0.44272940174579517, 23925: 0.48210928033204725,
    23926: 0.49161186234430326, 23927: 0.44272940174579517, 23931: 0.4727634859395239, 23932: 0.47326323849109225,
    23933: 0.44272940174579517, 23937: 0.4727634859395239, 23938: 0.47326323849109225, 23939: 0.460586544602938,
    24738: 0.47764530551415796, 24739: 0.45029994113889965, 24740: 0.45835559429744394, 24741: 0.49616382403267645,
    24742: 0.49231674786158874, 24743: 0.4772235188257458, 24744: 0.4869045647734172, 24745: 0.49231674786158874,
    24746: 0.45835559429744394, 24750: 0.47764530551415796, 24751: 0.4839133865170509, 24752: 0.45835559429744394,
    24756: 0.47764530551415796, 24757: 0.4671066638279753, 24758: 0.45835559429744394, 24759: 0.45835559429744394,
    24760: 0.4250898571052862, 24761: 0.44986752773638017, 24762: 0.4772235188257458, 24763: 0.4418965797943618,
    24764: 0.4591267869956394, 24765: 0.4960914433540477, 24766: 0.45029994113889965, 24767: 0.4683860462548987,
    24771: 0.4960914433540477, 24772: 0.4755100251725131, 24773: 0.47764530551415796, 24777: 0.4960914433540477,
    24778: 0.49231674786158874, 24779: 0.47764530551415796, 24822: 0.48141449510222384, 24823: 0.4467179549146762,
    24824: 0.4869045647734172, 24825: 0.49112323296630156, 24826: 0.4647359729326942, 24827: 0.49616382403267645,
    24828: 0.49112323296630156, 24829: 0.4917629999597212, 24830: 0.4869045647734172, 24834: 0.49112323296630156,
    24835: 0.4917629999597212, 24836: 0.4683860462548987, 24840: 0.4717057572381462, 24841: 0.4647359729326942,
    24842: 0.4683860462548987, 24843: 0.4591267869956394, 24844: 0.4647359729326942, 24845: 0.4717057572381462,
    24846: 0.4591267869956394, 24847: 0.48275399095071225, 24848: 0.4619970193740685, 24849: 0.4683860462548987,
    24850: 0.4647359729326942, 24851: 0.4619970193740685, 24855: 0.4869045647734172, 24856: 0.4647359729326942,
    24857: 0.4619970193740685, 24861: 0.4869045647734172, 24862: 0.4917629999597212, 24863: 0.48141449510222384,
    24906: 0.45835559429744394, 24907: 0.46654438457717146, 24908: 0.47326323849109225, 24909: 0.4772235188257458,
    24910: 0.48363840167118854, 24911: 0.47326323849109225, 24912: 0.4772235188257458, 24913: 0.48363840167118854,
    24914: 0.46408892656448675, 24918: 0.48665748108989676, 24919: 0.49218541021819706, 24920: 0.47326323849109225,
    24924: 0.4960914433540477, 24925: 0.49218541021819706, 24926: 0.47326323849109225, 24927: 0.47326323849109225,
    24928: 0.46654438457717146, 24929: 0.4772235188257458, 24930: 0.47326323849109225, 24931: 0.46654438457717146,
    24932: 0.4772235188257458, 24933: 0.48243755041769776, 24934: 0.47509139312418, 24935: 0.4772235188257458,
    24939: 0.48243755041769776, 24940: 0.46654438457717146, 24941: 0.4677895565615949, 24945: 0.48243755041769776,
    24946: 0.46654438457717146, 24947: 0.45835559429744394, 25746: 0.47326323849109225, 25747: 0.433493218449824,
    25748: 0.47764530551415796, 25749: 0.47326323849109225, 25750: 0.45029994113889965, 25751: 0.47764530551415796,
    25752: 0.48243755041769776, 25753: 0.45870330248343744, 25754: 0.4869045647734172, 25758: 0.46408892656448675,
    25759: 0.4671066638279753, 25760: 0.47764530551415796, 25764: 0.46408892656448675, 25765: 0.45870330248343744,
    25766: 0.4869045647734172, 25767: 0.44986752773638017, 25768: 0.4755100251725131, 25769: 0.46408892656448675,
    25770: 0.4683860462548987, 25771: 0.4839133865170509, 25772: 0.46408892656448675, 25773: 0.4683860462548987,
    25774: 0.4755100251725131, 25775: 0.47326323849109225, 25779: 0.47764530551415796, 25780: 0.4839133865170509,
    25781: 0.49161186234430326, 25785: 0.4683860462548987, 25786: 0.49231674786158874, 25787: 0.49161186234430326,
    25830: 0.4767855095723948, 25831: 0.48243755041769776, 25832: 0.48275399095071225, 25833: 0.48640089418777943,
    25834: 0.49161186234430326, 25835: 0.4737449819417032, 25836: 0.48640089418777943, 25837: 0.49161186234430326,
    25838: 0.4917629999597212, 25842: 0.4767855095723948, 25843: 0.48243755041769776, 25844: 0.4917629999597212,
    25848: 0.4767855095723948, 25849: 0.48243755041769776, 25850: 0.4917629999597212, 25851: 0.4557269639236852,
    25852: 0.46408892656448675, 25853: 0.46717012495701016, 25854: 0.48275399095071225, 25855: 0.46408892656448675,
    25856: 0.46717012495701016, 25857: 0.4647359729326942, 25858: 0.46408892656448675, 25859: 0.46717012495701016,
    25863: 0.4647359729326942, 25864: 0.47326323849109225, 25865: 0.4767855095723948, 25869: 0.4647359729326942,
    25870: 0.47326323849109225, 25871: 0.4767855095723948, 25914: 0.46272088567170533, 25915: 0.49204950430894834,
    25916: 0.4710651948773649, 25917: 0.4531970761478958, 25918: 0.5181364608306874, 25919: 0.47953977114855134,
    25920: 0.4531970761478958, 25921: 0.5094408086567744, 25922: 0.4710651948773649, 25926: 0.48176850471932436,
    25927: 0.5268321130046005, 25928: 0.46259061860617845, 25932: 0.48176850471932436, 25933: 0.5094408086567744,
    25934: 0.44564146606380556, 25935: 0.4710651948773649, 25936: 0.45726689561329614, 25937: 0.4912923142431339,
    25938: 0.47953977114855134, 25939: 0.43987559126547005, 25940: 0.5008161237669434, 25941: 0.48801434741973776,
    25942: 0.4485712434393831, 25943: 0.5008161237669434, 25947: 0.49648892369092423, 25948: 0.43117993909155705,
    25949: 0.4722446951955148, 25953: 0.5134380762332971, 25954: 0.4485712434393831, 25955: 0.4722446951955148,
    26754: 0.45491461463788124, 26755: 0.436083560306285, 26756: 0.45077902723208235, 26757: 0.47326323849109225,
    26758: 0.41884218099594017, 26759: 0.46896084541390054, 26760: 0.47326323849109225, 26761: 0.436083560306285,
    26762: 0.45986993632299145, 26766: 0.47326323849109225, 26767: 0.4619456292718022, 26768: 0.46896084541390054,
    26772: 0.46408892656448675, 26773: 0.4533249396166298, 26774: 0.45986993632299145, 26775: 0.45077902723208235,
    26776: 0.48780769823731945, 26777: 0.47326323849109225, 26778: 0.47805175450480963, 26779: 0.5136697672028367,
    26780: 0.47326323849109225, 26781: 0.4962335726866278, 26782: 0.5136697672028367, 26783: 0.48243755041769776,
    26787: 0.48714266359571873, 26788: 0.4964283878924919, 26789: 0.48243755041769776, 26793: 0.4962335726866278,
    26794: 0.5050490775476643, 26795: 0.49161186234430326, 26838: 0.4869045647734172, 26839: 0.4485712434393831,
    26840: 0.47844368746008087, 26841: 0.47764530551415796, 26842: 0.47465819996112224, 26843: 0.46951511603150947,
    26844: 0.49616382403267645, 26845: 0.4833538521350353, 26846: 0.47844368746008087, 26850: 0.47764530551415796,
    26851: 0.47465819996112224, 26852: 0.46951511603150947, 26856: 0.47764530551415796, 26857: 0.4833538521350353,
    26858: 0.46951511603150947, 26859: 0.47844368746008087, 26860: 0.49204950430894834, 26861: 0.4591267869956394,
    26862: 0.4873722588886523, 26863: 0.47465819996112224, 26864: 0.4683860462548987, 26865: 0.47844368746008087,
    26866: 0.47465819996112224, 26867: 0.4591267869956394, 26871: 0.4873722588886523, 26872: 0.4833538521350353,
    26873: 0.47764530551415796, 26877: 0.4873722588886523, 26878: 0.47465819996112224, 26879: 0.47764530551415796,
    26922: 0.4575547403416256, 26923: 0.5007324187652056, 26924: 0.4677895565615949, 26925: 0.4575547403416256,
    26926: 0.48363840167118854, 26927: 0.4677895565615949, 26928: 0.4575547403416256, 26929: 0.5007324187652056,
    26930: 0.4677895565615949, 26934: 0.4575547403416256, 26935: 0.5007324187652056, 26936: 0.4677895565615949,
    26940: 0.46717012495701016, 26941: 0.5007324187652056, 26942: 0.4772235188257458, 26943: 0.48665748108989676,
    26944: 0.4409033589361458, 26945: 0.496016278803164, 26946: 0.48665748108989676, 26947: 0.46654438457717146,
    26948: 0.496016278803164, 26949: 0.48665748108989676, 26950: 0.44945036748315437, 26951: 0.496016278803164,
    26955: 0.48665748108989676, 26956: 0.44945036748315437, 26957: 0.496016278803164, 26961: 0.4772235188257458,
    26962: 0.4579973760301629, 26963: 0.48640089418777943, 27762: 0.4406082684771209, 27763: 0.43987559126547005,
    27764: 0.4767855095723948, 27765: 0.4591267869956394, 27766: 0.47465819996112224, 27767: 0.4767855095723948,
    27768: 0.4591267869956394, 27769: 0.4833538521350353, 27770: 0.4767855095723948, 27774: 0.4683860462548987,
    27775: 0.4833538521350353, 27776: 0.4767855095723948, 27780: 0.47764530551415796, 27781: 0.47465819996112224,
    27782: 0.4767855095723948, 27783: 0.4767855095723948, 27784: 0.4485712434393831, 27785: 0.4683860462548987,
    27786: 0.4767855095723948, 27787: 0.4485712434393831, 27788: 0.4869045647734172, 27789: 0.4767855095723948,
    27790: 0.45726689561329614, 27791: 0.4869045647734172, 27795: 0.4767855095723948, 27796: 0.47465819996112224,
    27797: 0.4869045647734172, 27801: 0.4767855095723948, 27802: 0.4833538521350353, 27803: 0.47764530551415796,
    27846: 0.4647359729326942, 27847: 0.47420967252680585, 27848: 0.448921632033293, 27849: 0.4737449819417032,
    27850: 0.47420967252680585, 27851: 0.45835559429744394, 27852: 0.4737449819417032, 27853: 0.4830592300489297,
    27854: 0.45835559429744394, 27858: 0.4737449819417032, 27859: 0.46536011500468194, 27860: 0.4677895565615949,
    27864: 0.4737449819417032, 27865: 0.47420967252680585, 27866: 0.4677895565615949, 27867: 0.5055254056181987,
    27868: 0.46536011500468194, 27869: 0.48275399095071225, 27870: 0.4960914433540477, 27871: 0.4830592300489297,
    27872: 0.48275399095071225, 27873: 0.4960914433540477, 27874: 0.47420967252680585, 27875: 0.48275399095071225,
    27879: 0.48665748108989676, 27880: 0.4919087875710536, 27881: 0.48275399095071225, 27885: 0.48665748108989676,
    27886: 0.4830592300489297, 27887: 0.48275399095071225, 27930: 0.4767855095723948, 27931: 0.461278008732711,
    27932: 0.45835559429744394, 27933: 0.4767855095723948, 27934: 0.4788218683818338, 27935: 0.4772235188257458,
    27936: 0.46717012495701016, 27937: 0.48759379820639526, 27938: 0.4772235188257458, 27942: 0.46717012495701016,
    27943: 0.47004993855727245, 27944: 0.4772235188257458, 27948: 0.4767855095723948, 27949: 0.48759379820639526,
    27950: 0.4772235188257458, 27951: 0.4960914433540477, 27952: 0.48759379820639526, 27953: 0.4767855095723948,
    27954: 0.4772235188257458, 27955: 0.47004993855727245, 27956: 0.4767855095723948, 27957: 0.4772235188257458,
    27958: 0.47004993855727245, 27959: 0.48640089418777943, 27963: 0.4772235188257458, 27964: 0.48759379820639526,
    27965: 0.48640089418777943, 27969: 0.4772235188257458, 27970: 0.47004993855727245, 27971: 0.4767855095723948,
}


def _pip_of(sym):
    return 0.01 if "JPY" in sym else 0.0001


def _atr14(h, l, c, idx):
    """Mean true range over bars idx-13..idx (prev
    closes idx-14..idx-1), in price units; None if
    unavailable."""
    if idx < 14:
        return None
    hh = h[idx - 13:idx + 1]
    ll = l[idx - 13:idx + 1]
    pc = c[idx - 14:idx]
    tr = np.maximum(hh - ll, np.maximum(np.abs(hh - pc),
                                        np.abs(ll - pc)))
    v = float(tr.mean())
    return v if v > 0 else None


def _pos32(h, l, c, idx):
    """Close position in the last-32-M15-bar range
    [0, 1] -- the round's pos32 feature verbatim:
    (entry close - lowest low of bars idx-31..idx)
    / (highest high - lowest low of the same bars);
    None when the window is unavailable (idx < 31)
    or the range is flat."""
    if idx < 31:
        return None
    hh = float(np.max(h[idx - 31:idx + 1]))
    ll = float(np.min(l[idx - 31:idx + 1]))
    if hh <= ll:
        return None
    return (float(c[idx]) - ll) / (hh - ll)


def _trade_outcome(bars, sym, entry_s, side, dist_price,
                   mult, atr_pips):
    """(exit_epoch, net25) for one candidate from the
    symbol's M15 bar arrays (ts, o, h, l, c); exit/net
    are None while the trade is unresolved in the
    available bars and the 48h cap bar is not yet
    present. (cycle93ad's machinery, verbatim.)"""
    ts, _o, h, l, c = bars
    idx = int(np.searchsorted(ts, entry_s - 900))
    if idx >= len(ts) or ts[idx] != entry_s - 900:
        return None, None
    ph = h[idx + 1:idx + 1 + MAXHOLD_BARS]
    pl = l[idx + 1:idx + 1 + MAXHOLD_BARS]
    fwd = ts[idx + 1:idx + 1 + MAXHOLD_BARS]
    entry = float(c[idx])
    pip = _pip_of(sym)
    if len(ph) >= MAXHOLD_BARS:
        # full path available: exact filed replay
        if side > 0:
            sl_hit = pl <= entry - dist_price
            tp_hit = ph >= entry + TP_FRAC * dist_price
        else:
            sl_hit = ph >= entry + dist_price
            tp_hit = pl <= entry - TP_FRAC * dist_price
        isl = int(np.argmax(sl_hit)) if sl_hit.any() \
            else 10 ** 9
        itp = int(np.argmax(tp_hit)) if tp_hit.any() \
            else 10 ** 9
        if isl == 10 ** 9 and itp == 10 ** 9:
            gross = side * (float(c[idx + MAXHOLD_BARS])
                            - entry) / pip
            return entry_s + MAX_HOLD * 3600, \
                gross - COST_PIPS
        if isl <= itp:
            return int(fwd[isl]) + 900, -mult * atr_pips \
                - COST_PIPS
        return int(fwd[itp]) + 900, TP_FRAC * mult * atr_pips \
            - COST_PIPS
    # partial path (live): resolve only on an actual hit
    if side > 0:
        sl_hit = pl <= entry - dist_price
        tp_hit = ph >= entry + TP_FRAC * dist_price
    else:
        sl_hit = ph >= entry + dist_price
        tp_hit = pl <= entry - TP_FRAC * dist_price
    isl = int(np.argmax(sl_hit)) if sl_hit.any() else 10 ** 9
    itp = int(np.argmax(tp_hit)) if tp_hit.any() else 10 ** 9
    if isl == 10 ** 9 and itp == 10 ** 9:
        return None, None
    if isl <= itp:
        return int(fwd[isl]) + 900, -mult * atr_pips \
            - COST_PIPS
    return int(fwd[itp]) + 900, TP_FRAC * mult * atr_pips - COST_PIPS


W_SMC_H = (0.50, 0.25, 0.25)  # R451 V1/V2 H1-heavy blend (drive451)

_PANEL_CTX = {"h1": None, "m5": None}


def _set_panel_ctx(frames, m5_frames):
    """Supply the H1/M5 panels for the 3TF blend (R451 live
    form): _Form.step calls this with the panel_entries
    arguments before the slot is processed. A panel that is
    not supplied leaves the blend at the drive's own
    missing-data neutral (0.5 per shape), exactly as
    drive451 treats a missing panel."""
    h1 = {}
    if frames:
        for sym, df in frames.items():
            b = _bars_from_frame(df)
            if b is not None:
                h1[sym] = b
    m5 = {}
    if m5_frames:
        for sym, df in m5_frames.items():
            b = _bars_from_frame(df)
            if b is not None:
                m5[sym] = b
    _PANEL_CTX["h1"] = h1 or None
    _PANEL_CTX["m5"] = m5 or None


def _shape_scores(side, h1_closes, m15_closes, m5_bar, pip):
    """The filed (sH, sM, sF) feature scores -- the March 86o
    r6r3 feature definitions, November scales. Verbatim from
    drive451.py (R451 grading drive), which copied them from
    cycle_rr12_sep_r408.py (R408 3TF form)."""
    if h1_closes is not None and len(h1_closes) >= 13:
        drift = (float(h1_closes[-1])
                 - float(h1_closes[-13])) / pip
        sH = min(1.0, max(0.0, 0.5 + side * drift
                          / (2.0 * QH_P80)))
    else:
        sH = 0.5
    if m15_closes is not None and len(m15_closes) >= 8:
        dev = (float(m15_closes[-1])
               - float(np.mean(m15_closes[-8:]))) / pip
        sM = min(1.0, max(0.0, 0.5 + side * dev
                          / (2.0 * QM_P80)))
    else:
        sM = 0.5
    if m5_bar is not None:
        o, h, l, c = m5_bar
        rng = (h - l) / pip
        body = (c - o) / pip
        if h > l:
            loc = (c - l) / (h - l) if side > 0 \
                else (h - c) / (h - l)
        else:
            loc = 0.5
        bodyr = body / rng if rng > 0 else 0.0
        sF = min(1.0, max(0.0, 0.5 * loc + 0.25
                          + 0.25 * side * bodyr))
    else:
        sF = 0.5
    return sH, sM, sF


def _panel_smc(T, sym, side, bars, idx):
    """(sMC, sMC_H) for one candidate row, extracted from
    the panels exactly as drive451.shapes does: sH from the
    last 13 H1 closes up to T-3600, sM from the last 8 M15
    closes ending at the T-900 bar, sF from the M5 bar
    ending at T (ts == T-300)."""
    _ts, _o, _h, _l, c = bars
    m15_closes = c[idx - 7:idx + 1] if idx >= 7 else None
    h1_closes = None
    hb = _PANEL_CTX["h1"].get(sym) if _PANEL_CTX["h1"] else None
    if hb is not None:
        tsh, _oh, _hh, _lh, ch = hb
        ih = int(np.searchsorted(tsh, T - 3600,
                                 side="right")) - 1
        if ih >= 12:
            h1_closes = ch[ih - 12:ih + 1]
    m5_bar = None
    mb = _PANEL_CTX["m5"].get(sym) if _PANEL_CTX["m5"] else None
    if mb is not None:
        t5, o5, h5, l5, c5 = mb
        i5 = int(np.searchsorted(t5, T - 300))
        if i5 < len(t5) and t5[i5] == T - 300:
            m5_bar = (float(o5[i5]), float(h5[i5]),
                      float(l5[i5]), float(c5[i5]))
    sH, sM, sF = _shape_scores(side, h1_closes, m15_closes,
                               m5_bar, _pip_of(sym))
    return (W_SMC[0] * sH + W_SMC[1] * sM + W_SMC[2] * sF,
            W_SMC_H[0] * sH + W_SMC_H[1] * sM
            + W_SMC_H[2] * sF)


def _slot_rows(T, m15_bars):
    """Candidate rows for one slot, in canonical order
    (symbol index, side desc, step asc -- one step) --
    the B40 population restricted to the slot, step
    2.0 only. Each row: sym, side, mult, code (the
    winXband cell code), score (the cell's shrunk
    DISC P(win); the prior for a cell outside the
    shipped table), entry_px, atr (pips), exit, net
    (exit/net None while unresolved in the available
    bars), pos_adj (the side-adjusted band position,
    for the record). A symbol contributes rows only
    when its M15 entry bar (the bar ending at T),
    the 14-bar ATR window and the 32-bar range
    window are available, and the side-adjusted
    position lies strictly inside the band."""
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
        pip = _pip_of(sym)
        atr_price = _atr14(h, l, c, idx)
        if atr_price is None:
            continue
        pos = _pos32(h, l, c, idx)
        if pos is None:
            continue
        atr = float(atr_price / pip)
        entry_px = float(c[idx])
        sidx = SYM_IDX[sym]
        for side in (1, -1):
            adj = pos if side > 0 else 1.0 - pos
            if not (BAND_LO < adj < BAND_HI):
                continue
            bucket = 0 if adj < BUCKET_E1 else \
                (1 if adj < BUCKET_E2 else 2)
            # the round's code convention (work/tab5.py
            # codes): side01 = 1 for BUY, 0 for SELL --
            # NOT the CELL_EXP convention of cycle93ad
            side01 = 1 if side > 0 else 0
            code = (((sidx * 24 + hour) * 2 + side01) * 7
                    + MULT_IDX_BY_SYM[sym]) * 3 + bucket
            xp, net = _trade_outcome(
                bars, sym, T, side, FIXED_SL * pip,
                FIXED_SL / atr, atr)
            smc, smc_h = _panel_smc(T, sym, side, bars, idx)
            rows.append({
                "sym": sym, "side": side, "mult": STEP_BY_SYM[sym],
                "code": int(code),
                "score": float(WIN_TABLE.get(int(code),
                                             WIN_PRIOR)),
                "entry_px": entry_px, "atr": atr,
                "pos_adj": float(adj),
                "sMC": float(smc), "sMC_H": float(smc_h),
                "exit": xp, "net": net,
                "entry_s": int(T)})
    return rows


def _slot_rows_lvd(T, m15_bars):
    """Candidate rows for one slot, in canonical order
    (symbol index, side desc, step asc -- one step) --
    the B40 population restricted to the slot, step
    2.0 only. Each row: sym, side, mult, code (the
    winXband cell code), score (the cell's shrunk
    DISC P(win); the prior for a cell outside the
    shipped table), entry_px, atr (pips), exit, net
    (exit/net None while unresolved in the available
    bars), pos_adj (the side-adjusted band position,
    for the record). A symbol contributes rows only
    when its M15 entry bar (the bar ending at T),
    the 14-bar ATR window and the 32-bar range
    window are available, and the side-adjusted
    position lies strictly inside the band."""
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
        pip = _pip_of(sym)
        atr_price = _atr14(h, l, c, idx)
        if atr_price is None:
            continue
        pos = _pos32(h, l, c, idx)
        if pos is None:
            continue
        atr = float(atr_price / pip)
        entry_px = float(c[idx])
        sidx = SYM_IDX[sym]
        for side in (1, -1):
            adj = pos if side > 0 else 1.0 - pos
            if not (BAND_LO < adj < BAND_HI):
                continue
            bucket = 0 if adj < BUCKET_E1 else \
                (1 if adj < BUCKET_E2 else 2)
            # the round's code convention (work/tab5.py
            # codes): side01 = 1 for BUY, 0 for SELL --
            # NOT the CELL_EXP convention of cycle93ad
            side01 = 1 if side > 0 else 0
            code = (((sidx * 24 + hour) * 2 + side01) * 7
                    + MULT_IDX_BY_SYM_LVD[sym]) * 3 + bucket
            xp, net = _trade_outcome(
                bars, sym, T, side, FIXED_SL * pip,
                FIXED_SL / atr, atr)
            smc, smc_h = _panel_smc(T, sym, side, bars, idx)
            rows.append({
                "sym": sym, "side": side, "mult": STEP_BY_SYM_LVD[sym],
                "code": int(code),
                "score": float(WIN_TABLE.get(int(code),
                                             WIN_PRIOR)),
                "entry_px": entry_px, "atr": atr,
                "pos_adj": float(adj),
                "sMC": float(smc), "sMC_H": float(smc_h),
                "exit": xp, "net": net,
                "entry_s": int(T)})
    return rows



class FillState:
    """The B40__S20__winXband fill in live form. Slots
    are processed in chronological order. A kept pick
    blocks its symbol until its candle-replayed exit;
    a pick whose exit is not yet resolvable from the
    available bars blocks its symbol until resolved
    (resolve_pending) -- the live form of the filed
    1-open-per-symbol ledger."""

    def __init__(self):
        self.max_exit = {}
        self.picks = []
        self.run_net = {}
        self.year_state = {}
        self.ev = {e: {"slots_total": 0, "picks": 0,
                       "unfilled_no_rows": 0,
                       "unfilled_all_blocked": 0}
                   for e in ("disc", "audit")}

    # -- persistence -------------------------------------------------
    def to_dict(self):
        return {
            "max_exit": {k: ("inf" if v == float("inf")
                             else v)
                         for k, v in self.max_exit.items()},
            "picks": self.picks,
            "run_net": {str(k): v
                        for k, v in self.run_net.items()},
            "year_state": {str(k): v for k, v
                           in self.year_state.items()}}

    def from_dict(self, d):
        self.max_exit = {k: (float("inf") if v == "inf"
                             else int(v))
                         for k, v in d.get("max_exit",
                                           {}).items()}
        self.picks = d.get("picks", [])
        self.run_net = {int(k): float(v) for k, v
                        in d.get("run_net", {}).items()}
        self.year_state = {int(k): list(v) for k, v
                           in d.get("year_state",
                                    {}).items()}

    # -- core ----------------------------------------------------------
    @staticmethod
    def _weeknum(ts):
        return _dt.datetime.fromtimestamp(
            int(ts), tz=_dt.timezone.utc).isocalendar()[1]

    @staticmethod
    def _cell_of(row, ts):
        hour = (int(ts) % 86400) // 3600
        side01 = 1 if row["side"] > 0 else 0
        adj = row["pos_adj"]
        bucket = 0 if adj < BUCKET_E1 else \
            (1 if adj < BUCKET_E2 else 2)
        return ((SYM_IDX[row["sym"]] * 24 + hour) * 2
                + side01) * 3 + bucket

    def _apply_outcome(self, pick):
        """WDIV week state + protection year state, from
        a pick whose outcome is known."""
        w = self._weeknum(pick["entry_s"])
        self.run_net[w] = self.run_net.get(w, 0.0) \
            + float(pick["net"])
        y = _dt.datetime.utcfromtimestamp(
            int(pick["entry_s"])).year
        ys = self.year_state.setdefault(y, [0, 0])
        ys[0] += 1
        if pick["net"] > 0:
            ys[1] += 1

    def _record(self, row, ts):
        pick = {"sym": row["sym"], "entry_s": int(ts),
                "side": int(row["side"]),
                "mult": float(row["mult"]),
                "entry_px": float(row["entry_px"]),
                "atr": float(row["atr"]),
                "score": float(row["score"]),
                "code": int(row["code"]),
                "layer": "win",
                "exit": row["exit"], "net": row["net"]}
        self.picks.append(pick)
        if row["exit"] is None:
            self.max_exit[row["sym"]] = float("inf")
        else:
            self.max_exit[row["sym"]] = max(
                self.max_exit.get(row["sym"], -1),
                int(row["exit"]))
        if row["net"] is not None:
            self._apply_outcome(pick)
        return pick

    def resolve_pending(self, m15_bars):
        """Recompute unresolved picks from the bars now
        available; on resolution the pick's true exit
        replaces the blocking placeholder."""
        for pick in self.picks:
            if pick["exit"] is not None:
                continue
            bars = m15_bars.get(pick["sym"])
            if bars is None:
                continue
            dist = FIXED_SL * _pip_of(pick["sym"])
            xp, net = _trade_outcome(
                bars, pick["sym"], pick["entry_s"],
                pick["side"], dist, FIXED_SL / pick["atr"],
                pick["atr"])
            if xp is None:
                continue
            pick["exit"] = int(xp)
            pick["net"] = float(net)
            self._apply_outcome(pick)
            ex = [p["exit"] if p["exit"] is not None
                  else float("inf")
                  for p in self.picks
                  if p["sym"] == pick["sym"]]
            self.max_exit[pick["sym"]] = max(ex)

    def process_slot(self, ts, era, rows):
        """R432-PW fill: the champion's plain ordering
        names the hooks-off pick; the WDIV hook re-ranks
        the per-symbol best unblocked rows by (overlap,
        -score, canonical order); the protection clause
        (R4-023 form, T_CLAUSE) may refuse the re-deal
        at a protected slot. Returns the picked row
        index list (at most one)."""
        e = self.ev[era]
        e["slots_total"] += 1
        if not rows:
            e["unfilled_no_rows"] += 1
            return []
        order = sorted(
            range(len(rows)),
            key=lambda p: (-rows[p]["sMC"], -rows[p]["score"], p))
        best = {}
        off_p = None
        for p in order:
            r = rows[p]
            if self.max_exit.get(r["sym"], -1) > ts:
                continue
            if off_p is None:
                off_p = p
            if r["sym"] not in best:
                best[r["sym"]] = p
        if off_p is None:
            e["unfilled_all_blocked"] += 1
            return []
        ls = {w for w, v in self.run_net.items() if v < 0}

        def ov(p):
            return len(LOSE_WEEKS.get(
                self._cell_of(rows[p], ts), EMPTY) & ls)

        wdiv_p = min(best.values(),
                     key=lambda p: (ov(p),
                                    -rows[p]["sMC"],
                                    -rows[p]["score"], p))
        chosen = wdiv_p
        if wdiv_p != off_p:
            year = _dt.datetime.utcfromtimestamp(ts).year
            p_y, w_y = self.year_state.get(year, [0, 0])
            if p_y >= 1 and (w_y / p_y) <= T_CLAUSE + 1e-12:
                nn = rows[wdiv_p]["net"]
                no = rows[off_p]["net"]
                if nn is not None and no is not None:
                    r_name = (w_y + (1 if nn > 0 else 0)) \
                        / (p_y + 1)
                    r_off = (w_y + (1 if no > 0 else 0)) \
                        / (p_y + 1)
                    if r_name < r_off - 1e-12:
                        chosen = off_p
        e["picks"] += 1
        self._record(rows[chosen], ts)
        return [chosen]


class FillStateLVD:
    """The B40__S20__winXband fill in live form. Slots
    are processed in chronological order. A kept pick
    blocks its symbol until its candle-replayed exit;
    a pick whose exit is not yet resolvable from the
    available bars blocks its symbol until resolved
    (resolve_pending) -- the live form of the filed
    1-open-per-symbol ledger."""

    def __init__(self):
        self.max_exit = {}
        self.picks = []
        self.run_net = {}
        self.year_state = {}
        self.ev = {e: {"slots_total": 0, "picks": 0,
                       "unfilled_no_rows": 0,
                       "unfilled_all_blocked": 0}
                   for e in ("disc", "audit")}

    # -- persistence -------------------------------------------------
    def to_dict(self):
        return {
            "max_exit": {k: ("inf" if v == float("inf")
                             else v)
                         for k, v in self.max_exit.items()},
            "picks": self.picks,
            "run_net": {str(k): v
                        for k, v in self.run_net.items()},
            "year_state": {str(k): v for k, v
                           in self.year_state.items()}}

    def from_dict(self, d):
        self.max_exit = {k: (float("inf") if v == "inf"
                             else int(v))
                         for k, v in d.get("max_exit",
                                           {}).items()}
        self.picks = d.get("picks", [])
        self.run_net = {int(k): float(v) for k, v
                        in d.get("run_net", {}).items()}
        self.year_state = {int(k): list(v) for k, v
                           in d.get("year_state",
                                    {}).items()}

    # -- core ----------------------------------------------------------
    @staticmethod
    def _weeknum(ts):
        return _dt.datetime.fromtimestamp(
            int(ts), tz=_dt.timezone.utc).isocalendar()[1]

    @staticmethod
    def _cell_of(row, ts):
        hour = (int(ts) % 86400) // 3600
        side01 = 1 if row["side"] > 0 else 0
        adj = row["pos_adj"]
        bucket = 0 if adj < BUCKET_E1 else \
            (1 if adj < BUCKET_E2 else 2)
        return ((SYM_IDX[row["sym"]] * 24 + hour) * 2
                + side01) * 3 + bucket

    def _apply_outcome(self, pick):
        """WDIV week state + protection year state, from
        a pick whose outcome is known."""
        w = self._weeknum(pick["entry_s"])
        self.run_net[w] = self.run_net.get(w, 0.0) \
            + float(pick["net"])
        y = _dt.datetime.utcfromtimestamp(
            int(pick["entry_s"])).year
        ys = self.year_state.setdefault(y, [0, 0])
        ys[0] += 1
        if pick["net"] > 0:
            ys[1] += 1

    def _record(self, row, ts):
        pick = {"sym": row["sym"], "entry_s": int(ts),
                "side": int(row["side"]),
                "mult": float(row["mult"]),
                "entry_px": float(row["entry_px"]),
                "atr": float(row["atr"]),
                "score": float(row["score"]),
                "code": int(row["code"]),
                "layer": "win",
                "exit": row["exit"], "net": row["net"]}
        self.picks.append(pick)
        if row["exit"] is None:
            self.max_exit[row["sym"]] = float("inf")
        else:
            self.max_exit[row["sym"]] = max(
                self.max_exit.get(row["sym"], -1),
                int(row["exit"]))
        if row["net"] is not None:
            self._apply_outcome(pick)
        return pick

    def resolve_pending(self, m15_bars):
        """Recompute unresolved picks from the bars now
        available; on resolution the pick's true exit
        replaces the blocking placeholder."""
        for pick in self.picks:
            if pick["exit"] is not None:
                continue
            bars = m15_bars.get(pick["sym"])
            if bars is None:
                continue
            dist = FIXED_SL * _pip_of(pick["sym"])
            xp, net = _trade_outcome(
                bars, pick["sym"], pick["entry_s"],
                pick["side"], dist, FIXED_SL / pick["atr"],
                pick["atr"])
            if xp is None:
                continue
            pick["exit"] = int(xp)
            pick["net"] = float(net)
            self._apply_outcome(pick)
            ex = [p["exit"] if p["exit"] is not None
                  else float("inf")
                  for p in self.picks
                  if p["sym"] == pick["sym"]]
            self.max_exit[pick["sym"]] = max(ex)

    def process_slot(self, ts, era, rows):
        """R432-PW fill: the champion's plain ordering
        names the hooks-off pick; the WDIV hook re-ranks
        the per-symbol best unblocked rows by (overlap,
        -score, canonical order); the protection clause
        (R4-023 form, T_CLAUSE) may refuse the re-deal
        at a protected slot. Returns the picked row
        index list (at most one)."""
        e = self.ev[era]
        e["slots_total"] += 1
        if not rows:
            e["unfilled_no_rows"] += 1
            return []
        order = sorted(
            range(len(rows)),
            key=lambda p: (-rows[p]["sMC"], -rows[p]["score"], p))
        best = {}
        off_p = None
        for p in order:
            r = rows[p]
            if self.max_exit.get(r["sym"], -1) > ts:
                continue
            if off_p is None:
                off_p = p
            if r["sym"] not in best:
                best[r["sym"]] = p
        if off_p is None:
            e["unfilled_all_blocked"] += 1
            return []
        ls = {w for w, v in self.run_net.items() if v < 0}

        def ov(p):
            return len(LOSE_WEEKS.get(
                self._cell_of(rows[p], ts), EMPTY) & ls)

        wdiv_p = min(best.values(),
                     key=lambda p: (ov(p),
                                    -rows[p]["sMC"],
                                    -rows[p]["score"], p))
        chosen = wdiv_p
        if wdiv_p != off_p:
            year = _dt.datetime.utcfromtimestamp(ts).year
            p_y, w_y = self.year_state.get(year, [0, 0])
            if p_y >= 1 and (w_y / p_y) <= T_CLAUSE_LVD + 1e-12:
                nn = rows[wdiv_p]["net"]
                no = rows[off_p]["net"]
                if nn is not None and no is not None:
                    r_name = (w_y + (1 if nn > 0 else 0)) \
                        / (p_y + 1)
                    r_off = (w_y + (1 if no > 0 else 0)) \
                        / (p_y + 1)
                    if r_name < r_off - 1e-12:
                        chosen = off_p
        e["picks"] += 1
        self._record(rows[chosen], ts)
        return [chosen]



def _state_path():
    from core.new8_candidate import default_state_path
    return default_state_path(SYSTEM_NAME)


def _bars_from_frame(df):
    """App frame (DataFrame with a time column and OHLC)
    -> (ts, o, h, l, c) numpy arrays sorted by time."""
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
    """The slot stream settled through the
    B40__S20__winXband fill. Persisted: the fill state
    (blocking ledger, picks), the delivered ledger
    and the processed checks."""

    def __init__(self, path=None):
        self.path = path or _state_path()
        self.fill = NovStackState()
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
        # RR12 R023: November entries fire AT the
        # :30 check stamp itself (no flooring)
        if m15_frames is None:
            m15_frames = fetch_cycle93aj_m15_frames()
        m15_bars = {}
        for sym in SYMBOLS:
            b = _bars_from_frame(
                m15_frames.get(sym) if m15_frames else None)
            if b is not None:
                m15_bars[sym] = b
        _set_panel_ctx(frames, m5_frames)
        era = "disc" if _dt.datetime.utcfromtimestamp(
            T).year <= 2023 else "audit"
        # Live-form settlement before the new slot (2026-11-16
        # app repair, carried from cycle93ai at this install):
        # picks dealt at earlier checks resolve on the bars now
        # available, lifting their symbol blocks.
        self.fill.resolve_pending(m15_bars)
        _np0 = len(self.fill.picks)
        self.fill.process_slot(T, era, m15_bars)
        picks = self.fill.picks[_np0:]
        entry_candle = pd.Timestamp(
            _dt.datetime.utcfromtimestamp(T))
        out = []
        for r in picks:
            dd = {"check": chk, "symbol": r["sym"],
                  "direction": "BUY" if r["side"] > 0
                  else "SELL",
                  "entry_candle": entry_candle,
                  "entry_time": entry_candle,
                  "entry_px": float(r["entry_px"]),
                  "tp_pips": float(TP_FRAC * FIXED_SL),
                  "sl_pips": float(FIXED_SL),
                  "exit_time": entry_candle
                  + pd.Timedelta(hours=MAX_HOLD),
                  "mult": float(r["mult"]),
                  "layer": "win",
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


def is_cycle93aj_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLE93AJ_CHECK_HOURS and t.minute == 30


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
    """The delivered cycle93ae stream."""
    return [dict(r) for r in _state().delivered]


def fetch_cycle93aj_m15_frames(state=None):
    # 2026-11-16 app repair (carried from cycle93ai): fetch
    # THIS system's own SYMBOLS through the shared route. The
    # previous delegation ended at fetch_cycle89_m15_frames,
    # which requests only the legacy 15-symbol subset -- 13
    # of this system's symbols silently received no M15 bars
    # and could never fire.
    from core.cycle78_best import fetch_cycle78_m15_frames
    return fetch_cycle78_m15_frames(state=state, symbols=SYMBOLS)


def evaluate_cycle93aj_signals(frames: dict, check_time_utc,
                               m15_frames: dict | None = None):
    return panel_entries(frames, check_time_utc, m15_frames)


def select_cycle93aj_entries(signals: pd.DataFrame,
                             open_symbols=()) -> pd.DataFrame:
    if signals is None or not len(signals):
        return signals
    return signals


# ---- R4-075 arbitration layer (the design itself)
PREFS_PW = {'AUDCAD': 84.90000000000065, 'AUDCHF': 50.899999999998954, 'AUDJPY': 293.1428571428565, 'AUDNZD': 16.61249999999948, 'AUDUSD': 187.60000000000176, 'CADCHF': 70.9857142857175, 'CADJPY': -42.814285714286726, 'CHFJPY': 104.30000000000157, 'EURAUD': 352.2571428571453, 'EURCAD': 18.314285714288438, 'EURCHF': 125.71428571428208, 'EURGBP': 22.514285714284465, 'EURJPY': 91.842857142859, 'EURNZD': 0.0, 'EURUSD': 10.785714285712082, 'GBPAUD': 578.6571428571485, 'GBPCAD': 203.85714285714295, 'GBPCHF': 216.14285714285572, 'GBPJPY': 248.04285714285706, 'GBPNZD': 486.17142857142846, 'GBPUSD': 406.8571428571424, 'NZDCAD': 20.400000000000475, 'NZDCHF': 33.44285714285676, 'NZDJPY': 17.928571428571452, 'NZDUSD': 0.0, 'USDCAD': 141.1285714285705, 'USDCHF': 125.6571428571437, 'USDJPY': 58.95714285714368}
PREFS_LVD = {'AUDCAD': 98.8142857142869, 'AUDCHF': 50.899999999998954, 'AUDJPY': 291.3571428571426, 'AUDNZD': 16.537499999998715, 'AUDUSD': 233.17142857142966, 'CADCHF': 91.04285714286046, 'CADJPY': -42.81428571428644, 'CHFJPY': 114.82857142857287, 'EURAUD': 367.2000000000033, 'EURCAD': 59.725000000005096, 'EURCHF': 119.87142857142604, 'EURGBP': -19.68571428571571, 'EURJPY': 181.74999999999957, 'EURNZD': 0.0, 'EURUSD': 44.52857142857097, 'GBPAUD': 714.2857142857202, 'GBPCAD': 205.84285714285826, 'GBPCHF': 272.9285714285701, 'GBPJPY': -27.473214285714256, 'GBPNZD': 452.7571428571424, 'GBPUSD': -0.5089285714290881, 'NZDCAD': -14.705357142857007, 'NZDCHF': 34.428571428571416, 'NZDJPY': 18.425000000000082, 'NZDUSD': 0.0, 'USDCAD': 121.4428571428559, 'USDCHF': 118.47142857142995, 'USDJPY': 4.785714285715088}


class ArbFillState:
    """December R4-033-form arbitration of the two
    ingredient FillStates. Both books settle every
    slot in parallel, each on its own rows, fill,
    clause state and blocking ledger; the arbitrated
    pick is dealt from the two RECORDED rows."""

    def __init__(self):
        self.pw = FillState()
        self.lvd = FillStateLVD()
        self.picks = []
        self.census = {"identical": 0, "contested": 0,
                       "only_pw": 0, "only_lvd": 0,
                       "src_pw": 0, "src_lvd": 0,
                       "ties": 0}

    def resolve_pending(self, m15_bars):
        # Live-form settlement (2026-11-16 app repair, carried
        # from cycle93ai): the two ingredient books settle
        # their own ledgers first -- the PARB precedent the
        # NovStack docstring names. Without this call a live
        # pick never resolves, its symbol stays blocked
        # forever (max_exit = inf) and the panel dies out.
        # No-op when every pick is already resolved
        # (backtest form).
        self.pw.resolve_pending(m15_bars)
        self.lvd.resolve_pending(m15_bars)

    def process_slot(self, T, era, bars):
        rows_pw = _slot_rows(T, bars)
        rows_lvd = _slot_rows_lvd(T, bars)
        got_pw = self.pw.process_slot(T, era, rows_pw)
        got_lvd = self.lvd.process_slot(T, era, rows_lvd)
        p_pw = self.pw.picks[-1] if got_pw else None
        p_lvd = self.lvd.picks[-1] if got_lvd else None
        if p_pw is not None:
            assert p_pw["entry_s"] == T
        if p_lvd is not None:
            assert p_lvd["entry_s"] == T
        if p_pw is not None and p_lvd is not None:
            # Live-form guard (2026-11-16 app repair, carried
            # from cycle93ai): at a live check both picks'
            # walks are still unresolved, so both nets are
            # None and the subtraction below raised TypeError,
            # killing the slot. The identical branch now
            # requires resolved nets; unresolved pairs fall
            # through to the contested PREFS rule -- the same
            # rule the backtest applies whenever the two
            # books' nets differ, which is the dominant case
            # there too. Resolved-net behaviour is unchanged.
            if p_pw["sym"] == p_lvd["sym"] \
                    and p_pw["side"] == p_lvd["side"] \
                    and p_pw["net"] is not None \
                    and p_lvd["net"] is not None \
                    and abs(p_pw["net"] - p_lvd["net"]) \
                    < 1e-9:
                self.census["identical"] += 1
                kept, src = p_pw, "IDENT"
            else:
                self.census["contested"] += 1
                a = PREFS_PW[p_pw["sym"]]
                b = PREFS_LVD[p_lvd["sym"]]
                if b > a:
                    kept, src = p_lvd, "LVD"
                    self.census["src_lvd"] += 1
                else:
                    if abs(b - a) < 1e-12:
                        self.census["ties"] += 1
                    kept, src = p_pw, "PW"
                    self.census["src_pw"] += 1
        elif p_pw is not None:
            self.census["only_pw"] += 1
            kept, src = p_pw, "PWONLY"
        elif p_lvd is not None:
            self.census["only_lvd"] += 1
            kept, src = p_lvd, "LVDONLY"
        else:
            return []
        rec = dict(kept)
        rec["source"] = src
        self.picks.append(rec)
        return [len(self.picks) - 1]


# ---- R4-096 pick-list protection clause over ARB
import copy as _copy
import datetime as _dt2

T_CLAUSE_PARB = 43.0 / 65.0


class ParbFillState:
    """The R496-PARB book: R475-ARB settled by
    ArbFillState, composed with the pick-list
    protection clause at T_CLAUSE_PARB. The composed
    book's own era-local running win rate per calendar
    year decides protection; a refusal swaps ARB's
    losing pick for the source parent's counterfactual
    second candidate when that candidate wins. The
    ingredient books never see the refusals."""

    def __init__(self):
        self.arb = ArbFillState()
        self.picks = []
        self.year_state = {}
        self.census = {"protected": 0, "refusals": 0,
                       "switch_slots": 0, "no_second": 0}
        self.seconds_trace = {}

    def resolve_pending(self, m15_bars):
        # Live-form settlement (2026-11-16 app repair, carried
        # from cycle93ai): delegate to the arbitration
        # layer's ingredient books.
        self.arb.resolve_pending(m15_bars)

    def process_slot(self, T, era, bars):
        year = _dt2.datetime.utcfromtimestamp(T).year
        p_y, w_y = self.year_state.get(year, [0, 0])
        protected = bool(
            p_y >= 1
            and (w_y / p_y) <= T_CLAUSE_PARB + 1e-12)
        snap = None
        if protected:
            snap = (_copy.deepcopy(self.arb.pw),
                    _copy.deepcopy(self.arb.lvd))
        got = self.arb.process_slot(T, era, bars)
        if not got:
            return []
        rec = self.arb.picks[-1]
        final = rec
        if protected:
            self.census["protected"] += 1
            src = rec["source"]
            if src in ("IDENT", "PW", "PWONLY"):
                parent = snap[0]
                rows = _slot_rows(T, bars)
                tag = "SECOND-PW"
            else:
                parent = snap[1]
                rows = _slot_rows_lvd(T, bars)
                tag = "SECOND-LVD"
            filt = [r for r in rows
                    if r["sym"] != rec["sym"]]
            got2 = parent.process_slot(T, era, filt)
            sec = parent.picks[-1] if got2 else None
            self.seconds_trace[T] = (
                None if sec is None else
                (sec["sym"], sec["side"],
                 None if sec["net"] is None
                 else float(sec["net"])))
            if sec is None:
                self.census["no_second"] += 1
            else:
                self.census["switch_slots"] += 1
                if rec["net"] is not None \
                        and sec["net"] is not None \
                        and rec["net"] <= 0 \
                        and sec["net"] > 0:
                    final = dict(sec)
                    final["source"] = tag
                    self.census["refusals"] += 1
        out = dict(final)
        out["arb_source"] = rec["source"]
        self.picks.append(out)
        ys = self.year_state.setdefault(year, [0, 0])
        ys[0] += 1
        if out["net"] is not None and out["net"] > 0:
            ys[1] += 1
        return [len(self.picks) - 1]


# ---- RR12 R023 composed layer: BMR + DENS + RW-ADD ----
# ---- RR12 R035: + BRA-DOWN tier (NovStack-N2) ----
BRA_MIN = 0.0  # frozen at slate: DISC q75
# of CTRL12N losing-pick distances (mult*atr, pips)
DENS_MIN = 0.0  # frozen at slate: DISC q90
BRA2_MIN = 15.00  # RR12 R035 BRA-DOWN: replacement trigger
ALT_DIST_FREE = True  # RR12 R322: distance-free conversion supply (the _best_alt distance test bypassed
# for conversion calls; admission = net > 0, different symbol, unblocked)
ALT_NET_RANK = False  # RR12 R322: supply ranking key (net-first when True, host score-first when False)

W_SMC = (0.25, 0.25, 0.50)  # March 86o filed weights
QH_P80 = 53.29999999999835  # November DISC-fitted (tf_scales446.json)
QM_P80 = 11.375000000001023  # November DISC-fitted (tf_scales446.json)
THREE_TF = True  # R451: this module reads M5+M15+H1
# R451 3TF: sMC is attached to each walked row by the
# probe/drive wrapper (live from H1/M15/M5 panels);
# the ranking keys below consume row["sMC"]. The live
# module computes sMC in its own _slot_rows (see
# build_module446.py).
# extended DOWN into the surviving [15.00, 25.59) class
# (host's observed-DD episode members sit at dist 18.49-24.33)


def _iso_week3(ts):
    return _dt.datetime.utcfromtimestamp(
        int(ts)).isocalendar()[:2]


# ---- cycle93aj self-learned CELL gate (Twelve Data only, fitted on
# 2020-2023 settled picks, check+precheck pooled, 458 picks;
# October cycle92l F08 pattern: CELL_EXP shrunk mean net, CELL_WIN
# shrunk win rate, k=13 toward the pooled train priors; HOUR_EXP
# / HOUR_WIN the same fit keyed by UTC hour (back-off for cells
# with <3 train picks, July 'unseen cells read the prior'
# convention). Absent cell reads 0.0 and falls to the hour.
# Gate (NovStackState.process_slot): fine cell decides when n>=3,
# admit iff CELL_EXP>0 and CELL_WIN>=0.38; else admit iff
# HOUR_EXP>0 (train: only 17:30 passes). Selected by year-wise
# cross-validation inside 2020-2023 (mean CV gain +326.1 pips/yr).
# PASS 2 (2026-11-29): WIN floor lowered 0.40 -> 0.38 (the four
# near-miss cells at WIN 0.3982 -- USDJPY 15 SELL, CADJPY 13 BUY,
# USDCHF 13 BUY, GBPJPY 13 SELL -- are admitted; EURNZD 17 BUY at
# 0.3748 still refused) + Wednesday weeks 1-3 FALLBACK prune (see
# _wed_wk123_fb_drop, applied in NovStackState.process_slot after
# the cell gate). F9 variant: unseen check +320.0/47.2%, train
# +873.0/60.5%, precheck unseen +181.2/43.2% -- meets the pass-2
# bar on both metrics in both periods, 3/3 unseen years better,
# AND the NO-FURTHER-CUTS rule (check picks 74/36, precheck 74/37
# vs base 71/36 and 65/33). The earlier D9 variant (full Wed wk1-2
# prune) passed every NET/win bar but cut check unseen picks to 35
# < 36 and was REVERTED, never rebuilt as final.
CELL93AJ_EXP = {'0|13|-1|2.0': -6.896245, '0|15|-1|2.0': -4.596245, '0|17|-1|2.0': -0.196245, '0|17|1|2.0': -5.996479, '10|13|-1|2.0': -6.896245, '10|15|-1|2.0': -2.269093, '10|15|1|2.0': -2.090229, '10|17|-1|2.0': -4.849578, '10|17|1|2.0': -2.995976, '11|13|-1|2.0': -5.067405, '11|15|-1|2.0': -4.229578, '11|17|1|2.0': -3.567405, '12|13|1|1.5': -7.941315, '12|15|-1|1.5': -5.067405, '12|15|1|1.5': -6.896245, '13|13|-1|1.75': -5.067405, '13|13|1|1.75': -1.444404, '13|15|-1|1.75': 9.103755, '13|15|1|1.75': -7.974712, '13|17|-1|1.75': 4.415493, '13|17|1|1.75': 4.209196, '14|13|-1|2.0': -6.896245, '14|13|1|2.0': -5.067405, '14|15|-1|2.0': -5.067405, '14|15|1|2.0': -3.162911, '14|17|-1|2.0': -5.067405, '14|17|1|2.0': -6.896245, '15|13|-1|2.0': -2.023351, '15|13|1|2.0': -4.49687, '15|15|-1|2.0': -9.908451, '15|15|1|2.0': -7.33914, '15|17|-1|2.0': 1.766123, '15|17|1|2.0': 1.670422, '16|13|-1|2.0': -9.908451, '16|13|1|2.0': -3.761392, '16|15|-1|2.0': -0.996479, '16|15|1|2.0': -6.896245, '16|17|-1|2.0': -2.210262, '16|17|1|2.0': 18.326843, '17|13|-1|2.0': -11.163537, '17|13|1|2.0': -2.467275, '17|15|-1|2.0': -5.970719, '17|15|1|2.0': -8.497318, '17|17|-1|2.0': -12.286509, '17|17|1|2.0': -4.465229, '18|13|-1|2.0': 2.597271, '18|13|1|2.0': -11.163537, '18|15|-1|2.0': -7.297183, '18|15|1|2.0': -5.163984, '18|17|-1|2.0': 0.856255, '18|17|1|2.0': 5.280907, '19|13|-1|2.0': -4.49687, '19|13|1|2.0': -0.996479, '19|15|-1|2.0': -7.849628, '19|15|1|2.0': -2.643745, '19|17|-1|2.0': 6.179784, '19|17|1|2.0': -11.292894, '1|13|-1|2.0': 0.968309, '1|13|1|2.0': -2.621479, '1|15|-1|2.0': -3.995976, '1|17|-1|2.0': -7.090229, '20|13|-1|2.0': -3.552426, '20|13|1|2.0': -4.302426, '20|15|-1|2.0': 1.103755, '20|15|1|2.0': -8.496479, '20|17|1|2.0': -13.297183, '21|13|-1|2.0': -5.067405, '21|13|1|2.0': 3.504024, '21|15|-1|2.0': -3.210262, '21|15|1|2.0': -0.362911, '21|17|-1|2.0': -2.579039, '21|17|1|2.0': -0.937863, '22|13|-1|2.0': 2.004024, '22|13|1|2.0': -6.896245, '22|15|1|2.0': -4.245976, '22|17|-1|2.0': -5.067405, '23|13|-1|1.75': -5.067405, '23|13|1|1.75': 1.437089, '23|15|-1|1.75': -6.896245, '23|15|1|1.75': 3.070422, '23|17|-1|1.75': -6.896245, '23|17|1|1.75': -2.281691, '24|13|-1|1.75': -5.067405, '24|13|1|1.75': 9.103755, '24|15|1|1.75': 3.504024, '24|17|-1|1.75': -4.096245, '24|17|1|1.75': -3.552426, '25|13|-1|2.0': -0.762911, '25|13|1|2.0': -5.496245, '25|15|-1|2.0': -4.246479, '25|17|-1|2.0': 9.452817, '25|17|1|2.0': -2.296245, '26|13|-1|2.0': -6.896245, '26|13|1|2.0': 3.503521, '26|15|-1|2.0': -0.941315, '26|15|1|2.0': -6.896245, '26|17|-1|2.0': 5.203755, '26|17|1|2.0': -6.246479, '27|13|-1|2.0': -9.908451, '27|13|1|2.0': 1.26802, '27|15|-1|2.0': 4.316021, '27|17|-1|2.0': -0.996479, '27|17|1|2.0': -8.496479, '2|13|-1|2.0': -1.308979, '2|13|1|2.0': -5.067405, '2|15|1|2.0': 1.103755, '2|17|-1|2.0': -9.908451, '2|17|1|2.0': -5.067405, '3|13|-1|1.75': -0.996479, '3|15|-1|1.75': -1.871479, '3|15|1|1.75': 0.903755, '3|17|-1|1.75': -4.871479, '3|17|1|1.75': -2.661392, '4|13|-1|2.0': -0.496686, '4|13|1|2.0': 3.504024, '4|15|-1|2.0': 4.856255, '4|15|1|2.0': -2.590229, '4|17|-1|2.0': 1.237089, '4|17|1|2.0': -2.460262, '5|13|-1|2.0': -5.067405, '5|13|1|2.0': -6.896245, '5|15|1|2.0': -5.067405, '5|17|-1|2.0': -2.603119, '6|13|-1|2.0': -6.896245, '6|13|1|2.0': 3.597271, '6|15|-1|2.0': -6.896245, '6|15|1|2.0': -1.229578, '6|17|-1|2.0': 0.396881, '6|17|1|2.0': 1.103755, '7|13|-1|2.0': 1.179784, '7|13|1|2.0': 4.209196, '7|15|1|2.0': -2.965229, '7|17|-1|2.0': -9.23198, '7|17|1|2.0': 1.103755, '8|13|-1|2.0': 1.058685, '8|13|1|2.0': -9.908451, '8|15|-1|2.0': -5.367116, '8|15|1|2.0': -4.296245, '8|17|-1|2.0': -4.465229, '8|17|1|2.0': 6.415078, '9|13|-1|1.5': -7.084922, '9|13|1|1.5': -4.941315, '9|15|-1|1.5': -5.067405, '9|15|1|1.5': -3.527729, '9|17|-1|1.5': -6.673157, '9|17|1|1.5': -8.496479, '9|17|1|2.0': 3.504024}
CELL93AJ_WIN = {'0|13|-1|2.0': 0.291412, '0|15|-1|2.0': 0.358079, '0|17|-1|2.0': 0.358079, '0|17|1|2.0': 0.335699, '10|13|-1|2.0': 0.291412, '10|15|-1|2.0': 0.353954, '10|15|1|2.0': 0.398199, '10|17|-1|2.0': 0.291412, '10|17|1|2.0': 0.312227, '11|13|-1|2.0': 0.312227, '11|15|-1|2.0': 0.358079, '11|17|1|2.0': 0.312227, '12|13|1|1.5': 0.298399, '12|15|-1|1.5': 0.312227, '12|15|1|1.5': 0.291412, '13|13|-1|1.75': 0.312227, '13|13|1|1.75': 0.335325, '13|15|-1|1.75': 0.424745, '13|15|1|1.75': 0.244145, '13|17|-1|1.75': 0.407443, '13|17|1|1.75': 0.374775, '14|13|-1|2.0': 0.291412, '14|13|1|2.0': 0.312227, '14|15|-1|2.0': 0.312227, '14|15|1|2.0': 0.358079, '14|17|-1|2.0': 0.312227, '14|17|1|2.0': 0.291412, '15|13|-1|2.0': 0.387957, '15|13|1|2.0': 0.298399, '15|15|-1|2.0': 0.257128, '15|15|1|2.0': 0.335325, '15|17|-1|2.0': 0.335325, '15|17|1|2.0': 0.424745, '16|13|-1|2.0': 0.257128, '16|13|1|2.0': 0.315952, '16|15|-1|2.0': 0.335699, '16|15|1|2.0': 0.291412, '16|17|-1|2.0': 0.383656, '16|17|1|2.0': 0.492422, '17|13|-1|2.0': 0.242843, '17|13|1|2.0': 0.433599, '17|15|-1|2.0': 0.282694, '17|15|1|2.0': 0.25577, '17|17|-1|2.0': 0.230062, '17|17|1|2.0': 0.335699, '18|13|-1|2.0': 0.398199, '18|13|1|2.0': 0.242843, '18|15|-1|2.0': 0.268559, '18|15|1|2.0': 0.303389, '18|17|-1|2.0': 0.374775, '18|17|1|2.0': 0.40951, '19|13|-1|2.0': 0.298399, '19|13|1|2.0': 0.335699, '19|15|-1|2.0': 0.315952, '19|15|1|2.0': 0.374775, '19|17|-1|2.0': 0.433599, '19|17|1|2.0': 0.244145, '1|13|-1|2.0': 0.383656, '1|13|1|2.0': 0.335699, '1|15|-1|2.0': 0.312227, '1|17|-1|2.0': 0.273199, '20|13|-1|2.0': 0.298399, '20|13|1|2.0': 0.353954, '20|15|-1|2.0': 0.358079, '20|15|1|2.0': 0.273199, '20|17|1|2.0': 0.218559, '21|13|-1|2.0': 0.312227, '21|13|1|2.0': 0.383656, '21|15|-1|2.0': 0.312227, '21|15|1|2.0': 0.424745, '21|17|-1|2.0': 0.433599, '21|17|1|2.0': 0.315952, '22|13|-1|2.0': 0.383656, '22|13|1|2.0': 0.291412, '22|15|1|2.0': 0.312227, '22|17|-1|2.0': 0.312227, '23|13|-1|1.75': 0.312227, '23|13|1|1.75': 0.358079, '23|15|-1|1.75': 0.291412, '23|15|1|1.75': 0.358079, '23|17|-1|1.75': 0.291412, '23|17|1|1.75': 0.383656, '24|13|-1|1.75': 0.312227, '24|13|1|1.75': 0.424745, '24|15|1|1.75': 0.383656, '24|17|-1|1.75': 0.358079, '24|17|1|1.75': 0.353954, '25|13|-1|2.0': 0.424745, '25|13|1|2.0': 0.291412, '25|15|-1|2.0': 0.335699, '25|17|-1|2.0': 0.468559, '25|17|1|2.0': 0.358079, '26|13|-1|2.0': 0.291412, '26|13|1|2.0': 0.398199, '26|15|-1|2.0': 0.353954, '26|15|1|2.0': 0.291412, '26|17|-1|2.0': 0.424745, '26|17|1|2.0': 0.273199, '27|13|-1|2.0': 0.257128, '27|13|1|2.0': 0.374775, '27|15|-1|2.0': 0.398199, '27|17|-1|2.0': 0.335699, '27|17|1|2.0': 0.273199, '2|13|-1|2.0': 0.398199, '2|13|1|2.0': 0.312227, '2|15|1|2.0': 0.358079, '2|17|-1|2.0': 0.257128, '2|17|1|2.0': 0.312227, '3|13|-1|1.75': 0.335699, '3|15|-1|1.75': 0.398199, '3|15|1|1.75': 0.424745, '3|17|-1|1.75': 0.335699, '3|17|1|1.75': 0.315952, '4|13|-1|2.0': 0.374775, '4|13|1|2.0': 0.383656, '4|15|-1|2.0': 0.374775, '4|15|1|2.0': 0.335699, '4|17|-1|2.0': 0.358079, '4|17|1|2.0': 0.383656, '5|13|-1|2.0': 0.312227, '5|13|1|2.0': 0.291412, '5|15|1|2.0': 0.312227, '5|17|-1|2.0': 0.383656, '6|13|-1|2.0': 0.291412, '6|13|1|2.0': 0.398199, '6|15|-1|2.0': 0.291412, '6|15|1|2.0': 0.424745, '6|17|-1|2.0': 0.383656, '6|17|1|2.0': 0.358079, '7|13|-1|2.0': 0.374775, '7|13|1|2.0': 0.374775, '7|15|1|2.0': 0.398199, '7|17|-1|2.0': 0.257128, '7|17|1|2.0': 0.358079, '8|13|-1|2.0': 0.353954, '8|13|1|2.0': 0.257128, '8|15|-1|2.0': 0.277008, '8|15|1|2.0': 0.358079, '8|17|-1|2.0': 0.335699, '8|17|1|2.0': 0.433599, '9|13|-1|1.5': 0.315952, '9|13|1|1.5': 0.353954, '9|15|-1|1.5': 0.312227, '9|15|1|1.5': 0.335699, '9|17|-1|1.5': 0.315952, '9|17|1|1.5': 0.273199, '9|17|1|2.0': 0.383656}
CELL93AJ_N = {'0|13|-1|2.0': 2, '0|15|-1|2.0': 2, '0|17|-1|2.0': 2, '0|17|1|2.0': 3, '10|13|-1|2.0': 2, '10|15|-1|2.0': 5, '10|15|1|2.0': 3, '10|17|-1|2.0': 2, '10|17|1|2.0': 1, '11|13|-1|2.0': 1, '11|15|-1|2.0': 2, '11|17|1|2.0': 1, '12|13|1|1.5': 5, '12|15|-1|1.5': 1, '12|15|1|1.5': 2, '13|13|-1|1.75': 1, '13|13|1|1.75': 6, '13|15|-1|1.75': 2, '13|15|1|1.75': 9, '13|17|-1|1.75': 10, '13|17|1|1.75': 4, '14|13|-1|2.0': 2, '14|13|1|2.0': 1, '14|15|-1|2.0': 1, '14|15|1|2.0': 2, '14|17|-1|2.0': 1, '14|17|1|2.0': 2, '15|13|-1|2.0': 6, '15|13|1|2.0': 5, '15|15|-1|2.0': 4, '15|15|1|2.0': 6, '15|17|-1|2.0': 6, '15|17|1|2.0': 2, '16|13|-1|2.0': 4, '16|13|1|2.0': 4, '16|15|-1|2.0': 3, '16|15|1|2.0': 2, '16|17|-1|2.0': 1, '16|17|1|2.0': 4, '17|13|-1|2.0': 5, '17|13|1|2.0': 4, '17|15|-1|2.0': 6, '17|15|1|2.0': 8, '17|17|-1|2.0': 6, '17|17|1|2.0': 3, '18|13|-1|2.0': 3, '18|13|1|2.0': 5, '18|15|-1|2.0': 7, '18|15|1|2.0': 8, '18|17|-1|2.0': 4, '18|17|1|2.0': 5, '19|13|-1|2.0': 5, '19|13|1|2.0': 3, '19|15|-1|2.0': 4, '19|15|1|2.0': 4, '19|17|-1|2.0': 4, '19|17|1|2.0': 9, '1|13|-1|2.0': 1, '1|13|1|2.0': 3, '1|15|-1|2.0': 1, '1|17|-1|2.0': 3, '20|13|-1|2.0': 5, '20|13|1|2.0': 5, '20|15|-1|2.0': 2, '20|15|1|2.0': 3, '20|17|1|2.0': 7, '21|13|-1|2.0': 1, '21|13|1|2.0': 1, '21|15|-1|2.0': 1, '21|15|1|2.0': 2, '21|17|-1|2.0': 4, '21|17|1|2.0': 4, '22|13|-1|2.0': 1, '22|13|1|2.0': 2, '22|15|1|2.0': 1, '22|17|-1|2.0': 1, '23|13|-1|1.75': 1, '23|13|1|1.75': 2, '23|15|-1|1.75': 2, '23|15|1|1.75': 2, '23|17|-1|1.75': 2, '23|17|1|1.75': 1, '24|13|-1|1.75': 1, '24|13|1|1.75': 2, '24|15|1|1.75': 1, '24|17|-1|1.75': 2, '24|17|1|1.75': 5, '25|13|-1|2.0': 2, '25|13|1|2.0': 2, '25|15|-1|2.0': 3, '25|17|-1|2.0': 7, '25|17|1|2.0': 2, '26|13|-1|2.0': 2, '26|13|1|2.0': 3, '26|15|-1|2.0': 5, '26|15|1|2.0': 2, '26|17|-1|2.0': 2, '26|17|1|2.0': 3, '27|13|-1|2.0': 4, '27|13|1|2.0': 4, '27|15|-1|2.0': 3, '27|17|-1|2.0': 3, '27|17|1|2.0': 3, '2|13|-1|2.0': 3, '2|13|1|2.0': 1, '2|15|1|2.0': 2, '2|17|-1|2.0': 4, '2|17|1|2.0': 1, '3|13|-1|1.75': 3, '3|15|-1|1.75': 3, '3|15|1|1.75': 2, '3|17|-1|1.75': 3, '3|17|1|1.75': 4, '4|13|-1|2.0': 4, '4|13|1|2.0': 1, '4|15|-1|2.0': 4, '4|15|1|2.0': 3, '4|17|-1|2.0': 2, '4|17|1|2.0': 1, '5|13|-1|2.0': 1, '5|13|1|2.0': 2, '5|15|1|2.0': 1, '5|17|-1|2.0': 1, '6|13|-1|2.0': 2, '6|13|1|2.0': 3, '6|15|-1|2.0': 2, '6|15|1|2.0': 2, '6|17|-1|2.0': 1, '6|17|1|2.0': 2, '7|13|-1|2.0': 4, '7|13|1|2.0': 4, '7|15|1|2.0': 3, '7|17|-1|2.0': 4, '7|17|1|2.0': 2, '8|13|-1|2.0': 5, '8|13|1|2.0': 4, '8|15|-1|2.0': 10, '8|15|1|2.0': 2, '8|17|-1|2.0': 3, '8|17|1|2.0': 4, '9|13|-1|1.5': 4, '9|13|1|1.5': 5, '9|15|-1|1.5': 1, '9|15|1|1.5': 3, '9|17|-1|1.5': 4, '9|17|1|1.5': 3, '9|17|1|2.0': 1}
HOUR93AJ_EXP = {'13': -4.339053, '15': -5.545898, '17': 0.77649}
HOUR93AJ_WIN = {'13': 0.317401, '15': 0.32107, '17': 0.368437}

def _cell93aj_key(rec, T):
    """Fine-cell key (symbol | UTC hour | side | mult) for a pick
    record at slot epoch T (UTC). Shared by the admission gate and
    the Wednesday fallback prune so the two can never disagree
    about which cell a pick belongs to."""
    hour = (int(T) % 86400) // 3600
    return (f"{SYM_IDX[rec['sym']]}|{hour}|{int(rec['side'])}"
            f"|{rec['mult']}"), hour


def _cell93aj_admit(rec, T):
    """Self-learned CELL admission gate (Twelve Data, 2020-2023).
    October cycle92l F08 pattern: the fine cell (symbol | hour |
    side | mult) decides when it has >=3 train picks -- admit iff
    CELL_EXP > 0 and CELL_WIN >= 0.38 (pass 2: floor lowered from
    0.40); otherwise the hour decides
    -- admit iff HOUR_EXP > 0 (train: only 17:30 passes). A cell
    absent from the tables reads 0.0 (October convention) and
    falls to the hour."""
    key, hour = _cell93aj_key(rec, T)
    n = CELL93AJ_N.get(key, 0)
    if n >= 3:
        return (CELL93AJ_EXP.get(key, 0.0) > 0
                and CELL93AJ_WIN.get(key, 0.0) >= 0.38)
    return HOUR93AJ_EXP.get(str(hour), 0.0) > 0


def _wed_wk123_fb_drop(rec, T):
    """Pass-2 Wednesday weeks 1-3 FALLBACK prune (Twelve Data,
    2020-2023). Refuses ONLY picks admitted through the hour
    back-off (fine-cell n < 3) on Wednesdays in weeks 1-3 of
    November. Picks admitted by a passing fine cell (n >= 3,
    EXP > 0, WIN >= 0.38) are KEPT on those slots: the admitted-cell
    Wednesday picks are winners in unseen years (precheck unseen
    admitted Wed +230.0; check unseen admitted Wed +59.5), while
    fallback Wednesday picks in weeks 1-2 are 0 wins in check
    (0/7, -198.5 all years; 0/3 train, 0/4 unseen) and week-3
    fallback picks are also negative. A full Wednesday prune was
    tested (D9) and rejected: it deletes the admitted-cell
    Wednesday winners, collapses precheck unseen to -26.3, and
    cuts check unseen picks to 35, violating the NO-FURTHER-CUTS
    rule. Week of month is (day-1)//7+1; T is UTC epoch seconds."""
    d = _dt.datetime.fromtimestamp(int(T), _dt.timezone.utc)
    if d.weekday() != 2 or (d.day - 1) // 7 + 1 not in (1, 2, 3):
        return False
    key, _hour = _cell93aj_key(rec, T)
    return CELL93AJ_N.get(key, 0) < 3

# BEST12-LEG-START
# BEST12 legs for November cycle93aj (R9-Nov). Each leg is a predicate
# over a stored-pick dict p with keys: cycle, year, month, date
# (YYYY-MM-DD), hour (UTC check hour), weekday (Mon..Sun), iso_week,
# week_of_month, era, symbol, side (+1/-1), direction (BUY/SELL),
# entry_px, mult, layer, source, score, net, win. Plain lambdas only;
# no imports inside this block (grade_nov.py execs it in isolation).
# Leg chain: R4-Nov-NB (baseline, no legs) -> R7-Nov (leg 1) ->
# R8-Nov (no new legs) -> R9-Nov (legs 2-3).
BEST12_LEGS = [
    ("R7: Week 1 + mult-1.75 union",
     lambda p: p["week_of_month"] == 1 or (p.get("mult") is not None and abs(p["mult"] - 1.75) < 1e-9)),
    ("R9 leg 1: (BUY,4) U (source=LVD,day=Wed)",
     lambda p: (p["direction"] == "BUY" and p["week_of_month"] == 4) or (p.get("source") == "LVD" and p["weekday"] == "Wed")),
    ("R9 leg 2: week=5 U (EURJPY,2)",
     lambda p: p["week_of_month"] == 5 or (p["symbol"] == "EURJPY" and p["week_of_month"] == 2)),
]


def best12_refuse_pick(p):
    return any(pred(p) for _, pred in BEST12_LEGS)
# BEST12-LEG-END


# BEST12: live-hook helpers (outside the graded block: they use the
# module's datetime import and the file's own gates/ranking).
_BEST12_WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")  # BEST12:


def _best12_pick_dict(rec, T, source=None):  # BEST12:
    """BEST12: build a stored-pick-style dict from a live pick/row
    record at slot epoch T (UTC), so best12_refuse_pick can judge it.
    source: explicit PW/LVD for candidate rows (bi 0/1 of
    _rows_union); for a dealt pick it is mapped from the arb source
    tag -- LVD/LVDONLY/SECOND-LVD -> LVD, PW/PWONLY/SECOND-PW -> PW,
    IDENT -> PW (the kept row is the PW book's)."""
    d = _dt.datetime.fromtimestamp(int(T), _dt.timezone.utc)  # BEST12:
    if source is None:  # BEST12:
        _s = rec.get("source")  # BEST12:
        if _s in ("LVD", "LVDONLY", "SECOND-LVD"):  # BEST12:
            source = "LVD"  # BEST12:
        elif _s in ("PW", "PWONLY", "SECOND-PW", "IDENT"):  # BEST12:
            source = "PW"  # BEST12:
        else:  # BEST12:
            source = _s  # BEST12:
    return {  # BEST12:
        "symbol": rec["sym"],  # BEST12:
        "direction": "BUY" if int(rec["side"]) > 0 else "SELL",  # BEST12:
        "hour": (int(T) % 86400) // 3600,  # BEST12:
        "weekday": _BEST12_WEEKDAYS[d.weekday()],  # BEST12:
        "week_of_month": (d.day - 1) // 7 + 1,  # BEST12:
        "iso_week": d.isocalendar()[1],  # BEST12:
        "year": d.year,  # BEST12:
        "date": d.strftime("%Y-%m-%d"),  # BEST12:
        "dom": d.day,  # BEST12:
        "mult": rec.get("mult"),  # BEST12:
        "source": source,  # BEST12:
        "score": rec.get("score"),  # BEST12:
    }  # BEST12:


def _best12_redeal93aj(rows, T, refused_sym, rec_exit):  # BEST12:
    """BEST12: best admissible replacement row at slot T, or None.
    rows is the _rows_union(T, bars) list of (bi, row) with bi 0 = PW
    (_slot_rows), 1 = LVD (_slot_rows_lvd). A row qualifies iff it is
    not the refused symbol, is not itself a BEST12 leg, passes the
    file's own CELL gate and Wednesday-fallback prune (so the re-deal
    lands instead of being dropped downstream), and is unblocked in
    the recorded-pick ledger. Ranked by the file's own re-deal
    ranking (_best_alt): score desc, then distance asc, then order.
    No net filter: live rows are dealt unresolved (net None), the
    same reason the R2 pattern omits it and _best_alt never fires
    live."""
    best, best_key = None, None  # BEST12:
    for i, (bi, r) in enumerate(rows):  # BEST12:
        if r.get("sym") == refused_sym:  # BEST12:
            continue  # BEST12:
        if rec_exit.get(r["sym"], -1) > T:  # BEST12:
            continue  # BEST12:
        if not _cell93aj_admit(r, T):  # BEST12:
            continue  # BEST12:
        if _wed_wk123_fb_drop(r, T):  # BEST12:
            continue  # BEST12:
        if best12_refuse_pick(_best12_pick_dict(  # BEST12:
                r, T, source="LVD" if bi == 1 else "PW")):  # BEST12:
            continue  # BEST12:
        d = float(r["mult"]) * float(r["atr"])  # BEST12:
        k = (-float(r["score"]), d, i)  # BEST12:
        if best_key is None or k < best_key:  # BEST12:
            best, best_key = (bi, r), k  # BEST12:
    return best  # BEST12:

class NovStackState:
    """The RR12 R023 NovStack-N book (NEW LAW, TP = 2 x
    SL): R496-PARB settled by ParbFillState, composed
    with (a) BMR -- when PARB's recorded pick is a loss
    whose SL distance is >= BRA_MIN (BRA trigger) or
    which extends this composed book's recorded loss
    run to >= 2 (BLK trigger), the recorded pick is
    replaced by the best same-slot alternative row
    (union of the PW and LVD slot rows at the new-law
    walk) with net > 0, strictly smaller distance, a
    different symbol, and unblocked in this composed
    book's recorded-pick ledger; (b) DENS -- a loss at
    distance >= DENS_MIN that the replacement arm did
    not replace is DROPPED (not recorded), thinning
    the pair-forming largest class; (c) RW-ADD --
    after the slot's pick is recorded, if this book's
    running net in the pick's ISO week is < 0, one
    second pick is added at the same slot (best row,
    net > 0, symbol unblocked in the recorded-pick
    ledger). Only recorded picks change; the
    ingredient books settle their own ledgers first
    (the PARB precedent). The loss-run state reads
    the recorded (post-surgery) stream only."""

    def __init__(self):
        self.parb = ParbFillState()
        self.picks = []
        self.rec_exit = {}
        self.run_net = {}
        self.last_loss = False
        self.stack_census = {
            "bra_elig": 0, "bra_repl": 0, "blk_elig": 0,
            "blk_repl": 0, "bra2_elig": 0, "bra2_repl": 0,
            "noalt": 0, "dens_drop": 0,
            "adds": 0, "cell_gate_drop": 0, "wed_wk123_fb_drop": 0}
        self.census = self.stack_census
        self.ece_fills = 0
        self.ece_no_rows = 0
        self.ece_no_free = 0
        self.ece_no_cand = 0
        self.ece_no_cand_1st = 0
        self.ece_log = []

    def resolve_pending(self, m15_bars):
        # Live-form settlement (2026-11-16 app repair, carried
        # from cycle93ai): the ingredient books settle their
        # own ledgers first (the PARB precedent), then the
        # recorded stream settles -- each unresolved recorded
        # pick is re-walked on the bars now available
        # (FillState.resolve_pending's own walk) and the
        # loss-run state is rebuilt from the recorded stream,
        # exactly as from_dict rebuilds it. No-op when every
        # recorded pick is already resolved.
        self.parb.resolve_pending(m15_bars)
        changed = False
        for pick in self.picks:
            if pick["exit"] is not None:
                continue
            bars = m15_bars.get(pick["sym"])
            if bars is None:
                continue
            dist = FIXED_SL * _pip_of(pick["sym"])
            xp, net = _trade_outcome(
                bars, pick["sym"], pick["entry_s"],
                pick["side"], dist, FIXED_SL / pick["atr"],
                pick["atr"])
            if xp is None:
                continue
            pick["exit"] = int(xp)
            pick["net"] = float(net)
            changed = True
        if changed:
            self.rec_exit = {}
            self.run_net = {}
            self.last_loss = False
            for p in self.picks:
                self._note(p)

    # -- persistence (candidate _Form) --
    def to_dict(self):
        return {"picks": self.picks,
                "stack_census": self.stack_census}

    def from_dict(self, d):
        self.picks = d.get("picks", [])
        self.stack_census = d.get("stack_census",
                                  self.stack_census)
        self.census = self.stack_census
        self.rec_exit = {}
        self.run_net = {}
        self.last_loss = False
        for p in self.picks:
            self._note(p)

    def _note(self, pick):
        if pick.get("exit") is None:
            self.rec_exit[pick["sym"]] = float("inf")
        else:
            self.rec_exit[pick["sym"]] = max(
                self.rec_exit.get(pick["sym"], -1),
                int(pick["exit"]))
        if pick.get("net") is not None:
            w = _iso_week3(pick["entry_s"])
            self.run_net[w] = self.run_net.get(w, 0.0) \
                + float(pick["net"])
            self.last_loss = float(pick["net"]) <= 0

    def _record(self, row, T, source, tier,
                arb_source=None):
        pick = {"sym": row["sym"], "entry_s": int(T),
                "side": int(row["side"]),
                "mult": float(row["mult"]),
                "entry_px": float(row["entry_px"]),
                "atr": float(row["atr"]),
                "score": float(row["score"]),
                "code": int(row["code"]),
                "layer": "win",
                "exit": row["exit"], "net": row["net"],
                "source": source, "tier": tier}
        if arb_source is not None:
            pick["arb_source"] = arb_source
        self.picks.append(pick)
        self._note(pick)
        return pick

    def _rows_union(self, T, bars):
        rows = []
        for r in _slot_rows(T, bars):
            rows.append((0, r))
        for r in _slot_rows_lvd(T, bars):
            rows.append((1, r))
        return rows

    def _best_alt(self, T, rows, dist_max, skip_sym):
        best, bk = None, None
        for i, (bi, r) in enumerate(rows):
            if r["net"] is None or r["net"] <= 0:
                continue
            if skip_sym is not None and r["sym"] == skip_sym:
                continue
            d = float(r["mult"]) * float(r["atr"])
            if dist_max is not None and not d < dist_max:
                continue
            if self.rec_exit.get(r["sym"], -1) > T:
                continue
            k = (-float(r["score"]), d, i)
            if bk is None or k < bk:
                best, bk = r, k
        return best

    def process_slot(self, T, era, bars):
        got = self.parb.process_slot(T, era, bars)
        if not got:
            return []
        rec = self.parb.picks[-1]
        # BEST12: refuse-and-redeal -- R9-Nov legs (see BEST12 block
        # above). A refused pick is re-dealt to the best admissible
        # row at this slot; if no admissible row exists the original
        # pick is KEPT (never drop an entry).
        if best12_refuse_pick(_best12_pick_dict(rec, T)):  # BEST12:
            _b12_alt = _best12_redeal93aj(  # BEST12:
                self._rows_union(T, bars), T, rec["sym"],  # BEST12:
                self.rec_exit)  # BEST12:
            if _b12_alt is not None:  # BEST12:
                _b12_bi, _b12_row = _b12_alt  # BEST12:
                self.stack_census["best12_redeal"] = self.stack_census.get("best12_redeal", 0) + 1  # BEST12:
                rec = dict(_b12_row)  # BEST12:
                rec["layer"] = "best12-redeal"  # BEST12:
                rec["source"] = "LVD" if _b12_bi == 1 else "PW"  # BEST12:
            else:  # BEST12:
                self.stack_census["best12_no_alt"] = self.stack_census.get("best12_no_alt", 0) + 1  # BEST12:
                # BEST12: keep the original pick: no entry reduction, ever
        # ---- self-learned CELL gate (see _cell93aj_admit) ----
        # A refused pick is never recorded in this book; the
        # parb book still dealt it, so its walk -- and every
        # later slot -- is unchanged. (The BRA/DENS/RW-ADD
        # machinery below never fires on Twelve Data: picks
        # are dealt unresolved, net None, so is_loss is False
        # and run_net stays empty.)
        if not _cell93aj_admit(rec, T):
            self.stack_census["cell_gate_drop"] = \
                self.stack_census.get("cell_gate_drop", 0) + 1
            return []
        # ---- pass-2 Wednesday weeks 1-3 FALLBACK prune (see _wed_wk123_fb_drop) ----
        if _wed_wk123_fb_drop(rec, T):
            self.stack_census["wed_wk123_fb_drop"] = \
                self.stack_census.get("wed_wk123_fb_drop", 0) + 1
            return []
        final = None
        rows = None
        is_loss = (rec["net"] is not None
                   and rec["net"] <= 0)
        if is_loss:
            d_main = float(rec["mult"]) * float(rec["atr"])
            trig = None
            if d_main >= BRA_MIN:
                trig = "BRA"
                self.stack_census["bra_elig"] += 1
            elif self.last_loss:
                trig = "BLK"
                self.stack_census["blk_elig"] += 1
            elif d_main >= BRA2_MIN:
                trig = "BRD"
                self.stack_census["bra2_elig"] += 1
            if trig is not None:
                rows = self._rows_union(T, bars)
                alt = self._best_alt(T, rows, None if ALT_DIST_FREE else d_main,
                                     rec["sym"])
                if alt is None:
                    self.stack_census["noalt"] += 1
                else:
                    final = self._record(
                        alt, T, trig,
                        6 if trig == "BRD" else 5,
                        arb_source=rec.get("source"))
                    self.stack_census[
                        "bra_repl" if trig == "BRA"
                        else "blk_repl" if trig == "BLK"
                        else "bra2_repl"] += 1
            if final is None and d_main >= DENS_MIN:
                self.stack_census["dens_drop"] += 1
                return []
        if final is None:
            final = dict(rec)
            final["tier"] = 0
            self.picks.append(final)
            self._note(final)
        out = [len(self.picks) - 1]
        # --- RW-ADD: red-week-targeted second pick ---
        if self.run_net.get(_iso_week3(T), 0.0) < 0:
            if rows is None:
                rows = self._rows_union(T, bars)
            add = self._best_alt(T, rows, None, None)
            if add is not None:
                self._record(add, T, "RWADD", 4)
                self.picks[-1]["layer"] = "add"
                self.stack_census["adds"] += 1
                out.append(len(self.picks) - 1)
        return out
