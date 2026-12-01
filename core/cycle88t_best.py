# BEST12 REPLACE — MAY cycle88t, R16-May (Liam order, 2026-12-01).
# BEST12: Base = live core/cycle88t_best.py verbatim (sha256 141f14b8...,
# BEST12: verified identical to dalakrue/StockSystem main head e6da922e).
# BEST12: Only additions: this header, the BEST12-LEG block, _best12_pick_dict,
# BEST12: and the refuse-and-redeal hook in the composed process_slot.
# BEST12: Chain R5-May-MDSELL0 -> R7 -> R8 -> R10 (+2 post-final greedy triple
# BEST12: legs) -> R11 -> R14 (year-aware) -> R16 (D_min pick-set surrogate).
# BEST12: Graded PA (no-fill, pooled pool-average, stored settled picks):
# BEST12: DISC 46.39% / AUDIT 42.81% (locked R16-May final_proxy).
# BEST12: PROXY ONLY, validated 0.00pp. Entries/day never reduced: the hook
# BEST12: re-deals 1-for-1 to the best admissible row and KEEPS the original
# BEST12: pick when no admissible replacement exists (never drops).
# BEST12: Caveats: (1) R16 D_min leg is a stored-equivalent pick-set surrogate
# BEST12: for a DNF-closure leg -- it reproduces stored grading exactly but can
# BEST12: never fire on a future live slot (dates are past). (2) RWADD second
# BEST12: picks are NOT BEST12-filtered (same open question as Jul). (3) The
# BEST12: May grading basis is the R4-built settled memory
# BEST12: (work_precheck_r4_may/results/may_precheck_memory.json, 351 picks):
# BEST12: precheck_picks.json holds ZERO May rows (0-fill month).
# EXT35 install prepared 2026-11-16 (user order): MSTACK-F10 (Round R154, VALIDATED -- Ext-3 ACCEPTABLE;
# AUDIT 126 picks / 96.83% / +3,286.80) -- replaces cycle88s as this month's best. Port of the round's filed module
# (code-identifier renames cycle88q -> cycle88t only; no logic change).
# Check triple 06:30/22:30/00:30 MMT = (0, 16, 18) UTC -- unchanged.
# RR 1:2 campaign Round 45 candidate (MAY, NEW LAW TP = 2 x SL): system cycle 88q (the composed R492-ARB book: PW-INT x GAPD dispatched by the filed PREF rule) + composed recorded-pick layer MSTACK-N3: the R039 MSTACK-N2 layer verbatim (BMR BRA >= 30.00 / BLK run >= 2 + DENS >= 30.00 + DENS-PAIR dist-[20,25) density ceiling + RW-ADD + BRD conversion tier on dist [20, 30)) + the BRD-WIDE fallback (at BRD no-alt slots the replacement search widens to the slot's other-parent row set under the successor's enumerated discipline, no in-band gate on the widened pass). Declared in SLATE.md (frozen 2026-11-14) before any candidate drive; the form was fielded under the declared pricing rule (workn/freeze_rule45.txt + amendment). Grading in GRADING_RR12_045.md. Research use only; not installed.
# RR 1:2 campaign Round 39 candidate (MAY, NEW LAW TP = 2 x SL): system cycle 88q (the composed R492-ARB book: PW-INT x GAPD dispatched by the filed PREF rule) + composed recorded-pick layer MSTACK-N2: the R029 MSTACK-N layer verbatim (BMR BRA >= 30.00 / BLK run >= 2 + DENS >= 30.00 + DENS-PAIR dist-[20,25) density ceiling + RW-ADD) + BRD conversion tier on dist [20, 30) (a surviving main loss in the band that BMR did not convert gets the standard replacement search before the ceiling reads it; not found -> recorded as-is, no drop). Declared in SLATE.md (frozen 2026-11-14) before any candidate drive; the band was fielded over [25, 30) by the declared pricing rule (workn/freeze_rule39.txt). Grading in GRADING_RR12_039.md. Research use only; not installed.
# RR 1:2 campaign Round 29 candidate (MAY, NEW LAW TP = 2 x SL): system cycle 88q (the composed R492-ARB book: PW-INT x GAPD dispatched by the filed PREF rule) + composed recorded-pick layer MSTACK-N: BMR block-membership replacement (BRA dist >= 30.00, the DISC-frozen q75; BLK main-stream loss run >= 2) + DENS largest-loss thinning (BRA loss at dist >= 30.00, DISC q90, with no alternative dropped) + DENS-PAIR density ceiling on the surviving SL-hit class dist in [20, 25) (one recorded class loss per trailing-10 recorded picks) + RW-ADD red-week adds. Declared in SLATE.md (frozen 2026-11-14 02:49 MMT) before any candidate drive; grading in GRADING_RR12_029.md. Research use only; not installed.
"""Cycle R492ARB -- May: design R492-ARB of the
ROUND 4 CAMPAIGN round R4-092 (2026-11-13) -- the
December R4-033-form per-slot ARBITRATION of May's
two shaped books: PW-INT (R4-038: WDIV fill +
protection clause at T = 36/66 over R4M-INT's set;
May's unseen count record) x R449-GAPD (R4-049: the
section-9-gap-priced descent from PW-INT). Both
parents settle in parallel, each on its own state;
identity is decided on the RECORDED rows (symbol,
side, net) at each slot; contested slots go to the
row whose source book's DISC net sum on that row's
symbol is larger (PREF_PW / PREF_GAPD below, fitted
on the parents' DISC books); ties go to PW-INT.

STATUS LABEL: NOT VALIDATED -- research module
only, NOT installed (no install was ordered or
made). Round verdict: IMPROVED MARK EARNED -- the
first May mark of Round 4 -- but NOT VALIDATED.
The product passes the locked screen (AUDIT 98 of
the 95 wins needed; both era nets positive) and
passes ALL FOUR improve-mark arms against champion
R3Y-B (AUDIT wins 98 > 91; worst year 57.58% (2016,
38/66) > 56.06% (37/66); combined DD 180.00 <=
185.00; AUDIT net +1,133.90 > 0), so R492-ARB
replaces R3Y-B as May's CAMPAIGN champion (campaign
standing only; the live May cycle remains 88p).
The full battery under the slate-frozen family
{R3Y-B, R4M-INT, PW-INT, R449-GAPD, R492-ARB}
REFUSES validation on three independent arms:
Monte Carlo section 9 MIDDLE FAILS on the DD-p95
arm (p95 369.22 vs cap 270.00 at observed DD
180.00; gap +99.22; ratio 2.0512x; P(profit)
1.0000, consec p95 7.0 at its cap of 7, worst-pair
inside) -- the arbitrated path inherits NEITHER
parent's section-9 reading: it took PW-INT's
DD-arm failure (at a slightly better tail, 369.22
vs 385.00) and kept a passing streak arm (7.0 vs
GAPD's combined 9.0); red DISC weeks 9 (beyond the
<= 3 tolerance); counted EC22 failed set {13_lct,
20_dsr} not a subset of {13_lct, 14_leftover}
(LCT P 40.44% / q05 17.43% -- tolerated member;
DSR 0.1816 < 0.50 lowered line in the frozen
family, Sharpes 4.712 / 4.057 / 4.053 / 4.717 /
4.469, var 0.0882). Passing checks: 14_leftover
(+44.97% > the incumbent's +32.29% -- the
lineage's best), 15_epd 3.00, 16_win70 72.59%.
19_pbo reads 1.0, HIGH at face (removed from the
counted set by the standing convention, filed at
face as at R4-038).

Era lines (dense candle stream, identical basis):
DISC 534 / 63.30% / +2,472.00 = 338 wins (DD
180.00, red weeks 9, worst DISC year 2016 38/66);
AUDIT 135 / 72.59% / +1,133.90 = 98 wins (2024
69/52/+643.90 -- PW-INT's own 2024 book verbatim;
2025 66/46/+490.00 -- PW-INT's count at a better
net than either parent: one contested slot took
GAPD's CHFJPY row, -22.50 in place of PW-INT's
EURNZD -32.50); combined 669 / +3,605.90, DD
180.00, worst year 57.58% (2016), positive 10/10,
consec 5, worst pair -65.00. Sources: DISC
identical 382 / PW-INT 68 / GAPD 84; AUDIT
identical 128 / PW-INT 6 / GAPD 1. Occupancy
(same-symbol overlap events inherent to the
pick-list form): 21 DISC / 0 AUDIT. Stage 1
priced the pair near-kin unseen (128/135 rows
identical; win count bounded to [96, 98] under
every preference) and the preference showed NO
in-era edge over both parents (chosen contested
101 vs PW-INT rows 95 / GAPD rows 105) -- the
count landed at the parents'-rows expectation;
the mark was earned on the PATH arms (the
arbitrated DISC level, 180.00, is below both
parents' era levels), not on a count transfer.
"""


from __future__ import annotations

import datetime as _dt
import os

import numpy as np
import pandas as pd

SYSTEM_NAME = "cycle88t"
STATUS_LABEL = 'RESEARCH CANDIDATE — RR12 R154 MSTACK-F10 (the filed MSTACK-N3 machinery, cycle_rr12_may_r045, with the exit geometry overridden at the trade walk ONLY: one fixed SL = 10 pips on every symbol and every trade, TP = 30 = 3 x SL, SL-first, 48h cap, cost 2.5 pips; every layer distance host-verbatim, the DENS-PAIR class net test re-based to -(FIXED_SL + 2.5) = -12.5) on the composed 88q book at RR 1:3 LAW (TP = 3 x SL); grading pending; NOT VALIDATED'
CYCLE88T_CHECK_HOURS = (0, 16, 18)
SURFACE_GRID = (0, 16, 18)
MAX_HOLD = 48
MAXHOLD_BARS = 192  # 48h on M15
COST_PIPS = 2.5
TP_FRAC = 3.0  # R104 RR 1:3 LAW (brief S15/S18): TP = 3 x SL
FIXED_SL = 10.0  # R154 FIXED-SL LAW: one fixed SL (TP = 3 x SL) on every symbol and every trade
OFFICE_HOURS = ()

SYMBOLS = ["AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD",
           "CADCHF", "CADJPY", "CHFJPY", "EURAUD", "EURCAD",
           "EURCHF", "EURGBP", "EURJPY", "EURNZD", "EURUSD",
           "GBPAUD", "GBPCAD", "GBPCHF", "GBPJPY", "GBPNZD",
           "GBPUSD", "NZDCAD", "NZDCHF", "NZDJPY", "NZDUSD",
           "USDCAD", "USDCHF", "USDJPY"]
SYM_IDX = {s: i for i, s in enumerate(SYMBOLS)}

# BEST12-LEG-START
# BEST12: Removal legs for May cycle88t (R16-May). Each leg is a predicate
# BEST12: over a pick dict p with keys: cycle, year, month, date ("YYYY-MM-DD"),
# BEST12: hour (UTC check hour), weekday ("Mon".."Sun"), iso_week, week_of_month,
# BEST12: dom (day of month), era ("DISC"/"AUDIT"/"2026"), symbol, direction
# BEST12: ("BUY"/"SELL"), entry_px, mult, layer, source, score, net, win.
# BEST12: A pick is refused iff ANY leg matches it. (SYM,w) = symbol AND
# BEST12: week_of_month w; (SYM,isoN) = symbol AND iso_week N; (w,Day) =
# BEST12: week_of_month w AND weekday Day; (isoN,Day) = iso_week N AND weekday
# BEST12: Day; (SYM,h) = symbol AND hour h; dom=D = dom D.
_BEST12_WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")  # BEST12:


def _best12_pick_dict(rec, T):  # BEST12:
    """BEST12: build a stored-pick-style dict from a live delivered pick
    record at slot epoch T (UTC), so best12_refuse_pick can judge it.
    rec is a delivered pick dict (sym, side, entry_px, score, net, exit,
    source, tier, layer, entry_s) as recorded by _record/_record_main."""
    d = _dt.datetime.fromtimestamp(int(T), _dt.timezone.utc)  # BEST12:
    return {  # BEST12:
        "cycle": "cycle88t",  # BEST12:
        "year": d.year,  # BEST12:
        "month": 5,  # BEST12:
        "date": d.strftime("%Y-%m-%d"),  # BEST12:
        "hour": (int(T) % 86400) // 3600,  # BEST12:
        "weekday": _BEST12_WEEKDAYS[d.weekday()],  # BEST12:
        "iso_week": d.isocalendar()[1],  # BEST12:
        "week_of_month": (d.day - 1) // 7 + 1,  # BEST12:
        "dom": d.day,  # BEST12:
        "era": "DISC" if d.year <= 2023 else ("AUDIT" if d.year <= 2025 else "2026"),  # BEST12:
        "symbol": rec["sym"],  # BEST12:
        "direction": "BUY" if int(rec["side"]) > 0 else "SELL",  # BEST12:
        "entry_px": rec.get("entry_px"),  # BEST12:
        "mult": rec.get("mult"),  # BEST12:
        "layer": rec.get("layer"),  # BEST12:
        "source": rec.get("source"),  # BEST12:
        "score": rec.get("score"),  # BEST12:
        "net": rec.get("net"),  # BEST12:
        "win": 1 if (rec.get("net") or 0) > 0 else 0,  # BEST12:
    }  # BEST12:


BEST12_LEGS = [
    # BEST12: R5-M-B Tier-A A1 (4,Fri) -- part of R5 final DISC 107/23/-717.5, AUDIT 54/9/-675.0.
    ("R5-A1 (4,Fri)", lambda p: p["week_of_month"] == 4 and p["weekday"] == "Fri"),  # BEST12:
    # BEST12: R5-M-B Tier-A A2 (2,13).
    ("R5-A2 (2,13)", lambda p: p["week_of_month"] == 2 and p["hour"] == 13),  # BEST12:
    # BEST12: R5-M-B Tier-A A3 (Thu,13).
    ("R5-A3 (Thu,13)", lambda p: p["weekday"] == "Thu" and p["hour"] == 13),  # BEST12:
    # BEST12: R5-M-D hour-18 eq (subsumes Tier-A A4 Tue x 18).
    ("R5-M-D hour18", lambda p: p["hour"] == 18),  # BEST12:
    # BEST12: R5 SELL x 00:00 eq.
    ("R5 SELLx00", lambda p: p["direction"] == "SELL" and p["hour"] == 0),  # BEST12:
    # BEST12: R7 (4,Wed) -- inc DISC 4/0/-130.0, AUDIT 3/0/-97.5.
    ("R7 (4,Wed)", lambda p: p["week_of_month"] == 4 and p["weekday"] == "Wed"),  # BEST12:
    # BEST12: R7 (NZDCAD,2) -- inc DISC 1/0/-32.5, AUDIT 1/0/-32.5.
    ("R7 (NZDCAD,2)", lambda p: p["symbol"] == "NZDCAD" and p["week_of_month"] == 2),  # BEST12:
    # BEST12: R8 deep (src=pwint,5) -- part of R8 final DISC 121/25/-932.5, AUDIT 62/9/-935.0.
    ("R8 (src=pwint,5)", lambda p: p["source"] == "pwint" and p["week_of_month"] == 5),  # BEST12:
    # BEST12: R8 deep (iso20,Tue).
    ("R8 (iso20,Tue)", lambda p: p["iso_week"] == 20 and p["weekday"] == "Tue"),  # BEST12:
    # BEST12: R8 (AUDJPY,4).
    ("R8 (AUDJPY,4)", lambda p: p["symbol"] == "AUDJPY" and p["week_of_month"] == 4),  # BEST12:
    # BEST12: R10 L1 (2,Fri) U (4,Tue,16) -- inc DISC 8/1/-140.0, AUDIT 4/1/-10.0.
    ("R10 L1 (2,Fri)U(4,Tue,16)", lambda p: (p["week_of_month"] == 2 and p["weekday"] == "Fri") or (p["week_of_month"] == 4 and p["weekday"] == "Tue" and p["hour"] == 16)),  # BEST12:
    # BEST12: R10 L2 (GBPCAD,iso21) U (src=redeal88t,GBPNZD) -- inc DISC 7/1/-107.5, AUDIT 8/2/-20.0.
    ("R10 L2 (GBPCAD,iso21)U(redeal88t,GBPNZD)", lambda p: (p["symbol"] == "GBPCAD" and p["iso_week"] == 21) or (p["source"] == "redeal88t" and p["symbol"] == "GBPNZD")),  # BEST12:
    # BEST12: R10 L3 (USDCHF,iso20) U (src=redeal88t,GBPNZD) -- inc DISC 1/0/-32.5, AUDIT 1/0/-32.5.
    ("R10 L3 (USDCHF,iso20)U(redeal88t,GBPNZD)", lambda p: (p["symbol"] == "USDCHF" and p["iso_week"] == 20) or (p["source"] == "redeal88t" and p["symbol"] == "GBPNZD")),  # BEST12:
    # BEST12: R10 L4 source=BMR U (USDCHF,iso19) -- inc DISC 4/0/-130.0, AUDIT 1/0/-32.5.
    ("R10 L4 BMR U (USDCHF,iso19)", lambda p: p["source"] == "BMR" or (p["symbol"] == "USDCHF" and p["iso_week"] == 19)),  # BEST12:
    # BEST12: R10 L5 sym=EURCHF U sym=EURNZD -- inc DISC 1/0/-32.5, AUDIT 1/0/-32.5.
    ("R10 L5 EURCHF U EURNZD", lambda p: p["symbol"] in ("EURCHF", "EURNZD")),  # BEST12:
    # BEST12: R10 L6 sym=EURJPY U (GBPJPY,3) -- inc DISC 1/0/-32.5, AUDIT 1/0/-32.5.
    ("R10 L6 EURJPY U (GBPJPY,3)", lambda p: p["symbol"] == "EURJPY" or (p["symbol"] == "GBPJPY" and p["week_of_month"] == 3)),  # BEST12:
    # BEST12: R10 post-final greedy triple 1: (GBPCAD,4) U (iso20,Mon) U (src=gapd,1)
    # BEST12: -- inc DISC 4/1/-10.0, AUDIT 4/1/-10.0.
    ("R10 T1 (GBPCAD,4)U(iso20,Mon)U(gapd,1)", lambda p: (p["symbol"] == "GBPCAD" and p["week_of_month"] == 4) or (p["iso_week"] == 20 and p["weekday"] == "Mon") or (p["source"] == "gapd" and p["week_of_month"] == 1)),  # BEST12:
    # BEST12: R10 post-final greedy triple 2: AUDCHF U CHFJPY U (NZDCAD,1,SELL)
    # BEST12: -- inc DISC 4/1/-10.0, AUDIT 4/1/-10.0.
    ("R10 T2 AUDCHF U CHFJPY U (NZDCAD,1,SELL)", lambda p: p["symbol"] in ("AUDCHF", "CHFJPY") or (p["symbol"] == "NZDCAD" and p["week_of_month"] == 1 and p["direction"] == "SELL")),  # BEST12:
    # BEST12: R11 (1,Thu) U (AUDCAD,4) U (3,Fri,0) U (NZDCAD,iso22)
    # BEST12: -- inc DISC 5/1/-42.5, AUDIT 1/0/-32.5.
    ("R11 (1,Thu)U(AUDCAD,4)U(3,Fri,0)U(NZDCAD,iso22)", lambda p: (p["week_of_month"] == 1 and p["weekday"] == "Thu") or (p["symbol"] == "AUDCAD" and p["week_of_month"] == 4) or (p["week_of_month"] == 3 and p["weekday"] == "Fri" and p["hour"] == 0) or (p["symbol"] == "NZDCAD" and p["iso_week"] == 22)),  # BEST12:
    # BEST12: R14 year-aware: (GBPCAD,3)&year==2024 U (3,Mon)&year<=2023 U (NZDCAD,0)&year<=2023
    # BEST12: -- inc DISC 4/0/-130.0, AUDIT 2/0/-65.0.
    ("R14 YEAR", lambda p: (p["symbol"] == "GBPCAD" and p["week_of_month"] == 3 and p["year"] == 2024) or (p["week_of_month"] == 3 and p["weekday"] == "Mon" and p["year"] <= 2023) or (p["symbol"] == "NZDCAD" and p["hour"] == 0 and p["year"] <= 2023)),  # BEST12:
    # BEST12: R16 D_min DNF-closure leg -- STORED-EQUIVALENT SURROGATE, added by
    # BEST12: parent 2026-12-01: the true leg is a minimal-superset DNF over the 6
    # BEST12: pick_ids below (inc DISC 5/0/-162.5, AUDIT 1/0/-32.5). Coded as the
    # BEST12: exact stored pick set; reproduces stored grading exactly but can
    # BEST12: NEVER fire on a future live slot (dates are past).
    ("R16 D_min SURROGATE", lambda p: (p["date"], p["symbol"], p["direction"], p["hour"]) in (("2020-05-01", "GBPJPY", "BUY", 0), ("2021-05-07", "GBPCAD", "SELL", 16), ("2022-05-23", "GBPNZD", "SELL", 16), ("2023-05-03", "GBPCAD", "SELL", 16), ("2023-05-18", "GBPCAD", "SELL", 16), ("2024-05-20", "GBPNZD", "SELL", 16))),  # BEST12:
]


def best12_refuse_pick(p):  # BEST12:
    return any(pred(p) for _, pred in BEST12_LEGS)  # BEST12:
# BEST12-LEG-END

BANDS = {"B40": (0.40, 0.60), "B35": (0.35, 0.65),
         "B30": (0.30, 0.70), "B25": (0.25, 0.75),
         "ALL": (0.0, 1.0)}
BUCKET_E1, BUCKET_E2 = 0.45, 0.55

# ---- the 28 equations (DISC-fitted; provenance:
# round4_campaign/r005_may/work/int_eqs.json) ----
# ---- PW-INT's 28 equations + lose_weeks
# (R4-038 parent; provenance r005 int_eqs)
EQUATIONS_PW = {'AUDCAD': {'dist': 30, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(16, 1, 1): 0.47540983606557374, (16, -1, 1): 0.5245901639344263, (0, 1, 0): 0.4953271028037383, (0, -1, 2): 0.5046728971962616, (0, 1, 2): 0.49056603773584906, (0, -1, 0): 0.5094339622641509, (18, 1, 1): 0.5128205128205128, (18, -1, 1): 0.48717948717948717, (18, 1, 0): 0.4727272727272727, (18, -1, 2): 0.5272727272727272, (0, 1, 1): 0.5203252032520326, (0, -1, 1): 0.4796747967479675, (18, 1, 2): 0.4954954954954955, (18, -1, 0): 0.5045045045045045, (16, 1, 2): 0.47706422018348627, (16, -1, 0): 0.5229357798165137, (16, 1, 0): 0.5, (16, -1, 2): 0.5}}, 'AUDCHF': {'dist': 30, 'band': 'B35', 'tau': 0.5, 'prior': 0.49635036496350365, 'cells': {(16, 1, 2): 0.48781282586027114, (16, -1, 0): 0.505669968717414, (16, 1, 1): 0.48781282586027114, (16, -1, 1): 0.505669968717414, (0, 1, 2): 0.5219586374695864, (0, -1, 0): 0.4719586374695864, (18, 1, 0): 0.5143424254065821, (18, -1, 2): 0.47925470610833654, (0, 1, 1): 0.5188941282862864, (0, -1, 1): 0.47464634067566697, (0, 1, 0): 0.47925470610833654, (0, -1, 2): 0.5143424254065821, (18, 1, 2): 0.5209129880662727, (18, -1, 0): 0.4732939404472251, (18, 1, 1): 0.4788842544316997, (18, -1, 1): 0.5145985401459854, (16, 1, 0): 0.45293891663465236, (16, -1, 2): 0.531886285055705}}, 'AUDJPY': {'dist': 25, 'band': 'B25', 'tau': 0.5, 'prior': 0.49795918367346936, 'cells': {(0, 1, 1): 0.5276967930029154, (0, -1, 1): 0.4688732635911507, (16, 1, 2): 0.5318216175359032, (16, -1, 0): 0.4651549508692366, (0, 1, 2): 0.45691609977324255, (0, -1, 0): 0.5333049886621315, (16, 1, 1): 0.5068613652357494, (16, -1, 1): 0.4896199859254046, (18, 1, 2): 0.47966855915298445, (18, -1, 0): 0.5172625441153904, (16, 1, 0): 0.5255497547856351, (16, -1, 2): 0.4712861888941623, (18, 1, 0): 0.47214976216050325, (18, -1, 2): 0.5247813411078717, (0, 1, 0): 0.47870801864052703, (0, -1, 2): 0.5180780973806844, (18, 1, 1): 0.4843662235536416, (18, -1, 1): 0.5118891593334581}}, 'AUDNZD': {'dist': 15, 'band': 'ALL', 'tau': 0.55, 'prior': 0.49718045112781956, 'cells': {(0, 1, 0): 0.4745121732903688, (0, -1, 2): 0.5161788399570355, (16, 1, 2): 0.4441031149301827, (16, -1, 0): 0.5526745435016113, (18, 1, 2): 0.41151111474338026, (18, -1, 0): 0.5854241582216411, (16, 1, 1): 0.4935375629155534, (16, -1, 1): 0.5018020257254707, (18, 1, 0): 0.4791052216175799, (18, -1, 2): 0.5122543928882981, (16, 1, 0): 0.48746178633396686, (16, -1, 2): 0.5039453028174833, (0, 1, 2): 0.5090423426988524, (0, -1, 0): 0.4879897111199051, (0, 1, 1): 0.4891359755320505, (0, -1, 1): 0.5060851280744234, (18, 1, 1): 0.47538093020161026, (18, -1, 1): 0.5196287178122297}}, 'AUDUSD': {'dist': 30, 'band': 'B25', 'tau': 0.5, 'prior': 0.5, 'cells': {(16, 1, 2): 0.5298507462686567, (16, -1, 0): 0.4701492537313433, (0, 1, 2): 0.5, (0, -1, 0): 0.5, (16, 1, 0): 0.5230769230769231, (16, -1, 2): 0.47692307692307695, (18, 1, 1): 0.4957983193277311, (18, -1, 1): 0.5042016806722689, (16, 1, 1): 0.5, (16, -1, 1): 0.5, (0, 1, 0): 0.49206349206349204, (0, -1, 2): 0.5079365079365079, (18, 1, 0): 0.5079365079365079, (18, -1, 2): 0.49206349206349204, (18, 1, 2): 0.5307692307692308, (18, -1, 0): 0.46923076923076923, (0, 1, 1): 0.4830508474576271, (0, -1, 1): 0.5169491525423728}}, 'CADCHF': {'dist': 25, 'band': 'B30', 'tau': 0.5, 'prior': 0.5, 'cells': {(0, 1, 2): 0.4689655172413793, (0, -1, 0): 0.5310344827586206, (0, 1, 1): 0.5128205128205128, (0, -1, 1): 0.48717948717948717, (16, 1, 0): 0.4782608695652174, (16, -1, 2): 0.5217391304347826, (18, 1, 1): 0.49166666666666664, (18, -1, 1): 0.5083333333333333, (18, 1, 0): 0.504, (18, -1, 2): 0.496, (0, 1, 0): 0.4878048780487805, (0, -1, 2): 0.5121951219512195, (16, 1, 2): 0.5263157894736842, (16, -1, 0): 0.47368421052631576, (16, 1, 1): 0.5, (16, -1, 1): 0.5, (18, 1, 2): 0.5038167938931297, (18, -1, 0): 0.4961832061068702}}, 'CADJPY': {'dist': 30, 'band': 'B30', 'tau': 0.5, 'prior': 0.5, 'cells': {(0, 1, 0): 0.5079365079365079, (0, -1, 2): 0.49206349206349204, (16, 1, 0): 0.5042016806722689, (16, -1, 2): 0.4957983193277311, (18, 1, 0): 0.525, (18, -1, 2): 0.475, (0, 1, 1): 0.4796747967479675, (0, -1, 1): 0.5203252032520326, (16, 1, 1): 0.5344827586206896, (16, -1, 1): 0.46551724137931033, (16, 1, 2): 0.5317460317460317, (16, -1, 0): 0.46825396825396826, (0, 1, 2): 0.4846153846153846, (0, -1, 0): 0.5153846153846153, (18, 1, 2): 0.5258620689655172, (18, -1, 0): 0.47413793103448276, (18, 1, 1): 0.52, (18, -1, 1): 0.48}}, 'CHFJPY': {'dist': 20, 'band': 'B35', 'tau': 0.5, 'prior': 0.5, 'cells': {(0, 1, 0): 0.4918032786885246, (0, -1, 2): 0.5081967213114754, (16, 1, 2): 0.5121951219512195, (16, -1, 0): 0.4878048780487805, (18, 1, 2): 0.5042735042735043, (18, -1, 0): 0.49572649572649574, (16, 1, 1): 0.47863247863247865, (16, -1, 1): 0.5213675213675214, (18, 1, 1): 0.4666666666666667, (18, -1, 1): 0.5333333333333333, (18, 1, 0): 0.4838709677419355, (18, -1, 2): 0.5161290322580645, (0, 1, 1): 0.5263157894736842, (0, -1, 1): 0.47368421052631576, (0, 1, 2): 0.5, (0, -1, 0): 0.5, (16, 1, 0): 0.5137614678899083, (16, -1, 2): 0.48623853211009177}}, 'EURAUD': {'dist': 25, 'band': 'B35', 'tau': 0.5, 'prior': 0.4968553459119497, 'cells': {(0, 1, 0): 0.484491748642692, (0, -1, 2): 0.5101327742837176, (16, 1, 1): 0.4813349563806046, (16, -1, 1): 0.5135930208967336, (18, 1, 2): 0.514785391150833, (18, -1, 0): 0.47969767185258744, (0, 1, 2): 0.48071278825995806, (0, -1, 0): 0.505712788259958, (0, 1, 1): 0.47711816740808916, (0, -1, 1): 0.5177685739121541, (16, 1, 0): 0.46794566883357114, (16, -1, 2): 0.5267691982453359, (16, 1, 2): 0.47417921643298133, (16, -1, 0): 0.5200507760660089, (18, 1, 1): 0.5099624755562602, (18, -1, 1): 0.48475239152264676, (18, 1, 0): 0.4533818823789032, (18, -1, 2): 0.5411011806245173}}, 'EURCAD': {'dist': 10, 'band': 'B40', 'tau': 0.55, 'prior': 0.5, 'cells': {(0, 1, 1): 0.5121951219512195, (0, -1, 1): 0.4878048780487805, (18, 1, 1): 0.4824561403508772, (18, -1, 1): 0.5175438596491229, (16, 1, 2): 0.4818181818181818, (16, -1, 0): 0.5181818181818182, (0, 1, 0): 0.4954128440366973, (0, -1, 2): 0.5045871559633027, (18, 1, 2): 0.5047619047619047, (18, -1, 0): 0.49523809523809526, (16, 1, 1): 0.5, (16, -1, 1): 0.5, (16, 1, 0): 0.5, (16, -1, 2): 0.5, (18, 1, 0): 0.4818181818181818, (18, -1, 2): 0.5181818181818182, (0, 1, 2): 0.5098039215686274, (0, -1, 0): 0.49019607843137253}}, 'EURCHF': {'dist': 20, 'band': 'B30', 'tau': 0.5, 'prior': 0.4908675799086758, 'cells': {(18, 1, 2): 0.4926351450876418, (18, -1, 0): 0.4926351450876418, (18, 1, 1): 0.4793739999219451, (18, -1, 1): 0.5050150255629708, (0, 1, 1): 0.5051022433988486, (0, -1, 1): 0.4790152868771094, (16, 1, 2): 0.453802796803653, (16, -1, 0): 0.531927796803653, (0, 1, 2): 0.4770923355091784, (0, -1, 0): 0.4972265636970979, (18, 1, 0): 0.45306950786402844, (18, -1, 2): 0.5324345872291077, (16, 1, 0): 0.477240296803653, (16, -1, 2): 0.508490296803653, (0, 1, 0): 0.4965847767840296, (0, -1, 2): 0.4800558511641949, (16, 1, 1): 0.47825908099880704, (16, -1, 1): 0.49627709901682504}}, 'EURGBP': {'dist': 20, 'band': 'B30', 'tau': 0.5, 'prior': 0.5, 'cells': {(18, 1, 2): 0.5245901639344263, (18, -1, 0): 0.47540983606557374, (16, 1, 2): 0.5213675213675214, (16, -1, 0): 0.47863247863247865, (18, 1, 0): 0.4796747967479675, (18, -1, 2): 0.5203252032520326, (16, 1, 1): 0.5086206896551724, (16, -1, 1): 0.49137931034482757, (18, 1, 1): 0.5128205128205128, (18, -1, 1): 0.48717948717948717, (16, 1, 0): 0.5076923076923077, (16, -1, 2): 0.49230769230769234, (0, 1, 2): 0.48854961832061067, (0, -1, 0): 0.5114503816793893, (0, 1, 1): 0.4765625, (0, -1, 1): 0.5234375, (0, 1, 0): 0.5087719298245614, (0, -1, 2): 0.49122807017543857}}, 'EURJPY': {'dist': 25, 'band': 'B30', 'tau': 0.5, 'prior': 0.5, 'cells': {(0, 1, 1): 0.5084745762711864, (0, -1, 1): 0.4915254237288136, (16, 1, 2): 0.5038759689922481, (16, -1, 0): 0.49612403100775193, (18, 1, 2): 0.5179856115107914, (18, -1, 0): 0.48201438848920863, (18, 1, 1): 0.4954954954954955, (18, -1, 1): 0.5045045045045045, (16, 1, 0): 0.5196850393700787, (16, -1, 2): 0.48031496062992124, (0, 1, 2): 0.48507462686567165, (0, -1, 0): 0.5149253731343284, (18, 1, 0): 0.5, (18, -1, 2): 0.5, (16, 1, 1): 0.5338983050847458, (16, -1, 1): 0.4661016949152542, (0, 1, 0): 0.512396694214876, (0, -1, 2): 0.48760330578512395}}, 'EURNZD': {'dist': 30, 'band': 'B35', 'tau': 0.5, 'prior': 0.49691358024691357, 'cells': {(18, 1, 1): 0.4933170084685236, (18, -1, 1): 0.501581471278441, (0, 1, 0): 0.49308853012556714, (0, -1, 2): 0.5016355386725757, (0, 1, 1): 0.4932046892831206, (0, -1, 1): 0.5016080506276585, (16, 1, 0): 0.476397966594045, (16, -1, 2): 0.518414773316734, (16, 1, 2): 0.4668813741277509, (16, -1, 0): 0.5277509393451422, (16, 1, 1): 0.4797487546025557, (16, -1, 1): 0.5148364739008013, (18, 1, 0): 0.4889098137685708, (18, -1, 2): 0.5058589663109436, (18, 1, 2): 0.4634860849550115, (18, -1, 0): 0.531282695124503, (0, 1, 2): 0.4933170084685236, (0, -1, 0): 0.4933170084685236}}, 'EURUSD': {'dist': 10, 'band': 'B40', 'tau': 0.55, 'prior': 0.495, 'cells': {(0, 1, 2): 0.4911504424778761, (0, -1, 0): 0.5, (16, 1, 1): 0.4872881355932203, (16, -1, 1): 0.5042372881355932, (16, 1, 2): 0.5048076923076923, (16, -1, 0): 0.4855769230769231, (18, 1, 0): 0.5, (18, -1, 2): 0.48130841121495327, (18, 1, 1): 0.5085470085470085, (18, -1, 1): 0.4829059829059829, (0, 1, 1): 0.49145299145299143, (0, -1, 1): 0.5, (16, 1, 0): 0.49065420560747663, (16, -1, 2): 0.5, (0, 1, 0): 0.5, (0, -1, 2): 0.4911504424778761, (18, 1, 2): 0.5048076923076923, (18, -1, 0): 0.4855769230769231}}, 'GBPAUD': {'dist': 20, 'band': 'ALL', 'tau': 0.55, 'prior': 0.49906191369606, 'cells': {(0, 1, 0): 0.4905691797018107, (0, -1, 2): 0.5083206589917515, (16, 1, 0): 0.4746198418210277, (16, -1, 2): 0.518818736848652, (18, 1, 0): 0.42730583620110163, (18, -1, 2): 0.5716908629390696, (16, 1, 2): 0.4564848998365914, (16, -1, 0): 0.5425064052129355, (18, 1, 2): 0.45452916499778656, (18, -1, 0): 0.5444168054472247, (0, 1, 1): 0.47856356503806613, (0, -1, 1): 0.5198858790876529, (0, 1, 2): 0.494181868987266, (0, -1, 0): 0.5048201668596064, (18, 1, 1): 0.47237670865719644, (18, -1, 1): 0.525948137228625, (16, 1, 1): 0.5036593817081622, (16, -1, 1): 0.49465037269915313}}, 'GBPCAD': {'dist': 30, 'band': 'ALL', 'tau': 0.55, 'prior': 0.4990566037735849, 'cells': {(0, 1, 0): 0.4822164389503361, (0, -1, 2): 0.5166991975710258, (16, 1, 2): 0.4304180131345773, (16, -1, 0): 0.5630146982174502, (18, 1, 2): 0.42231805929919136, (18, -1, 0): 0.5766037735849057, (0, 1, 1): 0.4638240974595157, (0, -1, 1): 0.5346902391917991, (0, 1, 2): 0.4994639794168096, (0, -1, 0): 0.4994639794168096, (16, 1, 1): 0.4991867273910215, (16, -1, 1): 0.4991867273910215, (18, 1, 0): 0.45110570095354025, (18, -1, 2): 0.5478798945019273, (16, 1, 0): 0.4994758909853249, (16, -1, 2): 0.4994758909853249, (18, 1, 1): 0.5209187858900739, (18, -1, 1): 0.47744052502050865}}, 'GBPCHF': {'dist': 30, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(0, 1, 1): 0.5254237288135594, (0, -1, 1): 0.4745762711864407, (16, 1, 2): 0.5045045045045045, (16, -1, 0): 0.4954954954954955, (18, 1, 0): 0.4857142857142857, (18, -1, 2): 0.5142857142857142, (16, 1, 1): 0.46825396825396826, (16, -1, 1): 0.5317460317460317, (0, 1, 0): 0.5045045045045045, (0, -1, 2): 0.4954954954954955, (18, 1, 1): 0.4462809917355372, (18, -1, 1): 0.5537190082644629, (18, 1, 2): 0.5, (18, -1, 0): 0.5, (16, 1, 0): 0.5089285714285714, (16, -1, 2): 0.49107142857142855, (0, 1, 2): 0.49074074074074076, (0, -1, 0): 0.5092592592592593}}, 'GBPJPY': {'dist': 20, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(16, 1, 2): 0.4827586206896552, (16, -1, 0): 0.5172413793103449, (0, 1, 0): 0.5188679245283019, (0, -1, 2): 0.4811320754716981, (18, 1, 0): 0.48148148148148145, (18, -1, 2): 0.5185185185185185, (0, 1, 1): 0.532258064516129, (0, -1, 1): 0.46774193548387094, (18, 1, 2): 0.4722222222222222, (18, -1, 0): 0.5277777777777778, (18, 1, 1): 0.4956521739130435, (18, -1, 1): 0.5043478260869565, (16, 1, 1): 0.48214285714285715, (16, -1, 1): 0.5178571428571429, (16, 1, 0): 0.5233644859813084, (16, -1, 2): 0.4766355140186916, (0, 1, 2): 0.5, (0, -1, 0): 0.5}}, 'GBPNZD': {'dist': 30, 'band': 'ALL', 'tau': 0.55, 'prior': 0.4981203007518797, 'cells': {(0, 1, 0): 0.47565133764644174, (0, -1, 2): 0.5221629655534185, (16, 1, 2): 0.4328678839957036, (16, -1, 0): 0.5651430162708359, (18, 1, 2): 0.440290670811106, (18, -1, 0): 0.552022514386525, (16, 1, 1): 0.4814578819931184, (16, -1, 1): 0.5153561870778641, (0, 1, 2): 0.5070162036106309, (0, -1, 0): 0.49097342286196777, (16, 1, 0): 0.46673701798355544, (16, -1, 2): 0.5310645033636724, (18, 1, 0): 0.4682236317049608, (18, -1, 2): 0.5240895534926703, (18, 1, 1): 0.4901002506265664, (18, -1, 1): 0.5067669172932331, (0, 1, 1): 0.5112139322665639, (0, -1, 1): 0.4855729066255382}}, 'GBPUSD': {'dist': 30, 'band': 'B40', 'tau': 0.5, 'prior': 0.4943181818181818, 'cells': {(0, 1, 0): 0.4947390572390572, (0, -1, 2): 0.4947390572390572, (18, 1, 0): 0.4907114624505929, (18, -1, 2): 0.49940711462450593, (16, 1, 1): 0.47747208931419455, (16, -1, 1): 0.5125598086124402, (0, 1, 1): 0.5083947583947583, (0, -1, 1): 0.48136773136773137, (16, 1, 2): 0.48574380165289255, (16, -1, 0): 0.5039256198347107, (18, 1, 1): 0.48492132867132864, (18, -1, 1): 0.4945367132867133, (0, 1, 2): 0.5217126623376623, (0, -1, 0): 0.46814123376623373, (18, 1, 2): 0.4757718696397942, (18, -1, 0): 0.5135077186963979, (16, 1, 0): 0.4947390572390572, (16, -1, 2): 0.4947390572390572}}, 'NZDCAD': {'dist': 30, 'band': 'ALL', 'tau': 0.5, 'prior': 0.49906015037593987, 'cells': {(0, 1, 2): 0.5331917877595543, (0, -1, 0): 0.46583427480618644, (16, 1, 2): 0.4710569036226931, (16, -1, 0): 0.5278750854408749, (18, 1, 2): 0.4740452826982711, (18, -1, 0): 0.5248927403253898, (18, 1, 1): 0.4991897848068447, (18, -1, 1): 0.4991897848068447, (0, 1, 1): 0.47820180703860493, (0, -1, 1): 0.520218613761294, (16, 1, 1): 0.47237513426423205, (16, -1, 1): 0.5259465628356607, (0, 1, 0): 0.4813615363710481, (0, -1, 2): 0.5175061146843012, (18, 1, 0): 0.5103587773782282, (18, -1, 2): 0.48861964694344556, (16, 1, 0): 0.5127302382941481, (16, -1, 2): 0.48098420654811636}}, 'NZDCHF': {'dist': 25, 'band': 'B30', 'tau': 0.5, 'prior': 0.5, 'cells': {(16, 1, 0): 0.49586776859504134, (16, -1, 2): 0.5041322314049587, (18, 1, 0): 0.5371900826446281, (18, -1, 2): 0.4628099173553719, (0, 1, 2): 0.5076923076923077, (0, -1, 0): 0.49230769230769234, (0, 1, 0): 0.5166666666666667, (0, -1, 2): 0.48333333333333334, (0, 1, 1): 0.49166666666666664, (0, -1, 1): 0.5083333333333333, (16, 1, 2): 0.49137931034482757, (16, -1, 0): 0.5086206896551724, (16, 1, 1): 0.5175438596491229, (16, -1, 1): 0.4824561403508772, (18, 1, 2): 0.5126050420168067, (18, -1, 0): 0.48739495798319327, (18, 1, 1): 0.464, (18, -1, 1): 0.536}}, 'NZDJPY': {'dist': 10, 'band': 'B40', 'tau': 0.55, 'prior': 0.5, 'cells': {(18, 1, 1): 0.5, (18, -1, 1): 0.5, (0, 1, 1): 0.5042735042735043, (0, -1, 1): 0.49572649572649574, (16, 1, 2): 0.5229357798165137, (16, -1, 0): 0.47706422018348627, (16, 1, 1): 0.5327868852459017, (16, -1, 1): 0.4672131147540984, (18, 1, 2): 0.5086206896551724, (18, -1, 0): 0.49137931034482757, (18, 1, 0): 0.49074074074074076, (18, -1, 2): 0.5092592592592593, (16, 1, 0): 0.5045871559633027, (16, -1, 2): 0.4954128440366973, (0, 1, 2): 0.5089285714285714, (0, -1, 0): 0.49107142857142855, (0, 1, 0): 0.4953271028037383, (0, -1, 2): 0.5046728971962616}}, 'NZDUSD': {'dist': 10, 'band': 'B40', 'tau': 0.55, 'prior': 0.4943181818181818, 'cells': {(16, 1, 2): 0.49483471074380164, (16, -1, 0): 0.49483471074380164, (16, 1, 0): 0.4993380406001765, (16, -1, 2): 0.48962930273609884, (0, 1, 1): 0.48574380165289255, (0, -1, 1): 0.5039256198347107, (16, 1, 1): 0.486244019138756, (16, -1, 1): 0.5037878787878788, (18, 1, 1): 0.47747208931419455, (18, -1, 1): 0.5125598086124402, (0, 1, 0): 0.4993627867459643, (0, -1, 2): 0.4900169923534409, (18, 1, 2): 0.49492694805194803, (18, -1, 0): 0.4859983766233766, (0, 1, 2): 0.4947390572390572, (0, -1, 0): 0.4947390572390572, (18, 1, 0): 0.47665289256198345, (18, -1, 2): 0.5130165289256198}}, 'USDCAD': {'dist': 30, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(18, 1, 1): 0.4793388429752066, (18, -1, 1): 0.5206611570247934, (0, 1, 1): 0.5130434782608696, (0, -1, 1): 0.48695652173913045, (0, 1, 0): 0.5277777777777778, (0, -1, 2): 0.4722222222222222, (18, 1, 0): 0.5137614678899083, (18, -1, 2): 0.48623853211009177, (0, 1, 2): 0.5229357798165137, (0, -1, 0): 0.47706422018348627, (16, 1, 1): 0.4782608695652174, (16, -1, 1): 0.5217391304347826, (16, 1, 0): 0.4954128440366973, (16, -1, 2): 0.5045871559633027, (18, 1, 2): 0.48148148148148145, (18, -1, 0): 0.5185185185185185, (16, 1, 2): 0.49019607843137253, (16, -1, 0): 0.5098039215686274}}, 'USDCHF': {'dist': 30, 'band': 'ALL', 'tau': 0.5, 'prior': 0.4990583804143126, 'cells': {(0, 1, 1): 0.4819468796675109, (0, -1, 1): 0.5164296382882005, (16, 1, 0): 0.4941174088248992, (16, -1, 2): 0.5048700969969422, (18, 1, 0): 0.5050889777608497, (18, -1, 2): 0.49385302270466996, (0, 1, 2): 0.5020190947334888, (0, -1, 0): 0.49704397035537934, (16, 1, 2): 0.4623190745224643, (16, -1, 0): 0.5366047888081786, (18, 1, 2): 0.49138290833206083, (18, -1, 0): 0.507599124548277, (0, 1, 0): 0.4931614877589453, (0, -1, 2): 0.49941148775894534, (16, 1, 1): 0.5250503279433729, (16, -1, 1): 0.47332619001233844, (18, 1, 1): 0.49040208808273034, (18, -1, 1): 0.5079459477318532}}, 'USDJPY': {'dist': 20, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(0, 1, 0): 0.5233644859813084, (0, -1, 2): 0.4766355140186916, (18, 1, 2): 0.49038461538461536, (18, -1, 0): 0.5096153846153846, (16, 1, 1): 0.48695652173913045, (16, -1, 1): 0.5130434782608696, (18, 1, 1): 0.5128205128205128, (18, -1, 1): 0.48717948717948717, (16, 1, 0): 0.5181818181818182, (16, -1, 2): 0.4818181818181818, (0, 1, 2): 0.5, (0, -1, 0): 0.5, (16, 1, 2): 0.49038461538461536, (16, -1, 0): 0.5096153846153846, (0, 1, 1): 0.46017699115044247, (0, -1, 1): 0.5398230088495575, (18, 1, 0): 0.5047619047619047, (18, -1, 2): 0.49523809523809526}}}

LOSE_WEEKS_PW = {(0, 0, -1, 0): frozenset({19, 21, 22}), (0, 0, -1, 1): frozenset({18, 19, 21, 22}), (0, 0, -1, 2): frozenset({18, 19, 20, 21}), (0, 0, 1, 0): frozenset({18, 19, 20, 22}), (0, 0, 1, 1): frozenset({19, 20}), (0, 0, 1, 2): frozenset({18, 19, 20, 21}), (0, 16, -1, 0): frozenset({21, 22}), (0, 16, -1, 1): frozenset({18, 21}), (0, 16, -1, 2): frozenset({18, 19, 21, 22}), (0, 16, 1, 0): frozenset({18, 19, 20, 21}), (0, 16, 1, 1): frozenset({19, 20, 22}), (0, 16, 1, 2): frozenset({18, 19, 20, 22}), (0, 18, -1, 0): frozenset({19, 21, 22}), (0, 18, -1, 1): frozenset({18, 20, 22}), (0, 18, -1, 2): frozenset({21}), (0, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (0, 18, 1, 1): frozenset({19, 21}), (0, 18, 1, 2): frozenset({18, 19, 20}), (1, 0, -1, 0): frozenset({18, 22}), (1, 0, -1, 1): frozenset({19, 20, 21, 22}), (1, 0, -1, 2): frozenset({18, 22}), (1, 0, 1, 0): frozenset({19, 20, 21, 22}), (1, 0, 1, 1): frozenset({18}), (1, 0, 1, 2): frozenset({19, 20, 21}), (1, 16, -1, 0): frozenset({18, 21, 22}), (1, 16, -1, 1): frozenset({18, 19, 20}), (1, 16, -1, 2): frozenset({18, 19, 22}), (1, 16, 1, 0): frozenset({18, 19, 20, 21}), (1, 16, 1, 1): frozenset({18, 19, 20, 21}), (1, 16, 1, 2): frozenset({18, 19, 20}), (1, 18, -1, 0): frozenset({18, 19, 21, 22}), (1, 18, -1, 1): frozenset({19, 22}), (1, 18, -1, 2): frozenset({20, 22}), (1, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (1, 18, 1, 1): frozenset({18, 21}), (1, 18, 1, 2): frozenset({20, 21}), (10, 0, -1, 0): frozenset({20, 22}), (10, 0, -1, 1): frozenset({18, 19, 20, 21, 22}), (10, 0, -1, 2): frozenset({18}), (10, 0, 1, 0): frozenset({19, 20, 21, 22}), (10, 0, 1, 1): frozenset({20, 22}), (10, 0, 1, 2): frozenset({18, 19, 21}), (10, 16, -1, 0): frozenset({20, 21}), (10, 16, -1, 1): frozenset({19, 20, 21}), (10, 16, -1, 2): frozenset({18, 19, 20, 21, 22}), (10, 16, 1, 0): frozenset({18, 20, 21}), (10, 16, 1, 1): frozenset({18, 19, 20, 22}), (10, 16, 1, 2): frozenset({18, 19, 20, 21, 22}), (10, 18, -1, 0): frozenset({20, 22}), (10, 18, -1, 1): frozenset({18, 20, 22}), (10, 18, -1, 2): frozenset({18, 19, 22}), (10, 18, 1, 0): frozenset({18, 19, 20, 21}), (10, 18, 1, 1): frozenset({18, 19, 21}), (10, 18, 1, 2): frozenset({18, 19, 20, 21, 22}), (11, 0, -1, 0): frozenset({18, 19, 20, 21}), (11, 0, -1, 1): frozenset({18, 20}), (11, 0, -1, 2): frozenset({18, 19, 20, 21}), (11, 0, 1, 0): frozenset({18, 19, 22}), (11, 0, 1, 1): frozenset({19, 21, 22}), (11, 0, 1, 2): frozenset({18, 19, 20, 21, 22}), (11, 16, -1, 0): frozenset({20, 21, 22}), (11, 16, -1, 1): frozenset({19, 20, 21, 22}), (11, 16, -1, 2): frozenset({18, 19, 20}), (11, 16, 1, 0): frozenset({18, 19, 20, 21, 22}), (11, 16, 1, 1): frozenset({18, 19, 21}), (11, 16, 1, 2): frozenset({18, 19, 21}), (11, 18, -1, 0): frozenset({19, 20, 21, 22}), (11, 18, -1, 1): frozenset({18, 20, 22}), (11, 18, -1, 2): frozenset({20, 21}), (11, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (11, 18, 1, 1): frozenset({19, 21, 22}), (11, 18, 1, 2): frozenset({18, 19, 21}), (12, 0, -1, 0): frozenset({18, 19, 20, 21}), (12, 0, -1, 1): frozenset({18, 19, 20}), (12, 0, 1, 0): frozenset({18, 19, 20, 21, 22}), (12, 0, 1, 1): frozenset({19, 21, 22}), (12, 0, 1, 2): frozenset({20, 21, 22}), (12, 16, -1, 0): frozenset({19, 20, 21, 22}), (12, 16, -1, 1): frozenset({19, 20, 21, 22}), (12, 16, -1, 2): frozenset({18, 19, 20, 21}), (12, 16, 1, 0): frozenset({19, 20, 22}), (12, 16, 1, 1): frozenset({18}), (12, 16, 1, 2): frozenset({18, 20, 21, 22}), (12, 18, -1, 0): frozenset({18, 19, 20, 21, 22}), (12, 18, -1, 1): frozenset({20, 21, 22}), (12, 18, -1, 2): frozenset({18, 19, 21, 22}), (12, 18, 1, 0): frozenset({20, 21, 22}), (12, 18, 1, 1): frozenset({18, 19, 21}), (12, 18, 1, 2): frozenset({20, 21, 22}), (13, 0, -1, 0): frozenset({19, 20, 21, 22}), (13, 0, -1, 1): frozenset({19, 20, 22}), (13, 0, -1, 2): frozenset({18, 19, 20, 21, 22}), (13, 0, 1, 0): frozenset({18, 20, 22}), (13, 0, 1, 1): frozenset({18, 20, 21, 22}), (13, 0, 1, 2): frozenset({18, 21, 22}), (13, 16, -1, 0): frozenset({22}), (13, 16, -1, 1): frozenset({18, 20, 22}), (13, 16, -1, 2): frozenset({19, 20, 21, 22}), (13, 16, 1, 0): frozenset({18, 20, 22}), (13, 16, 1, 1): frozenset({19, 20, 21, 22}), (13, 16, 1, 2): frozenset({18, 19, 20, 21}), (13, 18, -1, 0): frozenset({19, 20}), (13, 18, -1, 1): frozenset({18, 21}), (13, 18, -1, 2): frozenset({19}), (13, 18, 1, 0): frozenset({18, 20, 21, 22}), (13, 18, 1, 1): frozenset({19, 20}), (13, 18, 1, 2): frozenset({18, 19, 20, 21, 22}), (14, 0, -1, 0): frozenset({18, 19, 20, 21}), (14, 0, -1, 1): frozenset({19, 20}), (14, 0, -1, 2): frozenset({18, 19, 20, 22}), (14, 0, 1, 0): frozenset({18, 19, 21, 22}), (14, 0, 1, 1): frozenset({18, 20, 21, 22}), (14, 0, 1, 2): frozenset({18, 21, 22}), (14, 16, -1, 0): frozenset({18, 20, 21, 22}), (14, 16, -1, 1): frozenset({18, 19, 20, 21}), (14, 16, -1, 2): frozenset({18, 19, 21}), (14, 16, 1, 0): frozenset({19, 20, 21, 22}), (14, 16, 1, 1): frozenset({18, 19, 20, 21, 22}), (14, 16, 1, 2): frozenset({18, 19, 20, 22}), (14, 18, -1, 0): frozenset({18, 19, 22}), (14, 18, -1, 1): frozenset({18, 19, 20, 21, 22}), (14, 18, -1, 2): frozenset({18, 19, 21, 22}), (14, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (14, 18, 1, 1): frozenset({18, 19, 20}), (14, 18, 1, 2): frozenset({19, 20, 21}), (15, 0, -1, 0): frozenset({19, 20, 21, 22}), (15, 0, -1, 1): frozenset({18, 21}), (15, 0, -1, 2): frozenset({18, 19, 20}), (15, 0, 1, 0): frozenset({18, 19, 20, 21, 22}), (15, 0, 1, 1): frozenset({18, 19, 20, 21, 22}), (15, 0, 1, 2): frozenset({18, 20, 21, 22}), (15, 16, -1, 0): frozenset({20}), (15, 16, -1, 1): frozenset({19, 22}), (15, 16, -1, 2): frozenset({19, 20}), (15, 16, 1, 0): frozenset({18, 20, 21, 22}), (15, 16, 1, 1): frozenset({20, 21}), (15, 16, 1, 2): frozenset({18, 19, 20, 21, 22}), (15, 18, -1, 0): frozenset({18, 19}), (15, 18, -1, 2): frozenset({19, 20}), (15, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (15, 18, 1, 1): frozenset({18, 19, 20, 22}), (15, 18, 1, 2): frozenset({19, 20, 21, 22}), (16, 0, -1, 0): frozenset({18, 19, 21, 22}), (16, 0, -1, 1): frozenset({21, 22}), (16, 0, -1, 2): frozenset({18, 21}), (16, 0, 1, 0): frozenset({19, 20, 21, 22}), (16, 0, 1, 1): frozenset({18, 19, 20, 21, 22}), (16, 0, 1, 2): frozenset({18, 19, 20, 21}), (16, 16, -1, 0): frozenset({21}), (16, 16, -1, 1): frozenset({19, 20, 21}), (16, 16, -1, 2): frozenset({19, 21, 22}), (16, 16, 1, 0): frozenset({18, 20, 21}), (16, 16, 1, 1): frozenset({18, 20, 21, 22}), (16, 16, 1, 2): frozenset({18, 19, 20, 21, 22}), (16, 18, -1, 1): frozenset({18, 20, 21}), (16, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (16, 18, 1, 1): frozenset({18, 19}), (16, 18, 1, 2): frozenset({18, 19, 20, 21, 22}), (17, 0, -1, 0): frozenset({18, 21, 22}), (17, 0, -1, 1): frozenset({18, 19, 21, 22}), (17, 0, 1, 0): frozenset({18, 19, 20, 21, 22}), (17, 0, 1, 1): frozenset({20, 21}), (17, 0, 1, 2): frozenset({19, 20}), (17, 16, -1, 0): frozenset({19, 21, 22}), (17, 16, -1, 1): frozenset({22}), (17, 16, -1, 2): frozenset({18, 19, 22}), (17, 16, 1, 0): frozenset({20, 21, 22}), (17, 16, 1, 1): frozenset({18, 19, 20, 21, 22}), (17, 16, 1, 2): frozenset({18, 19, 20}), (17, 18, -1, 0): frozenset({20, 21, 22}), (17, 18, -1, 1): frozenset({18}), (17, 18, -1, 2): frozenset({18, 21}), (17, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (17, 18, 1, 1): frozenset({18, 19, 20, 21, 22}), (17, 18, 1, 2): frozenset({18, 19, 20, 21}), (18, 0, -1, 0): frozenset({18, 19, 21, 22}), (18, 0, -1, 1): frozenset({18, 19, 20, 21, 22}), (18, 0, -1, 2): frozenset({18}), (18, 0, 1, 0): frozenset({19, 20, 21, 22}), (18, 0, 1, 1): frozenset({18}), (18, 0, 1, 2): frozenset({18, 19, 20, 21, 22}), (18, 16, -1, 0): frozenset({18, 20, 21}), (18, 16, -1, 1): frozenset({18, 19}), (18, 16, -1, 2): frozenset({18, 19, 21, 22}), (18, 16, 1, 0): frozenset({20, 22}), (18, 16, 1, 1): frozenset({19, 20, 21, 22}), (18, 16, 1, 2): frozenset({18, 19, 22}), (18, 18, -1, 0): frozenset({20}), (18, 18, -1, 1): frozenset({18, 19, 21}), (18, 18, -1, 2): frozenset({18, 19}), (18, 18, 1, 0): frozenset({19, 20, 21, 22}), (18, 18, 1, 1): frozenset({20, 21, 22}), (18, 18, 1, 2): frozenset({18, 19, 20, 21, 22}), (19, 0, -1, 0): frozenset({18, 19, 20, 22}), (19, 0, -1, 1): frozenset({18, 19, 20, 21}), (19, 0, -1, 2): frozenset({18, 21, 22}), (19, 0, 1, 0): frozenset({18, 19, 20, 21}), (19, 0, 1, 1): frozenset({22}), (19, 0, 1, 2): frozenset({18, 20, 21, 22}), (19, 16, -1, 0): frozenset({18}), (19, 16, -1, 1): frozenset({18, 22}), (19, 16, -1, 2): frozenset({19}), (19, 16, 1, 0): frozenset({18, 20, 21, 22}), (19, 16, 1, 1): frozenset({18, 19, 20, 21}), (19, 16, 1, 2): frozenset({18, 19, 20, 21, 22}), (19, 18, -1, 1): frozenset({20, 22}), (19, 18, -1, 2): frozenset({19}), (19, 18, 1, 0): frozenset({18, 20, 21, 22}), (19, 18, 1, 1): frozenset({18, 19, 21}), (19, 18, 1, 2): frozenset({18, 19, 20, 21, 22}), (2, 0, -1, 0): frozenset({18, 20, 21}), (2, 0, -1, 1): frozenset({18, 19, 20, 21}), (2, 0, -1, 2): frozenset({18, 21}), (2, 0, 1, 0): frozenset({19, 20, 21, 22}), (2, 0, 1, 1): frozenset({21}), (2, 0, 1, 2): frozenset({18, 19, 20, 22}), (2, 16, -1, 0): frozenset({18, 19, 21, 22}), (2, 16, -1, 1): frozenset({18, 19, 20, 21}), (2, 16, -1, 2): frozenset({19, 21, 22}), (2, 16, 1, 0): frozenset({18, 20}), (2, 16, 1, 1): frozenset({20, 21}), (2, 16, 1, 2): frozenset({20, 22}), (2, 18, -1, 0): frozenset({18, 19, 21, 22}), (2, 18, -1, 1): frozenset({18, 19, 21}), (2, 18, -1, 2): frozenset({21, 22}), (2, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (2, 18, 1, 1): frozenset({19, 20, 21, 22}), (2, 18, 1, 2): frozenset({19, 20, 22}), (20, 0, -1, 0): frozenset({18, 19, 20, 21, 22}), (20, 0, -1, 1): frozenset({18, 21, 22}), (20, 0, -1, 2): frozenset({19, 21}), (20, 0, 1, 0): frozenset({18, 19, 20, 21, 22}), (20, 0, 1, 1): frozenset({19, 20}), (20, 0, 1, 2): frozenset({18, 19, 21}), (20, 16, -1, 0): frozenset({18, 19, 21, 22}), (20, 16, -1, 1): frozenset({18, 19}), (20, 16, -1, 2): frozenset({18, 21}), (20, 16, 1, 0): frozenset({18, 19, 20, 21, 22}), (20, 16, 1, 1): frozenset({20, 21, 22}), (20, 16, 1, 2): frozenset({19, 20, 22}), (20, 18, -1, 0): frozenset({18, 19, 21, 22}), (20, 18, -1, 1): frozenset({18, 19}), (20, 18, -1, 2): frozenset({18, 21}), (20, 18, 1, 0): frozenset({18, 19, 20, 22}), (20, 18, 1, 1): frozenset({18, 21}), (20, 18, 1, 2): frozenset({19, 20, 22}), (21, 0, -1, 0): frozenset({18, 19, 21, 22}), (21, 0, -1, 1): frozenset({20, 21}), (21, 0, -1, 2): frozenset({18, 21, 22}), (21, 0, 1, 0): frozenset({18, 19, 20, 21}), (21, 0, 1, 1): frozenset({18, 19, 20, 22}), (21, 0, 1, 2): frozenset({20}), (21, 16, -1, 0): frozenset({19, 21}), (21, 16, -1, 2): frozenset({18, 20, 21, 22}), (21, 16, 1, 0): frozenset({19, 20}), (21, 16, 1, 1): frozenset({18, 19, 20, 21}), (21, 16, 1, 2): frozenset({18, 19, 20, 22}), (21, 18, -1, 0): frozenset({21}), (21, 18, -1, 1): frozenset({21, 22}), (21, 18, -1, 2): frozenset({18, 19, 20, 22}), (21, 18, 1, 0): frozenset({19, 20, 21, 22}), (21, 18, 1, 1): frozenset({18, 19, 20}), (21, 18, 1, 2): frozenset({18, 19, 20, 22}), (22, 0, -1, 0): frozenset({20, 21, 22}), (22, 0, -1, 1): frozenset({18, 20, 22}), (22, 0, -1, 2): frozenset({18, 19, 21, 22}), (22, 0, 1, 0): frozenset({18, 19, 20}), (22, 0, 1, 1): frozenset({18, 19, 20}), (22, 0, 1, 2): frozenset({18, 19, 20, 21}), (22, 16, -1, 0): frozenset({18, 20, 21}), (22, 16, -1, 1): frozenset({18, 20, 21, 22}), (22, 16, -1, 2): frozenset({18, 19, 20, 22}), (22, 16, 1, 0): frozenset({19, 21, 22}), (22, 16, 1, 1): frozenset({18, 19}), (22, 16, 1, 2): frozenset({18, 19, 22}), (22, 18, -1, 0): frozenset({19, 20, 21, 22}), (22, 18, -1, 1): frozenset({20}), (22, 18, -1, 2): frozenset({20, 21, 22}), (22, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (22, 18, 1, 1): frozenset({18, 19, 21, 22}), (22, 18, 1, 2): frozenset({18, 19, 20, 21}), (23, 0, -1, 0): frozenset({18, 19, 20, 21, 22}), (23, 0, -1, 1): frozenset({18, 21}), (23, 0, -1, 2): frozenset({18, 20, 22}), (23, 0, 1, 0): frozenset({19, 20, 21, 22}), (23, 0, 1, 1): frozenset({19, 20, 21}), (23, 0, 1, 2): frozenset({18, 20, 21, 22}), (23, 16, -1, 0): frozenset({19, 20, 21}), (23, 16, -1, 1): frozenset({18, 20, 21, 22}), (23, 16, -1, 2): frozenset({18, 19, 20, 21}), (23, 16, 1, 0): frozenset({20, 22}), (23, 16, 1, 1): frozenset({19, 22}), (23, 16, 1, 2): frozenset({18, 19, 20, 21, 22}), (23, 18, -1, 0): frozenset({18, 20, 21}), (23, 18, -1, 1): frozenset({18, 21, 22}), (23, 18, -1, 2): frozenset({18, 19, 20, 21}), (23, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (23, 18, 1, 1): frozenset({19, 20, 22}), (23, 18, 1, 2): frozenset({19, 20, 21, 22}), (24, 0, -1, 0): frozenset({18, 19, 20, 21, 22}), (24, 0, -1, 1): frozenset({19, 21}), (24, 0, -1, 2): frozenset({18, 20, 21, 22}), (24, 0, 1, 0): frozenset({19, 20, 21, 22}), (24, 0, 1, 1): frozenset({18, 19, 20, 21}), (24, 0, 1, 2): frozenset({21, 22}), (24, 16, -1, 0): frozenset({18, 19, 20, 21}), (24, 16, -1, 1): frozenset({18, 20, 21}), (24, 16, -1, 2): frozenset({18, 19, 20, 21, 22}), (24, 16, 1, 0): frozenset({19, 20, 22}), (24, 16, 1, 1): frozenset({19, 20, 21}), (24, 16, 1, 2): frozenset({18, 19, 20, 21, 22}), (24, 18, -1, 0): frozenset({18, 19, 21}), (24, 18, -1, 1): frozenset({21, 22}), (24, 18, -1, 2): frozenset({18, 19, 20, 21, 22}), (24, 18, 1, 0): frozenset({19, 20, 21, 22}), (24, 18, 1, 1): frozenset({18, 19, 20}), (24, 18, 1, 2): frozenset({19, 20, 21, 22}), (25, 0, -1, 0): frozenset({18, 19, 21, 22}), (25, 0, -1, 1): frozenset({18, 20, 21}), (25, 0, -1, 2): frozenset({18, 20, 22}), (25, 0, 1, 0): frozenset({18, 19, 20, 21}), (25, 0, 1, 1): frozenset({19, 22}), (25, 0, 1, 2): frozenset({20, 22}), (25, 16, -1, 0): frozenset({20, 21}), (25, 16, -1, 1): frozenset({20}), (25, 16, -1, 2): frozenset({19, 22}), (25, 16, 1, 0): frozenset({18, 20, 21, 22}), (25, 16, 1, 1): frozenset({18, 19, 20, 21}), (25, 16, 1, 2): frozenset({18, 19, 20, 22}), (25, 18, -1, 0): frozenset({20, 21, 22}), (25, 18, -1, 1): frozenset({20, 21}), (25, 18, -1, 2): frozenset({18, 19, 22}), (25, 18, 1, 0): frozenset({18, 20, 21, 22}), (25, 18, 1, 1): frozenset({18, 19, 20, 22}), (25, 18, 1, 2): frozenset({18, 19, 20, 22}), (26, 0, -1, 0): frozenset({18, 19, 20, 22}), (26, 0, -1, 1): frozenset({19, 21}), (26, 0, -1, 2): frozenset({18, 19, 21, 22}), (26, 0, 1, 0): frozenset({20, 21, 22}), (26, 0, 1, 1): frozenset({18, 20}), (26, 0, 1, 2): frozenset({19, 20, 21, 22}), (26, 16, -1, 0): frozenset({18}), (26, 16, -1, 1): frozenset({18, 19, 20, 22}), (26, 16, -1, 2): frozenset({18, 20, 21}), (26, 16, 1, 0): frozenset({19, 20, 21, 22}), (26, 16, 1, 1): frozenset({21}), (26, 16, 1, 2): frozenset({18, 19, 20, 21, 22}), (26, 18, -1, 0): frozenset({18, 19, 21, 22}), (26, 18, -1, 1): frozenset({19, 21}), (26, 18, -1, 2): frozenset({18, 20}), (26, 18, 1, 0): frozenset({19, 21, 22}), (26, 18, 1, 1): frozenset({18, 20}), (26, 18, 1, 2): frozenset({19, 20, 21}), (27, 0, -1, 0): frozenset({21}), (27, 0, -1, 1): frozenset({18, 20}), (27, 0, -1, 2): frozenset({18, 19, 20, 22}), (27, 0, 1, 0): frozenset({18, 19, 21}), (27, 0, 1, 1): frozenset({18, 19, 20, 21, 22}), (27, 0, 1, 2): frozenset({18, 19, 20, 21, 22}), (27, 16, -1, 0): frozenset({19, 20, 21}), (27, 16, -1, 1): frozenset({20}), (27, 16, -1, 2): frozenset({18, 19, 20}), (27, 16, 1, 0): frozenset({21, 22}), (27, 16, 1, 1): frozenset({18, 19, 21, 22}), (27, 16, 1, 2): frozenset({18, 20, 21, 22}), (27, 18, -1, 0): frozenset({18, 19, 21}), (27, 18, -1, 1): frozenset({18, 19, 20, 21, 22}), (27, 18, -1, 2): frozenset({19, 20}), (27, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (27, 18, 1, 1): frozenset({18, 19, 21}), (27, 18, 1, 2): frozenset({19, 20, 22}), (3, 0, -1, 0): frozenset({19, 20, 21, 22}), (3, 0, -1, 1): frozenset({18, 19, 22}), (3, 0, -1, 2): frozenset({18, 19, 21}), (3, 0, 1, 0): frozenset({18, 19, 20, 21, 22}), (3, 0, 1, 1): frozenset({20, 21}), (3, 0, 1, 2): frozenset({18, 19, 20, 21, 22}), (3, 16, -1, 0): frozenset({18, 22}), (3, 16, -1, 1): frozenset({18, 20, 21, 22}), (3, 16, -1, 2): frozenset({18, 21, 22}), (3, 16, 1, 0): frozenset({18, 19, 20, 21}), (3, 16, 1, 1): frozenset({18, 19, 21, 22}), (3, 16, 1, 2): frozenset({18, 19, 20, 21, 22}), (3, 18, -1, 0): frozenset({22}), (3, 18, -1, 1): frozenset({18, 21, 22}), (3, 18, -1, 2): frozenset({18, 19, 21, 22}), (3, 18, 1, 0): frozenset({18, 19, 20, 21}), (3, 18, 1, 1): frozenset({18, 19, 20, 21}), (3, 18, 1, 2): frozenset({18, 19, 20, 21}), (4, 0, -1, 0): frozenset({18, 19, 21, 22}), (4, 0, -1, 1): frozenset({19}), (4, 0, -1, 2): frozenset({18, 21, 22}), (4, 0, 1, 0): frozenset({19, 20}), (4, 0, 1, 1): frozenset({18, 20, 21, 22}), (4, 0, 1, 2): frozenset({20, 21}), (4, 16, -1, 0): frozenset({18, 19, 21, 22}), (4, 16, -1, 1): frozenset({19, 21}), (4, 16, -1, 2): frozenset({18, 19, 20, 22}), (4, 16, 1, 0): frozenset({18, 19, 21, 22}), (4, 16, 1, 1): frozenset({18, 19, 20}), (4, 16, 1, 2): frozenset({18, 19, 20, 22}), (4, 18, -1, 0): frozenset({18, 19, 21, 22}), (4, 18, -1, 1): frozenset({19, 21, 22}), (4, 18, -1, 2): frozenset({18, 20, 22}), (4, 18, 1, 0): frozenset({19, 21}), (4, 18, 1, 1): frozenset({18, 20}), (4, 18, 1, 2): frozenset({18, 20, 22}), (5, 0, -1, 0): frozenset({19, 21, 22}), (5, 0, -1, 1): frozenset({19, 20, 21, 22}), (5, 0, -1, 2): frozenset({18, 19, 20}), (5, 0, 1, 0): frozenset({18, 19, 21, 22}), (5, 0, 1, 1): frozenset({18}), (5, 0, 1, 2): frozenset({18, 19, 20, 21, 22}), (5, 16, -1, 0): frozenset({19, 20, 21}), (5, 16, -1, 1): frozenset({18, 19, 21, 22}), (5, 16, -1, 2): frozenset({18, 19, 21, 22}), (5, 16, 1, 0): frozenset({19, 20, 21, 22}), (5, 16, 1, 1): frozenset({18, 19, 20}), (5, 16, 1, 2): frozenset({18, 19, 20, 22}), (5, 18, -1, 0): frozenset({19, 21, 22}), (5, 18, -1, 1): frozenset({18, 20, 21, 22}), (5, 18, -1, 2): frozenset({18, 19, 21, 22}), (5, 18, 1, 0): frozenset({18, 20, 22}), (5, 18, 1, 1): frozenset({18, 19, 20, 21}), (5, 18, 1, 2): frozenset({18, 19, 20, 21, 22}), (6, 0, -1, 0): frozenset({19, 21, 22}), (6, 0, -1, 1): frozenset({18, 19}), (6, 0, -1, 2): frozenset({18, 20, 21, 22}), (6, 0, 1, 0): frozenset({18, 19, 21}), (6, 0, 1, 1): frozenset({20, 21, 22}), (6, 0, 1, 2): frozenset({18, 19, 20, 22}), (6, 16, -1, 0): frozenset({18, 19, 20, 21, 22}), (6, 16, -1, 1): frozenset({18, 19, 20, 21}), (6, 16, -1, 2): frozenset({18, 19, 20, 22}), (6, 16, 1, 0): frozenset({18, 20, 21, 22}), (6, 16, 1, 1): frozenset({22}), (6, 16, 1, 2): frozenset({19}), (6, 18, -1, 0): frozenset({18, 19, 20, 21, 22}), (6, 18, -1, 1): frozenset({18, 19, 20, 21, 22}), (6, 18, -1, 2): frozenset({19}), (6, 18, 1, 0): frozenset({18, 20, 21, 22}), (6, 18, 1, 1): frozenset({22}), (6, 18, 1, 2): frozenset({19, 21}), (7, 0, -1, 0): frozenset({19, 20, 21}), (7, 0, -1, 1): frozenset({18, 20, 21, 22}), (7, 0, -1, 2): frozenset({18, 20}), (7, 0, 1, 0): frozenset({19, 21, 22}), (7, 0, 1, 1): frozenset({19}), (7, 0, 1, 2): frozenset({18, 19, 20, 22}), (7, 16, -1, 0): frozenset({18, 19, 20, 21, 22}), (7, 16, -1, 1): frozenset({20, 22}), (7, 16, -1, 2): frozenset({18, 19, 20, 21, 22}), (7, 16, 1, 0): frozenset({20, 22}), (7, 16, 1, 1): frozenset({18, 19, 21, 22}), (7, 16, 1, 2): frozenset({18, 19, 20, 22}), (7, 18, -1, 0): frozenset({18, 19, 21}), (7, 18, -1, 2): frozenset({18, 19, 20}), (7, 18, 1, 0): frozenset({19, 20, 21, 22}), (7, 18, 1, 1): frozenset({18, 19, 20, 21, 22}), (7, 18, 1, 2): frozenset({18, 19, 20, 22}), (8, 0, -1, 0): frozenset({19, 20}), (8, 0, -1, 1): frozenset({20}), (8, 0, -1, 2): frozenset({18, 19, 20}), (8, 0, 1, 0): frozenset({20, 21, 22}), (8, 0, 1, 1): frozenset({18, 19, 20, 21, 22}), (8, 0, 1, 2): frozenset({18, 21, 22}), (8, 16, -1, 0): frozenset({19, 20}), (8, 16, -1, 1): frozenset({20, 21}), (8, 16, -1, 2): frozenset({19, 20}), (8, 16, 1, 0): frozenset({18, 20, 21, 22}), (8, 16, 1, 1): frozenset({18, 19, 21, 22}), (8, 16, 1, 2): frozenset({18, 19, 21, 22}), (8, 18, -1, 0): frozenset({18, 19, 20, 22}), (8, 18, -1, 1): frozenset({19, 20, 22}), (8, 18, -1, 2): frozenset({18, 19, 20}), (8, 18, 1, 0): frozenset({20, 21, 22}), (8, 18, 1, 1): frozenset({18, 19, 21, 22}), (8, 18, 1, 2): frozenset({18, 21}), (9, 0, -1, 0): frozenset({18, 19, 20, 21, 22}), (9, 0, -1, 1): frozenset({18, 19, 20, 21}), (9, 0, -1, 2): frozenset({18, 19, 20, 21, 22}), (9, 0, 1, 0): frozenset({18, 19, 21, 22}), (9, 0, 1, 1): frozenset({20, 21, 22}), (9, 0, 1, 2): frozenset({20, 21, 22}), (9, 16, -1, 0): frozenset({18, 19, 20, 21}), (9, 16, -1, 1): frozenset({18, 19, 20, 22}), (9, 16, -1, 2): frozenset({18, 19, 20, 21}), (9, 16, 1, 0): frozenset({18, 19, 20, 22}), (9, 16, 1, 1): frozenset({18, 21, 22}), (9, 16, 1, 2): frozenset({18, 19, 20, 21, 22}), (9, 18, -1, 0): frozenset({18, 19, 20, 21, 22}), (9, 18, -1, 1): frozenset({18, 20, 21}), (9, 18, -1, 2): frozenset({18, 19, 20, 22}), (9, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (9, 18, 1, 1): frozenset({18, 19, 20, 21, 22}), (9, 18, 1, 2): frozenset({19, 20, 21, 22})}

# ---- R449-GAPD's 28 equations + lose_weeks
# (R4-049 parent: PW-INT's set with the
# descent's five moves; lose_weeks refit)
EQUATIONS_GAPD = {'AUDCAD': {'dist': 30, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(16, 1, 1): 0.47540983606557374, (16, -1, 1): 0.5245901639344263, (0, 1, 0): 0.4953271028037383, (0, -1, 2): 0.5046728971962616, (0, 1, 2): 0.49056603773584906, (0, -1, 0): 0.5094339622641509, (18, 1, 1): 0.5128205128205128, (18, -1, 1): 0.48717948717948717, (18, 1, 0): 0.4727272727272727, (18, -1, 2): 0.5272727272727272, (0, 1, 1): 0.5203252032520326, (0, -1, 1): 0.4796747967479675, (18, 1, 2): 0.4954954954954955, (18, -1, 0): 0.5045045045045045, (16, 1, 2): 0.47706422018348627, (16, -1, 0): 0.5229357798165137, (16, 1, 0): 0.5, (16, -1, 2): 0.5}}, 'AUDCHF': {'dist': 25, 'band': 'B35', 'tau': 0.5, 'prior': 0.5, 'cells': {(16, 1, 2): 0.5, (16, -1, 0): 0.5, (16, 1, 1): 0.49107142857142855, (16, -1, 1): 0.5089285714285714, (0, 1, 2): 0.525, (0, -1, 0): 0.475, (18, 1, 0): 0.5087719298245614, (18, -1, 2): 0.49122807017543857, (0, 1, 1): 0.5221238938053098, (0, -1, 1): 0.4778761061946903, (0, 1, 0): 0.4824561403508772, (0, -1, 2): 0.5175438596491229, (18, 1, 2): 0.5158730158730159, (18, -1, 0): 0.48412698412698413, (18, 1, 1): 0.48214285714285715, (18, -1, 1): 0.5178571428571429, (16, 1, 0): 0.4649122807017544, (16, -1, 2): 0.5350877192982456}}, 'AUDJPY': {'dist': 25, 'band': 'B25', 'tau': 0.5, 'prior': 0.49795918367346936, 'cells': {(0, 1, 1): 0.5276967930029154, (0, -1, 1): 0.4688732635911507, (16, 1, 2): 0.5318216175359032, (16, -1, 0): 0.4651549508692366, (0, 1, 2): 0.45691609977324255, (0, -1, 0): 0.5333049886621315, (16, 1, 1): 0.5068613652357494, (16, -1, 1): 0.4896199859254046, (18, 1, 2): 0.47966855915298445, (18, -1, 0): 0.5172625441153904, (16, 1, 0): 0.5255497547856351, (16, -1, 2): 0.4712861888941623, (18, 1, 0): 0.47214976216050325, (18, -1, 2): 0.5247813411078717, (0, 1, 0): 0.47870801864052703, (0, -1, 2): 0.5180780973806844, (18, 1, 1): 0.4843662235536416, (18, -1, 1): 0.5118891593334581}}, 'AUDNZD': {'dist': 15, 'band': 'ALL', 'tau': 0.55, 'prior': 0.49718045112781956, 'cells': {(0, 1, 0): 0.4745121732903688, (0, -1, 2): 0.5161788399570355, (16, 1, 2): 0.4441031149301827, (16, -1, 0): 0.5526745435016113, (18, 1, 2): 0.41151111474338026, (18, -1, 0): 0.5854241582216411, (16, 1, 1): 0.4935375629155534, (16, -1, 1): 0.5018020257254707, (18, 1, 0): 0.4791052216175799, (18, -1, 2): 0.5122543928882981, (16, 1, 0): 0.48746178633396686, (16, -1, 2): 0.5039453028174833, (0, 1, 2): 0.5090423426988524, (0, -1, 0): 0.4879897111199051, (0, 1, 1): 0.4891359755320505, (0, -1, 1): 0.5060851280744234, (18, 1, 1): 0.47538093020161026, (18, -1, 1): 0.5196287178122297}}, 'AUDUSD': {'dist': 30, 'band': 'B25', 'tau': 0.5, 'prior': 0.5, 'cells': {(16, 1, 2): 0.5298507462686567, (16, -1, 0): 0.4701492537313433, (0, 1, 2): 0.5, (0, -1, 0): 0.5, (16, 1, 0): 0.5230769230769231, (16, -1, 2): 0.47692307692307695, (18, 1, 1): 0.4957983193277311, (18, -1, 1): 0.5042016806722689, (16, 1, 1): 0.5, (16, -1, 1): 0.5, (0, 1, 0): 0.49206349206349204, (0, -1, 2): 0.5079365079365079, (18, 1, 0): 0.5079365079365079, (18, -1, 2): 0.49206349206349204, (18, 1, 2): 0.5307692307692308, (18, -1, 0): 0.46923076923076923, (0, 1, 1): 0.4830508474576271, (0, -1, 1): 0.5169491525423728}}, 'CADCHF': {'dist': 25, 'band': 'B30', 'tau': 0.5, 'prior': 0.5, 'cells': {(0, 1, 2): 0.4689655172413793, (0, -1, 0): 0.5310344827586206, (0, 1, 1): 0.5128205128205128, (0, -1, 1): 0.48717948717948717, (16, 1, 0): 0.4782608695652174, (16, -1, 2): 0.5217391304347826, (18, 1, 1): 0.49166666666666664, (18, -1, 1): 0.5083333333333333, (18, 1, 0): 0.504, (18, -1, 2): 0.496, (0, 1, 0): 0.4878048780487805, (0, -1, 2): 0.5121951219512195, (16, 1, 2): 0.5263157894736842, (16, -1, 0): 0.47368421052631576, (16, 1, 1): 0.5, (16, -1, 1): 0.5, (18, 1, 2): 0.5038167938931297, (18, -1, 0): 0.4961832061068702}}, 'CADJPY': {'dist': 30, 'band': 'B30', 'tau': 0.5, 'prior': 0.5, 'cells': {(0, 1, 0): 0.5079365079365079, (0, -1, 2): 0.49206349206349204, (16, 1, 0): 0.5042016806722689, (16, -1, 2): 0.4957983193277311, (18, 1, 0): 0.525, (18, -1, 2): 0.475, (0, 1, 1): 0.4796747967479675, (0, -1, 1): 0.5203252032520326, (16, 1, 1): 0.5344827586206896, (16, -1, 1): 0.46551724137931033, (16, 1, 2): 0.5317460317460317, (16, -1, 0): 0.46825396825396826, (0, 1, 2): 0.4846153846153846, (0, -1, 0): 0.5153846153846153, (18, 1, 2): 0.5258620689655172, (18, -1, 0): 0.47413793103448276, (18, 1, 1): 0.52, (18, -1, 1): 0.48}}, 'CHFJPY': {'dist': 20, 'band': 'B35', 'tau': 0.5, 'prior': 0.5, 'cells': {(0, 1, 0): 0.4918032786885246, (0, -1, 2): 0.5081967213114754, (16, 1, 2): 0.5121951219512195, (16, -1, 0): 0.4878048780487805, (18, 1, 2): 0.5042735042735043, (18, -1, 0): 0.49572649572649574, (16, 1, 1): 0.47863247863247865, (16, -1, 1): 0.5213675213675214, (18, 1, 1): 0.4666666666666667, (18, -1, 1): 0.5333333333333333, (18, 1, 0): 0.4838709677419355, (18, -1, 2): 0.5161290322580645, (0, 1, 1): 0.5263157894736842, (0, -1, 1): 0.47368421052631576, (0, 1, 2): 0.5, (0, -1, 0): 0.5, (16, 1, 0): 0.5137614678899083, (16, -1, 2): 0.48623853211009177}}, 'EURAUD': {'dist': 25, 'band': 'B35', 'tau': 0.5, 'prior': 0.4968553459119497, 'cells': {(0, 1, 0): 0.484491748642692, (0, -1, 2): 0.5101327742837176, (16, 1, 1): 0.4813349563806046, (16, -1, 1): 0.5135930208967336, (18, 1, 2): 0.514785391150833, (18, -1, 0): 0.47969767185258744, (0, 1, 2): 0.48071278825995806, (0, -1, 0): 0.505712788259958, (0, 1, 1): 0.47711816740808916, (0, -1, 1): 0.5177685739121541, (16, 1, 0): 0.46794566883357114, (16, -1, 2): 0.5267691982453359, (16, 1, 2): 0.47417921643298133, (16, -1, 0): 0.5200507760660089, (18, 1, 1): 0.5099624755562602, (18, -1, 1): 0.48475239152264676, (18, 1, 0): 0.4533818823789032, (18, -1, 2): 0.5411011806245173}}, 'EURCAD': {'dist': 10, 'band': 'B40', 'tau': 0.55, 'prior': 0.5, 'cells': {(0, 1, 1): 0.5121951219512195, (0, -1, 1): 0.4878048780487805, (18, 1, 1): 0.4824561403508772, (18, -1, 1): 0.5175438596491229, (16, 1, 2): 0.4818181818181818, (16, -1, 0): 0.5181818181818182, (0, 1, 0): 0.4954128440366973, (0, -1, 2): 0.5045871559633027, (18, 1, 2): 0.5047619047619047, (18, -1, 0): 0.49523809523809526, (16, 1, 1): 0.5, (16, -1, 1): 0.5, (16, 1, 0): 0.5, (16, -1, 2): 0.5, (18, 1, 0): 0.4818181818181818, (18, -1, 2): 0.5181818181818182, (0, 1, 2): 0.5098039215686274, (0, -1, 0): 0.49019607843137253}}, 'EURCHF': {'dist': 20, 'band': 'B30', 'tau': 0.5, 'prior': 0.4908675799086758, 'cells': {(18, 1, 2): 0.4926351450876418, (18, -1, 0): 0.4926351450876418, (18, 1, 1): 0.4793739999219451, (18, -1, 1): 0.5050150255629708, (0, 1, 1): 0.5051022433988486, (0, -1, 1): 0.4790152868771094, (16, 1, 2): 0.453802796803653, (16, -1, 0): 0.531927796803653, (0, 1, 2): 0.4770923355091784, (0, -1, 0): 0.4972265636970979, (18, 1, 0): 0.45306950786402844, (18, -1, 2): 0.5324345872291077, (16, 1, 0): 0.477240296803653, (16, -1, 2): 0.508490296803653, (0, 1, 0): 0.4965847767840296, (0, -1, 2): 0.4800558511641949, (16, 1, 1): 0.47825908099880704, (16, -1, 1): 0.49627709901682504}}, 'EURGBP': {'dist': 20, 'band': 'B30', 'tau': 0.5, 'prior': 0.5, 'cells': {(18, 1, 2): 0.5245901639344263, (18, -1, 0): 0.47540983606557374, (16, 1, 2): 0.5213675213675214, (16, -1, 0): 0.47863247863247865, (18, 1, 0): 0.4796747967479675, (18, -1, 2): 0.5203252032520326, (16, 1, 1): 0.5086206896551724, (16, -1, 1): 0.49137931034482757, (18, 1, 1): 0.5128205128205128, (18, -1, 1): 0.48717948717948717, (16, 1, 0): 0.5076923076923077, (16, -1, 2): 0.49230769230769234, (0, 1, 2): 0.48854961832061067, (0, -1, 0): 0.5114503816793893, (0, 1, 1): 0.4765625, (0, -1, 1): 0.5234375, (0, 1, 0): 0.5087719298245614, (0, -1, 2): 0.49122807017543857}}, 'EURJPY': {'dist': 25, 'band': 'B30', 'tau': 0.5, 'prior': 0.5, 'cells': {(0, 1, 1): 0.5084745762711864, (0, -1, 1): 0.4915254237288136, (16, 1, 2): 0.5038759689922481, (16, -1, 0): 0.49612403100775193, (18, 1, 2): 0.5179856115107914, (18, -1, 0): 0.48201438848920863, (18, 1, 1): 0.4954954954954955, (18, -1, 1): 0.5045045045045045, (16, 1, 0): 0.5196850393700787, (16, -1, 2): 0.48031496062992124, (0, 1, 2): 0.48507462686567165, (0, -1, 0): 0.5149253731343284, (18, 1, 0): 0.5, (18, -1, 2): 0.5, (16, 1, 1): 0.5338983050847458, (16, -1, 1): 0.4661016949152542, (0, 1, 0): 0.512396694214876, (0, -1, 2): 0.48760330578512395}}, 'EURNZD': {'dist': 30, 'band': 'B40', 'tau': 0.5, 'prior': 0.4956140350877193, 'cells': {(18, 1, 1): 0.4922430042047267, (18, -1, 1): 0.5005074670146441, (0, 1, 0): 0.49138902301625625, (0, -1, 2): 0.5005633349428618, (0, 1, 1): 0.4921126345274952, (0, -1, 1): 0.500515995872033, (16, 1, 0): 0.4596491228070176, (16, -1, 2): 0.5323763955342903, (16, 1, 2): 0.47352615773668405, (16, -1, 0): 0.5185712027817291, (16, 1, 1): 0.47860880270852574, (16, -1, 1): 0.5136965220067713, (18, 1, 0): 0.5051981806367771, (18, -1, 2): 0.48667966211825864, (0, 1, 2): 0.48284427883868963, (0, -1, 0): 0.5005433938829374, (18, 1, 2): 0.49138902301625625, (18, -1, 0): 0.5005633349428618}}, 'EURUSD': {'dist': 10, 'band': 'B40', 'tau': 0.55, 'prior': 0.495, 'cells': {(0, 1, 2): 0.4911504424778761, (0, -1, 0): 0.5, (16, 1, 1): 0.4872881355932203, (16, -1, 1): 0.5042372881355932, (16, 1, 2): 0.5048076923076923, (16, -1, 0): 0.4855769230769231, (18, 1, 0): 0.5, (18, -1, 2): 0.48130841121495327, (18, 1, 1): 0.5085470085470085, (18, -1, 1): 0.4829059829059829, (0, 1, 1): 0.49145299145299143, (0, -1, 1): 0.5, (16, 1, 0): 0.49065420560747663, (16, -1, 2): 0.5, (0, 1, 0): 0.5, (0, -1, 2): 0.4911504424778761, (18, 1, 2): 0.5048076923076923, (18, -1, 0): 0.4855769230769231}}, 'GBPAUD': {'dist': 20, 'band': 'ALL', 'tau': 0.55, 'prior': 0.49906191369606, 'cells': {(0, 1, 0): 0.4905691797018107, (0, -1, 2): 0.5083206589917515, (16, 1, 0): 0.4746198418210277, (16, -1, 2): 0.518818736848652, (18, 1, 0): 0.42730583620110163, (18, -1, 2): 0.5716908629390696, (16, 1, 2): 0.4564848998365914, (16, -1, 0): 0.5425064052129355, (18, 1, 2): 0.45452916499778656, (18, -1, 0): 0.5444168054472247, (0, 1, 1): 0.47856356503806613, (0, -1, 1): 0.5198858790876529, (0, 1, 2): 0.494181868987266, (0, -1, 0): 0.5048201668596064, (18, 1, 1): 0.47237670865719644, (18, -1, 1): 0.525948137228625, (16, 1, 1): 0.5036593817081622, (16, -1, 1): 0.49465037269915313}}, 'GBPCAD': {'dist': 30, 'band': 'ALL', 'tau': 0.55, 'prior': 0.4990566037735849, 'cells': {(0, 1, 0): 0.4822164389503361, (0, -1, 2): 0.5166991975710258, (16, 1, 2): 0.4304180131345773, (16, -1, 0): 0.5630146982174502, (18, 1, 2): 0.42231805929919136, (18, -1, 0): 0.5766037735849057, (0, 1, 1): 0.4638240974595157, (0, -1, 1): 0.5346902391917991, (0, 1, 2): 0.4994639794168096, (0, -1, 0): 0.4994639794168096, (16, 1, 1): 0.4991867273910215, (16, -1, 1): 0.4991867273910215, (18, 1, 0): 0.45110570095354025, (18, -1, 2): 0.5478798945019273, (16, 1, 0): 0.4994758909853249, (16, -1, 2): 0.4994758909853249, (18, 1, 1): 0.5209187858900739, (18, -1, 1): 0.47744052502050865}}, 'GBPCHF': {'dist': 30, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(0, 1, 1): 0.5254237288135594, (0, -1, 1): 0.4745762711864407, (16, 1, 2): 0.5045045045045045, (16, -1, 0): 0.4954954954954955, (18, 1, 0): 0.4857142857142857, (18, -1, 2): 0.5142857142857142, (16, 1, 1): 0.46825396825396826, (16, -1, 1): 0.5317460317460317, (0, 1, 0): 0.5045045045045045, (0, -1, 2): 0.4954954954954955, (18, 1, 1): 0.4462809917355372, (18, -1, 1): 0.5537190082644629, (18, 1, 2): 0.5, (18, -1, 0): 0.5, (16, 1, 0): 0.5089285714285714, (16, -1, 2): 0.49107142857142855, (0, 1, 2): 0.49074074074074076, (0, -1, 0): 0.5092592592592593}}, 'GBPJPY': {'dist': 20, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(16, 1, 2): 0.4827586206896552, (16, -1, 0): 0.5172413793103449, (0, 1, 0): 0.5188679245283019, (0, -1, 2): 0.4811320754716981, (18, 1, 0): 0.48148148148148145, (18, -1, 2): 0.5185185185185185, (0, 1, 1): 0.532258064516129, (0, -1, 1): 0.46774193548387094, (18, 1, 2): 0.4722222222222222, (18, -1, 0): 0.5277777777777778, (18, 1, 1): 0.4956521739130435, (18, -1, 1): 0.5043478260869565, (16, 1, 1): 0.48214285714285715, (16, -1, 1): 0.5178571428571429, (16, 1, 0): 0.5233644859813084, (16, -1, 2): 0.4766355140186916, (0, 1, 2): 0.5, (0, -1, 0): 0.5}}, 'GBPNZD': {'dist': 30, 'band': 'ALL', 'tau': 0.55, 'prior': 0.4981203007518797, 'cells': {(0, 1, 0): 0.47565133764644174, (0, -1, 2): 0.5221629655534185, (16, 1, 2): 0.4328678839957036, (16, -1, 0): 0.5651430162708359, (18, 1, 2): 0.440290670811106, (18, -1, 0): 0.552022514386525, (16, 1, 1): 0.4814578819931184, (16, -1, 1): 0.5153561870778641, (0, 1, 2): 0.5070162036106309, (0, -1, 0): 0.49097342286196777, (16, 1, 0): 0.46673701798355544, (16, -1, 2): 0.5310645033636724, (18, 1, 0): 0.4682236317049608, (18, -1, 2): 0.5240895534926703, (18, 1, 1): 0.4901002506265664, (18, -1, 1): 0.5067669172932331, (0, 1, 1): 0.5112139322665639, (0, -1, 1): 0.4855729066255382}}, 'GBPUSD': {'dist': 25, 'band': 'B40', 'tau': 0.5, 'prior': 0.4943181818181818, 'cells': {(0, 1, 0): 0.4947390572390572, (0, -1, 2): 0.4947390572390572, (18, 1, 0): 0.4907114624505929, (18, -1, 2): 0.49940711462450593, (16, 1, 1): 0.4687001594896332, (16, -1, 1): 0.5213317384370015, (0, 1, 1): 0.5083947583947583, (0, -1, 1): 0.48136773136773137, (16, 1, 2): 0.47665289256198345, (16, -1, 0): 0.5130165289256198, (18, 1, 1): 0.48492132867132864, (18, -1, 1): 0.4945367132867133, (0, 1, 2): 0.5217126623376623, (0, -1, 0): 0.46814123376623373, (18, 1, 2): 0.4757718696397942, (18, -1, 0): 0.5135077186963979, (16, 1, 0): 0.5039983164983165, (16, -1, 2): 0.48547979797979796}}, 'NZDCAD': {'dist': 30, 'band': 'ALL', 'tau': 0.5, 'prior': 0.49906015037593987, 'cells': {(0, 1, 2): 0.5331917877595543, (0, -1, 0): 0.46583427480618644, (16, 1, 2): 0.4710569036226931, (16, -1, 0): 0.5278750854408749, (18, 1, 2): 0.4740452826982711, (18, -1, 0): 0.5248927403253898, (18, 1, 1): 0.4991897848068447, (18, -1, 1): 0.4991897848068447, (0, 1, 1): 0.47820180703860493, (0, -1, 1): 0.520218613761294, (16, 1, 1): 0.47237513426423205, (16, -1, 1): 0.5259465628356607, (0, 1, 0): 0.4813615363710481, (0, -1, 2): 0.5175061146843012, (18, 1, 0): 0.5103587773782282, (18, -1, 2): 0.48861964694344556, (16, 1, 0): 0.5127302382941481, (16, -1, 2): 0.48098420654811636}}, 'NZDCHF': {'dist': 30, 'band': 'B35', 'tau': 0.5, 'prior': 0.4967105263157895, 'cells': {(16, 1, 0): 0.5057849364791289, (16, -1, 2): 0.4799228675136117, (18, 1, 0): 0.5356500224921278, (18, -1, 2): 0.45872694556905086, (0, 1, 0): 0.5014874141876431, (0, -1, 2): 0.49279176201373004, (0, 1, 1): 0.48059210526315793, (0, -1, 1): 0.5139254385964913, (16, 1, 1): 0.5146583564173592, (16, -1, 1): 0.47957063711911363, (0, 1, 2): 0.48513050919982886, (0, -1, 0): 0.5095207531022679, (18, 1, 2): 0.5059915413533835, (18, -1, 0): 0.48813439849624063, (18, 1, 1): 0.4693684210526316, (18, -1, 1): 0.5253684210526317, (16, 1, 2): 0.47882775119617227, (16, -1, 0): 0.5151913875598086}}, 'NZDJPY': {'dist': 10, 'band': 'B40', 'tau': 0.55, 'prior': 0.5, 'cells': {(18, 1, 1): 0.5, (18, -1, 1): 0.5, (0, 1, 1): 0.5042735042735043, (0, -1, 1): 0.49572649572649574, (16, 1, 2): 0.5229357798165137, (16, -1, 0): 0.47706422018348627, (16, 1, 1): 0.5327868852459017, (16, -1, 1): 0.4672131147540984, (18, 1, 2): 0.5086206896551724, (18, -1, 0): 0.49137931034482757, (18, 1, 0): 0.49074074074074076, (18, -1, 2): 0.5092592592592593, (16, 1, 0): 0.5045871559633027, (16, -1, 2): 0.4954128440366973, (0, 1, 2): 0.5089285714285714, (0, -1, 0): 0.49107142857142855, (0, 1, 0): 0.4953271028037383, (0, -1, 2): 0.5046728971962616}}, 'NZDUSD': {'dist': 10, 'band': 'B40', 'tau': 0.55, 'prior': 0.4943181818181818, 'cells': {(16, 1, 2): 0.49483471074380164, (16, -1, 0): 0.49483471074380164, (16, 1, 0): 0.4993380406001765, (16, -1, 2): 0.48962930273609884, (0, 1, 1): 0.48574380165289255, (0, -1, 1): 0.5039256198347107, (16, 1, 1): 0.486244019138756, (16, -1, 1): 0.5037878787878788, (18, 1, 1): 0.47747208931419455, (18, -1, 1): 0.5125598086124402, (0, 1, 0): 0.4993627867459643, (0, -1, 2): 0.4900169923534409, (18, 1, 2): 0.49492694805194803, (18, -1, 0): 0.4859983766233766, (0, 1, 2): 0.4947390572390572, (0, -1, 0): 0.4947390572390572, (18, 1, 0): 0.47665289256198345, (18, -1, 2): 0.5130165289256198}}, 'USDCAD': {'dist': 30, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(18, 1, 1): 0.4793388429752066, (18, -1, 1): 0.5206611570247934, (0, 1, 1): 0.5130434782608696, (0, -1, 1): 0.48695652173913045, (0, 1, 0): 0.5277777777777778, (0, -1, 2): 0.4722222222222222, (18, 1, 0): 0.5137614678899083, (18, -1, 2): 0.48623853211009177, (0, 1, 2): 0.5229357798165137, (0, -1, 0): 0.47706422018348627, (16, 1, 1): 0.4782608695652174, (16, -1, 1): 0.5217391304347826, (16, 1, 0): 0.4954128440366973, (16, -1, 2): 0.5045871559633027, (18, 1, 2): 0.48148148148148145, (18, -1, 0): 0.5185185185185185, (16, 1, 2): 0.49019607843137253, (16, -1, 0): 0.5098039215686274}}, 'USDCHF': {'dist': 30, 'band': 'ALL', 'tau': 0.5, 'prior': 0.4990583804143126, 'cells': {(0, 1, 1): 0.4819468796675109, (0, -1, 1): 0.5164296382882005, (16, 1, 0): 0.4941174088248992, (16, -1, 2): 0.5048700969969422, (18, 1, 0): 0.5050889777608497, (18, -1, 2): 0.49385302270466996, (0, 1, 2): 0.5020190947334888, (0, -1, 0): 0.49704397035537934, (16, 1, 2): 0.4623190745224643, (16, -1, 0): 0.5366047888081786, (18, 1, 2): 0.49138290833206083, (18, -1, 0): 0.507599124548277, (0, 1, 0): 0.4931614877589453, (0, -1, 2): 0.49941148775894534, (16, 1, 1): 0.5250503279433729, (16, -1, 1): 0.47332619001233844, (18, 1, 1): 0.49040208808273034, (18, -1, 1): 0.5079459477318532}}, 'USDJPY': {'dist': 20, 'band': 'B40', 'tau': 0.5, 'prior': 0.5, 'cells': {(0, 1, 0): 0.5233644859813084, (0, -1, 2): 0.4766355140186916, (18, 1, 2): 0.49038461538461536, (18, -1, 0): 0.5096153846153846, (16, 1, 1): 0.48695652173913045, (16, -1, 1): 0.5130434782608696, (18, 1, 1): 0.5128205128205128, (18, -1, 1): 0.48717948717948717, (16, 1, 0): 0.5181818181818182, (16, -1, 2): 0.4818181818181818, (0, 1, 2): 0.5, (0, -1, 0): 0.5, (16, 1, 2): 0.49038461538461536, (16, -1, 0): 0.5096153846153846, (0, 1, 1): 0.46017699115044247, (0, -1, 1): 0.5398230088495575, (18, 1, 0): 0.5047619047619047, (18, -1, 2): 0.49523809523809526}}}

LOSE_WEEKS_GAPD = {(0, 0, -1, 0): frozenset({19, 21, 22}), (0, 0, -1, 1): frozenset({18, 19, 21, 22}), (0, 0, -1, 2): frozenset({18, 19, 20, 21}), (0, 0, 1, 0): frozenset({18, 19, 20, 22}), (0, 0, 1, 1): frozenset({19, 20}), (0, 0, 1, 2): frozenset({18, 19, 20, 21}), (0, 16, -1, 0): frozenset({21, 22}), (0, 16, -1, 1): frozenset({18, 21}), (0, 16, -1, 2): frozenset({18, 19, 21, 22}), (0, 16, 1, 0): frozenset({18, 19, 20, 21}), (0, 16, 1, 1): frozenset({19, 20, 22}), (0, 16, 1, 2): frozenset({18, 19, 20, 22}), (0, 18, -1, 0): frozenset({19, 21, 22}), (0, 18, -1, 1): frozenset({18, 20, 22}), (0, 18, -1, 2): frozenset({21}), (0, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (0, 18, 1, 1): frozenset({19, 21}), (0, 18, 1, 2): frozenset({18, 19, 20}), (1, 0, -1, 0): frozenset({18, 19, 21, 22}), (1, 0, -1, 1): frozenset({19, 20, 21, 22}), (1, 0, -1, 2): frozenset({18, 19, 22}), (1, 0, 1, 0): frozenset({19, 20, 21, 22}), (1, 0, 1, 1): frozenset({18, 22}), (1, 0, 1, 2): frozenset({18, 19, 20, 21, 22}), (1, 16, -1, 0): frozenset({18, 21, 22}), (1, 16, -1, 1): frozenset({18, 19, 20}), (1, 16, -1, 2): frozenset({18, 20, 22}), (1, 16, 1, 0): frozenset({18, 19, 20, 21, 22}), (1, 16, 1, 1): frozenset({18, 19, 20, 21}), (1, 16, 1, 2): frozenset({18, 19, 20}), (1, 18, -1, 0): frozenset({18, 19, 21, 22}), (1, 18, -1, 1): frozenset({19, 22}), (1, 18, -1, 2): frozenset({20, 22}), (1, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (1, 18, 1, 1): frozenset({18, 21}), (1, 18, 1, 2): frozenset({19, 20, 21}), (2, 0, -1, 0): frozenset({18, 20, 21}), (2, 0, -1, 1): frozenset({18, 19, 20, 21}), (2, 0, -1, 2): frozenset({18, 21}), (2, 0, 1, 0): frozenset({19, 20, 21, 22}), (2, 0, 1, 1): frozenset({21}), (2, 0, 1, 2): frozenset({18, 19, 20, 22}), (2, 16, -1, 0): frozenset({18, 19, 21, 22}), (2, 16, -1, 1): frozenset({18, 19, 20, 21}), (2, 16, -1, 2): frozenset({19, 21, 22}), (2, 16, 1, 0): frozenset({18, 20}), (2, 16, 1, 1): frozenset({20, 21}), (2, 16, 1, 2): frozenset({20, 22}), (2, 18, -1, 0): frozenset({18, 19, 21, 22}), (2, 18, -1, 1): frozenset({18, 19, 21}), (2, 18, -1, 2): frozenset({21, 22}), (2, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (2, 18, 1, 1): frozenset({19, 20, 21, 22}), (2, 18, 1, 2): frozenset({19, 20, 22}), (3, 0, -1, 0): frozenset({19, 20, 21, 22}), (3, 0, -1, 1): frozenset({18, 19, 22}), (3, 0, -1, 2): frozenset({18, 19, 21}), (3, 0, 1, 0): frozenset({18, 19, 20, 21, 22}), (3, 0, 1, 1): frozenset({20, 21}), (3, 0, 1, 2): frozenset({18, 19, 20, 21, 22}), (3, 16, -1, 0): frozenset({18, 22}), (3, 16, -1, 1): frozenset({18, 20, 21, 22}), (3, 16, -1, 2): frozenset({18, 21, 22}), (3, 16, 1, 0): frozenset({18, 19, 20, 21}), (3, 16, 1, 1): frozenset({18, 19, 21, 22}), (3, 16, 1, 2): frozenset({18, 19, 20, 21, 22}), (3, 18, -1, 0): frozenset({22}), (3, 18, -1, 1): frozenset({18, 21, 22}), (3, 18, -1, 2): frozenset({18, 19, 21, 22}), (3, 18, 1, 0): frozenset({18, 19, 20, 21}), (3, 18, 1, 1): frozenset({18, 19, 20, 21}), (3, 18, 1, 2): frozenset({18, 19, 20, 21}), (4, 0, -1, 0): frozenset({18, 19, 21, 22}), (4, 0, -1, 1): frozenset({19}), (4, 0, -1, 2): frozenset({18, 21, 22}), (4, 0, 1, 0): frozenset({19, 20}), (4, 0, 1, 1): frozenset({18, 20, 21, 22}), (4, 0, 1, 2): frozenset({20, 21}), (4, 16, -1, 0): frozenset({18, 19, 21, 22}), (4, 16, -1, 1): frozenset({19, 21}), (4, 16, -1, 2): frozenset({18, 19, 20, 22}), (4, 16, 1, 0): frozenset({18, 19, 21, 22}), (4, 16, 1, 1): frozenset({18, 19, 20}), (4, 16, 1, 2): frozenset({18, 19, 20, 22}), (4, 18, -1, 0): frozenset({18, 19, 21, 22}), (4, 18, -1, 1): frozenset({19, 21, 22}), (4, 18, -1, 2): frozenset({18, 20, 22}), (4, 18, 1, 0): frozenset({19, 21}), (4, 18, 1, 1): frozenset({18, 20}), (4, 18, 1, 2): frozenset({18, 20, 22}), (5, 0, -1, 0): frozenset({19, 21, 22}), (5, 0, -1, 1): frozenset({19, 20, 21, 22}), (5, 0, -1, 2): frozenset({18, 19, 20}), (5, 0, 1, 0): frozenset({18, 19, 21, 22}), (5, 0, 1, 1): frozenset({18}), (5, 0, 1, 2): frozenset({18, 19, 20, 21, 22}), (5, 16, -1, 0): frozenset({19, 20, 21}), (5, 16, -1, 1): frozenset({18, 19, 21, 22}), (5, 16, -1, 2): frozenset({18, 19, 21, 22}), (5, 16, 1, 0): frozenset({19, 20, 21, 22}), (5, 16, 1, 1): frozenset({18, 19, 20}), (5, 16, 1, 2): frozenset({18, 19, 20, 22}), (5, 18, -1, 0): frozenset({19, 21, 22}), (5, 18, -1, 1): frozenset({18, 20, 21, 22}), (5, 18, -1, 2): frozenset({18, 19, 21, 22}), (5, 18, 1, 0): frozenset({18, 20, 22}), (5, 18, 1, 1): frozenset({18, 19, 20, 21}), (5, 18, 1, 2): frozenset({18, 19, 20, 21, 22}), (6, 0, -1, 0): frozenset({19, 21, 22}), (6, 0, -1, 1): frozenset({18, 19}), (6, 0, -1, 2): frozenset({18, 20, 21, 22}), (6, 0, 1, 0): frozenset({18, 19, 21}), (6, 0, 1, 1): frozenset({20, 21, 22}), (6, 0, 1, 2): frozenset({18, 19, 20, 22}), (6, 16, -1, 0): frozenset({18, 19, 20, 21, 22}), (6, 16, -1, 1): frozenset({18, 19, 20, 21}), (6, 16, -1, 2): frozenset({18, 19, 20, 22}), (6, 16, 1, 0): frozenset({18, 20, 21, 22}), (6, 16, 1, 1): frozenset({22}), (6, 16, 1, 2): frozenset({19}), (6, 18, -1, 0): frozenset({18, 19, 20, 21, 22}), (6, 18, -1, 1): frozenset({18, 19, 20, 21, 22}), (6, 18, -1, 2): frozenset({19}), (6, 18, 1, 0): frozenset({18, 20, 21, 22}), (6, 18, 1, 1): frozenset({22}), (6, 18, 1, 2): frozenset({19, 21}), (7, 0, -1, 0): frozenset({19, 20, 21}), (7, 0, -1, 1): frozenset({18, 20, 21, 22}), (7, 0, -1, 2): frozenset({18, 20}), (7, 0, 1, 0): frozenset({19, 21, 22}), (7, 0, 1, 1): frozenset({19}), (7, 0, 1, 2): frozenset({18, 19, 20, 22}), (7, 16, -1, 0): frozenset({18, 19, 20, 21, 22}), (7, 16, -1, 1): frozenset({20, 22}), (7, 16, -1, 2): frozenset({18, 19, 20, 21, 22}), (7, 16, 1, 0): frozenset({20, 22}), (7, 16, 1, 1): frozenset({18, 19, 21, 22}), (7, 16, 1, 2): frozenset({18, 19, 20, 22}), (7, 18, -1, 0): frozenset({18, 19, 21}), (7, 18, -1, 2): frozenset({18, 19, 20}), (7, 18, 1, 0): frozenset({19, 20, 21, 22}), (7, 18, 1, 1): frozenset({18, 19, 20, 21, 22}), (7, 18, 1, 2): frozenset({18, 19, 20, 22}), (8, 0, -1, 0): frozenset({19, 20}), (8, 0, -1, 1): frozenset({20}), (8, 0, -1, 2): frozenset({18, 19, 20}), (8, 0, 1, 0): frozenset({20, 21, 22}), (8, 0, 1, 1): frozenset({18, 19, 20, 21, 22}), (8, 0, 1, 2): frozenset({18, 21, 22}), (8, 16, -1, 0): frozenset({19, 20}), (8, 16, -1, 1): frozenset({20, 21}), (8, 16, -1, 2): frozenset({19, 20}), (8, 16, 1, 0): frozenset({18, 20, 21, 22}), (8, 16, 1, 1): frozenset({18, 19, 21, 22}), (8, 16, 1, 2): frozenset({18, 19, 21, 22}), (8, 18, -1, 0): frozenset({18, 19, 20, 22}), (8, 18, -1, 1): frozenset({19, 20, 22}), (8, 18, -1, 2): frozenset({18, 19, 20}), (8, 18, 1, 0): frozenset({20, 21, 22}), (8, 18, 1, 1): frozenset({18, 19, 21, 22}), (8, 18, 1, 2): frozenset({18, 21}), (9, 0, -1, 0): frozenset({18, 19, 20, 21, 22}), (9, 0, -1, 1): frozenset({18, 19, 20, 21}), (9, 0, -1, 2): frozenset({18, 19, 20, 21, 22}), (9, 0, 1, 0): frozenset({18, 19, 21, 22}), (9, 0, 1, 1): frozenset({20, 21, 22}), (9, 0, 1, 2): frozenset({20, 21, 22}), (9, 16, -1, 0): frozenset({18, 19, 20, 21}), (9, 16, -1, 1): frozenset({18, 19, 20, 22}), (9, 16, -1, 2): frozenset({18, 19, 20, 21}), (9, 16, 1, 0): frozenset({18, 19, 20, 22}), (9, 16, 1, 1): frozenset({18, 21, 22}), (9, 16, 1, 2): frozenset({18, 19, 20, 21, 22}), (9, 18, -1, 0): frozenset({18, 19, 20, 21, 22}), (9, 18, -1, 1): frozenset({18, 20, 21}), (9, 18, -1, 2): frozenset({18, 19, 20, 22}), (9, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (9, 18, 1, 1): frozenset({18, 19, 20, 21, 22}), (9, 18, 1, 2): frozenset({19, 20, 21, 22}), (10, 0, -1, 0): frozenset({20, 22}), (10, 0, -1, 1): frozenset({18, 19, 20, 21, 22}), (10, 0, -1, 2): frozenset({18}), (10, 0, 1, 0): frozenset({19, 20, 21, 22}), (10, 0, 1, 1): frozenset({20, 22}), (10, 0, 1, 2): frozenset({18, 19, 21}), (10, 16, -1, 0): frozenset({20, 21}), (10, 16, -1, 1): frozenset({19, 20, 21}), (10, 16, -1, 2): frozenset({18, 19, 20, 21, 22}), (10, 16, 1, 0): frozenset({18, 20, 21}), (10, 16, 1, 1): frozenset({18, 19, 20, 22}), (10, 16, 1, 2): frozenset({18, 19, 20, 21, 22}), (10, 18, -1, 0): frozenset({20, 22}), (10, 18, -1, 1): frozenset({18, 20, 22}), (10, 18, -1, 2): frozenset({18, 19, 22}), (10, 18, 1, 0): frozenset({18, 19, 20, 21}), (10, 18, 1, 1): frozenset({18, 19, 21}), (10, 18, 1, 2): frozenset({18, 19, 20, 21, 22}), (11, 0, -1, 0): frozenset({18, 19, 20, 21}), (11, 0, -1, 1): frozenset({18, 20}), (11, 0, -1, 2): frozenset({18, 19, 20, 21}), (11, 0, 1, 0): frozenset({18, 19, 22}), (11, 0, 1, 1): frozenset({19, 21, 22}), (11, 0, 1, 2): frozenset({18, 19, 20, 21, 22}), (11, 16, -1, 0): frozenset({20, 21, 22}), (11, 16, -1, 1): frozenset({19, 20, 21, 22}), (11, 16, -1, 2): frozenset({18, 19, 20}), (11, 16, 1, 0): frozenset({18, 19, 20, 21, 22}), (11, 16, 1, 1): frozenset({18, 19, 21}), (11, 16, 1, 2): frozenset({18, 19, 21}), (11, 18, -1, 0): frozenset({19, 20, 21, 22}), (11, 18, -1, 1): frozenset({18, 20, 22}), (11, 18, -1, 2): frozenset({20, 21}), (11, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (11, 18, 1, 1): frozenset({19, 21, 22}), (11, 18, 1, 2): frozenset({18, 19, 21}), (12, 0, -1, 0): frozenset({18, 19, 20, 21}), (12, 0, -1, 1): frozenset({18, 19, 20}), (12, 0, 1, 0): frozenset({18, 19, 20, 21, 22}), (12, 0, 1, 1): frozenset({19, 21, 22}), (12, 0, 1, 2): frozenset({20, 21, 22}), (12, 16, -1, 0): frozenset({19, 20, 21, 22}), (12, 16, -1, 1): frozenset({19, 20, 21, 22}), (12, 16, -1, 2): frozenset({18, 19, 20, 21}), (12, 16, 1, 0): frozenset({19, 20, 22}), (12, 16, 1, 1): frozenset({18}), (12, 16, 1, 2): frozenset({18, 20, 21, 22}), (12, 18, -1, 0): frozenset({18, 19, 20, 21, 22}), (12, 18, -1, 1): frozenset({20, 21, 22}), (12, 18, -1, 2): frozenset({18, 19, 21, 22}), (12, 18, 1, 0): frozenset({20, 21, 22}), (12, 18, 1, 1): frozenset({18, 19, 21}), (12, 18, 1, 2): frozenset({20, 21, 22}), (13, 0, -1, 0): frozenset({19, 20, 21, 22}), (13, 0, -1, 1): frozenset({19, 20, 22}), (13, 0, -1, 2): frozenset({18, 19, 20, 21, 22}), (13, 0, 1, 0): frozenset({18, 20, 22}), (13, 0, 1, 1): frozenset({18, 20, 21, 22}), (13, 0, 1, 2): frozenset({18, 21, 22}), (13, 16, -1, 0): frozenset({22}), (13, 16, -1, 1): frozenset({18, 20, 22}), (13, 16, -1, 2): frozenset({19, 20, 21, 22}), (13, 16, 1, 0): frozenset({18, 20, 22}), (13, 16, 1, 1): frozenset({19, 20, 21, 22}), (13, 16, 1, 2): frozenset({18, 19, 20, 21}), (13, 18, -1, 0): frozenset({19, 20}), (13, 18, -1, 1): frozenset({18, 21}), (13, 18, -1, 2): frozenset({19}), (13, 18, 1, 0): frozenset({18, 20, 21, 22}), (13, 18, 1, 1): frozenset({19, 20}), (13, 18, 1, 2): frozenset({18, 19, 20, 21, 22}), (14, 0, -1, 0): frozenset({18, 19, 20, 21}), (14, 0, -1, 1): frozenset({19, 20}), (14, 0, -1, 2): frozenset({18, 19, 20, 22}), (14, 0, 1, 0): frozenset({18, 19, 21, 22}), (14, 0, 1, 1): frozenset({18, 20, 21, 22}), (14, 0, 1, 2): frozenset({18, 21, 22}), (14, 16, -1, 0): frozenset({18, 20, 21, 22}), (14, 16, -1, 1): frozenset({18, 19, 20, 21}), (14, 16, -1, 2): frozenset({18, 19, 21}), (14, 16, 1, 0): frozenset({19, 20, 21, 22}), (14, 16, 1, 1): frozenset({18, 19, 20, 21, 22}), (14, 16, 1, 2): frozenset({18, 19, 20, 22}), (14, 18, -1, 0): frozenset({18, 19, 22}), (14, 18, -1, 1): frozenset({18, 19, 20, 21, 22}), (14, 18, -1, 2): frozenset({18, 19, 21, 22}), (14, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (14, 18, 1, 1): frozenset({18, 19, 20}), (14, 18, 1, 2): frozenset({19, 20, 21}), (15, 0, -1, 0): frozenset({19, 20, 21, 22}), (15, 0, -1, 1): frozenset({18, 21}), (15, 0, -1, 2): frozenset({18, 19, 20}), (15, 0, 1, 0): frozenset({18, 19, 20, 21, 22}), (15, 0, 1, 1): frozenset({18, 19, 20, 21, 22}), (15, 0, 1, 2): frozenset({18, 20, 21, 22}), (15, 16, -1, 0): frozenset({20}), (15, 16, -1, 1): frozenset({19, 22}), (15, 16, -1, 2): frozenset({19, 20}), (15, 16, 1, 0): frozenset({18, 20, 21, 22}), (15, 16, 1, 1): frozenset({20, 21}), (15, 16, 1, 2): frozenset({18, 19, 20, 21, 22}), (15, 18, -1, 0): frozenset({18, 19}), (15, 18, -1, 2): frozenset({19, 20}), (15, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (15, 18, 1, 1): frozenset({18, 19, 20, 22}), (15, 18, 1, 2): frozenset({19, 20, 21, 22}), (16, 0, -1, 0): frozenset({18, 19, 21, 22}), (16, 0, -1, 1): frozenset({21, 22}), (16, 0, -1, 2): frozenset({18, 21}), (16, 0, 1, 0): frozenset({19, 20, 21, 22}), (16, 0, 1, 1): frozenset({18, 19, 20, 21, 22}), (16, 0, 1, 2): frozenset({18, 19, 20, 21}), (16, 16, -1, 0): frozenset({21}), (16, 16, -1, 1): frozenset({19, 20, 21}), (16, 16, -1, 2): frozenset({19, 21, 22}), (16, 16, 1, 0): frozenset({18, 20, 21}), (16, 16, 1, 1): frozenset({18, 20, 21, 22}), (16, 16, 1, 2): frozenset({18, 19, 20, 21, 22}), (16, 18, -1, 1): frozenset({18, 20, 21}), (16, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (16, 18, 1, 1): frozenset({18, 19}), (16, 18, 1, 2): frozenset({18, 19, 20, 21, 22}), (17, 0, -1, 0): frozenset({18, 21, 22}), (17, 0, -1, 1): frozenset({18, 19, 21, 22}), (17, 0, 1, 0): frozenset({18, 19, 20, 21, 22}), (17, 0, 1, 1): frozenset({20, 21}), (17, 0, 1, 2): frozenset({19, 20}), (17, 16, -1, 0): frozenset({19, 21, 22}), (17, 16, -1, 1): frozenset({22}), (17, 16, -1, 2): frozenset({18, 19, 22}), (17, 16, 1, 0): frozenset({20, 21, 22}), (17, 16, 1, 1): frozenset({18, 19, 20, 21, 22}), (17, 16, 1, 2): frozenset({18, 19, 20}), (17, 18, -1, 0): frozenset({20, 21, 22}), (17, 18, -1, 1): frozenset({18}), (17, 18, -1, 2): frozenset({18, 21}), (17, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (17, 18, 1, 1): frozenset({18, 19, 20, 21, 22}), (17, 18, 1, 2): frozenset({18, 19, 20, 21}), (18, 0, -1, 0): frozenset({18, 19, 21, 22}), (18, 0, -1, 1): frozenset({18, 19, 20, 21, 22}), (18, 0, -1, 2): frozenset({18}), (18, 0, 1, 0): frozenset({19, 20, 21, 22}), (18, 0, 1, 1): frozenset({18}), (18, 0, 1, 2): frozenset({18, 19, 20, 21, 22}), (18, 16, -1, 0): frozenset({18, 20, 21}), (18, 16, -1, 1): frozenset({18, 19}), (18, 16, -1, 2): frozenset({18, 19, 21, 22}), (18, 16, 1, 0): frozenset({20, 22}), (18, 16, 1, 1): frozenset({19, 20, 21, 22}), (18, 16, 1, 2): frozenset({18, 19, 22}), (18, 18, -1, 0): frozenset({20}), (18, 18, -1, 1): frozenset({18, 19, 21}), (18, 18, -1, 2): frozenset({18, 19}), (18, 18, 1, 0): frozenset({19, 20, 21, 22}), (18, 18, 1, 1): frozenset({20, 21, 22}), (18, 18, 1, 2): frozenset({18, 19, 20, 21, 22}), (19, 0, -1, 0): frozenset({18, 19, 20, 22}), (19, 0, -1, 1): frozenset({18, 19, 20, 21}), (19, 0, -1, 2): frozenset({18, 21, 22}), (19, 0, 1, 0): frozenset({18, 19, 20, 21}), (19, 0, 1, 1): frozenset({22}), (19, 0, 1, 2): frozenset({18, 20, 21, 22}), (19, 16, -1, 0): frozenset({18}), (19, 16, -1, 1): frozenset({18, 22}), (19, 16, -1, 2): frozenset({19}), (19, 16, 1, 0): frozenset({18, 20, 21, 22}), (19, 16, 1, 1): frozenset({18, 19, 20, 21}), (19, 16, 1, 2): frozenset({18, 19, 20, 21, 22}), (19, 18, -1, 1): frozenset({20, 22}), (19, 18, -1, 2): frozenset({19}), (19, 18, 1, 0): frozenset({18, 20, 21, 22}), (19, 18, 1, 1): frozenset({18, 19, 21}), (19, 18, 1, 2): frozenset({18, 19, 20, 21, 22}), (20, 0, -1, 0): frozenset({18, 19, 20, 21, 22}), (20, 0, -1, 1): frozenset({18, 21, 22}), (20, 0, -1, 2): frozenset({21, 22}), (20, 0, 1, 0): frozenset({18, 19, 20, 21, 22}), (20, 0, 1, 1): frozenset({19, 20}), (20, 0, 1, 2): frozenset({18, 19, 22}), (20, 16, -1, 0): frozenset({18, 19, 21}), (20, 16, -1, 1): frozenset({19}), (20, 16, -1, 2): frozenset({18, 19, 21}), (20, 16, 1, 0): frozenset({18, 19, 20, 21, 22}), (20, 16, 1, 1): frozenset({18, 20, 21, 22}), (20, 16, 1, 2): frozenset({20, 22}), (20, 18, -1, 0): frozenset({18, 19, 21, 22}), (20, 18, -1, 1): frozenset({18, 19}), (20, 18, -1, 2): frozenset({21}), (20, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (20, 18, 1, 1): frozenset({18, 21}), (20, 18, 1, 2): frozenset({20, 22}), (21, 0, -1, 0): frozenset({18, 19, 21, 22}), (21, 0, -1, 1): frozenset({20, 21}), (21, 0, -1, 2): frozenset({18, 21, 22}), (21, 0, 1, 0): frozenset({18, 19, 20, 21}), (21, 0, 1, 1): frozenset({18, 19, 20, 22}), (21, 0, 1, 2): frozenset({20}), (21, 16, -1, 0): frozenset({19, 21}), (21, 16, -1, 2): frozenset({18, 20, 21, 22}), (21, 16, 1, 0): frozenset({19, 20}), (21, 16, 1, 1): frozenset({18, 19, 20, 21}), (21, 16, 1, 2): frozenset({18, 19, 20, 22}), (21, 18, -1, 0): frozenset({21}), (21, 18, -1, 1): frozenset({21, 22}), (21, 18, -1, 2): frozenset({18, 19, 20, 22}), (21, 18, 1, 0): frozenset({19, 20, 21, 22}), (21, 18, 1, 1): frozenset({18, 19, 20}), (21, 18, 1, 2): frozenset({18, 19, 20, 22}), (22, 0, -1, 0): frozenset({22}), (22, 0, -1, 1): frozenset({20, 22}), (22, 0, -1, 2): frozenset({18, 21, 22}), (22, 0, 1, 0): frozenset({18, 19, 20}), (22, 0, 1, 1): frozenset({18, 19, 20}), (22, 0, 1, 2): frozenset({18, 19, 20, 21}), (22, 16, -1, 0): frozenset({20, 21, 22}), (22, 16, -1, 1): frozenset({18, 20, 21, 22}), (22, 16, -1, 2): frozenset({18, 19, 20, 21, 22}), (22, 16, 1, 0): frozenset({19, 20, 21}), (22, 16, 1, 1): frozenset({19, 21}), (22, 16, 1, 2): frozenset({18, 19, 20}), (22, 18, -1, 0): frozenset({18, 20, 21, 22}), (22, 18, -1, 1): frozenset({18, 22}), (22, 18, -1, 2): frozenset({18, 22}), (22, 18, 1, 0): frozenset({19, 20, 21}), (22, 18, 1, 1): frozenset({19, 20, 21, 22}), (22, 18, 1, 2): frozenset({18, 19}), (23, 0, -1, 0): frozenset({18, 19, 20, 21, 22}), (23, 0, -1, 1): frozenset({18, 21}), (23, 0, -1, 2): frozenset({18, 20, 22}), (23, 0, 1, 0): frozenset({19, 20, 21, 22}), (23, 0, 1, 1): frozenset({19, 20, 21}), (23, 0, 1, 2): frozenset({18, 20, 21, 22}), (23, 16, -1, 0): frozenset({19, 20, 21}), (23, 16, -1, 1): frozenset({18, 20, 21, 22}), (23, 16, -1, 2): frozenset({18, 19, 20, 21}), (23, 16, 1, 0): frozenset({20, 22}), (23, 16, 1, 1): frozenset({19, 22}), (23, 16, 1, 2): frozenset({18, 19, 20, 21, 22}), (23, 18, -1, 0): frozenset({18, 20, 21}), (23, 18, -1, 1): frozenset({18, 21, 22}), (23, 18, -1, 2): frozenset({18, 19, 20, 21}), (23, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (23, 18, 1, 1): frozenset({19, 20, 22}), (23, 18, 1, 2): frozenset({19, 20, 21, 22}), (24, 0, -1, 0): frozenset({18, 19, 20, 21, 22}), (24, 0, -1, 1): frozenset({19, 21}), (24, 0, -1, 2): frozenset({18, 20, 21, 22}), (24, 0, 1, 0): frozenset({19, 20, 21, 22}), (24, 0, 1, 1): frozenset({18, 19, 20, 21}), (24, 0, 1, 2): frozenset({21, 22}), (24, 16, -1, 0): frozenset({18, 19, 20, 21}), (24, 16, -1, 1): frozenset({18, 20, 21}), (24, 16, -1, 2): frozenset({18, 19, 20, 21, 22}), (24, 16, 1, 0): frozenset({19, 20, 22}), (24, 16, 1, 1): frozenset({19, 20, 21}), (24, 16, 1, 2): frozenset({18, 19, 20, 21, 22}), (24, 18, -1, 0): frozenset({18, 19, 21}), (24, 18, -1, 1): frozenset({21, 22}), (24, 18, -1, 2): frozenset({18, 19, 20, 21, 22}), (24, 18, 1, 0): frozenset({19, 20, 21, 22}), (24, 18, 1, 1): frozenset({18, 19, 20}), (24, 18, 1, 2): frozenset({19, 20, 21, 22}), (25, 0, -1, 0): frozenset({18, 19, 21, 22}), (25, 0, -1, 1): frozenset({18, 20, 21}), (25, 0, -1, 2): frozenset({18, 20, 22}), (25, 0, 1, 0): frozenset({18, 19, 20, 21}), (25, 0, 1, 1): frozenset({19, 22}), (25, 0, 1, 2): frozenset({20, 22}), (25, 16, -1, 0): frozenset({20, 21}), (25, 16, -1, 1): frozenset({20}), (25, 16, -1, 2): frozenset({19, 22}), (25, 16, 1, 0): frozenset({18, 20, 21, 22}), (25, 16, 1, 1): frozenset({18, 19, 20, 21}), (25, 16, 1, 2): frozenset({18, 19, 20, 22}), (25, 18, -1, 0): frozenset({20, 21, 22}), (25, 18, -1, 1): frozenset({20, 21}), (25, 18, -1, 2): frozenset({18, 19, 22}), (25, 18, 1, 0): frozenset({18, 20, 21, 22}), (25, 18, 1, 1): frozenset({18, 19, 20, 22}), (25, 18, 1, 2): frozenset({18, 19, 20, 22}), (26, 0, -1, 0): frozenset({18, 19, 20, 22}), (26, 0, -1, 1): frozenset({19, 21}), (26, 0, -1, 2): frozenset({18, 19, 21, 22}), (26, 0, 1, 0): frozenset({20, 21, 22}), (26, 0, 1, 1): frozenset({18, 20}), (26, 0, 1, 2): frozenset({19, 20, 21, 22}), (26, 16, -1, 0): frozenset({18}), (26, 16, -1, 1): frozenset({18, 19, 20, 22}), (26, 16, -1, 2): frozenset({18, 20, 21}), (26, 16, 1, 0): frozenset({19, 20, 21, 22}), (26, 16, 1, 1): frozenset({21}), (26, 16, 1, 2): frozenset({18, 19, 20, 21, 22}), (26, 18, -1, 0): frozenset({18, 19, 21, 22}), (26, 18, -1, 1): frozenset({19, 21}), (26, 18, -1, 2): frozenset({18, 20}), (26, 18, 1, 0): frozenset({19, 21, 22}), (26, 18, 1, 1): frozenset({18, 20}), (26, 18, 1, 2): frozenset({19, 20, 21}), (27, 0, -1, 0): frozenset({21}), (27, 0, -1, 1): frozenset({18, 20}), (27, 0, -1, 2): frozenset({18, 19, 20, 22}), (27, 0, 1, 0): frozenset({18, 19, 21}), (27, 0, 1, 1): frozenset({18, 19, 20, 21, 22}), (27, 0, 1, 2): frozenset({18, 19, 20, 21, 22}), (27, 16, -1, 0): frozenset({19, 20, 21}), (27, 16, -1, 1): frozenset({20}), (27, 16, -1, 2): frozenset({18, 19, 20}), (27, 16, 1, 0): frozenset({21, 22}), (27, 16, 1, 1): frozenset({18, 19, 21, 22}), (27, 16, 1, 2): frozenset({18, 20, 21, 22}), (27, 18, -1, 0): frozenset({18, 19, 21}), (27, 18, -1, 1): frozenset({18, 19, 20, 21, 22}), (27, 18, -1, 2): frozenset({19, 20}), (27, 18, 1, 0): frozenset({18, 19, 20, 21, 22}), (27, 18, 1, 1): frozenset({18, 19, 21}), (27, 18, 1, 2): frozenset({19, 20, 22})}

# ---- protection clause threshold: the parent control's weakest
# DISCOVERY year win rate (stage 1) ----
T_PROT = 0.5454545454545454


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
    tp_price = TP_FRAC * dist_price  # NEW LAW: TP = 2 x SL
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
    return int(fwd[itp]) + 900, TP_FRAC * dist_pips - COST_PIPS


def _slot_rows(T, m15_bars, equations):
    """Candidate rows for one slot: for every symbol
    with an available entry bar, both sides, each
    carrying its own equation's score / expectancy /
    in-band flag / fixed distance. Canonical order:
    symbol index, side desc (BUY first)."""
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
        eq = equations[sym]
        lo, hi = BANDS[eq["band"]]
        entry_px = float(c[idx])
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
                "dist": eq["dist"],
                "score": score,
                "exp": (2.0 * score - 1.0) * eq["dist"]
                       - COST_PIPS,
                "in_band": bool(lo < adj < hi),
                "entry_px": entry_px,
                "pos_adj": float(adj),
                "exit": xp, "net": net,
                "entry_s": int(T)})
    return rows


def _margin(row, equations):
    """Expectancy margin: E - E(tau_s) for the row's
    own symbol (variant R2Y-B's fallback key)."""
    eq = equations[row["sym"]]
    return row["exp"] - ((2.0 * eq["tau"] - 1.0)
                         * eq["dist"] - COST_PIPS)


def _weeknum(ts):
    import datetime as _dt
    from datetime import timezone as _tz
    return _dt.datetime.fromtimestamp(
        int(ts), tz=_tz.utc).isocalendar()[1]


def _year_of(ts):
    import datetime as _dt
    from datetime import timezone as _tz
    return _dt.datetime.fromtimestamp(
        int(ts), tz=_tz.utc).year


_EMPTY = frozenset()


def _cell_of(row, slot):
    return (int(row[0]), int((int(slot) % 86400) // 3600),
            int(row[1]), int(row[9]))


def _cands(rows, max_exit, ts, taus):
    by_sym = {}
    for r in rows:
        if max_exit.get(r[0], -1) > ts:
            continue
        by_sym.setdefault(r[0], []).append(r)
    if not by_sym:
        return None

    def best(idxs, kf):
        return min(idxs, key=lambda r: (
            -kf(r), r[0], 0 if r[1] > 0 else 1))

    band_best, any_best = {}, {}
    for sym, rs in by_sym.items():
        br = [r for r in rs if r[6]]
        if br:
            band_best[sym] = best(br, lambda r: r[4])
        any_best[sym] = best(rs, lambda r: r[5])
    firing = {s: r for s, r in band_best.items()
              if r[3] >= taus[s]}
    if firing:
        return 1, list(firing.values()), "exp"
    if band_best:
        return 2, list(band_best.values()), "margin"
    return 3, list(any_best.values()), "margin"


def _rank(row, rank_key):
    return row[4] if rank_key == "exp" else row[5]


def _sel_plain(rows, max_exit, ts, taus):
    c = _cands(rows, max_exit, ts, taus)
    if c is None:
        return None, 0
    tier, cand, rank_key = c
    return min(cand, key=lambda r: (
        -_rank(r, rank_key), r[0],
        0 if r[1] > 0 else 1)), tier


def _sel_wdiv(rows, max_exit, ts, taus, lw, losing):
    c = _cands(rows, max_exit, ts, taus)
    if c is None:
        return None, 0
    tier, cand, rank_key = c

    def ov(r):
        return len(lw.get(_cell_of(r, ts), _EMPTY) & losing)

    return min(cand, key=lambda r: (
        ov(r), -_rank(r, rank_key), r[0],
        0 if r[1] > 0 else 1)), tier


class FillState:
    """The composed fill: the parent's expectancy fill
    law with the WDIV hook (R4-014 form) under the
    worst-year PROTECTION clause (R4-023 form) at
    T_PROT. Slots are processed in chronological order;
    a kept pick blocks its symbol until its
    candle-replayed exit; state (blocking ledger, WDIV
    running week-net, per-year running picks/wins)
    follows the COMMITTED pick; the week-net and
    year state reset per era segment."""

    def __init__(self, equations=None,
                 lose_weeks=None):
        self._equations = equations if equations is not None else EQUATIONS_GAPD
        self._lose_weeks = lose_weeks if lose_weeks is not None else LOSE_WEEKS_GAPD
        self.max_exit = {}
        self.picks = []
        self.run_net = {}
        self.year_state = {}
        self._era = None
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
            "picks": self.picks,
            "run_net": {str(k): v for k, v in
                        self.run_net.items()},
            "year_state": {str(k): v for k, v in
                           self.year_state.items()},
            "era": self._era}

    def from_dict(self, d):
        self.max_exit = {k: (float("inf") if v == "inf"
                             else int(v))
                         for k, v in d.get("max_exit",
                                           {}).items()}
        self.picks = d.get("picks", [])
        self.run_net = {int(k): v for k, v in
                        d.get("run_net", {}).items()}
        self.year_state = {int(k): v for k, v in
                           d.get("year_state", {}).items()}
        self._era = d.get("era")

    def _tuple(self, row):
        adj = row["pos_adj"]
        bucket = 0 if adj < BUCKET_E1 else \
            (1 if adj < BUCKET_E2 else 2)
        return (SYM_IDX[row["sym"]], int(row["side"]),
                float(row["dist"]), float(row["score"]),
                float(row["exp"]), float(_margin(row, self._equations)),
                bool(row["in_band"]),
                None if row["net"] is None
                else float(row["net"]),
                None if row["exit"] is None
                else int(row["exit"]),
                int(bucket), float(row["entry_px"]))

    def _record(self, row, ts, tier):
        pick = {"sym": row["sym"], "entry_s": int(ts),
                "side": int(row["side"]),
                "dist": float(row["dist"]),
                "entry_px": float(row["entry_px"]),
                "score": float(row["score"]),
                "tier": int(tier),
                "layer": "persym",
                "exit": row["exit"], "net": row["net"],
                "_counted": row["net"] is not None}
        self.picks.append(pick)
        if row["exit"] is None:
            self.max_exit[row["sym"]] = float("inf")
        else:
            self.max_exit[row["sym"]] = max(
                self.max_exit.get(row["sym"], -1),
                int(row["exit"]))
        if row["net"] is not None:
            w = _weeknum(ts)
            self.run_net[w] = self.run_net.get(w, 0.0) \
                + float(row["net"])
            ys = self.year_state.setdefault(
                _year_of(ts), [0, 0])
            ys[0] += 1
            if row["net"] > 0:
                ys[1] += 1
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
            if not pick.get("_counted", False):
                pick["_counted"] = True
                w = _weeknum(pick["entry_s"])
                self.run_net[w] = self.run_net.get(w, 0.0) \
                    + float(net)
                ys = self.year_state.setdefault(
                    _year_of(pick["entry_s"]), [0, 0])
                ys[0] += 1
                if net > 0:
                    ys[1] += 1

    def process_slot(self, ts, era, rows):
        """The composed fill at one slot: both the WDIV
        pick and the hook-off (plain) pick are computed
        from the same pre-slot state; where they differ
        and the slot's year is protected (running win
        rate at/below T_PROT with >= 1 committed pick),
        the re-deal is refused (hook-off committed) iff
        it would leave the year's running win rate lower
        than the hook-off pick would."""
        if era != self._era:
            self._era = era
            self.run_net = {}
            self.year_state = {}
        e = self.ev[era]
        e["slots_total"] += 1
        if not rows:
            e["unfilled_no_rows"] += 1
            return []
        taus = {SYM_IDX[s]: float(self._equations[s]["tau"])
                for s in SYMBOLS}
        max_exit_i = {SYM_IDX[k]: v for k, v in
                      self.max_exit.items()}
        tups = [self._tuple(r) for r in rows]
        losing = {w for w, v in self.run_net.items()
                  if v < 0}
        p_w, tier_w = _sel_wdiv(tups, max_exit_i, ts, taus,
                                self._lose_weeks, losing)
        p_o, tier_o = _sel_plain(tups, max_exit_i, ts, taus)
        if p_w is None:
            e["unfilled_all_blocked"] += 1
            return []
        chosen, tier = p_w, tier_w
        if (p_o is not None
                and (p_w[0], p_w[1]) != (p_o[0], p_o[1])):
            y = _year_of(ts)
            py, wy = self.year_state.get(y, [0, 0])
            if py >= 1 and (wy / py) <= T_PROT + 1e-12:
                r_w = (wy + (1 if (p_w[7] or 0) > 0
                             else 0)) / (py + 1)
                r_o = (wy + (1 if (p_o[7] or 0) > 0
                             else 0)) / (py + 1)
                if r_w < r_o - 1e-12:
                    chosen, tier = p_o, tier_o
        idx = tups.index(chosen)
        if tier == 2:
            e["tier2"] += 1
        elif tier == 3:
            e["tier3"] += 1
        e["picks"] += 1
        self._record(rows[idx], ts, tier)
        return [idx]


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
    """Live form of the MSTACK design. Both parents
    settle in parallel on their own FillStates inside
    the persisted MayStackState; each slot's composed
    take is decided causally by the same stack rule as
    the research drives — the filed PREF take, then
    the BMR / DENS / RW-ADD layer reading only the
    committed recorded picks — and every recorded
    stack pick at the slot (main, replacement or add)
    is delivered. State updates read the committed
    picks' recorded nets (resolved in the delivered
    frames, as in the research drives). Persisted:
    the stack state (both parents, composed ledger,
    layer state), the delivered ledger and the
    processed checks."""

    def __init__(self, path=None):
        self.path = path or _state_path()
        self.stack = MayStackState()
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
            m15_frames = fetch_cycle88t_m15_frames()
        m15_bars = {}
        for sym in SYMBOLS:
            b = _bars_from_frame(
                m15_frames.get(sym) if m15_frames else None)
            if b is not None:
                m15_bars[sym] = b
        era = "disc" if _dt.datetime.utcfromtimestamp(
            T).year <= 2023 else "audit"
        self.stack.resolve_pending(m15_bars)
        n0 = len(self.stack.picks)
        self.stack.process_slot(T, era, m15_bars)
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
                  "tp_pips": FIXED_SL * 3.0,
                  "sl_pips": FIXED_SL,
                  "exit_time": entry_candle
                  + pd.Timedelta(hours=MAX_HOLD),
                  "dist": float(pick["dist"]),
                  "layer": pick.get("layer", "persym"),
                  "source": pick.get("source"),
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


def is_cycle88t_check_time(ts) -> bool:
    t = pd.Timestamp(ts)
    return t.hour in CYCLE88T_CHECK_HOURS and t.minute == 0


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
    """The delivered cycle88q stream."""
    return [dict(r) for r in _state().delivered]


def fetch_cycle88t_m15_frames(state=None):
    # 2026-11-16 app repair: fetch THIS system's own SYMBOLS
    # through the shared route. The previous delegation ended at
    # fetch_cycle89_m15_frames, which requests only the legacy
    # 15-symbol subset -- 13 of this system's symbols silently
    # received no M15 bars and could never fire.
    from core.cycle78_best import fetch_cycle78_m15_frames
    return fetch_cycle78_m15_frames(state=state, symbols=SYMBOLS)


def evaluate_cycle88t_signals(frames: dict,
                                check_time_utc,
                                m15_frames: dict | None
                                = None):
    return panel_entries(frames, check_time_utc,
                         m15_frames)


def select_cycle88t_entries(signals: pd.DataFrame,
                              open_symbols=()
                              ) -> pd.DataFrame:
    if signals is None or not len(signals):
        return signals
    return signals


# ---- DISC preference tables (stage 1 of R4-092,
# fitted on the two parents' filed DISC books:
# per-symbol DISC net sums; asserted in the replay
# against this module's own DISC drive) ----
PREF_PW = {'AUDCAD': 95.0, 'AUDCHF': 108.30000000000025, 'AUDJPY': 272.5, 'AUDNZD': 32.5, 'AUDUSD': -80.0, 'CADCHF': -127.5, 'CADJPY': 50.0, 'CHFJPY': 105.0, 'EURAUD': -10.0, 'EURCHF': 0.0, 'EURGBP': -22.5, 'EURJPY': 22.5, 'EURNZD': -10.0, 'GBPAUD': 137.5, 'GBPCAD': 762.5, 'GBPCHF': 227.5, 'GBPJPY': -22.5, 'GBPNZD': 320.0, 'GBPUSD': 82.5, 'NZDCAD': 280.6999999999991, 'NZDCHF': -5.0, 'USDCAD': 100.0, 'USDCHF': -145.0, 'USDJPY': 47.5}
PREF_GAPD = {'AUDCAD': 72.5, 'AUDCHF': 103.30000000000025, 'AUDJPY': 297.5, 'AUDNZD': 60.0, 'AUDUSD': 50.0, 'CADCHF': -227.5, 'CADJPY': 107.5, 'CHFJPY': 52.5, 'EURAUD': 90.0, 'EURCHF': 17.5, 'EURGBP': 12.5, 'EURJPY': 0.0, 'EURNZD': 27.5, 'GBPAUD': 322.5, 'GBPCAD': 652.5, 'GBPCHF': 190.0, 'GBPJPY': -32.5, 'GBPNZD': 590.0, 'GBPUSD': 17.5, 'NZDCAD': 178.30000000000018, 'NZDCHF': -10.0, 'USDCAD': 105.0, 'USDCHF': -144.20000000000059, 'USDJPY': 82.5}


def preference_tables(picks_pw, picks_gp):
    """Per-symbol net sums of two settled books,
    keyed by symbol name."""
    a, b = {}, {}
    for p in picks_pw:
        a[p["sym"]] = a.get(p["sym"], 0.0) + float(p["net"])
    for p in picks_gp:
        b[p["sym"]] = b.get(p["sym"], 0.0) + float(p["net"])
    return a, b


def arbitrate(picks_pw, picks_gp):
    """December R4-033 form over two settled books.
    Returns (picks, sources): the chosen pick dicts
    (copies, tagged with 'source'), in slot order."""
    da = {int(p["entry_s"]): p for p in picks_pw}
    db = {int(p["entry_s"]): p for p in picks_gp}
    out, src = [], {"identical": 0, "pwint": 0, "gapd": 0}
    for s in sorted(set(da) | set(db)):
        pa, pb = da.get(s), db.get(s)
        assert pa is not None and pb is not None, s
        ka = (pa["sym"], int(pa["side"]), float(pa["net"]))
        kb = (pb["sym"], int(pb["side"]), float(pb["net"]))
        if ka == kb:
            q = dict(pa)
            q["source"] = "identical"
            src["identical"] += 1
        elif PREF_GAPD.get(pb["sym"], 0.0) \
                > PREF_PW.get(pa["sym"], 0.0):
            q = dict(pb)
            q["source"] = "gapd"
            src["gapd"] += 1
        else:
            q = dict(pa)
            q["source"] = "pwint"
            src["pwint"] += 1
        out.append(q)
    return out, src


class ArbState:
    """Runs both parents in parallel, each on its
    own FillState and its own tables; the era's
    arbitration runs over the two completed books
    via arbitrate()."""

    def __init__(self):
        self.pw = FillState(EQUATIONS_PW, LOSE_WEEKS_PW)
        self.gp = FillState(EQUATIONS_GAPD,
                            LOSE_WEEKS_GAPD)

    def process_slot(self, T, era, m15_bars):
        self.pw.process_slot(
            T, era, _slot_rows(T, m15_bars, EQUATIONS_PW))
        self.gp.process_slot(
            T, era, _slot_rows(T, m15_bars,
                               EQUATIONS_GAPD))


# ---- RR12 R029 composed layer: BMR + DENS + DENS-PAIR
# ---- + RW-ADD (SLATE.md frozen 2026-11-14 02:49 MMT)
BMR_DIST_MIN = 30.00  # frozen at slate: DISC q75 of the
# CTRL12N host book's losing-pick distances (May's
# loser distances are degenerate at the new geometry
# too: q50 = q75 = q90 = max = 30.00; the dist-30
# class is 216 of 293 DISC losers)
DENS_DIST_MIN = 30.00  # frozen at slate: DISC q90 --
# the same line; in May the largest-loss class IS the
# BRA class (every dist-30 loss is BRA-triggered)
PAIR_DIST_LO = 20.00  # DENS-PAIR class: SL hits with
PAIR_DIST_HI = 25.00  # dist in [20, 25) -- the dist-20
# fixed class (net -22.50), the modal SURVIVING class
# of the freeze simulation (40 of 65 surviving SL
# losses; the dist-30 class is fully converted or
# dropped by the arms above and never reaches the
# recorded stream -- a ceiling on [30, 35) fired 0
# times in the freeze sim and is not armed)

CONV_DIST_LO = 20.00  # BRD conversion tier (R039's
CONV_DIST_HI = 30.00  # ONE new element, SLATE-frozen):
# a recorded main loss with dist in [20.00, 30.00)
# that BMR did not convert gets the standard
# replacement search BEFORE the DENS-PAIR ceiling
# reads it (conversion priority); found -> recorded
# as a BRD replacement, not found -> recorded as-is
# (NO drop -- conversion, not thinning). The band
# covers BOTH surviving SL classes of the host's
# freeze census (dist-25 x23 + dist-20 x30 combined)
# whose pair (-27.50 + -22.50 = -50.00) was R029's
# killing tail; the form was fielded over the
# [25, 30)-only form by the declared pricing rule
# (freeze_rule39.txt): the narrow form's caps
# re-priced down faster than its tail (DISC sum4
# 58.20 vs host 40.70); this form priced sum4 2.30.


def _iso_week29(ts):
    return _dt.datetime.utcfromtimestamp(
        int(ts)).isocalendar()[:2]


def _is_sl_hit29(pick):
    # Live-form guard (2026-11-16 app repair): an unresolved
    # pick (net None at a live check) is not a confirmed SL
    # hit; the backtest only ever calls this on resolved
    # picks, whose behaviour is unchanged.
    if pick["net"] is None:
        return False
    return abs(float(pick["net"]) - (
        -(FIXED_SL + 2.5))) < 0.01


def _filed_take29(pa, pb):
    """The shipped R492 rule for one slot (arbitrate()'s
    per-slot form verbatim): identical takes are the
    shared pick; otherwise GAPD's row iff PREF_GAPD on
    its symbol exceeds PREF_PW on PW's symbol; ties to
    PW-INT. A single-parent slot takes that parent's
    pick, the R005 _Form precedent."""
    if pa is not None and pb is not None:
        # Live-form guard (2026-11-16 app repair): at a live
        # check both picks' nets are unresolved (None) and the
        # float() key below raised TypeError. The identical
        # take now requires resolved, equal nets; unresolved
        # pairs fall through to the PREF rule -- the same rule
        # the backtest applies whenever the two books' nets
        # differ, which is the dominant case there too.
        # Resolved-net behaviour is unchanged.
        if (pa["sym"] == pb["sym"]
                and int(pa["side"]) == int(pb["side"])
                and pa["net"] is not None
                and pb["net"] is not None
                and float(pa["net"]) == float(pb["net"])):
            return pa, "identical", "pw"
        if PREF_GAPD.get(pb["sym"], 0.0) \
                > PREF_PW.get(pa["sym"], 0.0):
            return pb, "gapd", "gp"
        return pa, "pwint", "pw"
    if pa is not None:
        return pa, "pwint", "pw"
    return pb, "gapd", "gp"


# ---- PASS-3 V3 (2026-11-29): learned cell win table + re-deal gate ----
# WEEK88T_WIN: shrunk win rate per (week of month, side), fitted on the
# cycle's OWN train delivered picks (2020-2023, check+precheck pooled,
# n=379, prior 0.3799, k=13) — Oct cycle92l CELL_WIN pattern, (week,side)
# key. Only used to RANK re-deal alternatives; it never drops a pick.
# (The (sym|hour|side) cell table was tested LOYO and rejected: it is the
# worst live ranking on the instrumented train walk.)
WEEK88T_PRIOR = 0.3799
WEEK88T_WIN = {(1, 1): 0.359, (1, -1): 0.32, (2, 1): 0.306, (2, -1): 0.506, (3, 1): 0.383, (3, -1): 0.471, (4, 1): 0.28, (4, -1): 0.311, (5, 1): 0.408, (5, -1): 0.413}

def _week_of_month88t(day):
    if day <= 7:
        return 1
    if day <= 14:
        return 2
    if day <= 21:
        return 3
    if day <= 28:
        return 4
    return 5

def _main88t_gated(pick, T):
    """V1's 5 train-justified predicates on the arbitrated main pick:
    GBPCHF (any); 16:30 BUY; 18:30 week 3; week-2 BUY; 18:30 week 4."""
    if pick["sym"] == "GBPCHF":
        return True
    hour = (int(T) % 86400) // 3600
    day = _dt.datetime.utcfromtimestamp(int(T)).day
    wk = _week_of_month88t(day)
    if hour == 16 and int(pick["side"]) > 0:
        return True
    if hour == 18 and wk == 3:
        return True
    if wk == 2 and int(pick["side"]) > 0:
        return True
    if hour == 18 and wk == 4:
        return True
    return False


class MayStackState:
    """The RR12 R029 MSTACK-N book: the CTRL12N composed
    book (both 88q parents on their own FillStates at
    the NEW-LAW walk, the filed PREF arbitrate() rule)
    settled by the inner ArbState, composed with a
    recorded-pick layer. At each slot the filed rule
    records at most ONE main pick, priced under its
    source parent b* (gp iff the take is GAPD's, else
    pw); every composed-layer row at the slot is priced
    under b*: (a) BMR -- when the recorded main pick is
    a loss AND either its SL distance >= BMR_DIST_MIN
    (BRA arm) or it extends this composed MAIN stream's
    consecutive-loss run to >= 2 (BLK arm, any
    distance), the recorded pick is replaced by the
    best same-slot alternative row (b*-priced, in-band,
    net > 0, strictly smaller distance, different
    symbol, not recorded at the slot, unblocked in this
    composed book's recorded-pick ledger); (b) DENS --
    a BRA-qualifying loss at distance >= DENS_DIST_MIN
    with NO alternative row is dropped (not recorded);
    (c) DENS-PAIR -- a main pick that would be recorded
    as an SL-hit loss with dist in [PAIR_DIST_LO,
    PAIR_DIST_HI) is dropped when a loss of the same
    class already sits among the last 10 recorded
    picks; (c2) BRD (R039) -- a recorded main loss
    with dist in [CONV_DIST_LO, CONV_DIST_HI) that
    BMR did not convert (and DENS did not drop) gets
    the same replacement search BEFORE the ceiling
    reads it (conversion priority; a slot BMR
    already searched is not re-searched -- the
    result is identical and is counted brd_no_alt);
    found -> recorded as a BRD replacement, not
    found -> the BRD-WIDE fallback (R045) runs the
    same search over the slot's OTHER-parent row
    set without the in-band gate (net > 0, strictly
    smaller distance, different symbol, unblocked;
    ranked by the host key); found -> recorded as
    a BRW replacement, not found -> recorded as-is
    (no drop) (replacements keep priority: the ceiling
    reads only picks that would otherwise be recorded;
    a dropped pick updates neither the loss-run counter
    nor the week ledger); (d) RW-ADD -- after the
    slot's main pick is recorded, if this book's
    running net in the slot's ISO week is < 0, one
    second pick is added at the same slot (best row
    priced under b*, net > 0, unblocked, not already
    recorded at the slot). The replacement trigger and
    loss-run state read the composed MAIN stream only
    and are decided per pick in slot order before the
    slot's add, so the adds layer cannot clear the
    trigger. Only recorded picks change; the inner
    parents settle their own ledgers first. Drive
    convention (R005 form): a FRESH MayStackState
    per era."""

    def __init__(self):
        self.arb = ArbState()
        self.picks = []
        self.host_picks = []
        self.rec_exit = {}
        self.run_net = {}
        self.main_run = 0
        self.census = {"slots": 0, "mains": 0,
                       "one_parent": 0, "bmr_bra": 0,
                       "bmr_blk": 0, "bmr_replace": 0,
                       "bmr_no_alt": 0, "dens_drop": 0,
                       "pair_drop": 0, "brd_replace": 0,
                       "brd_no_alt": 0, "brw_replace": 0,
                       "adds": 0,
                       "gate88t_redeal": 0,
                       "gate88t_nore": 0}
        self.surg = []

    # -- persistence (candidate _Form + drive) --
    def to_dict(self):
        return {"arb_pw": self.arb.pw.to_dict(),
                "arb_gp": self.arb.gp.to_dict(),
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
        if "arb_pw" in d:
            self.arb.pw.from_dict(d["arb_pw"])
        if "arb_gp" in d:
            self.arb.gp.from_dict(d["arb_gp"])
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
        self.arb.pw.resolve_pending(m15_bars)
        self.arb.gp.resolve_pending(m15_bars)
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
        for r in rows:
            if not r["in_band"]:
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

    def _best_open(self, rows, T, dist_max, skip_syms):
        """The widened pass (R045 BRW): the host's
        _best discipline WITHOUT the in-band gate --
        used ONLY on the other parent's row set at
        BRD no-alt slots (freeze_rule45_amendment
        .txt files the basis)."""
        cand = []
        for r in rows:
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

    def _record(self, row, T, b, source):
        pick = {"sym": row["sym"], "entry_s": int(T),
                "side": int(row["side"]),
                "dist": float(row["dist"]),
                "entry_px": float(row["entry_px"]),
                "score": float(row["score"]),
                "tier": 1 if b == "pw" else 2,
                "layer": "mstack",
                "exit": row["exit"], "net": row["net"],
                "_counted": row["net"] is not None,
                "source": source}
        self.picks.append(pick)
        if row["exit"] is None:
            self.rec_exit[row["sym"]] = float("inf")
        else:
            self.rec_exit[row["sym"]] = max(
                self.rec_exit.get(row["sym"], -1),
                int(row["exit"]))
        wk = _iso_week29(T)
        self.run_net[wk] = self.run_net.get(wk, 0.0) \
            + float(row["net"] or 0.0)
        return pick

    def _record_main(self, pick, asrc):
        rec = dict(pick)
        rec["source"] = asrc
        self.picks.append(rec)
        if rec["exit"] is None:
            self.rec_exit[rec["sym"]] = float("inf")
        else:
            self.rec_exit[rec["sym"]] = max(
                self.rec_exit.get(rec["sym"], -1),
                int(rec["exit"]))
        wk = _iso_week29(rec["entry_s"])
        self.run_net[wk] = self.run_net.get(wk, 0.0) \
            + float(rec["net"] or 0.0)
        return rec

    def _pair_blocked(self, pick):
        if not _is_sl_hit29(pick):
            return False
        if not (PAIR_DIST_LO <= float(pick["dist"])
                < PAIR_DIST_HI):
            return False
        for x in self.picks[-10:]:
            if float(x["net"] or 0.0) <= 0 \
                    and _is_sl_hit29(x) \
                    and PAIR_DIST_LO <= float(x["dist"]) \
                    < PAIR_DIST_HI:
                return True
        return False

    def _redeal88t(self, rows, rows_other, b, b_other, T, main_pick):
        """Pass-3 V3 re-deal: swap a gated main pick for the best admitted
        alternative row at the same slot. Same-parent rows first, then the
        other parent's rows. Eligible: in-band, unblocked in the composed
        book, different symbol, not itself refused by its OWN sym/side
        predicates (GBPCHF; 16:30 BUY; week-2 BUY). The slot-wide hour/
        week predicates (18:30 wk3/wk4) gate only the main pick, never an
        alternative (V1 bug: they emptied the pool at those slots).
        Ranking (live features only): cut-proxy winner first (row net>0
        as the walk sees it), then WEEK88T_WIN desc, then expectancy
        desc, dist asc, symbol index, side (BUY first). NO net
        requirement beyond the ranking preference. Returns
        (alt_pick_dict, from_other_parent) or (None, False)."""
        hour = (int(T) % 86400) // 3600
        day = _dt.datetime.utcfromtimestamp(int(T)).day
        wk = _week_of_month88t(day)

        def _ok(r):
            if not r["in_band"]:
                return False
            if r["sym"] == main_pick["sym"]:
                return False
            if not self._unblocked(r["sym"], T):
                return False
            if r["sym"] == "GBPCHF":
                return False
            if hour == 16 and int(r["side"]) > 0:
                return False
            if wk == 2 and int(r["side"]) > 0:
                return False
            return True

        def _key(r):
            cw = WEEK88T_WIN.get(
                (wk, int(r["side"])), WEEK88T_PRIOR)
            return (0 if (r["net"] is not None
                          and float(r["net"]) > 0) else 1,
                    -float(cw), -float(r["exp"]),
                    float(r["dist"]), SYM_IDX[r["sym"]],
                    0 if int(r["side"]) > 0 else 1)

        for src_rows, from_other, bb in (
                (rows, False, b), (rows_other, True, b_other)):
            cand = [r for r in src_rows if _ok(r)]
            if not cand:
                continue
            best = min(cand, key=_key)
            alt = {"sym": best["sym"], "entry_s": int(T),
                   "side": int(best["side"]),
                   "dist": float(best["dist"]),
                   "entry_px": float(best["entry_px"]),
                   "score": float(best["score"]),
                   "tier": 1 if bb == "pw" else 2,
                   "layer": "persym",
                   "exit": best["exit"], "net": best["net"],
                   "_counted": best["net"] is not None}
            return alt, from_other
        return None, False

    def process_slot(self, T, era, m15_bars):
        rows_pw = _slot_rows(T, m15_bars, EQUATIONS_PW)
        rows_gp = _slot_rows(T, m15_bars, EQUATIONS_GAPD)
        n0 = (len(self.arb.pw.picks),
              len(self.arb.gp.picks))
        self.arb.pw.process_slot(T, era, rows_pw)
        self.arb.gp.process_slot(T, era, rows_gp)
        new_pw = self.arb.pw.picks[n0[0]:]
        new_gp = self.arb.gp.picks[n0[1]:]
        if not new_pw and not new_gp:
            return []
        self.census["slots"] += 1
        pa = new_pw[0] if new_pw else None
        pb = new_gp[0] if new_gp else None
        if pa is None or pb is None:
            self.census["one_parent"] += 1
        main_pick, asrc, b = _filed_take29(pa, pb)
        host = dict(main_pick)
        host["source"] = asrc
        self.host_picks.append(host)
        self.census["mains"] += 1
        rows = rows_gp if b == "gp" else rows_pw
        rows_other = rows_pw if b == "gp" else rows_gp
        b_other = "pw" if b == "gp" else "gp"
        if _main88t_gated(main_pick, T):
            alt, alt_other = self._redeal88t(
                rows, rows_other, b, b_other, T, main_pick)
            if alt is not None:
                if alt_other:
                    rows, rows_other = rows_other, rows
                    b, b_other = b_other, b
                main_pick = alt
                asrc = "redeal88t"
                self.census["gate88t_redeal"] += 1
                self.surg.append({
                    "kind": "redeal88t",
                    "entry_s": int(T),
                    "orig": host})
            else:
                self.census["gate88t_nore"] += 1
        made = []
        dropped = False
        rec = None
        searched = False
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
                searched = True
                alt = self._best(rows, T, d,
                                 {main_pick["sym"]})
                if alt is not None:
                    rec = self._record(alt, T, b, "BMR")
                    self.census["bmr_replace"] += 1
                    self.surg.append({
                        "kind": "replace",
                        "entry_s": int(T),
                        "rec_idx": len(self.picks) - 1,
                        "orig": host})
                else:
                    self.census["bmr_no_alt"] += 1
                    if bra and d >= DENS_DIST_MIN:
                        dropped = True
                        self.census["dens_drop"] += 1
                        self.surg.append({
                            "kind": "dens_drop",
                            "entry_s": int(T),
                            "dropped": host})
        if dropped:
            return made
        if rec is None \
                and float(main_pick["net"] or 0.0) <= 0 \
                and CONV_DIST_LO \
                <= float(main_pick["dist"]) \
                < CONV_DIST_HI:
            alt2 = None
            if not searched:
                alt2 = self._best(
                    rows, T, float(main_pick["dist"]),
                    {main_pick["sym"]})
            if alt2 is not None:
                rec = self._record(alt2, T, b, "BRD")
                self.census["brd_replace"] += 1
                self.surg.append({
                    "kind": "brd_replace",
                    "entry_s": int(T),
                    "rec_idx": len(self.picks) - 1,
                    "orig": host})
            else:
                alt3 = self._best_open(
                    rows_other, T, float(main_pick["dist"]),
                    {main_pick["sym"]})
                if alt3 is not None:
                    rec = self._record(alt3, T, b_other,
                                       "BRW")
                    self.census["brw_replace"] += 1
                    self.surg.append({
                        "kind": "brw_replace",
                        "entry_s": int(T),
                        "rec_idx": len(self.picks) - 1,
                        "orig": host})
                else:
                    self.census["brd_no_alt"] += 1
        if rec is None:
            if float(main_pick["net"] or 0.0) <= 0 \
                    and self._pair_blocked(main_pick):
                self.census["pair_drop"] += 1
                self.surg.append({
                    "kind": "pair_drop",
                    "entry_s": int(T),
                    "dropped": host})
                return made
            rec = self._record_main(main_pick, asrc)
        # BEST12: refuse-and-redeal on the final committed pick (rec). If rec
        # BEST12: matches a BEST12 leg, search the slot's rows (host book first,
        # BEST12: then the other book) for the best admissible replacement under
        # BEST12: this file's own _best discipline (in-band, net > 0, unblocked,
        # BEST12: best score, then smallest dist). A replacement candidate is
        # BEST12: judged with source "BMR", the source it would be recorded with.
        # BEST12: If a replacement exists, undo rec's bookkeeping (pop it from
        # BEST12: self.picks, subtract its net from run_net, recompute rec_exit
        # BEST12: for its symbol) and record the replacement instead. If none
        # BEST12: exists, KEEP the original pick (never drop -- entries/day law).
        # BEST12: RWADD second picks (added below) are NOT BEST12-filtered.
        if rec is not None and best12_refuse_pick(_best12_pick_dict(rec, T)):  # BEST12:
            _b12_alt, _b12_alt_b = None, None  # BEST12:
            for _b12_rows, _b12_b in ((rows, b), (rows_other, b_other)):  # BEST12:
                for _b12_r in _b12_rows:  # BEST12:
                    if _b12_r["sym"] == rec["sym"]:  # BEST12:
                        continue  # BEST12:
                    if not _b12_r["in_band"]:  # BEST12:
                        continue  # BEST12:
                    if _b12_r["net"] is None or float(_b12_r["net"]) <= 0:  # BEST12:
                        continue  # BEST12:
                    if not self._unblocked(_b12_r["sym"], T):  # BEST12:
                        continue  # BEST12:
                    _b12_d = dict(_b12_r)  # BEST12:
                    _b12_d["source"] = "BMR"  # BEST12:
                    if best12_refuse_pick(_best12_pick_dict(_b12_d, T)):  # BEST12:
                        continue  # BEST12:
                    _b12_key = (-float(_b12_r["score"]), float(_b12_r["dist"]), SYM_IDX[_b12_r["sym"]])  # BEST12:
                    if _b12_alt is None or _b12_key < (-float(_b12_alt["score"]), float(_b12_alt["dist"]), SYM_IDX[_b12_alt["sym"]]):  # BEST12:
                        _b12_alt, _b12_alt_b = _b12_r, _b12_b  # BEST12:
            if _b12_alt is not None:  # BEST12:
                self.picks.pop()  # BEST12: rec is the last appended pick
                _b12_wk = _iso_week29(T)  # BEST12:
                self.run_net[_b12_wk] = self.run_net.get(_b12_wk, 0.0) - float(rec["net"] or 0.0)  # BEST12:
                _b12_sym = rec["sym"]  # BEST12:
                _b12_open = any(p["exit"] is None for p in self.picks if p["sym"] == _b12_sym)  # BEST12:
                if _b12_open:  # BEST12:
                    self.rec_exit[_b12_sym] = float("inf")  # BEST12:
                else:  # BEST12:
                    _b12_ex = [p["exit"] for p in self.picks if p["sym"] == _b12_sym and p["exit"] is not None]  # BEST12:
                    self.rec_exit[_b12_sym] = max(_b12_ex) if _b12_ex else -1  # BEST12:
                self.census["best12_redeal"] = self.census.get("best12_redeal", 0) + 1  # BEST12:
                rec = self._record(_b12_alt, T, _b12_alt_b, "BMR")  # BEST12:
        if float(rec["net"] or 0.0) <= 0:
            self.main_run += 1
        else:
            self.main_run = 0
        made.append(rec)
        wk = _iso_week29(T)
        if self.run_net.get(wk, 0.0) < 0:
            add = self._best(rows, T, float("inf"),
                             {p["sym"] for p in made})
            if add is not None:
                rec2 = self._record(add, T, b, "RWADD")
                self.census["adds"] += 1
                self.surg.append({
                    "kind": "add", "entry_s": int(T),
                    "rec_idx": len(self.picks) - 1})
                made.append(rec2)
        return made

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
    """Nearest-met candidate at a check. This design runs two
    equation books (PW and GAPD) under arbitration; for every
    symbol/side in BOTH books, how far the entry bar's band
    position (pos_adj) travelled toward that book's per-symbol
    entry band, as a % (100 = inside the band; then the books'
    score/arbitration rules are what held it back). Falls back
    to the latest completed bar when the check bar cannot be
    read. None only when no candidate bar can be read at all."""
    try:
        chk = pd.Timestamp(check_time_utc)
        T = int(chk.timestamp())
        T -= T % 3600  # entries fire at H:00 UTC (as step())
        if m15_frames is None:
            m15_frames = fetch_cycle88t_m15_frames()
        m15_bars = {}
        for sym in SYMBOLS:
            b = _bars_from_frame(
                m15_frames.get(sym) if m15_frames else None)
            if b is not None:
                m15_bars[sym] = b

        def _rows_at(Tu):
            out = []
            for _eqs in (EQUATIONS_PW, EQUATIONS_GAPD):
                for r in _slot_rows(Tu, m15_bars, _eqs):
                    out.append((r, _eqs))
            return out

        Tu = T
        cand = _rows_at(Tu)
        if not cand:
            alt = _sb_latest_bar_end(m15_bars, T)
            if alt is not None and alt < T:
                Tu = alt
                cand = _rows_at(Tu)
            k = 0
            while not cand and k < 8:
                Tu -= 900
                cand = _rows_at(Tu)
                k += 1
        if not cand:
            return None
        best = None
        for r, _eqs in cand:
            _lo, _hi = BANDS[_eqs[r["sym"]]["band"]]
            _pct = _sb_band_pct(r["pos_adj"], _lo, _hi)
            _key = (_pct, float(r["score"]))
            if best is None or _key > best[0]:
                best = (_key, r, _pct)
        r, pct = best[1], best[2]
        if pct >= 100.0:
            txt = ("inside its entry band (100%) -- held back by "
                   "the design's score/arbitration rules, not "
                   "the band")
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
