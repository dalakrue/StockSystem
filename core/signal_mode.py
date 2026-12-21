"""Live-signal router -- the 12 standing monthly systems ONLY.

2026-10-22 purge (user order): every older cycle system was removed
from this router, the UI selector and the panel renderers. The only
selectable systems are the 12 Program-4 standing winners, one per
month: Jan C60-03, Feb C85-23, Mar C86-24, Apr C87-24, May C88-03,
Jun C89-21, Jul C78-34, Aug C67-04, Sep C91-15, Oct C92-24,
Nov C93-24, Dec C94-23. Each winner module delegates internally to
its frozen incumbent engine (kept in core/ as internal code, NOT
selectable). The trading universe grew from 20 to 29 symbols on
2026-10-27 (see the 29-symbol note below).

2026-10-25 addition (user waiver order): two SECOND-BEST systems
are selectable alongside the standing winners -- Sep cycle287
(BRIEF18 C287 stack) and Dec cycle274 (BRIEF18 C274 stack). Each
is its month's recorded second-best challenger, integrated under
the user's explicit waiver of the chain-floor and DSR terms (the
only battery terms they failed). They are NEVER month defaults:
MONTH_SYSTEMS and the panels' month default are unchanged, and
the live signal crons do not use them. (February's H485_veto was
in the same waiver order but is NOT integrated: its recorded
ledger is a subset of the control walk and cannot be reproduced
by a stateless app panel -- see
FIX_NOTES_20261025_WAIVER_INTEGRATION.md.)

2026-10-26 changes (user order; see FIX_NOTES_20261026_COMBINED_
NDIV3.md): (1) SYSTEM_BEST_N now holds each month's Best N
DIVIDED BY 3 (the values from the user's verified 2026-10-25
div3 prediction simulation); the original full values are kept
in SYSTEM_BEST_N_FULL. (2) A combined best + second-best API,
evaluate_combined_entries(): at any check time the month's BEST
cycle has priority, and the month's SECOND-BEST cycle is
evaluated and shown ONLY when the best cycle produces NO entry
at that check time. MONTH_SYSTEMS defaults and every incumbent
evaluator/selector are unchanged; October's internal C155
dual-pick is untouched.

2026-10-27 changes (user order; 29-symbol build, see
work_29load/BUILD_RESULT.md): the Twelve Data universe grew
from 20 to 29 symbols (the 8 NEW8 FX crosses + DXY), and the
NEW8 layer installs landed behind exact app replay: May best
cycle88n (C88-03 + Round-4 E07 design; May's second becomes
cycle88), June best cycle89n (C89-21 + Plan-B P07; second
becomes cycle89), September best cycle91n (C91-15 + Round-2
D26 then Plan-B P07; second stays cycle287), November best
cycle93n (cycle93b + Plan B-4 partner C16; second becomes
cycle93b, replacing cycle93), October second cycle92e
(Round-4 E07 standalone), August second cycle67p (Plan-B
P07 standalone). February and April are HELD BY USER ORDER:
their NEW8 layers use the dollar index feed, which the
user will fix himself -- February stays cycle85 best-only
and April stays cycle87b/cycle87 exactly as shipped.

2026-11-06 change (user order; path-fix programme Rounds
17-24 update): SECOND-BEST REMOVED ENTIRELY. The
MONTH_SECOND_BEST registry is deleted, the combined
fallback in evaluate_combined_entries() is gone (the
function keeps its name/signature and now always returns
the month's BEST selection, source 'BEST'), and
month_combined_info() returns (best, None). The app is
best-only: the 12 MONTH_SYSTEMS cycles are the only live
signal systems. No cycle installs in this update: of the
programme's standing forms only June's (R20 C08) reached
VALIDATED, and it is not live-installable without
approximation (its candidate surface is a research-lane
stream with no live app generator) -- June stays on
cycle89q; all other months keep their current cycles.
"""
from __future__ import annotations

import pandas as pd

SYSTEM_CYCLE60 = "cycle60"   # C60-03 -- January system
SYSTEM_CYCLE85 = "cycle85"   # C85-23 -- February system
SYSTEM_CYCLE85B = "cycle85b"   # C85-23 + C96-N082 + BRIEF22 C19 -- February IMPROVED system (2026-10-27 update)
SYSTEM_CYCLE86 = "cycle86"   # C86-24 -- March system
SYSTEM_CYCLE86B = "cycle86b"   # C86-24 + BRIEF22 C01 veto -- March IMPROVED system (2026-10-27 update)
SYSTEM_CYCLE87 = "cycle87"   # C87-24 -- April system
SYSTEM_CYCLE88 = "cycle88"   # C88-03 -- May system
SYSTEM_CYCLE89 = "cycle89"   # C89-21 -- June system
SYSTEM_CYCLE78 = "cycle78"   # C78-34 -- July system
SYSTEM_CYCLE78D = "cycle78d"   # R2 Jul D3 (pruned cycle78 + PLANB cand1 C18 fills + B04 cascade fills) -- July IMPROVED system (2026-10-30 install; over cycle78)
SYSTEM_CYCLE78E = "cycle78e"   # Plan E Jul E09 (78d stream + CONS3 consensus fills over 20 pool walks in 9 families + CCAP 100 symbol-day cap) -- July IMPROVED system (2026-11-01 install, validate-and-replace order; VALIDATED IMPROVE, see work_r5_20cyc/results/jul_planE_FINAL_VALIDATION.md)
SYSTEM_CYCLE78F = "cycle78f"   # RR 1:1 R18C08 (78e stream + exposure-skip 6% + 12h currency loss-cooldown, cap 1xTP) -- July IMPROVED system (2026-11-06 install, user order; VALIDATED under the LOWERED STANDARD, record work_rr1_lowered_validate/results/jul_R18C08_VALIDATION.md)
SYSTEM_CYCLE78G = "cycle78g"   # RR 1:1 NEW-COMBO R2 C04 (78e panel surface, KW base = R18C14 winner set + partner2u/admG unions + trx25/celxS excisions + lockout -60 + exposure-skip 5.8%, cap 1xTP) -- July IMPROVED system (2026-11-06 install, user order; VALIDATED under the LOWERED STANDARD, record work_rr1_newcombo_r2/validate/jul/VALIDATION.md)
# RR 1:1 chain R18C07, VALIDATED at the FULL STANDARD
# (2026-11-07 best-validated install; sizing arm
# re-graded under the 2026-11-07 live-rules sizing law)
SYSTEM_CYCLE78H = "cycle78h"
SYSTEM_CYCLE78I = "cycle78i"   # M5 validation series M5R71A01 MP-ALWAYS equation (sMC fill + unconditional second pick) -- July install (2026-11-11, user order; written from the validated design, not checked; check triple 21:30/23:30/00:30 MMT = (15, 17, 18) UTC)
SYSTEM_CYCLE78J = "cycle78j"   # R440-WDIV-PROT governed wide-divergence + protection-clause equation -- July install (2026-11-13, user order; NOT VALIDATED — Round 4 campaign champion R440-WDIV-PROT; live replay verified IDENTICAL (AUDIT 138 picks / 93 wins / +507.06); blocker: screen 4 wins short (93-win ceiling); check triple 21:30/23:30/00:30 MMT = (15, 17, 18) UTC)
SYSTEM_CYCLE78K = "cycle78k"   # RR12 JSTACK-N2 (RR 1:2 campaign R041, VALIDATED) -- July install (2026-11-14, user order; AUDIT 138 picks / 97.83% / +3,809.09; sizing N 103 carried from 78j; check triple 21:30/23:30/00:30 MMT = (15, 17, 18) UTC unchanged)
SYSTEM_CYCLE78L = "cycle78l"   # RR13 JSTACK-F15 (RR 1:3 campaign R142, VALIDATED) -- July install (2026-11-15, user order; AUDIT 138 picks / 97.10% / +4,788.50; sizing N 103 carried from 78k; check triple 21:30/23:30/00:30 MMT = (15, 17, 18) UTC unchanged)
SYSTEM_CYCLE78M = "cycle78m"   # EXT35 JSTACK-F10 (Ext-3 R156, VALIDATED) -- July install (2026-11-16, user order; AUDIT 138 picks / 97.10% / +3,570.90; sizing N 103 carried from 78l; check triple 21:30/23:30/00:30 MMT = (15, 17, 18) UTC unchanged)
SYSTEM_CYCLE78V = "cycle78v"   # July COMBINED main (user order 2026-12-05 11:37 MMT): ONE main cycle holding THREE sub-cycles, one per check time, NOT mixed -- 21:30 MMT (15) -> cycle78v_15 (rounds_jul15 r1_Ks10; DISC 81.82% / +1,985.5 live, UNSEEN 50.75% / +411.9 live; filed DISC 83.33% / +1,998.5, UNSEEN 52.24% / +467.5 do not reproduce, flagged), 23:30 MMT (17) -> cycle78v_17 (rounds_jul17 r10c02_child; DISC 57.58% / +757.0, UNSEEN 52.24% / +760.3 live; filed UNSEEN net +731.9 does not reproduce, flagged), 00:30 MMT (18) -> cycle78v_18 (rounds_jul18 r67c09_child; DISC 57.58% / +1,131.0, UNSEEN 67.16% / +1,343.1); each sub-cycle has its own fitted tables, own walk ledger and own open-trade lock; fixed TP 90 / SL 30 RR 1:3 everywhere
SYSTEM_CYCLE67 = "cycle67"   # C67-04 -- August system
SYSTEM_CYCLE67Q = "cycle67q"   # RR 1:1 R20C08 (67 stream; exposure-skip 6% + hour-1 excision + windowed week repair) -- August COMPOSITION install (2026-11-06, user order; NEAREST -- blocked by 4-check form + office rows + 20_dsr)
SYSTEM_CYCLE67R = "cycle67r"   # M5 validation series M5R97A04 mined equation (DISC-fitted cell fill, WDIV first pick + STAB second pick) -- August install (2026-11-11, user order; written from the validated design, not checked; check triple 07:30/22:30/23:30 MMT = (1, 16, 17) UTC)
SYSTEM_CYCLE67S = "cycle67s"   # FIXONLY fixed-exit repair of the 67r stream -- August install (2026-11-13, user order; VALIDATED (middle standard, family-scoped, FIX lineage), Round 3 campaign R3-057 champion; live replay verified EXACT on this machine (DISC 781 picks / 588 wins / +5,194.80; AUDIT 213 picks / 152 wins / +954.40; combined DD 257.50); check triple 07:30/22:30/23:30 MMT = (1, 16, 17) UTC)
SYSTEM_CYCLE67T = "cycle67t"   # RR12 WSTACK-N3 (RR 1:2 campaign R047, VALIDATED) -- August install (2026-11-14, user order; AUDIT 219 picks / 96.35% / +6,240.66; sizing N 121 carried from 67s; check triple 07:30/22:30/23:30 MMT = (1, 16, 17) UTC unchanged)
SYSTEM_CYCLE67U = "cycle67u"   # RR13 WSTACK-F60 (RR 1:3 campaign R143, VALIDATED) -- August install (2026-11-15, user order; AUDIT 212 picks / 87.74% / +10,363.50; sizing N 121 carried from 67t; check triple 07:30/22:30/23:30 MMT = (1, 16, 17) UTC unchanged)
SYSTEM_CYCLE67W = "cycle67w"   # EXT35 WSTACK-D15-F40 (Ext-5 R253, VALIDATED) -- August install (2026-11-16, user order; AUDIT 209 picks / 87.08% / +9,975.60; sizing N 121 carried from 67u; check triple 07:30/22:30/23:30 MMT = (1, 16, 17) UTC unchanged)
SYSTEM_CYCLE67V = "cycle67v"   # August COMBINED main (user order 2026-12-05 11:37 MMT): ONE main cycle holding THREE sub-cycles, one per check time, NOT mixed -- 07:30 MMT (1) -> cycle67v_01 (rounds_aug01 r19c04_child; DISC 98.04% / +2,628.0 live, UNSEEN 55.56% / +704.0; filed DISC net +2,554.0 does not reproduce, flagged), 22:30 MMT (16) -> cycle67v_16 (phase12d 12d_r30 flip dir_posq_wday BUY-9-1; DISC 77.27% / +1,966.0, UNSEEN 65.15% / +934.1; bar replay win% exact, DISC net +1,958.5 / UNSEEN net +935.1 live -- cap nets differ, flagged; install 2026-12-06 engine-rules job), 23:30 MMT (17) -> cycle67v_17 (rounds_aug17 r82c10_child; DISC 60.61% / +929.0, UNSEEN 53.03% / +291.7); each sub-cycle has its own fitted tables, own walk ledger and own open-trade lock; fixed TP 90 / SL 30 RR 1:3 everywhere
SYSTEM_CYCLE67Y = "cycle67y"   # August main (user order 2026-12-17 ~10:42 MMT): Aug50B Round 50 elite design, ONE cycle all three check times 07:30/22:30/23:30 MMT = (1, 16, 17) UTC, 20 broker symbols, score 40 candidates (blend of deep26 k=0.3 / base8 k=3.0 / deep26 k=0.5 FIT memory), 156 overlay layers, same-symbol-day + dup3 check rule, TP99/SL33 RR 1:3, 48h cap; measured DISC 78.38% (203/259), UNSEEN Aug 2025 85.71% (54/63) -- new target UNSEEN>=85% + MC pass MET, original >=90% NOT met (3 wins short), pooled 2-loss 6.10% MC PASS p=0.0000, UNSEEN-only 2-loss 55.56% (MC p=0.9656 plainly bad, pooled pass dilution-assisted); overfit HIGH, CUR Aug 2026 23/63 net -332.7 weak out-of-sample -- installed on explicit user order after warnings; app re-walk proof install_aug50b_r50_20261217/ (451/451 picks); replaces cycle67v combined August main (67v sub-cycles kept in repo, routing replaced)
SYSTEM_CYCLE91 = "cycle91"   # C91-15 -- September system
SYSTEM_CYCLE92 = "cycle92"   # C92-24 -- October system
SYSTEM_CYCLE93 = "cycle93"   # C93-24 -- November system
SYSTEM_CYCLE94 = "cycle94"   # C94-23 -- December system

# Second-best systems (2026-10-25, integrated under the user's
# chain+DSR waiver; selectable alternatives, never month defaults).
SYSTEM_CYCLE287 = "cycle287"   # C287 stack -- September SECOND-BEST system
SYSTEM_CYCLE274 = "cycle274"   # C274 stack -- December SECOND-BEST system
SYSTEM_CYCLE93B = "cycle93b"   # BRIEF21 C20a -- November IMPROVED system
SYSTEM_CYCLE94B = "cycle94b"   # BRIEF21 C20a -- December IMPROVED system
SYSTEM_CYCLE60B = "cycle60b"   # BRIEF23 C20_STACK -- January IMPROVED system
SYSTEM_CYCLE60C = "cycle60c"
SYSTEM_CYCLE60D = "cycle60d"   # DIFFWAY W1 (60c stream + design excision mom_AUDUSD_h13 + stop cap 4xTP, EXACT basis) -- January RISK-REDUCTION IMPROVED system (2026-11-03 install, user order; VALIDATED, record work_diffway_validate/results/jan_VALIDATION.md; second-best slot stays emptied -- combined stream internalised)   # ROBUSTNESS-FIX D21-RC (60b+60 combined stream + exposure-skip 10% + stop cap 5xTP) -- January IMPROVED system (2026-11-03 install, user order; VALIDATED, record work_rob_validate/results/jan_VALIDATION.md; second-best slot emptied -- combined stream internalised)
SYSTEM_CYCLE60E = "cycle60e"   # RR 1:1 R18C12 (60c stream, 60d reference set; partner/readmit union + exposure-skip 5% + 4%) -- January COMPOSITION install (2026-11-06, user order: system-wide RR 1:1 replacement; NEAREST, not a validation pass -- blocked by 15_epd + 20_dsr; record work_rr1_system_replace/RECEIPT.md)
# RR 1:1 norm R9 C07, VALIDATED under the LOWERED
# STANDARD (2026-11-07 best-validated install; sizing
# arm re-graded under the live-rules sizing law)
SYSTEM_CYCLE60F = "cycle60f"
SYSTEM_CYCLE60G = "cycle60g"   # R423-PJW live port (WDIV-NAME fill + protection clause P) -- January install (2026-11-13, user order; NOT VALIDATED — Round 4 campaign champion R423-PJW; live replay verified EXACT (AUDIT 180 picks / 110 wins / +1,003.20, combined DD 351.96); blocker: screen fails — AUDIT win 61.11% < 70% (110 of 126 wins); §9/EC22 battery never ran; check triple 17:30/19:30/23:30 MMT = (11, 13, 17) UTC)
SYSTEM_CYCLE60H = "cycle60h"   # RR12 JSTACK-N2 (RR 1:2 campaign R037, VALIDATED) -- January install (2026-11-14, user order; AUDIT 181 picks / 87.29% / +7,422.16; sizing N 83 carried from 60g; check triple 17:30/19:30/23:30 MMT = (11, 13, 17) UTC unchanged)
SYSTEM_CYCLE60I = "cycle60i"   # RR13 JSTACK-F8 (RR 1:3 campaign R100, VALIDATED) -- January install (2026-11-15, user order; AUDIT 164 picks / 85.37% / +2,758.00; sizing N 83 carried from 60h; check triple 17:30/19:30/23:30 MMT = (11, 13, 17) UTC unchanged)
SYSTEM_CYCLE60J = "cycle60j"   # EXT35 JSTACK-WPC-B0W30-F10 (Ext-5 R257, VALIDATED) -- January install (2026-11-16, user order; AUDIT 139 picks / 97.12% / +3,662.50; sizing N 83 carried from 60i; check triple 17:30/19:30/23:30 MMT = (11, 13, 17) UTC unchanged)
SYSTEM_CYCLE60K = "cycle60k"   # EXT9 JSTACK-WPC-B0W40-{NDC,BMRNB,NF}-NR-MRP15-3TF-ECE-F30 (Ext-9 R400 V2, ACCEPTABLE under the Extension 9 standard; 28-equation flag at face: 15/28 per-symbol, installed with the flag by user order) -- January install (2026-11-19, user order 2026-11-18; 776 picks / 100.00% win / +62,822.50 combined; sizing N 83 carried from 60j; check triple 17:30/19:30/23:30 MMT = (11, 13, 17) UTC unchanged)
SYSTEM_CYCLE87B = "cycle87b"   # BRIEF21 C20a -- April IMPROVED system
SYSTEM_CYCLE88N = "cycle88n"   # NEW8 Round-4 E07 -- May IMPROVED system
SYSTEM_CYCLE88O = "cycle88o"   # RR 1:1 R11C01 (88n reference set + cycle88 second stream; exposure-skip 6%) -- May COMPOSITION install (2026-11-06, user order; only buildable May 1:1 form, zero mined rows; NEAREST -- blocked by check-count + EC22 13/14/15)
SYSTEM_CYCLE88P = "cycle88p"   # M5 validation series M5R23A02 equation (weighted sMC fill (0.0612, 0.179, 0.7599)) -- May install (2026-11-11, user order; written from the validated design, not checked; check triple 06:30/22:30/00:30 MMT = (0, 16, 18) UTC -- REPLACES the old (10, 16, 18) May grid)
SYSTEM_CYCLE88Q = "cycle88q"   # R492-ARB source-arbitration equation -- May install (2026-11-13, user order; NOT VALIDATED — Round 4 campaign champion R492-ARB; live replay verified PASS EXACT (AUDIT 135 picks / 98 wins / +1,133.90); blocker: battery refused (§9 DD-p95 tail, red weeks 9, DSR 0.18); check triple 06:30/22:30/00:30 MMT = (0, 16, 18) UTC)
SYSTEM_CYCLE88R = "cycle88r"   # RR12 MSTACK-N3 (RR 1:2 campaign R045, VALIDATED) -- May install (2026-11-14, user order; AUDIT 134 picks / 98.51% / +4,732.90; sizing N 66 carried from 88q; check triple 06:30/22:30/00:30 MMT = (0, 16, 18) UTC unchanged)
SYSTEM_CYCLE88S = "cycle88s"   # RR13 MSTACK-F12 (RR 1:3 campaign R140, VALIDATED) -- May install (2026-11-15, user order; AUDIT 124 picks / 94.35% / +3,678.00; sizing N 66 carried from 88r; check triple 06:30/22:30/00:30 MMT = (0, 16, 18) UTC unchanged)
SYSTEM_CYCLE88T = "cycle88t"   # EXT35 MSTACK-F10 (Ext-3 R154, VALIDATED) -- May install (2026-11-16, user order; AUDIT 126 picks / 96.83% / +3,286.80; sizing N 66 carried from 88s; check triple 06:30/22:30/00:30 MMT = (0, 16, 18) UTC unchanged)
SYSTEM_CYCLE89N = "cycle89n"   # NEW8 Plan-B P07 -- June IMPROVED system
SYSTEM_CYCLE91N = "cycle91n"   # NEW8 D26 + Plan-B P07 -- September IMPROVED system
SYSTEM_CYCLE93N = "cycle93n"   # NEW8 Plan B-4 partner C16 -- November IMPROVED system
SYSTEM_CYCLE93P = "cycle93p"   # NEW8 Plan B-7 C02 -- November IMPROVED system (2026-10-27 update)
SYSTEM_CYCLE92E = "cycle92e"   # NEW8 Round-4 E07 -- October SECOND-BEST system
SYSTEM_CYCLE67P = "cycle67p"   # NEW8 Plan-B P07 -- August SECOND-BEST system
SYSTEM_CYCLE87C = "cycle87c"   # Plan B-2 Q09 (non-dollar) + P-VOTE C01 -- April IMPROVED system (2026-10-28 update)
SYSTEM_CYCLE89P = "cycle89p"   # NEW8 Plan B-9 C10 -- June IMPROVED system (2026-10-28 update)
SYSTEM_CYCLE89Q = "cycle89q"   # RR 1:1 R18C14 (89p stream + exposure-skip 6% + worst-10-day excision + 12h currency loss-cooldown, cap 1xTP) -- June IMPROVED system (2026-11-05 install, user order; VALIDATED, record work_rr1_validate/results/jun_VALIDATION.md)
SYSTEM_CYCLE89R = "cycle89r"   # RR 1:1 R11C01 (89p stream + exposure-skip 6%, cap 1xTP) -- June IMPROVED system (2026-11-06 install, user order; VALIDATED under the LOWERED STANDARD, record work_rr1_lowered_validate/results/jun_R11C01_VALIDATION.md)
SYSTEM_CYCLE89T = "cycle89t"   # M5 validation series M5R23A01 equation (plain sMC fill; validated under the red-week tolerance label) -- June install (2026-11-11, user order; written from the validated design, not checked; check triple 07:30/21:30/00:30 MMT = (1, 15, 18) UTC; the held cycle89s is a different design and is NOT touched by this install)
SYSTEM_CYCLE89U = "cycle89u"   # R493-PPH union preference-table arbitration equation -- June install (2026-11-13, user order; NOT VALIDATED — Round 4 campaign champion R493-PPH; live replay verified PASS (AUDIT 123 picks / 86 wins / +485.04, 0 mismatches); blocker: screen 1 win short; check triple 07:30/21:30/00:30 MMT = (1, 15, 18) UTC)
SYSTEM_CYCLE89V = "cycle89v"   # RR12 JuneStack-N4 (RR 1:2 campaign R049, VALIDATED) -- June install (2026-11-14, user order; AUDIT 123 picks / 75.61% / +2,070.16; sizing N 84 carried from 89u; check triple 07:30/21:30/00:30 MMT = (1, 15, 18) UTC unchanged)
SYSTEM_CYCLE89W = "cycle89w"   # RR13 JuneStack-F30 (RR 1:3 campaign R141, VALIDATED) -- June install (2026-11-15, user order; AUDIT 120 picks / 76.67% / +3,511.10; sizing N 84 carried from 89v; check triple 07:30/21:30/00:30 MMT = (1, 15, 18) UTC unchanged)
SYSTEM_CYCLE89X = "cycle89x"   # EXT35 JuneStack-DPF20C25-F20 (Ext-5 R259, VALIDATED) -- June install (2026-11-16, user order; AUDIT 85 picks / 94.12% / +3,116.20; sizing N 84 carried from 89w; check triple 07:30/21:30/00:30 MMT = (1, 15, 18) UTC unchanged)
SYSTEM_CYCLE91P = "cycle91p"   # NEW8 Plan B-9 C02 + Plan C C06 -- September IMPROVED system (2026-10-28 update)
SYSTEM_CYCLE91R = "cycle91r"   # B-13 Sep OfficeAlt (91q stream minus the 10 UTC office-hour slot + sep_b13o02 fills at the 18 UTC slot) -- September IMPROVE HUGE system (2026-11-01 install, validate-and-replace programme Step 4; second-best cycle91s kept)
SYSTEM_CYCLE91T = "cycle91t"   # RR 1:1 R18C02 (91r stream + exposure-skip 8% + worst-10-day excision, cap 1xTP) -- September IMPROVED system (2026-11-05 install, user order; VALIDATED, record work_rr1_validate/results/sep_VALIDATION.md; second-best cycle91s kept)
SYSTEM_CYCLE91U = "cycle91u"   # RR 1:1 NEW-COMBO R4 C05 (91r panel surface, KW base = R18C02 winner set (cycle91t chain) + admG union + wkx6 excision + winrep + maxopen 26 + exposure-skip 8.2%, cap 1xTP) -- September IMPROVED system (2026-11-06 install, user order; VALIDATED under the LOWERED STANDARD, record work_rr1_newcombo_r4/validate/sep/VALIDATION.md; CHECK HOURS CHANGE to (1, 11, 18) UTC)
SYSTEM_CYCLE91V = "cycle91v"   # M5 validation series M5R23A01 equation (plain sMC fill) -- September install (2026-11-11, user order; written from the validated design, not checked; check triple 07:30/17:30/00:30 MMT = (1, 11, 18) UTC)
SYSTEM_CYCLE91W = "cycle91w"   # R494-GAPW governed weighted-ballot gap-window equation -- September install (2026-11-13, user order; NOT VALIDATED — Round 4 campaign champion R494-GAPW; live replay verified IDENTICAL (AUDIT 129 picks / 96 wins / +692.10, combined DD 123.81); blocker: fails DSR check alone; check triple 07:30/17:30/00:30 MMT = (1, 11, 18) UTC)
SYSTEM_CYCLE91X = "cycle91x"   # RR12 SSTACK-N2 (RR 1:2 campaign R033, VALIDATED) -- September install (2026-11-14, user order; AUDIT 132 picks / 81.82% / +2,555.33; sizing N 83 carried from 91w; check triple 07:30/17:30/00:30 MMT = (1, 11, 18) UTC unchanged)
SYSTEM_CYCLE91Y = "cycle91y"   # RR13 SSTACK-F20 (RR 1:3 campaign R144, VALIDATED) -- September install (2026-11-15, user order; AUDIT 131 picks / 76.34% / +3,783.20; sizing N 83 carried from 91x; check triple 07:30/17:30/00:30 MMT = (1, 11, 18) UTC unchanged)
SYSTEM_CYCLE91Z = "cycle91z"   # EXT35 SSTACK-F10 (Ext-3 R158, VALIDATED) -- September install (2026-11-16, user order; AUDIT 131 picks / 74.81% / +2,220.80; sizing N 83 carried from 91y; check triple 07:30/17:30/00:30 MMT = (1, 11, 18) UTC unchanged)
SYSTEM_CYCLE91V2 = "cycle91v2"   # September COMBINED main (user order 2026-12-05 11:37 MMT): ONE main cycle holding THREE sub-cycles, one per check time, NOT mixed -- 07:30 MMT (1) -> cycle91v2_01 (rounds_sep01 r14c10_child; DISC 67.92% / +1,219.0 live, UNSEEN 44.00% / +46.6; filed DISC 69.81% / +1,276.5 does not reproduce, flagged), 17:30 MMT (11) -> cycle91v2_11 (rounds_sep11 r1_ssp_only; DISC 71.21% / +1,782.0, UNSEEN 40.62% / -35.4 -- KNOWN-LOSING, sep11 had NO passer in 400 rounds; Liam may rule NO SIGNAL for that slot instead), 00:30 MMT (18) -> cycle91v2_18 (rounds_sep18 r46c05_child; DISC 90.77% / +2,893.0 live, UNSEEN 53.12% / +522.3 live; filed DISC net +2,981.5, UNSEEN net +589.6 do not reproduce, flagged); each sub-cycle has its own fitted tables, own walk ledger and own open-trade lock; fixed TP 90 / SL 30 RR 1:3 everywhere (v2 because an old cycle91v file already exists)
SYSTEM_CYCLE91Q = "cycle91q"   # R3 Sep R04 (drop 2 DISC-negative FB equations + 7-design pool cascade refill) -- September IMPROVED system (2026-10-31 install; over cycle91p)
SYSTEM_CYCLE93Q = "cycle93q"   # P-BRANCH Plan C C10 -- November IMPROVED system (2026-10-28 update)
SYSTEM_CYCLE91S = "cycle91s"   # NEW8 Plan B-9 Track B R14 -- September SECOND-BEST system (2026-10-28 update, user waiver)
SYSTEM_CYCLE94S = "cycle94s"   # NEW8 Plan B-6 SB-REDO R18 -- December SECOND-BEST system (2026-10-28 phase 2, user order)
SYSTEM_CYCLE86S = "cycle86s"   # NEW8 Plan B-6 SB-REDO R17 -- March SECOND-BEST system (2026-10-28 phase 2, user order)
SYSTEM_CYCLE93S = "cycle93s"   # NEW8 P-BRANCH Track B R12 -- November SECOND-BEST system (2026-10-28 phase 2, user order)
SYSTEM_CYCLE87S = "cycle87s"   # NEW8 P-VOTE Track B fallback R13 -- April SECOND-BEST system (2026-10-28 phase 2, user order)
SYSTEM_CYCLE86C = "cycle86c"   # P-REPLACE Track A C06 -- March IMPROVED system (2026-10-29 update; slot REPLACEMENT over cycle86b+86s)
SYSTEM_CYCLE93R = "cycle93r"   # P-REPLACE Track A C04 -- November IMPROVED system (2026-10-29 update; over cycle93q+93s)
SYSTEM_CYCLE93T = "cycle93t"   # NOV40 R2D11_COMBO (93r combined + B16_FMR_t30 merge + state-conditional cap) -- November IMPROVED system (2026-10-31 install, user conditional order; second-best slot emptied)
SYSTEM_CYCLE93U = "cycle93u"   # SL-FIX R2 T20 FULLSTACK (93t stream + WIDEVOL filter + dollar stop caps $15 base / $10 CHF / $10 EURNZD) -- November IMPROVED system (2026-11-02 install, user order; VALIDATED port-exact, record work_nov_slfix2/results/T20_VALIDATION.md; second-best slot stays empty)
SYSTEM_CYCLE93W = "cycle93w"   # ROBUSTNESS-FIX D21-RC (93u stream + exposure-skip 10% + stop cap 5xTP) -- November IMPROVED system (2026-11-03 install, user order; VALIDATED, record work_rob_validate/results/nov_VALIDATION.md; second-best slot stays empty)
SYSTEM_CYCLE93X = "cycle93x"   # NOV20-SL4 N09 (93w stream + exposure-skip 7.5% + stop cap 4xTP) -- November IMPROVED system (2026-11-03 install, user order; VALIDATED, record work_nov20_sl4/results/n09_VALIDATION.md; second-best slot stays empty)
SYSTEM_CYCLE93AA = "cycle93aa"   # 10CYC-R2 R1 (93x stream + exposure-skip 6%) -- November IMPROVED system (2026-11-04 install, user order; VALIDATED, record work_r2_validate/results/nov_VALIDATION.md; second-best slot stays empty)
SYSTEM_CYCLE93AC = "cycle93ac"   # RR 1:1 R11C01 (93aa stream, office-excised; exposure-skip 6%) -- November COMPOSITION install (2026-11-06, user order; only buildable November 1:1 form, zero mined rows; NEAREST -- blocked by check-count alone)
SYSTEM_CYCLE93AD = "cycle93ad"   # M5 validation series M5R143A02 UNION-GAP equation (base W2 score fill + mined gap layer) -- November install (2026-11-11, user order; written from the validated design, not checked; check triple 19:30/21:30/23:30 MMT = (13, 15, 17) UTC)
SYSTEM_CYCLE93AE = "cycle93ae"   # November improvement round 5 B40__S20__winXband equation (narrow mid-band (0.40, 0.60) generation + step 2.0 + shrunk P(win) winXband ranking) -- November install (2026-11-11, user order; NOT VALIDATED — installed by user order 2026-11-11. Round verdict: NO IMPROVEMENT (AUDIT dense-stream win 61.5% vs 70% floor; §9/EC22 battery not run — screen stopped it). Written from November improvement round 5's filed design B40__S20__winXband. Check triple 19:30/21:30/23:30 MMT = (13, 15, 17) UTC)
SYSTEM_CYCLE93AF = "cycle93af"   # R496-PARB protection-clause arbitration equation -- November install (2026-11-13, user order; VALIDATED (middle standard), Round 4 campaign champion R496-PARB; live replay verified EXACT (AUDIT 122 picks / 89 wins / +856.26, combined DD 138.87); check triple 19:30/21:30/23:30 MMT = (13, 15, 17) UTC)
SYSTEM_CYCLE93AG = "cycle93ag"   # RR12 NovStack-N2 (RR 1:2 campaign R035, VALIDATED) -- November install (2026-11-14, user order; AUDIT 123 picks / 82.11% / +3,087.65; sizing N 100 carried from 93af; check triple 19:30/21:30/23:30 MMT = (13, 15, 17) UTC unchanged)
SYSTEM_CYCLE93AH = "cycle93ah"   # RR13 NovStack-F60 (RR 1:3 campaign R146, VALIDATED) -- November install (2026-11-15, user order; AUDIT 123 picks / 89.43% / +5,475.70; sizing N 100 carried from 93ag; check triple 19:30/21:30/23:30 MMT = (13, 15, 17) UTC unchanged)
SYSTEM_CYCLE93AI = "cycle93ai"   # EXT6 NovStack-BRA0-NFC-DENS0-F35 (Ext-6 R326, ACCEPTABLE under Amendment A3 -- 2026 read NOT taken) -- November install (2026-11-16, user order; AUDIT 110 picks / 100.00% / +7,198.60; sizing N 100 carried from 93ah; check triple 19:30/21:30/23:30 MMT = (13, 15, 17) UTC unchanged)
SYSTEM_CYCLE93AJ = "cycle93aj"   # EXT10 NovStack-DFC-PARB-3TF-F30 (Ext-10 R451, ACCEPTABLE under the Extension 10 standard -- 2026 read NOT taken) -- November install (2026-11-18, user order; AUDIT 107 picks / 100.00% / +5,943.20; sizing N 100 carried from 93ai; check triple 19:30/21:30/23:30 MMT = (13, 15, 17) UTC unchanged)
SYSTEM_CYCLE94C = "cycle94c"   # P-REGIME Track A C07 + Plan C C07 -- December IMPROVED system (2026-10-29 update; over cycle94b+94s)
SYSTEM_CYCLE85C = "cycle85c"   # R2 Plan A A16 (FB veto + PLANB P38 partner) -- February IMPROVED system (2026-10-30 install; over cycle85b)
SYSTEM_CYCLE85D = "cycle85d"   # R2 Feb A16+X12 combined (85c + X12 cascade second-priority fills) -- February IMPROVED system (2026-10-30 install; over cycle85c)
SYSTEM_CYCLE85E = "cycle85e"   # R3 Feb C01 (85d + CC03-NEW8 cascade layer) -- February IMPROVED system (2026-10-31 install; over cycle85d)
SYSTEM_CYCLE85F = "cycle85f"   # RISK6 Feb C18_FCAP_t0.60_INC (85e stream + EURUSD atr_pct>=0.60 filter + R2D11 cap stack) -- February IMPROVED system (2026-11-01 install, user standing conditional order; VALIDATED under the relaxed re-screen standard, LCT P 70.0 boundary; February has no second-best)
SYSTEM_CYCLE85G = "cycle85g"   # ROBUSTNESS-FIX D21-RC (85f stream + exposure-skip 10% + stop cap 5xTP) -- February IMPROVED system (2026-11-03 install, user order; VALIDATED, record work_rob_validate/results/feb_VALIDATION.md; February has no second-best)
SYSTEM_CYCLE85J = "cycle85j"   # RR 1:1 R18C12 (85e panel, 85g reference set; exposure-skip 6% + 4%) -- February COMPOSITION install (2026-11-06, user order; NEAREST -- blocked by 8_weeks + 20_dsr + S9)
# RR 1:1 norm R8 C07, VALIDATED under the LOWERED
# STANDARD (2026-11-07 best-validated install; sizing
# arm re-graded under the live-rules sizing law)
SYSTEM_CYCLE85K = "cycle85k"
SYSTEM_CYCLE85L = "cycle85l"   # R34A08 February design install (2026-11-09, user order; built on Everest, anchor proof skipped on his scoped waiver) -- NOT VALIDATED
SYSTEM_CYCLE85M = "cycle85m"   # M5 validation series M5R73A02 ANCH-BROAD equation (sMC fill + anchored second pick) -- February install (2026-11-11, user order; written from the validated design, not checked; check triple 17:30/19:30/22:30 MMT = (11, 13, 16) UTC)
SYSTEM_CYCLE85N = "cycle85n"   # R478-DW dual-priced-walk equation -- February install (2026-11-13, user order; NOT VALIDATED — Round 4 campaign champion R478-DW; live replay verified EXACT (AUDIT 123 picks / 75 wins / +338.09); blocker: screen 12 wins short + §9 tail +2.10; check triple 17:30/19:30/22:30 MMT = (11, 13, 16) UTC)
SYSTEM_CYCLE85O = "cycle85o"   # RR12 FSTACK-N (RR 1:2 campaign R026, VALIDATED) -- February install (2026-11-14, user order; AUDIT 120 picks / 71.67% / +1,813.03; sizing N 104 carried from 85n; check triple 17:30/19:30/22:30 MMT = (11, 13, 16) UTC unchanged)
SYSTEM_CYCLE85P = "cycle85p"   # RR13 FSTACK-F40 (RR 1:3 campaign R101, VALIDATED) -- February install (2026-11-15, user order; AUDIT 123 picks / 99.19% / +5,634.00; sizing N 104 carried from 85o; check triple 17:30/19:30/22:30 MMT = (11, 13, 16) UTC unchanged)
SYSTEM_CYCLE85R = "cycle85r"   # EXT35 FSTACK-PW20-F30 (Ext-5 R251, VALIDATED) -- February install (2026-11-16, user order; AUDIT 123 picks / 100.00% / +5,913.40; sizing N 104 carried from 85p; check triple 17:30/19:30/22:30 MMT = (11, 13, 16) UTC unchanged)
SYSTEM_CYCLE85S = "cycle85s"   # EXT9 FSTACK-BMRNB0.00-3TF-NF15-ECE-F30 (Ext-9 R401 V3, ACCEPTABLE under the Extension 9 standard; 28 per-symbol equations) -- February install (2026-11-19, user order 2026-11-18; 606 picks / 100.00% win / +38,362.00 combined; sizing N 104 carried from 85r; check triple 17:30/19:30/22:30 MMT = (11, 13, 16) UTC unchanged)
SYSTEM_CYCLE85I = "cycle85i"   # 10CYC-R2 R9 (85g stream walked on the full (11,13,16) grid, the UTC-11 check never delivered, stop cap 4xTP) -- February IMPROVED system (2026-11-04 install, user order; VALIDATED, record work_r2_validate/results/feb_VALIDATION.md; February has no second-best; CHECK HOURS CHANGE to (13, 16) UTC = 19:30/22:30 MMT)
SYSTEM_CYCLE92C = "cycle92c"   # R2 Oct C14 (PLANB9 C09 partner) -- October IMPROVED system (2026-10-30 install; over cycle92+92e)
SYSTEM_CYCLE92D = "cycle92d"   # RR 1:1 R18C12 (92c stream; exposure-skip 6% + 4%) -- October COMPOSITION install (2026-11-06, user order; NEAREST -- blocked by 8_weeks ALONE)
# RR 1:1 NEW-COMBO R1 C04, VALIDATED at the FULL
# STANDARD (2026-11-07 best-validated install; sizing
# arm re-graded under the live-rules sizing law)
SYSTEM_CYCLE92F = "cycle92f"
SYSTEM_CYCLE92G = "cycle92g"   # M5 validation series M5R23A06 equation (weighted sMC fill (0.236, 0.1812, 0.5828), single pick) -- October install (2026-11-11, user order; written from the validated design, not checked; check triple 21:30/23:30/00:30 MMT = (15, 17, 18) UTC)
SYSTEM_CYCLE92H = "cycle92h"   # October improvement round F08 win-gate equation (mined-cell win gate 0.55 + cell expectancy + component agreement) -- October install (2026-11-11, user order; NOT VALIDATED -- round verdict NO IMPROVEMENT: AUDIT dense-stream win 64.5% vs 70% floor, section 9/EC22 battery not run (screen stopped it); written from the round's filed design F08; check triple 21:30/23:30/00:30 MMT = (15, 17, 18) UTC)
SYSTEM_CYCLE92I = "cycle92i"   # R442-ARB source-arbitration equation on the live on-the-hour basis -- October install (2026-11-13, user order; NOT VALIDATED — Round 4 campaign champion R442-ARB; live replay verified PASS (AUDIT 138 picks / 86 wins / +100.38, mask identical, combined DD 291.88); blocker: screen 13 wins short, §9 2.60×; check triple 21:30/23:30/00:30 MMT = (15, 17, 18) UTC)
SYSTEM_CYCLE92J = "cycle92j"   # RR12 OSTACK-N4 (RR 1:2 campaign R048, VALIDATED) -- October install (2026-11-14, user order; AUDIT 138 picks / 95.65% / +3,687.16; sizing N 83 carried from 92i; check triple 21:30/23:30/00:30 MMT = (15, 17, 18) UTC unchanged)
SYSTEM_CYCLE92K = "cycle92k"   # RR13 OSTACK-F8 (RR 1:3 campaign R109, VALIDATED) -- October install (2026-11-15, user order; AUDIT 138 picks / 92.75% / +2,647.00; sizing N 83 carried from 92j; check triple 21:30/23:30/00:30 MMT = (15, 17, 18) UTC unchanged)
SYSTEM_CYCLE92L = "cycle92l"   # EXT35 OSTACK-N5-F10 (Ext-5 R254, VALIDATED) -- October install (2026-11-16, user order; AUDIT 138 picks / 100.00% / +3,791.10; sizing N 83 carried from 92k; check triple 21:30/23:30/00:30 MMT = (15, 17, 18) UTC unchanged)
SYSTEM_CYCLE94D = "cycle94d"   # R2 Dec D19 (PC03 veto + dec_rg/dec_rgc refill + PLANB12C partner) -- December IMPROVED system (2026-10-30 install; over cycle94c)
SYSTEM_CYCLE94E = "cycle94e"   # R3 Dec P15 (94d + PLANB4 cand1 partner cascade) -- December IMPROVED system (2026-10-31 install; over cycle94d)
SYSTEM_CYCLE94F = "cycle94f"   # RISK6 Dec C15_FCAP_MERGED (94e stream + 18-design curated partner merge + high-vol EURJPY/EURUSD filter + R2D11 cap stack) -- December IMPROVED system (2026-11-01 install, user standing conditional order; second-best cycle94s kept)
SYSTEM_CYCLE87F = "cycle87f"   # Plan E Apr E04 (87e<-87s combined stream + PCOL {EURCHF,USDCHF}/{CADJPY,USDJPY} cap + CONS3 fills over 43 pool designs) -- April ACCEPT system (2026-11-01 install, validate-and-replace programme; 87s internalised, second-best slot empty)
SYSTEM_CYCLE87G = "cycle87g"   # SL4-10CYC D6 (87f stream + stop-tighten 30p + stop cap 4xTP) -- April RISK-REDUCTION IMPROVED system (2026-11-03 install, user order; VALIDATED, record work_sl4_validate/results/apr_VALIDATION.md; DECLARED POOL basis for the ratio audit -- exact basis covers only 1,108/1,156 rows, pool substitute authorised by the user 2026-11-03, GATES Amendment 1; second-best slot stays empty -- combined stream internalised)
SYSTEM_CYCLE87H = "cycle87h"
SYSTEM_CYCLE87I = "cycle87i"   # R5 T4 (87h stream, worst DISC hour 19 UTC dropped + exposure-skip 10%, stop cap 3xTP) -- April IMPROVED system (2026-11-04 install, user order; VALIDATED on the DECLARED POOL basis, record work_r5_validate9/results/apr_t4_VALIDATION.md; second-best slot stays empty -- combined stream internalised)   # 10CYC-R2 R1 (87g stream + exposure-skip 6% on the stop-tighten-30 accounting basis) -- April IMPROVED system (2026-11-04 install, user order; VALIDATED on the DECLARED POOL basis of the 87g install, record work_r2_validate/results/apr_VALIDATION.md; second-best slot stays empty -- combined stream internalised)
SYSTEM_CYCLE87J = "cycle87j"   # RR 1:1 R20C09 (87i stream + 12h currency loss-cooldown + worst-5-day excision + partner union + exposure re-skip 5%, cap 1xTP) -- April IMPROVED system (2026-11-05 install, user order; VALIDATED, record work_rr1_validate/results/apr_VALIDATION.md; second-best slot stays empty)
SYSTEM_CYCLE87K = "cycle87k"   # R108A09 April design install (2026-11-09, user order; built on Everest, anchor proof skipped on his scoped waiver) -- NOT VALIDATED
SYSTEM_CYCLE87L = "cycle87l"   # M5 validation series M5R23A06 equation (membership-first fill, W2 base + eps 0.02 W8 jitter blend) -- April install (2026-11-11, user order; written from the validated design, not checked; check triple 22:30/23:30/00:30 MMT = (16, 17, 18) UTC)
SYSTEM_CYCLE87M = "cycle87m"   # R448-PVHI ballot + protection-clause equation -- April install (2026-11-13, user order; NOT VALIDATED — Round 4 campaign champion R448-PVHI; live replay verified IDENTICAL (AUDIT 132 picks / 86 wins / +546.48); blocker: screen 6 wins short, §9 only at levels ≥301; check triple 22:30/23:30/00:30 MMT = (16, 17, 18) UTC)
SYSTEM_CYCLE87N = "cycle87n"   # RR12 ASTACK-N (RR 1:2 campaign R028, VALIDATED) -- April install (2026-11-14, user order; AUDIT 131 picks / 79.39% / +2,995.41; sizing N 150 carried from 87m; check triple 22:30/23:30/00:30 MMT = (16, 17, 18) UTC unchanged)
SYSTEM_CYCLE87O = "cycle87o"   # RR13 ASTACK-F20 (RR 1:3 campaign R139, VALIDATED) -- April install (2026-11-15, user order; AUDIT 127 picks / 74.80% / +3,976.50; sizing N 150 carried from 87n; check triple 22:30/23:30/00:30 MMT = (16, 17, 18) UTC unchanged)
SYSTEM_CYCLE87P = "cycle87p"   # EXT35 ASTACK-F18 (Ext-3 R153, VALIDATED) -- April install (2026-11-16, user order; AUDIT 123 picks / 72.36% / +3,377.40; sizing N 150 carried from 87o; check triple 22:30/23:30/00:30 MMT = (16, 17, 18) UTC unchanged)
SYSTEM_CYCLE94G = "cycle94g"   # Plan E Dec E03 (94f stream + PCOL {GBPJPY,USDJPY} cap + CONS3 fills over 48 pool designs) -- December ACCEPT system (2026-11-01 install, validate-and-replace programme; second-best cycle94s kept)
SYSTEM_CYCLE94H = "cycle94h"   # ROBUSTNESS-FIX D21-RC (94g+94s combined stream + exposure-skip 10% + stop cap 5xTP) -- December IMPROVED system (2026-11-03 install, user order; VALIDATED, record work_rob_validate/results/dec_VALIDATION.md; second-best slot emptied -- combined stream internalised)
SYSTEM_CYCLE94I = "cycle94i"   # RISKOPT5 C2 (94h stream + cluster-skip 12h + stop cap 4xTP) -- December IMPROVED system (2026-11-03 install, user order; VALIDATED, record work_riskopt5_validate/results/dec_VALIDATION.md; second-best slot stays empty -- combined stream internalised)
SYSTEM_CYCLE94J = "cycle94j"   # RR 1:1 R18C14 (94e panel, 94i reference set; partner/readmit union + exposure-skip 6% + week lockout + 12h loss-cooldown) -- December COMPOSITION install (2026-11-06, user order; NEAREST -- blocked by 8_weeks + 20_dsr)
# RR 1:1 norm R8 C07, VALIDATED under the LOWERED
# STANDARD (2026-11-07 best-validated install; sizing
# arm re-graded under the live-rules sizing law)
SYSTEM_CYCLE94K = "cycle94k"
SYSTEM_CYCLE94L = "cycle94l"   # R44A10 December design install (2026-11-09, user order; built on Everest, anchor proof skipped on his scoped waiver) -- NOT VALIDATED
SYSTEM_CYCLE94M = "cycle94m"   # M5 validation series M5R23A02 equation (weighted sMC fill (0.142, 0.6593, 0.1987)) -- December install (2026-11-11, user order; written from the validated design, not checked; check triple 17:30/19:30/20:30 MMT = (11, 13, 14) UTC)
SYSTEM_CYCLE94N = "cycle94n"   # R444-ARB2 dual-source arbitration equation -- December install (2026-11-13, user order; NOT VALIDATED — Round 4 campaign champion R444-ARB2; live replay verified PASS (AUDIT 129 picks / 86 wins / +633.50, combined DD 125.00); blocker: screen fails (§9-clean books at 79–83 wins); check triple 17:30/19:30/20:30 MMT = (11, 13, 14) UTC)
SYSTEM_CYCLE94O = "cycle94o"   # RR12 DSTACK-N (RR 1:2 campaign R024, VALIDATED) -- December install (2026-11-14, user order; AUDIT 136 picks / 77.21% / +2,722.70; sizing N 150 carried from 94n; check triple 17:30/19:30/20:30 MMT = (11, 13, 14) UTC unchanged)
SYSTEM_CYCLE94P = "cycle94p"   # RR13 DSTACK-F8 (RR 1:3 campaign R097, VALIDATED) -- December install (2026-11-15, user order; AUDIT 134 picks / 73.13% / +1,712.30; sizing N 150 carried from 94o; check triple 17:30/19:30/20:30 MMT = (11, 13, 14) UTC unchanged)
SYSTEM_CYCLE94Q = "cycle94q"   # EXT6 DSTACK-BMR0-NFC-DENS0-F10 (Ext-6 R323, ACCEPTABLE under Amendment A3 -- 2026 read NOT taken) -- December install (2026-11-16, user order; AUDIT 129 picks / 100.00% / +3,514.50; sizing N 150 carried from 94p; check triple 17:30/19:30/20:30 MMT = (11, 13, 14) UTC unchanged)
SYSTEM_CYCLE94R = "cycle94r"   # EXT7 DSTACK-BMR0-NFC-DENS0-MNF27.5-F40 (Ext-7 R347, ACCEPTABLE under Amendment A3 -- 2026 read NOT taken) -- December install (2026-11-16, user order; AUDIT 102 picks / 100.00% / +9,863.40; sizing N 150 carried from 94q; check triple 17:30/19:30/20:30 MMT = (11, 13, 14) UTC unchanged)
SYSTEM_CYCLE94T = "cycle94t"   # EXT10 DSTACK-BMR0-NFC-DENS0-MNF35.00-3TF-pFILLSELF-ECE-NF-F30 (Ext-10 R452 V3, ACCEPTABLE under the Extension 10 standard -- 2026 read NOT taken) -- December install (2026-11-19, user standing order 2026-11-18; DISC 510 picks / +42,391.10, AUDIT 129 picks / 100.00% / +10,670.50, combined +53,061.60; sizing N 150 carried from 94r; check triple 17:30/19:30/20:30 MMT = (11, 13, 14) UTC unchanged)
SYSTEM_CYCLE94U = "cycle94u"   # bj3_94u_union-fullclean_flip-u7-r7 (phase-19 filed best; base dp12j_r5c11_AE1_K-Ax0.984375 board K11.2939 [side,ss,ss_posq] blended 0.49375 with ssp K1.3183 [side,ss,ss_trq], rule cell4u union-flip 5 groups, DISC-fitted tables + tf_cuts in core/cycle94u_tables.json) -- install as-is (2026-12-07, Liam's order Dec 7, 7:32 AM; APP-LAW live numbers, merged-engine replay: DISC 68 picks / 55 wins / +2,006.5, UNSEEN 63 picks / 43 wins / +1,655.7; filed programme-law DISC 58/68 / +2,084.0, UNSEEN 44/63 / +1,661.2 -- shortfall is the M15-clock 48h cap law + the master's artificial USDCHF gap Dec 1-15, 2021, flagged; still beats live dp8 DISC 48/68 / UNSEEN 41/63; fixed TP 90 / SL 30 RR 1:3; ONE check 17:30 MMT = (11) UTC, state at check -15 min, 1 pick/day, open-trade lock; cell4u rule FAILS LOUDLY without m5_frames -- the live combined router passes the M5 panel)
SYSTEM_CYCLE94V = "cycle94v"   # December COMBINED main (user order 2026-12-04 19:11 MMT): ONE main cycle holding THREE sub-cycles, one per check time, NOT mixed -- 17:30 MMT (11) -> cycle94u (bj3_94u_union-fullclean_flip-u7-r7, phase-19; APP-LAW DISC 68 / 55 wins / +2,006.5, UNSEEN 63 / 43 / +1,655.7), 19:30 MMT (13) -> cycle94w (cj1_94w_cj1-domband4-h1ret48q5_flip-u3, phase-19; APP-LAW DISC 68 / 45 wins / +1,090.0, UNSEEN 63 / 40 / +947.2), 20:30 MMT (14) -> cycle94x (R7 pick SL52/TP156, 2025+2026 job R7, verified 42/47 / 89.36% / net +1,081.4); each sub-cycle has its own fitted tables, own walk ledger and own open-trade lock; per-slot TP/SL at RR 1:3 (94u/94w TP90/SL30, 94x TP156/SL52); 94u + 94w installed as-is 2026-12-07, 94x replaced by R7 pick 2026-12-10 (Liam's orders Dec 7, 7:32 AM and 7:51 AM) at app-law numbers -- filed programme-law numbers are higher by 3 DISC + 1 UNSEEN win (94u), 0 wins but DISC net +16.0 / UNSEEN net +3.0 (94w), and 1 + 1 win (94x dp17, replaced by R7), settlement-law shortfall, flagged
SYSTEM_CYCLE94Y = "cycle94y"   # December main (user order 2026-12-17 09:38 MMT, confirmed 09:39): Dec50B Round 4 design, ONE cycle all three check times 17:30/19:30/20:30 MMT = (11, 13, 14) UTC, 20 broker symbols, score 40 candidates, 363 overlay layers, dup3 check rule, TP99/SL33 RR 1:3, 48h cap; measured DISC 93.61% (249/266), UNSEEN Dec 2025 90.91% (60/66), pooled 2-loss 4.88% MC PASS p=0.0486 (marginal), UNSEEN-only 2-loss 33.33%; overfit HIGH, Dec 2026 13/29 net -138.9 weak out-of-sample -- installed on explicit user order after warnings; app re-walk proof install_dec50b_r4_20261217/ (427/427 picks); replaces cycle94v combined December main (94u/94w/94x kept in repo, routing replaced)
SYSTEM_CYCLE94YFIT10 = "cycle94yfit10"
SYSTEM_CYCLE94B500 = "cycle94b500"   # December B500 main (explicit user install order 2026-12-21 17:32 MMT): Dec500B B500 ML quant, TP110/SL36.67 RR1:3, DISC 83.83 UNSEEN 80.30 forward 93.55 selection-shaped, overfit HIGH selection-fitted LL/MC FAIL, re-walk 427/427; replaces cycle94r100 routing (kept archived, no deletes)
SYSTEM_CYCLE94R100 = "cycle94r100"   # December main (user order 2026-12-21): paired R100 design, 316 layers, TP99/SL33, DISC 87.88 SEL 80.95 FWD 63.64% +1017.3 measured only not fitted; replaces cycle94yfit10 routing (kept, archived)   # December IMPROVED main (Liam order 2026-12-17 15:13 MMT): cycle94y + 3 FIT10 stack layers (verify.py apply_stack exact), ONE cycle 17:30/19:30/20:30 MMT (11/13/14 UTC), 20 symbols, TP99/SL33 RR 1:3, 48h cap; DISC 93.98% (250/266), UNSEEN Dec2025 95.45% (63/66), month-only 2-loss 12.09%, same-day 66.67% WORSE, layers robustness PASS/not HIGH, base HIGH, no-cap DISC 63.16%/UNSEEN 53.03%, ALL3 FAIL; proxy/unvalidated; replaces cycle94y December routing (94y kept in repo, no deletes)
SYSTEM_CYCLE85V = "cycle85v"   # February COMBINED main (user order 2026-12-05 11:37 MMT): ONE main cycle holding THREE sub-cycles, one per check time, NOT mixed -- 17:30 MMT (11) -> cycle85v_11 (rounds_feb11 r4c08; DISC 72.50% / +833.4, UNSEEN 45.90% / +55.0), 19:30 MMT (13) -> cycle85v_13 (rounds_feb13 r11c00; DISC 82.50% / +1,203.9, UNSEEN 52.46% / +429.7), 22:30 MMT (16) -> cycle85v_16 (phase12d 12d_r5c07 streak-loss global flip n2; DISC 82.50% / +1,359.1, UNSEEN 60.66% / +989.8; bar replay win% exact, DISC net +1,365.1 / UNSEEN net +988.8 live -- cap nets differ, flagged; install 2026-12-06 engine-rules job); each sub-cycle has its own fitted tables, own walk ledger and own open-trade lock; fixed TP 90 / SL 30 RR 1:3 everywhere
SYSTEM_CYCLE86V = "cycle86v"   # March COMBINED main (user order 2026-12-05 11:37 MMT): ONE main cycle holding THREE sub-cycles, one per check time, NOT mixed -- 17:30 MMT (11) -> cycle86v_11 (rounds_mar11 r135c02; DISC 87.27% / +2,596.5, UNSEEN 53.85% / +655.8), 22:30 MMT (16) -> cycle86v_16 (rounds_mar16 r4c02; DISC 61.82% / +1,660.0, UNSEEN 43.08% / +488.0), 23:30 MMT (17) -> cycle86v_17 (rounds_mar17 r21c08; DISC 70.91% / +2,177.0, UNSEEN 33.85% / +158.2); each sub-cycle has its own fitted tables, own walk ledger and own open-trade lock; fixed TP 90 / SL 30 RR 1:3 everywhere
SYSTEM_CYCLE87V = "cycle87v"   # April COMBINED main (user order 2026-12-05 11:37 MMT): ONE main cycle holding THREE sub-cycles, one per check time, NOT mixed -- 22:30 MMT (16) -> cycle87v_16 (rounds_apr16 r65c09_G2_gate_sswday_apr16; DISC 86.15% / +2,372.5, UNSEEN 54.69% / +749.6; gated ss_wday thr 0.6 min_n 8, 1/280 cells admitted), 23:30 MMT (17) -> cycle87v_17 (rounds_apr17 r23c01; DISC 67.69% / +1,411.0, UNSEEN 48.44% / +647.4), 00:30 MMT (18) -> cycle87v_18 (rounds_apr18 r19c01; DISC 63.08% / +1,474.0, UNSEEN 51.56% / +909.0); each sub-cycle has its own fitted tables, own walk ledger and own open-trade lock; fixed TP 90 / SL 30 RR 1:3 everywhere
SYSTEM_CYCLE88V = "cycle88v"   # May COMBINED main (user order 2026-12-05 11:37 MMT): ONE main cycle holding THREE sub-cycles, one per check time, NOT mixed -- 06:30 MMT (0) -> cycle88v_00 (rounds_may00 r170c07_B06_third_pos005_may00; DISC 56.00% / +1,059.5, UNSEEN 49.09% / +690.2 live; filed UNSEEN 52.73% / +850.4 does not reproduce, flagged), 22:30 MMT (16) -> cycle88v_16 (rounds_may16 r24c11; DISC 62.50% / +1,286.0, UNSEEN 45.59% / +124.6), 00:30 MMT (18) -> cycle88v_18 (rounds_may18 r7c08; DISC 56.25% / +980.0, UNSEEN 47.06% / +618.6); each sub-cycle has its own fitted tables, own walk ledger and own open-trade lock; fixed TP 90 / SL 30 RR 1:3 everywhere
SYSTEM_CYCLE89V2 = "cycle89v2"   # June COMBINED main (user order 2026-12-05 11:37 MMT): ONE main cycle holding THREE sub-cycles, one per check time, NOT mixed -- 07:30 MMT (1) -> cycle89v2_01 (rounds_jun01 r70c07_D_W_SYM_DIR; DISC 62.26% / +1,186.5, UNSEEN 54.00% / +313.8 live; filed DISC 64.15% / +1,301.5, UNSEEN 56.00% / +341.8 does not reproduce, D-fill wrapper, flagged), 21:30 MMT (15) -> cycle89v2_15 (rounds_jun15 r2c08; DISC 62.12% / +991.0, UNSEEN 46.03% / +604.8), 00:30 MMT (18) -> cycle89v2_18 (rounds_jun18 r19c07; DISC 74.24% / +1,853.0, UNSEEN 53.97% / +900.4); each sub-cycle has its own fitted tables, own walk ledger and own open-trade lock; fixed TP 90 / SL 30 RR 1:3 everywhere
SYSTEM_CYCLE89Y = "cycle89y"   # June main (user order 2026-12-17 ~13:01 MMT): Jun100B Round 16 target-met design, ONE cycle all three check times 07:30/21:30/00:30 MMT = (1, 15, 18) UTC, 20 broker symbols, score 40 candidates (blend mem dom k=1 / logistic l2=5 / mem wday k=5 / f_rsi_follow FIT-frozen), 877 overlay layers, same-symbol-day + dup3 check rule, TP99/SL33 RR 1:3, 48h cap; measured DISC 85.98% (227/264), UNSEEN Jun 2025 85.71% (54/63) -- new target UNSEEN>=85% + MC pass MET, original >=90% NOT met (3 wins short), pooled 2-loss 3.23% MC PASS p=0.0001, UNSEEN-only 2-loss 22.22% (MC p=0.7018 at chance, pooled pass dilution-assisted); overfit HIGH, CUR Jun 2026 25/66 net -82.3 weak out-of-sample -- installed on explicit user order after warnings; app re-walk proof install_jun100b_r16_20261217/ (453/453 picks); replaces cycle89v2 combined June main (89v2 sub-cycles kept in repo, routing replaced)
SYSTEM_CYCLE92V = "cycle92v"   # October COMBINED main (user order 2026-12-05 11:37 MMT): ONE main cycle holding THREE sub-cycles, one per check time, NOT mixed -- 21:30 MMT (15) -> cycle92v_15 (rounds_oct15 r77c06_child; DISC 65.63% / +1,280.0, UNSEEN 47.06% / +378.6), 23:30 MMT (17) -> cycle92v_17 (rounds_oct17 r75c06_A11_epxq_boardonly; DISC 59.38% / +1,034.5 live, UNSEEN 41.18% / +276.8; filed DISC 60.94% / +1,104.5 does not reproduce, flagged), 00:30 MMT (18) -> cycle92v_18 (rounds_oct18 r48c10_child; DISC 57.81% / +1,010.5, UNSEEN 48.53% / +658.8); each sub-cycle has its own fitted tables, own walk ledger and own open-trade lock; fixed TP 90 / SL 30 RR 1:3 everywhere
SYSTEM_CYCLE92Y = "cycle92y"   # October main (user order 2026-12-17 10:22 MMT): Oct50B Round 38 design, ONE cycle all three check times 21:30/23:30/00:30 MMT = (15, 17, 18) UTC (slots assumed from cycle92l registry; filed STEP1_OCT card states no slots), 20 broker symbols, score 40 candidates, 93 overlay layers, same-symbol-day + dup3 check rule, TP99/SL33 RR 1:3, 48h cap; measured DISC 84.31% (215/255), UNSEEN Oct 2025 91.30% (63/69) TARGET MET, pooled 2-loss 7.41% MC PASS p=0.0110, UNSEEN-only 2-loss 0.00%; overfit HIGH, CUR Oct 2026 26/66 net +206.1 weak win rate out-of-sample -- installed on explicit user order after warnings; app re-walk proof install_oct50b_r38_20261217/ (459/459 picks); replaces cycle92v combined October main (92v sub-cycles + 92l kept in repo, routing replaced)
SYSTEM_CYCLE93V = "cycle93v"   # November COMBINED main (user order 2026-12-05 11:37 MMT): ONE main cycle holding THREE sub-cycles, one per check time, NOT mixed -- 19:30 MMT (13) -> cycle93v_13 (phase12d 12d_r10 streak-loss pair redeal n2; DISC 71.88% / +2,018.5, UNSEEN 63.49% / +854.7; bar replay win% exact, DISC net +2,016.0 / UNSEEN net +857.8 live -- cap nets differ, flagged; install 2026-12-06 engine-rules job), 21:30 MMT (15) -> cycle93v_15 (phase12d 12d_r21 streak-loss pair flip n3; DISC 86.15% / +3,112.5, UNSEEN 63.49% / +1,301.5; bar replay win% exact, DISC net +3,110.0 / UNSEEN net +1,301.5 live -- cap nets differ, flagged; install 2026-12-06 engine-rules job), 23:30 MMT (17) -> cycle93v_17 (rounds_nov17 r8c03_child; DISC 81.54% / +2,647.5, UNSEEN 53.97% / +630.4); each sub-cycle has its own fitted tables, own walk ledger and own open-trade lock; fixed TP 90 / SL 30 RR 1:3 everywhere
SYSTEM_CYCLE93Y = "cycle93y"   # November main (user order 2026-12-17 ~10:42 MMT): Nov50B Round 17 elite design carried to Round 50, ONE cycle all three check times 19:30/21:30/23:30 MMT = (13, 15, 17) UTC, 20 broker symbols, score 40 candidates (mem:14:80 atrq/tfag memory), 137 overlay layers, dup3 check rule, no same-symbol-day block (design flag False), TP99/SL33 RR 1:3, 48h cap; measured DISC 79.69% (208/261), UNSEEN Nov 2025 86.67% (52/60) -- new target UNSEEN>=85% + MC pass MET, original >=90% NOT met (2 wins short), pooled 2-loss 22.89% MC PASS p=0.0075, UNSEEN-only 2-loss 25.00% (MC p=0.7914 at chance, pooled pass dilution-assisted); overfit HIGH, CUR Nov 2026 23/63 net -390.8 weak out-of-sample -- installed on explicit user order after warnings; app re-walk proof install_nov50b_r17_20261217/ (447/447 picks); replaces cycle93v combined November main (93v sub-cycles kept in repo, routing replaced)
SYSTEM_CYCLE60V = "cycle60v"   # January COMBINED main (user order 2026-12-05 11:37 MMT): ONE main cycle holding THREE sub-cycles, one per check time, NOT mixed -- 17:30 MMT (11) -> cycle60v_11 (rounds_jan11 r89c09; DISC 88.10% / +1,836.0, UNSEEN 56.06% / +744.7), 19:30 MMT (13) -> cycle60v_13 (rounds_jan13 r23c00; DISC 80.95% / +1,426.0, UNSEEN 48.48% / +638.8), 23:30 MMT (17) -> cycle60v_17 (rounds_jan17 r36c06; DISC 71.43% / +989.0, UNSEEN 59.09% / +966.5); each sub-cycle has its own fitted tables, own walk ledger and own open-trade lock; fixed TP 90 / SL 30 RR 1:3 everywhere
SYSTEM_CYCLE86D = "cycle86d"   # R2 Mar M18 (PC14 M15 veto + EURAUD h12 b6v slot veto + mar_rp refill) -- March IMPROVED system (2026-10-30 install; over cycle86c)
SYSTEM_CYCLE86E = "cycle86e"   # R3 Mar D10 (86d + dual veto + cool1) -- March IMPROVED system (2026-10-31 install; over cycle86d)
SYSTEM_CYCLE86F = "cycle86f"   # RISK6 Mar C10_EXC (86e construction with FB_EURGBP_h16_2 excised at the input; refill 20 vs 8) -- March IMPROVED system (2026-11-01 install, user standing conditional order; VALIDATED under the relaxed re-screen standard, LCT P 71.41; second-best cycle86s kept)
SYSTEM_CYCLE86G = "cycle86g"
SYSTEM_CYCLE86H = "cycle86h"   # FIX-BLOCKED Mar S18-M1 (partner-add>=1 + drop hour 12 with month-final-day exemption + stop cap 4xTP over cycle86g) -- March IMPROVED system (2026-11-04 install, user order; VALIDATED, record work_fix_blocked/results/mar_m1_VALIDATION.md; March best-only, no second slot)   # SL4-10CYC D5 (86f stream + exposure-skip 12.5% + stop cap 4xTP, EXACT basis rebuilt 527/527) -- March IMPROVED system (2026-11-03 install, user order; VALIDATED, record work_sl4_validate/results/mar_VALIDATION.md; March best-only, no second slot)
SYSTEM_CYCLE86I = "cycle86i"   # RR 1:1 R19C03 (86c panel, 86h reference set; exposure-skip 10% + worst-5-day/worst-3-trade excision) -- March COMPOSITION install (2026-11-06, user order; NEAREST -- blocked by 4-check form + 8_weeks + 20_dsr)
# RR 1:1 4-month lane R2 C02, VALIDATED under the LOWERED
# STANDARD (2026-11-07 install, user order; sizing NOT
# graded -- TRI lane no-sizing order)
SYSTEM_CYCLE86J = "cycle86j"
SYSTEM_CYCLE86K = "cycle86k"   # R34A10 March design install (2026-11-09, user order; built on Everest, anchor proof skipped on his scoped waiver) -- NOT VALIDATED
SYSTEM_CYCLE86L = "cycle86l"   # M5 validation series stored R100A06 kept set written as the plain sMC fill equation -- March install (2026-11-11, user order; written from the validated design, not checked; check triple 17:30/22:30/23:30 MMT = (11, 16, 17) UTC)
SYSTEM_CYCLE86M = "cycle86m"   # RR12 CELLEXC-N3-STACK (RR 1:2 campaign R044, VALIDATED) -- March install (2026-11-14, user order; AUDIT 132 picks / 79.55% / +581.59; sizing N 86 carried from 86l; check triple 17:30/22:30/23:30 MMT = (11, 16, 17) UTC unchanged)
SYSTEM_CYCLE86N = "cycle86n"   # RR13 CELLEXC-F40 (RR 1:3 campaign R138, VALIDATED) -- March install (2026-11-15, user order; AUDIT 134 picks / 79.10% / +4,565.20; sizing N 86 carried from 86m; check triple 17:30/22:30/23:30 MMT = (11, 16, 17) UTC unchanged)
SYSTEM_CYCLE86O = "cycle86o"   # EXT35 CELLEXC-F30 (Ext-3 R164, VALIDATED) -- March install (2026-11-16, user order; AUDIT 132 picks / 80.30% / +4,571.90; sizing N 86 carried from 86n; check triple 17:30/22:30/23:30 MMT = (11, 16, 17) UTC unchanged)
SYSTEM_CYCLE87D = "cycle87d"   # R2 Apr C19 (FB_NZDUSD_h17_0 veto + q09/pvote/pvsb refill + PLANB9C partner) -- April IMPROVED system (2026-10-30 install; over cycle87c)
SYSTEM_CYCLE87E = "cycle87e"   # R3 Apr R01 (87d minus the negative mom_EURAUD strategy + 6-design pool cascade refill) -- April IMPROVED system (2026-10-31 install; over cycle87d)

MONTH_SYSTEMS = {
    1: SYSTEM_CYCLE60V,   # January -- COMBINED main (user order 2026-12-05 11:37 MMT): 17:30 -> cycle60v_11 (r89c09), 19:30 -> cycle60v_13 (r23c00), 23:30 -> cycle60v_17 (r36c06); one sub-cycle per check time, own memory + trade design each; replaces cycle60k January main (install 2026-12-05)
    2: SYSTEM_CYCLE85V,   # February -- COMBINED main (user order 2026-12-05 11:37 MMT): 17:30 -> cycle85v_11 (r4c08), 19:30 -> cycle85v_13 (r11c00), 22:30 -> cycle85v_16 (r22c00); one sub-cycle per check time, own memory + trade design each; replaces cycle85s February main (install 2026-12-05)
    3: SYSTEM_CYCLE86V,   # March -- COMBINED main (user order 2026-12-05 11:37 MMT): 17:30 -> cycle86v_11 (r135c02), 22:30 -> cycle86v_16 (r4c02), 23:30 -> cycle86v_17 (r21c08); one sub-cycle per check time, own memory + trade design each; replaces cycle86o March main (install 2026-12-05)
    4: SYSTEM_CYCLE87V,   # April -- COMBINED main (user order 2026-12-05 11:37 MMT): 22:30 -> cycle87v_16 (r65c09_G2_gate_sswday_apr16), 23:30 -> cycle87v_17 (r23c01), 00:30 -> cycle87v_18 (r19c01); one sub-cycle per check time, own memory + trade design each; replaces cycle87p April main (install 2026-12-05)
    5: SYSTEM_CYCLE88V,   # May -- COMBINED main (user order 2026-12-05 11:37 MMT): 06:30 -> cycle88v_00 (r170c07_B06_third_pos005_may00), 22:30 -> cycle88v_16 (r24c11), 00:30 -> cycle88v_18 (r7c08); one sub-cycle per check time, own memory + trade design each; replaces cycle88t May main (install 2026-12-05)
    6: SYSTEM_CYCLE89Y,   # June -- Jun100B Round 16 main (user order 2026-12-17): ONE cycle 07:30/21:30/00:30 MMT (1/15/18 UTC), 20 symbols, TP99/SL33 RR 1:3, DISC 85.98% / UNSEEN 85.71% measured (new target >=85% + MC pass met; original >=90% not met), overfit HIGH; replaces cycle89v2 combined June main (install 2026-12-17)
    7: SYSTEM_CYCLE78V,   # July -- COMBINED main (user order 2026-12-05 11:37 MMT): 21:30 -> cycle78v_15 (r1_Ks10), 23:30 -> cycle78v_17 (r10c02_child), 00:30 -> cycle78v_18 (r67c09_child); one sub-cycle per check time, own memory + trade design each; replaces cycle78m July main (install 2026-12-05)
    8: SYSTEM_CYCLE67Y,   # August -- Aug50B Round 50 main (user order 2026-12-17): ONE cycle 07:30/22:30/23:30 MMT (1/16/17 UTC), 20 symbols, TP99/SL33 RR 1:3, DISC 78.38% / UNSEEN 85.71% measured (new target >=85% + MC pass met; original >=90% not met), overfit HIGH; replaces cycle67v combined August main (install 2026-12-17)
    9: SYSTEM_CYCLE91V2,   # September -- COMBINED main (user order 2026-12-05 11:37 MMT): 07:30 -> cycle91v2_01 (r14c10_child), 17:30 -> cycle91v2_11 (r1_ssp_only, KNOWN-LOSING), 00:30 -> cycle91v2_18 (r46c05_child); one sub-cycle per check time, own memory + trade design each; replaces cycle91z September main (install 2026-12-05)
    10: SYSTEM_CYCLE92Y,   # October -- Oct50B Round 38 main (user order 2026-12-17): ONE cycle 21:30/23:30/00:30 MMT (15/17/18 UTC, slot assumption from cycle92l), 20 symbols, TP99/SL33 RR 1:3, DISC 84.31% / UNSEEN 91.30% TARGET MET measured, overfit HIGH; replaces cycle92v combined October main (install 2026-12-17)
    11: SYSTEM_CYCLE93Y,   # November -- Nov50B Round 17 elite main (user order 2026-12-17): ONE cycle 19:30/21:30/23:30 MMT (13/15/17 UTC), 20 symbols, TP99/SL33 RR 1:3, DISC 79.69% / UNSEEN 86.67% measured (new target >=85% + MC pass met; original >=90% not met), overfit HIGH; replaces cycle93v combined November main (install 2026-12-17)
    12: SYSTEM_CYCLE94B500,   # December B500 main replaces cycle94r100 (kept archived)
    #12-old: SYSTEM_CYCLE94R100,   # December -- cycle94r100 main (user order 2026-12-21): paired R100, 17:30/19:30/20:30 MMT, TP99/SL33, DISC 87.88/SEL 80.95/FWD 63.64 +1017.3 measured only; replaces cycle94yfit10 (kept, archived)
}

# Original verified Best N per system (full values, pre-division).
SYSTEM_BEST_N_FULL = {
    SYSTEM_CYCLE60: 83,   # C60-03 -- January
    SYSTEM_CYCLE85: 104,   # C85-23 -- February
    SYSTEM_CYCLE85B: 104,   # BRIEF22 C19 February improved (as C85-23 + C96-N082)
    SYSTEM_CYCLE86: 86,   # C86-24 -- March
    SYSTEM_CYCLE86B: 86,   # BRIEF22 C01 March improved (as C86-24)
    SYSTEM_CYCLE87: 104,   # C87-24 -- April
    SYSTEM_CYCLE88: 66,   # C88-03 -- May
    SYSTEM_CYCLE89: 84,   # C89-21 -- June
    SYSTEM_CYCLE78: 103,   # C78-34 -- July
    SYSTEM_CYCLE78D: 103,   # R2 D3 July improved (month N carried from cycle78)
    SYSTEM_CYCLE78E: 103,   # Plan E E09 July improved (month N carried; own sizing grid pass N=100, at 103 peak margin 57.99%)
    SYSTEM_CYCLE78F: 103,   # RR 1:1 July validated, lowered standard (month N carried)
    SYSTEM_CYCLE78G: 103,   # RR 1:1 NEW-COMBO July validated under the LOWERED STANDARD (month N carried)
    SYSTEM_CYCLE78H: 103,
    SYSTEM_CYCLE78I: 103,   # M5R71A01 July equation install (as 78h; month N carried)
    SYSTEM_CYCLE78J: 103,   # R440-WDIV-PROT July campaign-champion install (as 78i; month N carried)
    SYSTEM_CYCLE78K: 103,   # RR12 JSTACK-N2 July install (as 78j; month N carried)
    SYSTEM_CYCLE78L: 103,   # RR13 JSTACK-F15 July install (as 78k; month N carried)
    SYSTEM_CYCLE78M: 103,   # EXT35 JSTACK-F10 July install (as 78l; month N carried)
    SYSTEM_CYCLE67: 121,   # C67-04 -- August
    SYSTEM_CYCLE67Q: 121,   # RR 1:1 August composition install (as 67; month N carried)
    SYSTEM_CYCLE67R: 121,   # M5R97A04 August equation install (as 67q; month N carried)
    SYSTEM_CYCLE67S: 121,   # FIXONLY August campaign-champion install (as 67r; month N carried)
    SYSTEM_CYCLE67T: 121,   # RR12 WSTACK-N3 August install (as 67s; month N carried)
    SYSTEM_CYCLE67U: 121,   # RR13 WSTACK-F60 August install (as 67t; month N carried)
    SYSTEM_CYCLE67W: 121,   # EXT35 WSTACK-D15-F40 August install (as 67u; month N carried)
    SYSTEM_CYCLE67Y: 121,   # August Aug50B R50 main (month N carried from 67w; no sizing study -- live sizing stays 0.01 lots flat under the standing live law)
    SYSTEM_CYCLE91: 83,   # C91-15 -- September
    SYSTEM_CYCLE92: 83,   # C92-24 -- October
    SYSTEM_CYCLE93: 83,   # C93-24 -- November
    SYSTEM_CYCLE94: 105,   # C94-23 -- December
    SYSTEM_CYCLE287: 83,   # C287 stack -- September second best (as C91-15)
    SYSTEM_CYCLE274: 105,   # C274 stack -- December second best (as C94-23)
    SYSTEM_CYCLE93B: 83,   # BRIEF21 C20a November improved (as C93-24)
    SYSTEM_CYCLE94B: 105,   # BRIEF21 C20a December improved (as C94-23)
    SYSTEM_CYCLE60B: 83,   # BRIEF23 C20_STACK January improved (as C60-03; no winner-specific Best N recorded)
    SYSTEM_CYCLE60C: 83,   # ROBUSTNESS-FIX D21-RC January validated (as C60_STACK; month N carried)
    SYSTEM_CYCLE60D: 83,   # DIFFWAY W1 January validated (as 60c; month N carried)
    SYSTEM_CYCLE60E: 83,   # RR 1:1 January composition install (as 60d; month N carried)
    SYSTEM_CYCLE60F: 83,
    SYSTEM_CYCLE60G: 83,   # R423-PJW January campaign-champion install (as 60f; month N carried)
    SYSTEM_CYCLE60H: 83,   # RR12 JSTACK-N2 January install (as 60g; month N carried)
    SYSTEM_CYCLE60I: 83,   # RR13 JSTACK-F8 January install (as 60h; month N carried)
    SYSTEM_CYCLE60J: 83,   # EXT35 JSTACK-WPC-B0W30-F10 January install (as 60i; month N carried)
    SYSTEM_CYCLE60K: 83,   # EXT9 R400 January install (as 60j; month N carried)
    SYSTEM_CYCLE87B: 104,   # BRIEF21 C20a April improved (as C87-24)
    SYSTEM_CYCLE88N: 66,   # NEW8 E07 May improved (as C88-03)
    SYSTEM_CYCLE88O: 66,   # RR 1:1 May composition install (as 88n; month N carried)
    SYSTEM_CYCLE88P: 66,   # M5R23A02 May equation install (as 88o; month N carried)
    SYSTEM_CYCLE88Q: 66,   # R492-ARB May campaign-champion install (as 88p; month N carried)
    SYSTEM_CYCLE88R: 66,   # RR12 MSTACK-N3 May install (as 88q; month N carried)
    SYSTEM_CYCLE88S: 66,   # RR13 MSTACK-F12 May install (as 88r; month N carried)
    SYSTEM_CYCLE88T: 66,   # EXT35 MSTACK-F10 May install (as 88s; month N carried)
    SYSTEM_CYCLE89N: 84,   # NEW8 P07 June improved (as C89-21)
    SYSTEM_CYCLE91N: 83,   # NEW8 D26+P07 September improved (as C91-15)
    SYSTEM_CYCLE93N: 83,   # NEW8 B-4 partner November improved (as C93-24)
    SYSTEM_CYCLE93P: 83,   # NEW8 B-7 November improved (as C93-24; B-7 sizing at Best N=83)
    SYSTEM_CYCLE92E: 83,   # NEW8 E07 October second best (as C92-24)
    SYSTEM_CYCLE67P: 121,   # NEW8 P07 August second best (as C67-04)
    SYSTEM_CYCLE87C: 104,   # B-2 Q09 + P-VOTE April improved (as C87-24)
    SYSTEM_CYCLE89P: 84,   # NEW8 Plan B-9 June improved (as C89-21)
    SYSTEM_CYCLE89Q: 84,   # RR 1:1 June validated (as 89p; month N carried)
    SYSTEM_CYCLE89R: 84,   # RR 1:1 June validated, lowered standard (month N carried)
    SYSTEM_CYCLE89T: 84,   # M5R23A01 June equation install (as 89r; month N carried)
    SYSTEM_CYCLE89U: 84,   # R493-PPH June campaign-champion install (as 89t; month N carried)
    SYSTEM_CYCLE89V: 84,   # RR12 JuneStack-N4 June install (as 89u; month N carried)
    SYSTEM_CYCLE89W: 84,   # RR13 JuneStack-F30 June install (as 89v; month N carried)
    SYSTEM_CYCLE89X: 84,   # EXT35 JuneStack-DPF20C25-F20 June install (as 89w; month N carried)
    SYSTEM_CYCLE89Y: 84,   # June Jun100B R16 main (month N carried from 89x; no sizing study -- live sizing stays 0.01 lots flat under the standing live law)
    SYSTEM_CYCLE91P: 83,   # NEW8 Plan B-9 September improved (as C91-15)
    SYSTEM_CYCLE91Q: 83,   # R3 R04 September improved (month N carried from cycle91p)
    SYSTEM_CYCLE91R: 83,   # B-13 OfficeAlt September (month N carried from cycle91q)
    SYSTEM_CYCLE91T: 83,   # RR 1:1 September validated (as 91r; month N carried)
    SYSTEM_CYCLE91U: 83,   # RR 1:1 NEW-COMBO September validated under the LOWERED STANDARD (as 91r; month N carried)
    SYSTEM_CYCLE91V: 83,   # M5R23A01 September equation install (as 91u; month N carried)
    SYSTEM_CYCLE91W: 83,   # R494-GAPW September campaign-champion install (as 91v; month N carried)
    SYSTEM_CYCLE91X: 83,   # RR12 SSTACK-N2 September install (as 91w; month N carried)
    SYSTEM_CYCLE91Y: 83,   # RR13 SSTACK-F20 September install (as 91x; month N carried)
    SYSTEM_CYCLE91Z: 83,   # EXT35 SSTACK-F10 September install (as 91y; month N carried)
    SYSTEM_CYCLE93Q: 83,   # P-BRANCH Plan C November improved (as C93-24)
    SYSTEM_CYCLE91S: 83,   # NEW8 Plan B-9 Track B September second best (as C91-15)
    SYSTEM_CYCLE94S: 105,   # NEW8 Plan B-6 SB-REDO December second best (as C94-23)
    SYSTEM_CYCLE86S: 86,   # NEW8 Plan B-6 SB-REDO March second best (as C86-24)
    SYSTEM_CYCLE93S: 83,   # NEW8 P-BRANCH Track B November second best (as C93-24)
    SYSTEM_CYCLE87S: 104,   # NEW8 P-VOTE Track B April second best (as C87-24)
    SYSTEM_CYCLE86C: 86,   # P-REPLACE Track A March improved (as C86-24)
    SYSTEM_CYCLE93R: 83,   # P-REPLACE Track A November improved (as C93-24)
    SYSTEM_CYCLE93T: 83,   # NOV40 R2D11 November improved (month N carried from cycle93r)
    SYSTEM_CYCLE93U: 100,   # SL-FIX R2 T20 November improved (own sizing-grid pass at N=100)
    SYSTEM_CYCLE93W: 100,   # ROBUSTNESS-FIX D21-RC November validated (as 93u; month N carried)
    SYSTEM_CYCLE93X: 100,   # NOV20-SL4 N09 November validated (as 93w; month N carried)
    SYSTEM_CYCLE93AA: 100,   # 10CYC-R2 R1 November validated (as 93x; month N carried)
    SYSTEM_CYCLE93AC: 100,   # RR 1:1 November composition install (as 93aa; month N carried)
    SYSTEM_CYCLE93AD: 100,   # M5R143A02 November equation install (as 93ac; month N carried)
    SYSTEM_CYCLE93AE: 100,   # B40__S20__winXband November improvement-round install (as 93ad; month N carried)
    SYSTEM_CYCLE93AF: 100,   # R496-PARB November campaign-champion install (as 93ae; month N carried)
    SYSTEM_CYCLE93AG: 100,   # RR12 NovStack-N2 November install (as 93af; month N carried)
    SYSTEM_CYCLE93AH: 100,   # RR13 NovStack-F60 November install (as 93ag; month N carried)
    SYSTEM_CYCLE93AI: 100,   # EXT6 NovStack-BRA0-NFC-DENS0-F35 November install (as 93ah; month N carried)
    SYSTEM_CYCLE93AJ: 100,   # EXT10 NovStack-DFC-PARB-3TF-F30 November install (as 93ai; month N carried)
    SYSTEM_CYCLE93Y: 100,   # November Nov50B R17 main (month N carried from 93aj; no sizing study -- live sizing stays 0.01 lots flat under the standing live law)
    SYSTEM_CYCLE94C: 105,   # P-REGIME Track A + Plan C December improved (as C94-23)
    SYSTEM_CYCLE85C: 104,   # R2 A16 February improved (as C85-23)
    SYSTEM_CYCLE85D: 104,   # R2 A16+X12 February improved (month N carried from cycle85c)
    SYSTEM_CYCLE85E: 104,   # R3 C01 February improved (month N carried from cycle85d)
    SYSTEM_CYCLE85F: 104,   # RISK6 C18 February improved (month N carried from cycle85e)
    SYSTEM_CYCLE85G: 104,   # ROBUSTNESS-FIX D21-RC February validated (as 85f; month N carried)
    SYSTEM_CYCLE85J: 104,   # RR 1:1 February composition install (as 85g; month N carried)
    SYSTEM_CYCLE85K: 104,
    SYSTEM_CYCLE85L: 104,
    SYSTEM_CYCLE85M: 104,   # M5R73A02 February equation install (as 85l; month N carried)
    SYSTEM_CYCLE85N: 104,   # R478-DW February campaign-champion install (as 85m; month N carried)
    SYSTEM_CYCLE85O: 104,   # RR12 FSTACK-N February install (as 85n; month N carried)
    SYSTEM_CYCLE85P: 104,   # RR13 FSTACK-F40 February install (as 85o; month N carried)
    SYSTEM_CYCLE85R: 104,   # EXT35 FSTACK-PW20-F30 February install (as 85p; month N carried)
    SYSTEM_CYCLE85S: 104,   # EXT9 R401 February install (as 85r; month N carried)
    SYSTEM_CYCLE85I: 104,   # 10CYC-R2 R9 February validated (as 85g; month N carried)
    SYSTEM_CYCLE92C: 83,   # R2 C14 October improved (as C92-24)
    SYSTEM_CYCLE92D: 83,   # RR 1:1 October composition install (as 92c; month N carried)
    SYSTEM_CYCLE92F: 83,
    SYSTEM_CYCLE92G: 83,   # M5R23A06 October equation install (as 92f; month N carried)
    SYSTEM_CYCLE92H: 83,   # F08 October improvement-round install (as 92g; month N carried)
    SYSTEM_CYCLE92I: 83,   # R442-ARB October campaign-champion install (as 92h; month N carried)
    SYSTEM_CYCLE92J: 83,   # RR12 OSTACK-N4 October install (as 92i; month N carried)
    SYSTEM_CYCLE92K: 83,   # RR13 OSTACK-F8 October install (as 92j; month N carried)
    SYSTEM_CYCLE92L: 83,   # EXT35 OSTACK-N5-F10 October install (as 92k; month N carried)
    SYSTEM_CYCLE92Y: 83,   # October Oct50B R38 main (month N carried from 92l; no sizing study -- live sizing stays 0.01 lots flat under the standing live law)
    SYSTEM_CYCLE94D: 105,   # R2 D19 December improved (as C94-23)
    SYSTEM_CYCLE94E: 105,   # R3 P15 December improved (month N carried from cycle94d)
    SYSTEM_CYCLE94F: 105,   # RISK6 C15 December improved (month N carried from cycle94e)
    SYSTEM_CYCLE94G: 150,   # Plan E E03 December accepted (own sizing-grid pass)
    SYSTEM_CYCLE94H: 150,   # ROBUSTNESS-FIX D21-RC December validated (as 94g; month N carried)
    SYSTEM_CYCLE94I: 150,   # RISKOPT5 C2 December validated (as 94h; month N carried)
    SYSTEM_CYCLE94J: 150,   # RR 1:1 December composition install (as 94i; month N carried)
    SYSTEM_CYCLE94K: 150,
    SYSTEM_CYCLE94L: 150,
    SYSTEM_CYCLE94M: 150,   # M5R23A02 December equation install (as 94l; month N carried)
    SYSTEM_CYCLE94N: 150,   # R444-ARB2 December campaign-champion install (as 94m; month N carried)
    SYSTEM_CYCLE94O: 150,   # RR12 DSTACK-N December install (as 94n; month N carried)
    SYSTEM_CYCLE94P: 150,   # RR13 DSTACK-F8 December install (as 94o; month N carried)
    SYSTEM_CYCLE94Q: 150,   # EXT6 DSTACK-BMR0-NFC-DENS0-F10 December install (as 94p; month N carried)
    SYSTEM_CYCLE94R: 150,   # EXT7 DSTACK-BMR0-NFC-DENS0-MNF27.5-F40 December install (as 94q; month N carried)
    SYSTEM_CYCLE94T: 150,   # EXT10 R452 December install (as 94r; month N carried)
    SYSTEM_CYCLE94U: 150,   # s191_c10 December install (month N carried from 94t; this design has no sizing study -- live sizing stays 0.01 lots flat under the standing live law)
    SYSTEM_CYCLE94V: 150,   # December combined main (month N carried from 94u; the sub-cycle designs have no sizing study -- live sizing stays 0.01 lots flat under the standing live law)
    SYSTEM_CYCLE94Y: 150,   # December Dec50B R4 main (month N carried from 94v; no sizing study -- live sizing stays 0.01 lots flat under the standing live law)
    SYSTEM_CYCLE94YFIT10: 150,
    SYSTEM_CYCLE94B500: 150,   # December B500 carried
    SYSTEM_CYCLE94R100: 150,   # December R100 (carried)   # December cycle94yfit10 improved main (month N carried from 94y; no sizing study -- live sizing stays 0.01 lots flat)
    SYSTEM_CYCLE87F: 150,   # Plan E E04 April accepted (own sizing-grid pass)
    SYSTEM_CYCLE87G: 150,   # SL4-10CYC D6 April validated (as 87f; month N carried)
    SYSTEM_CYCLE87H: 150,   # 10CYC-R2 R1 April validated (as 87g; month N carried)
    SYSTEM_CYCLE87I: 150,   # R5 April validated (as 87h; month N carried)
    SYSTEM_CYCLE87J: 150,   # RR 1:1 April validated (as 87i; month N carried)
    SYSTEM_CYCLE87K: 150,
    SYSTEM_CYCLE87L: 150,   # M5R23A06 April equation install (as 87k; month N carried)
    SYSTEM_CYCLE87M: 150,   # R448-PVHI April campaign-champion install (as 87l; month N carried)
    SYSTEM_CYCLE87N: 150,   # RR12 ASTACK-N April install (as 87m; month N carried)
    SYSTEM_CYCLE87O: 150,   # RR13 ASTACK-F20 April install (as 87n; month N carried)
    SYSTEM_CYCLE87P: 150,   # EXT35 ASTACK-F18 April install (as 87o; month N carried)
    SYSTEM_CYCLE86D: 86,   # R2 M18 March improved (month N carried from cycle86c)
    SYSTEM_CYCLE86E: 86,   # R3 D10 March improved (month N carried from cycle86d)
    SYSTEM_CYCLE86F: 86,   # RISK6 C10 March improved (month N carried from cycle86e)
    SYSTEM_CYCLE86G: 86,   # SL4-10CYC D5 March validated (as 86f; month N carried)
    SYSTEM_CYCLE86H: 86,   # FIX-BLOCKED S18-M1 March validated (as 86g; month N carried)
    SYSTEM_CYCLE86I: 86,   # RR 1:1 March composition install (as 86h; month N carried)
    SYSTEM_CYCLE86J: 86,
    SYSTEM_CYCLE86K: 86,
    SYSTEM_CYCLE86L: 86,   # R100A06 March equation install (as 86k; month N carried)
    SYSTEM_CYCLE86M: 86,   # RR12 CELLEXC-N3-STACK March install (as 86l; month N carried)
    SYSTEM_CYCLE86N: 86,   # RR13 CELLEXC-F40 March install (as 86m; month N carried)
    SYSTEM_CYCLE86O: 86,   # EXT35 CELLEXC-F30 March install (as 86n; month N carried)
    SYSTEM_CYCLE87D: 104,   # R2 C19 April improved (month N carried from cycle87c)
    SYSTEM_CYCLE87E: 104,   # R3 R01 April improved (month N carried from cycle87d)
}

# ACTIVE Best N values (user order 2026-10-26): every month's Best N
# DIVIDED BY 3 -- the exact values of the verified 2026-10-25 div3
# prediction simulation. Position sizing uses these; the full values
# above are kept for reference only.
SYSTEM_BEST_N = {
    SYSTEM_CYCLE60: 27.666666666666668,   # C60-03 -- January (83 / 3)
    SYSTEM_CYCLE85: 34.666666666666664,   # C85-23 -- February (104 / 3)
    SYSTEM_CYCLE85B: 34.666666666666664,   # BRIEF22 C19 February improved (104 / 3)
    SYSTEM_CYCLE86: 28.666666666666668,   # C86-24 -- March (86 / 3)
    SYSTEM_CYCLE86B: 28.666666666666668,   # BRIEF22 C01 March improved (86 / 3)
    SYSTEM_CYCLE87: 34.666666666666664,   # C87-24 -- April (104 / 3)
    SYSTEM_CYCLE88: 22.0,   # C88-03 -- May (66 / 3)
    SYSTEM_CYCLE89: 28.0,   # C89-21 -- June (84 / 3)
    SYSTEM_CYCLE78: 34.333333333333336,   # C78-34 -- July (103 / 3)
    SYSTEM_CYCLE78D: 34.333333333333336,   # R2 D3 July improved (103 / 3)
    SYSTEM_CYCLE78E: 34.333333333333336,   # Plan E E09 July improved (103 / 3)
    SYSTEM_CYCLE78F: 34.333333333333336,   # RR 1:1 July validated, lowered standard (103 / 3)
    SYSTEM_CYCLE78G: 34.333333333333336,   # RR 1:1 NEW-COMBO July validated under the LOWERED STANDARD (103 / 3)
    SYSTEM_CYCLE78H: 34.333333333333336,
    SYSTEM_CYCLE78I: 34.333333333333336,   # M5R71A01 July equation install (103 / 3)
    SYSTEM_CYCLE67: 40.333333333333336,   # C67-04 -- August (121 / 3)
    SYSTEM_CYCLE78J: 34.333333333333336,   # R440-WDIV-PROT July campaign-champion install (103 / 3)
    SYSTEM_CYCLE78K: 34.333333333333336,   # RR12 JSTACK-N2 July install (103 / 3)
    SYSTEM_CYCLE78L: 34.333333333333336,   # RR13 JSTACK-F15 July install (103 / 3)
    SYSTEM_CYCLE78M: 34.333333333333336,   # EXT35 JSTACK-F10 July install (103 / 3)
    SYSTEM_CYCLE67Q: 40.333333333333336,   # RR 1:1 August composition install (121 / 3)
    SYSTEM_CYCLE67R: 40.333333333333336,   # M5R97A04 August equation install (121 / 3)
    SYSTEM_CYCLE91: 27.666666666666668,   # C91-15 -- September (83 / 3)
    SYSTEM_CYCLE67S: 40.333333333333336,   # FIXONLY August campaign-champion install (121 / 3)
    SYSTEM_CYCLE67T: 40.333333333333336,   # RR12 WSTACK-N3 August install (121 / 3)
    SYSTEM_CYCLE67U: 40.333333333333336,   # RR13 WSTACK-F60 August install (121 / 3)
    SYSTEM_CYCLE67W: 40.333333333333336,   # EXT35 WSTACK-D15-F40 August install (121 / 3)
    SYSTEM_CYCLE67Y: 40.333333333333336,   # August Aug50B R50 main (121 / 3, carried)
    SYSTEM_CYCLE92: 27.666666666666668,   # C92-24 -- October (83 / 3)
    SYSTEM_CYCLE93: 27.666666666666668,   # C93-24 -- November (83 / 3)
    SYSTEM_CYCLE94: 35.0,   # C94-23 -- December (105 / 3)
    SYSTEM_CYCLE287: 27.666666666666668,   # C287 stack -- September second best (as C91-15)
    SYSTEM_CYCLE274: 35.0,   # C274 stack -- December second best (as C94-23)
    SYSTEM_CYCLE93B: 27.666666666666668,   # BRIEF21 C20a November improved (83 / 3)
    SYSTEM_CYCLE94B: 35.0,   # BRIEF21 C20a December improved (105 / 3)
    SYSTEM_CYCLE60B: 27.666666666666668,   # BRIEF23 C20_STACK January improved (83 / 3)
    SYSTEM_CYCLE60C: 27.666666666666668,   # ROBUSTNESS-FIX D21-RC January validated (83 / 3)
    SYSTEM_CYCLE60D: 27.666666666666668,   # DIFFWAY W1 January validated (83 / 3)
    SYSTEM_CYCLE60E: 27.666666666666668,   # RR 1:1 January composition install (83 / 3)
    SYSTEM_CYCLE60F: 27.666666666666668,
    SYSTEM_CYCLE87B: 34.666666666666664,   # BRIEF21 C20a April improved (104 / 3)
    SYSTEM_CYCLE60G: 27.666666666666668,   # R423-PJW January campaign-champion install (83 / 3)
    SYSTEM_CYCLE60H: 27.666666666666668,   # RR12 JSTACK-N2 January install (83 / 3)
    SYSTEM_CYCLE60I: 27.666666666666668,   # RR13 JSTACK-F8 January install (83 / 3)
    SYSTEM_CYCLE60J: 27.666666666666668,   # EXT35 JSTACK-WPC-B0W30-F10 January install (83 / 3)
    SYSTEM_CYCLE60K: 27.666666666666668,   # EXT9 R400 January install (83 / 3)
    SYSTEM_CYCLE88N: 22.0,   # NEW8 E07 May improved (66 / 3)
    SYSTEM_CYCLE88O: 22.0,   # RR 1:1 May composition install (66 / 3)
    SYSTEM_CYCLE88P: 22.0,   # M5R23A02 May equation install (66 / 3)
    SYSTEM_CYCLE89N: 28.0,   # NEW8 P07 June improved (84 / 3)
    SYSTEM_CYCLE88Q: 22.0,   # R492-ARB May campaign-champion install (66 / 3)
    SYSTEM_CYCLE88R: 22.0,   # RR12 MSTACK-N3 May install (66 / 3)
    SYSTEM_CYCLE88S: 22.0,   # RR13 MSTACK-F12 May install (66 / 3)
    SYSTEM_CYCLE88T: 22.0,   # EXT35 MSTACK-F10 May install (66 / 3)
    SYSTEM_CYCLE91N: 27.666666666666668,   # NEW8 D26+P07 September improved (83 / 3)
    SYSTEM_CYCLE93N: 27.666666666666668,   # NEW8 B-4 partner November improved (83 / 3)
    SYSTEM_CYCLE93P: 27.666666666666668,   # NEW8 B-7 November improved (83 / 3)
    SYSTEM_CYCLE92E: 27.666666666666668,   # NEW8 E07 October second best (83 / 3)
    SYSTEM_CYCLE67P: 40.333333333333336,   # NEW8 P07 August second best (121 / 3)
    SYSTEM_CYCLE87C: 34.666666666666664,   # B-2 Q09 + P-VOTE April improved (104 / 3)
    SYSTEM_CYCLE89P: 28.0,   # NEW8 Plan B-9 June improved (84 / 3)
    SYSTEM_CYCLE89Q: 28.0,   # RR 1:1 June validated (84 / 3)
    SYSTEM_CYCLE89R: 28.0,   # RR 1:1 June validated, lowered standard (84 / 3)
    SYSTEM_CYCLE89T: 28.0,   # M5R23A01 June equation install (84 / 3)
    SYSTEM_CYCLE91P: 27.666666666666668,   # NEW8 Plan B-9 September improved (83 / 3)
    SYSTEM_CYCLE89U: 28.0,   # R493-PPH June campaign-champion install (84 / 3)
    SYSTEM_CYCLE89V: 28.0,   # RR12 JuneStack-N4 June install (84 / 3)
    SYSTEM_CYCLE89W: 28.0,   # RR13 JuneStack-F30 June install (84 / 3)
    SYSTEM_CYCLE89X: 28.0,   # EXT35 JuneStack-DPF20C25-F20 June install (84 / 3)
    SYSTEM_CYCLE89Y: 28.0,   # June Jun100B R16 main (84 / 3, carried)
    SYSTEM_CYCLE91Q: 27.666666666666668,   # R3 R04 September improved (83 / 3)
    SYSTEM_CYCLE91R: 27.666666666666668,   # B-13 OfficeAlt September (83 / 3)
    SYSTEM_CYCLE91T: 27.666666666666668,   # RR 1:1 September validated (83 / 3)
    SYSTEM_CYCLE91U: 27.666666666666668,   # RR 1:1 NEW-COMBO September validated under the LOWERED STANDARD (83 / 3)
    SYSTEM_CYCLE91V: 27.666666666666668,   # M5R23A01 September equation install (83 / 3)
    SYSTEM_CYCLE93Q: 27.666666666666668,   # P-BRANCH Plan C November improved (83 / 3)
    SYSTEM_CYCLE91W: 27.666666666666668,   # R494-GAPW September campaign-champion install (83 / 3)
    SYSTEM_CYCLE91X: 27.666666666666668,   # RR12 SSTACK-N2 September install (83 / 3)
    SYSTEM_CYCLE91Y: 27.666666666666668,   # RR13 SSTACK-F20 September install (83 / 3)
    SYSTEM_CYCLE91Z: 27.666666666666668,   # EXT35 SSTACK-F10 September install (83 / 3)
    SYSTEM_CYCLE91S: 27.666666666666668,   # NEW8 Plan B-9 Track B September second best (83 / 3)
    SYSTEM_CYCLE94S: 35.0,   # NEW8 Plan B-6 SB-REDO December second best (105 / 3)
    SYSTEM_CYCLE86S: 28.666666666666668,   # NEW8 Plan B-6 SB-REDO March second best (86 / 3)
    SYSTEM_CYCLE93S: 27.666666666666668,   # NEW8 P-BRANCH Track B November second best (83 / 3)
    SYSTEM_CYCLE87S: 34.666666666666664,   # NEW8 P-VOTE Track B April second best (104 / 3)
    SYSTEM_CYCLE86C: 28.666666666666668,   # P-REPLACE Track A March improved (86 / 3)
    SYSTEM_CYCLE93R: 27.666666666666668,   # P-REPLACE Track A November improved (83 / 3)
    SYSTEM_CYCLE93T: 27.666666666666668,   # NOV40 R2D11 November improved (83 / 3)
    SYSTEM_CYCLE93U: 33.333333333333336,   # SL-FIX R2 T20 November improved (100 / 3)
    SYSTEM_CYCLE93W: 33.333333333333336,   # ROBUSTNESS-FIX D21-RC November validated (100 / 3)
    SYSTEM_CYCLE93X: 33.333333333333336,   # NOV20-SL4 N09 November validated (100 / 3)
    SYSTEM_CYCLE93AA: 33.333333333333336,   # 10CYC-R2 R1 November validated (100 / 3)
    SYSTEM_CYCLE93AC: 33.333333333333336,   # RR 1:1 November composition install (100 / 3)
    SYSTEM_CYCLE93AD: 33.333333333333336,   # M5R143A02 November equation install (100 / 3)
    SYSTEM_CYCLE93AE: 33.333333333333336,   # B40__S20__winXband November improvement-round install (100 / 3)
    SYSTEM_CYCLE94C: 35.0,   # P-REGIME Track A + Plan C December improved (105 / 3)
    SYSTEM_CYCLE93AF: 33.333333333333336,   # R496-PARB November campaign-champion install (100 / 3)
    SYSTEM_CYCLE93AG: 33.333333333333336,   # RR12 NovStack-N2 November install (100 / 3)
    SYSTEM_CYCLE93AH: 33.333333333333336,   # RR13 NovStack-F60 November install (100 / 3)
    SYSTEM_CYCLE93AI: 33.333333333333336,   # EXT6 NovStack-BRA0-NFC-DENS0-F35 November install (100 / 3)
    SYSTEM_CYCLE93AJ: 33.333333333333336,   # EXT10 NovStack-DFC-PARB-3TF-F30 November install (100 / 3)
    SYSTEM_CYCLE93Y: 33.333333333333336,   # November Nov50B R17 main (100 / 3, carried)
    SYSTEM_CYCLE85C: 34.666666666666664,   # R2 A16 February improved (104 / 3)
    SYSTEM_CYCLE85D: 34.666666666666664,   # R2 A16+X12 February improved (104 / 3)
    SYSTEM_CYCLE85E: 34.666666666666664,   # R3 C01 February improved (104 / 3)
    SYSTEM_CYCLE85F: 34.666666666666664,   # RISK6 C18 February improved (104 / 3)
    SYSTEM_CYCLE85G: 34.666666666666664,   # ROBUSTNESS-FIX D21-RC February validated (104 / 3)
    SYSTEM_CYCLE85J: 34.666666666666664,   # RR 1:1 February composition install (104 / 3)
    SYSTEM_CYCLE85K: 34.666666666666664,
    SYSTEM_CYCLE85L: 34.666666666666664,
    SYSTEM_CYCLE85M: 34.666666666666664,   # M5R73A02 February equation install (104 / 3)
    SYSTEM_CYCLE85I: 34.666666666666664,   # 10CYC-R2 R9 February validated (104 / 3)
    SYSTEM_CYCLE85N: 34.666666666666664,   # R478-DW February campaign-champion install (104 / 3)
    SYSTEM_CYCLE85O: 34.666666666666664,   # RR12 FSTACK-N February install (104 / 3)
    SYSTEM_CYCLE85P: 34.666666666666664,   # RR13 FSTACK-F40 February install (104 / 3)
    SYSTEM_CYCLE85R: 34.666666666666664,   # EXT35 FSTACK-PW20-F30 February install (104 / 3)
    SYSTEM_CYCLE85S: 34.666666666666664,   # EXT9 R401 February install (104 / 3)
    SYSTEM_CYCLE92C: 27.666666666666668,   # R2 C14 October improved (83 / 3)
    SYSTEM_CYCLE92D: 27.666666666666668,   # RR 1:1 October composition install (83 / 3)
    SYSTEM_CYCLE92F: 27.666666666666668,
    SYSTEM_CYCLE92G: 27.666666666666668,   # M5R23A06 October equation install (83 / 3)
    SYSTEM_CYCLE92H: 27.666666666666668,   # F08 October improvement-round install (83 / 3)
    SYSTEM_CYCLE94D: 35.0,   # R2 D19 December improved (105 / 3)
    SYSTEM_CYCLE92I: 27.666666666666668,   # R442-ARB October campaign-champion install (83 / 3)
    SYSTEM_CYCLE92J: 27.666666666666668,   # RR12 OSTACK-N4 October install (83 / 3)
    SYSTEM_CYCLE92K: 27.666666666666668,   # RR13 OSTACK-F8 October install (83 / 3)
    SYSTEM_CYCLE92L: 27.666666666666668,   # EXT35 OSTACK-N5-F10 October install (83 / 3)
    SYSTEM_CYCLE92Y: 27.666666666666668,   # October Oct50B R38 main (83 / 3, carried)
    SYSTEM_CYCLE94E: 35.0,   # R3 P15 December improved (105 / 3)
    SYSTEM_CYCLE94F: 35.0,   # RISK6 C15 December improved (105 / 3)
    SYSTEM_CYCLE94G: 50.0,   # Plan E E03 December accepted (150 / 3)
    SYSTEM_CYCLE94H: 50.0,   # ROBUSTNESS-FIX D21-RC December validated (150 / 3)
    SYSTEM_CYCLE94I: 50.0,   # RISKOPT5 C2 December validated (150 / 3)
    SYSTEM_CYCLE94J: 50.0,   # RR 1:1 December composition install (150 / 3)
    SYSTEM_CYCLE94K: 50.0,
    SYSTEM_CYCLE94L: 50.0,
    SYSTEM_CYCLE94M: 50.0,   # M5R23A02 December equation install (150 / 3)
    SYSTEM_CYCLE87F: 50.0,   # Plan E E04 April accepted (150 / 3)
    SYSTEM_CYCLE94N: 50.0,   # R444-ARB2 December campaign-champion install (150 / 3)
    SYSTEM_CYCLE94O: 50.0,   # RR12 DSTACK-N December install (150 / 3)
    SYSTEM_CYCLE94P: 50.0,   # RR13 DSTACK-F8 December install (150 / 3)
    SYSTEM_CYCLE94Q: 50.0,   # EXT6 DSTACK-BMR0-NFC-DENS0-F10 December install (150 / 3)
    SYSTEM_CYCLE94R: 50.0,   # EXT7 DSTACK-BMR0-NFC-DENS0-MNF27.5-F40 December install (150 / 3)
    SYSTEM_CYCLE94T: 50.0,   # EXT10 R452 December install (150 / 3)
    SYSTEM_CYCLE94U: 50.0,   # s191_c10 December install (150 / 3, carried)
    SYSTEM_CYCLE94V: 50.0,   # December combined main (150 / 3, carried)
    SYSTEM_CYCLE94Y: 50.0,   # December Dec50B R4 main (150 / 3, carried)
    SYSTEM_CYCLE94YFIT10: 50.0,
    SYSTEM_CYCLE94B500: 50.0,
    SYSTEM_CYCLE94R100: 50.0,   # December R100 (150/3)   # December cycle94yfit10 improved main (150 / 3, carried)
    SYSTEM_CYCLE87G: 50.0,   # SL4-10CYC D6 April validated (150 / 3)
    SYSTEM_CYCLE87H: 50.0,   # 10CYC-R2 R1 April validated (150 / 3)
    SYSTEM_CYCLE87I: 50.0,   # R5 April validated (150 / 3)
    SYSTEM_CYCLE87J: 50.0,   # RR 1:1 April validated (150 / 3)
    SYSTEM_CYCLE87K: 50.0,
    SYSTEM_CYCLE87L: 50.0,   # M5R23A06 April equation install (150 / 3)
    SYSTEM_CYCLE86D: 28.666666666666668,   # R2 M18 March improved (86 / 3)
    SYSTEM_CYCLE87M: 50.0,   # R448-PVHI April campaign-champion install (150 / 3)
    SYSTEM_CYCLE87N: 50.0,   # RR12 ASTACK-N April install (150 / 3)
    SYSTEM_CYCLE87O: 50.0,   # RR13 ASTACK-F20 April install (150 / 3)
    SYSTEM_CYCLE87P: 50.0,   # EXT35 ASTACK-F18 April install (150 / 3)
    SYSTEM_CYCLE86E: 28.666666666666668,   # R3 D10 March improved (86 / 3)
    SYSTEM_CYCLE86F: 28.666666666666668,   # RISK6 C10 March improved (86 / 3)
    SYSTEM_CYCLE86G: 28.666666666666668,   # SL4-10CYC D5 March validated (86 / 3)
    SYSTEM_CYCLE86H: 28.666666666666668,   # FIX-BLOCKED S18-M1 March validated (86 / 3)
    SYSTEM_CYCLE86I: 28.666666666666668,   # RR 1:1 March composition install (86 / 3)
    SYSTEM_CYCLE86J: 28.666666666666668,
    SYSTEM_CYCLE86K: 28.666666666666668,
    SYSTEM_CYCLE86L: 28.666666666666668,   # R100A06 March equation install (86 / 3)
    SYSTEM_CYCLE86M: 28.666666666666668,   # RR12 CELLEXC-N3-STACK March install (86 / 3)
    SYSTEM_CYCLE86N: 28.666666666666668,   # RR13 CELLEXC-F40 March install (86 / 3)
    SYSTEM_CYCLE86O: 28.666666666666668,   # EXT35 CELLEXC-F30 March install (86 / 3)
    SYSTEM_CYCLE87D: 34.666666666666664,   # R2 C19 April improved (104 / 3)
    SYSTEM_CYCLE87E: 34.666666666666664,   # R3 R01 April improved (104 / 3)
}

# SECOND-BEST REMOVED (user order, path-fix programme update 2026-11-06): the app is BEST-ONLY. There is no second-best registry, no combined fallback and no second-best panel; every month signals from its MONTH_SYSTEMS best cycle alone.


def best_n_for_system(name=None):
    """Active Best N for `name` (default: the active system) or None.

    Since 2026-10-26 this is the Best N DIVIDED BY 3 value from
    SYSTEM_BEST_N (user order). Use best_n_full_for_system() for the
    original undivided value."""
    n = _ACTIVE if name is None else str(name).strip().lower()
    return SYSTEM_BEST_N.get(n)


def best_n_full_for_system(name=None):
    """Original (undivided) Best N for `name`, or None."""
    n = _ACTIVE if name is None else str(name).strip().lower()
    return SYSTEM_BEST_N_FULL.get(n)


import datetime as _datetime

_ACTIVE = MONTH_SYSTEMS[_datetime.datetime.now(_datetime.timezone.utc).month]


def set_active_system(name: str) -> str:
    """Switch live-signal system (the 12 standing monthly best
    systems only; best-only since the 2026-11-06 update)."""
    global _ACTIVE
    n = str(name).strip().lower()
    if n not in (SYSTEM_CYCLE60, SYSTEM_CYCLE85, SYSTEM_CYCLE86, SYSTEM_CYCLE87, SYSTEM_CYCLE88, SYSTEM_CYCLE89, SYSTEM_CYCLE78, SYSTEM_CYCLE67, SYSTEM_CYCLE91, SYSTEM_CYCLE92, SYSTEM_CYCLE93, SYSTEM_CYCLE94, SYSTEM_CYCLE93B, SYSTEM_CYCLE94B, SYSTEM_CYCLE60B, SYSTEM_CYCLE87B, SYSTEM_CYCLE88N, SYSTEM_CYCLE89N, SYSTEM_CYCLE91N, SYSTEM_CYCLE93N, SYSTEM_CYCLE92E, SYSTEM_CYCLE67P, SYSTEM_CYCLE93P, SYSTEM_CYCLE85B, SYSTEM_CYCLE86B, SYSTEM_CYCLE87C, SYSTEM_CYCLE89P, SYSTEM_CYCLE91P, SYSTEM_CYCLE93Q, SYSTEM_CYCLE91S, SYSTEM_CYCLE94S, SYSTEM_CYCLE86S, SYSTEM_CYCLE93S, SYSTEM_CYCLE87S, SYSTEM_CYCLE86C, SYSTEM_CYCLE93R, SYSTEM_CYCLE93T, SYSTEM_CYCLE94C, SYSTEM_CYCLE85C, SYSTEM_CYCLE92C, SYSTEM_CYCLE94D, SYSTEM_CYCLE86D, SYSTEM_CYCLE87D, SYSTEM_CYCLE85D, SYSTEM_CYCLE78D, SYSTEM_CYCLE85E, SYSTEM_CYCLE86E, SYSTEM_CYCLE94E, SYSTEM_CYCLE87E, SYSTEM_CYCLE91Q, SYSTEM_CYCLE94F, SYSTEM_CYCLE85F, SYSTEM_CYCLE86F, SYSTEM_CYCLE78E, SYSTEM_CYCLE94G, SYSTEM_CYCLE87F, SYSTEM_CYCLE91R, SYSTEM_CYCLE93W, SYSTEM_CYCLE94H, SYSTEM_CYCLE94I, SYSTEM_CYCLE60C, SYSTEM_CYCLE85G, SYSTEM_CYCLE93X, SYSTEM_CYCLE86G, SYSTEM_CYCLE87G, SYSTEM_CYCLE60D, SYSTEM_CYCLE93AA, SYSTEM_CYCLE85I, SYSTEM_CYCLE87H, SYSTEM_CYCLE87I, SYSTEM_CYCLE86H, SYSTEM_CYCLE87J, SYSTEM_CYCLE89Q, SYSTEM_CYCLE87K, SYSTEM_CYCLE91T, SYSTEM_CYCLE89R, SYSTEM_CYCLE78F, SYSTEM_CYCLE78G, SYSTEM_CYCLE91U, SYSTEM_CYCLE60F, SYSTEM_CYCLE85K, SYSTEM_CYCLE78H, SYSTEM_CYCLE92F, SYSTEM_CYCLE94K, SYSTEM_CYCLE86J, SYSTEM_CYCLE94L, SYSTEM_CYCLE86K, SYSTEM_CYCLE85L, SYSTEM_CYCLE93AD, SYSTEM_CYCLE93AE, SYSTEM_CYCLE67R, SYSTEM_CYCLE85M, SYSTEM_CYCLE86L, SYSTEM_CYCLE87L, SYSTEM_CYCLE88P, SYSTEM_CYCLE89T, SYSTEM_CYCLE78I, SYSTEM_CYCLE91V, SYSTEM_CYCLE92G, SYSTEM_CYCLE92H, SYSTEM_CYCLE94M, SYSTEM_CYCLE85N, SYSTEM_CYCLE87M, SYSTEM_CYCLE88Q, SYSTEM_CYCLE89U, SYSTEM_CYCLE78J, SYSTEM_CYCLE67S, SYSTEM_CYCLE91W, SYSTEM_CYCLE92I, SYSTEM_CYCLE93AF, SYSTEM_CYCLE94N, SYSTEM_CYCLE60G, SYSTEM_CYCLE60H, SYSTEM_CYCLE85O, SYSTEM_CYCLE86M, SYSTEM_CYCLE87N, SYSTEM_CYCLE88R, SYSTEM_CYCLE89V, SYSTEM_CYCLE78K, SYSTEM_CYCLE67T, SYSTEM_CYCLE91X, SYSTEM_CYCLE92J, SYSTEM_CYCLE93AG, SYSTEM_CYCLE94O, SYSTEM_CYCLE60I, SYSTEM_CYCLE85P, SYSTEM_CYCLE86N, SYSTEM_CYCLE87O, SYSTEM_CYCLE88S, SYSTEM_CYCLE89W, SYSTEM_CYCLE78L, SYSTEM_CYCLE67U, SYSTEM_CYCLE91Y, SYSTEM_CYCLE92K, SYSTEM_CYCLE93AH, SYSTEM_CYCLE94P, SYSTEM_CYCLE60J, SYSTEM_CYCLE85R, SYSTEM_CYCLE86O, SYSTEM_CYCLE87P, SYSTEM_CYCLE88T, SYSTEM_CYCLE89X, SYSTEM_CYCLE78M, SYSTEM_CYCLE67W, SYSTEM_CYCLE91Z, SYSTEM_CYCLE92L, SYSTEM_CYCLE93AI, SYSTEM_CYCLE94Q, SYSTEM_CYCLE94R, SYSTEM_CYCLE93AJ, SYSTEM_CYCLE94T, SYSTEM_CYCLE94U, SYSTEM_CYCLE94V, SYSTEM_CYCLE94Y, SYSTEM_CYCLE94YFIT10, SYSTEM_CYCLE94R100, SYSTEM_CYCLE94B500, SYSTEM_CYCLE60V, SYSTEM_CYCLE85V, SYSTEM_CYCLE86V, SYSTEM_CYCLE87V, SYSTEM_CYCLE88V, SYSTEM_CYCLE89V2, SYSTEM_CYCLE89Y, SYSTEM_CYCLE92V, SYSTEM_CYCLE92Y, SYSTEM_CYCLE93V, SYSTEM_CYCLE93Y, SYSTEM_CYCLE78V, SYSTEM_CYCLE67V, SYSTEM_CYCLE67Y, SYSTEM_CYCLE91V2, SYSTEM_CYCLE60K, SYSTEM_CYCLE85S,):
        raise ValueError(f"unknown system {name!r}; only the 12 standing "
                         f"monthly best systems remain: "
                         f"{sorted(MONTH_SYSTEMS.values())}")
    _ACTIVE = n
    return _ACTIVE


def active_system() -> str:
    return _ACTIVE


def describe_active() -> str:
    """Human description of the ACTIVE system (branches carried over verbatim
    from the pre-purge router)."""
    if _ACTIVE == SYSTEM_CYCLE60:
        return ("cycle60 (C60-03): 32 equations (incumbent 24 walked plain "
                "+ 8 fresh GMMA/TSF/Tillson-T3 legs), entries 11:00/13:00/"
                "17:00 UTC (18:00/20:00/00:00 MMT), exactly 1 entry/check "
                "-- January @2.5-pip net +335.4 pips / leftover 62.3% / "
                "weak 1 (11/12 checks; paired LCT P 98.15%, Muse's-"
                "decision promotion, replaced C52-04)")
    if _ACTIVE == SYSTEM_CYCLE85B:
        return ("cycle85b (C85-23 + C96-N082 + BRIEF22 C19 "
                "IMPROVED): cycle85 plus the C05 EURUSD "
                "price-vol veto (volr > 1.643, fall-through) "
                "and the loose score-gated dual partner "
                "(score >= 959, cap 3) -- February @2.5-pip "
                "discovery leftover 66.21% -> 76.92% (LCT "
                "middle + strict PASS P 96.63% / q05 60.13%)")
    if _ACTIVE == SYSTEM_CYCLE85:
        return ("cycle85 (C85-23): C56-15 entry engine frozen (hours "
                "11/13/16 delegate to cycle56) minus 4 FB legs "
                "(FB_GBPUSD_h16_2, FB_USDCAD_h13_1, FB_EURGBP_h13_2, "
                "FB_NZDUSD_h11_2) + TP x1.75 on surviving FB trades, "
                "exactly 1 entry/check -- February @2.5-pip net +184.2 "
                "pips / win 85.71% / leftover 29.35% / 2.45 entries/day "
                "(LCT middle PASS P 90.42% / p5 40.14%, Program 4 "
                "promotion, replaced C56-15)")
    if _ACTIVE == SYSTEM_CYCLE86B:
        return ("cycle86b (C86-24 + BRIEF22 C01 IMPROVED): "
                "cycle86 plus the C01 pick-position veto of "
                "FB_EURGBP_h16_2 (fall-through) -- March "
                "@2.5-pip discovery leftover 56.70% -> 59.09%, "
                "audit identical to control (LCT middle + "
                "strict PASS P 95.99% / q05 41.59%)")
    if _ACTIVE == SYSTEM_CYCLE86:
        return ("cycle86 (C86-24): C62-10 entry engine frozen (hours "
                "11/16/17 delegate to cycle62) minus FB_USDCAD_h16_1 "
                "+ M08 Reject15 rerank within top-3 + TP x0.95 on FB "
                "trades (exits simulated on M15 in research), exactly "
                "1 entry/check -- March @2.5-pip net +350.3 pips / win "
                "93.55% / leftover 69.30% / 2.95 entries/day (LCT "
                "middle PASS P 87.34% / p5 35.38%, Program 4 "
                "promotion, replaced C62-10)")
    if _ACTIVE == SYSTEM_CYCLE87:
        return ("cycle87 (C87-24): C63-04 entry engine frozen (hours "
                "16/17/18 delegate to cycle63) with FB_EURGBP_h18_1, "
                "FB_GBPUSD_h16_1 and FB_USDCHF_h18_2 banned + M18 "
                "common-range rerank within top-3, exactly 1 "
                "entry/check -- April @2.5-pip net +633.2 pips / win "
                "92.42% / leftover 60.26% / 3.00 entries/day (LCT "
                "middle PASS P 92.44% / p5 65.55%, Program 4 "
                "promotion, replaced C63-04)")
    if _ACTIVE == SYSTEM_CYCLE88:
        return ("cycle88 (C88-03): C64-09 entry engine frozen (hours "
                "10/16/18 delegate to cycle64) minus the entire FB "
                "layer (all 9 FB legs), exactly 1 entry/check -- May "
                "@2.5-pip net +377.0 pips / win 91.84% / leftover "
                "58.69% / 2.23 entries/day (LCT middle+strict PASS "
                "P 100.00% / p5 84.43%, Program 4 promotion, "
                "replaced C64-09)")
    if _ACTIVE == SYSTEM_CYCLE89:
        return ("cycle89 (C89-21): C65-01 entry engine frozen (hours "
                "1/15/18 delegate to cycle65) minus FB_AUDJPY_h18_0 "
                "+ FBGATE veto on h18 bench picks (ATR-pct > 80 & "
                "M15 CLV < 0.50) + TP x1.25 on the REV_lr2 legs, "
                "exactly 1 entry/check -- June @2.5-pip net +364.0 "
                "pips / win 95.24% / leftover 58.20% / 3.00 "
                "entries/day (LCT middle+strict PASS P 99.91% / p5 "
                "52.13%, Program 4 promotion, replaced C65-01)")
    if _ACTIVE == SYSTEM_CYCLE78:
        return ("cycle78 (C78-34): C66-08 entry engine frozen (hours "
                "15/17/18 delegate to cycle66) + X30 at-entry stop "
                "tightening (ER15(16) <= 0.20 & r1(1) >= 0 -> SL x0.90), "
                "exactly 1 entry/check -- July @2.5-pip net +487.7 pips / "
                "win 95.59% / leftover 62.48% / weak 1 (15/16 Program-3 "
                "checks, fails only check 8 which C66-08 itself fails; "
                "LCT middle PASS, Muse's-decision promotion, replaced "
                "C66-08)")
    if _ACTIVE == SYSTEM_CYCLE78F:
        return ("cycle78f (RR 1:1 R18C08 VALIDATED "
                "under the LOWERED STANDARD, user order "
                "2026-11-06) -- July system: the "
                "cycle78e stream settled through a 6% "
                "exposure-skip and a 12h currency "
                "loss-cooldown, stops capped at 1xTP -- "
                "path-basis EC22 failed {13_lct, "
                "14_leftover} only, AUDIT win 70.41 at "
                "the 70.0 floor, S9 PASS, Gate A "
                "bit-exact, sizing peak 37.64% <= 60% "
                "(lowered absolute arm); record "
                "work_rr1_lowered_validate/results/"
                "jul_R18C08_VALIDATION.md")
    if _ACTIVE == SYSTEM_CYCLE78G:
        return ("cycle78g (RR 1:1 NEW-COMBO R2 C04 VALIDATED "
                "under the LOWERED STANDARD, user order "
                "2026-11-06) -- July system: the "
                "cycle78e panel surface settled through "
                "the R2 C04 multi-combination chain (KW "
                "base over the R18C14 winner set, partner2u "
                "+ admG unions, trx25/celxS excisions, "
                "lockout -60, exposure-skip 5.8%), stops "
                "capped at 1xTP -- path-basis EC22 failed "
                "{13_lct, 14_leftover, 16_win} under the "
                "recorded standard, tolerated under the "
                "lowered standard (AUDIT win 70.21 >= 70.0, "
                "DSR 1.0, red weeks 0), S9 PASS, Gate A "
                "bit-exact (kept 468), sizing peak 36.34% "
                "<= 60% (lowered absolute arm); record "
                "work_rr1_newcombo_r2/validate/jul/"
                "VALIDATION.md")
    if _ACTIVE == SYSTEM_CYCLE78H:
        return ("cycle78h (RR 1:1 chain R18C07 VALIDATED "
                "under the FULL STANDARD, sizing arm "
                "re-graded under the 2026-11-07 live-rules "
                "sizing law, user order 2026-11-07) -- July "
                "system: the cycle78e stream settled through "
                "R11C01 -> R18C07 (6% exposure-skip, then 6h "
                "loss-cooldown), stops capped at 1xTP -- "
                "path-basis EC22 failed {13_lct, 14_leftover} "
                "only (tolerated carve-out), AUDIT +371.65 "
                "win 70.71, DSR 1.0, S9 PASS, Gate A bit-exact "
                "(kept 484), live-rules sizing peak 2.33% "
                "(incumbent 3.72%); record "
                "work_rr1_second_validate/results/"
                "jul_VALIDATION.md")
    if _ACTIVE == SYSTEM_CYCLE60F:
        return ("cycle60f (RR 1:1 norm R9 C07 VALIDATED "
                "under the LOWERED STANDARD, sizing arm "
                "re-graded under the 2026-11-07 live-rules "
                "sizing law, user order 2026-11-07) -- January "
                "system: the cycle60c panel surface settled "
                "through the R9 C07 chain (KW base = R18C12 "
                "winner set, adm70 union, wkx6/celx "
                "excisions, daycap 6, skip 4.8%), stops capped "
                "at 1xTP -- AUDIT +311.59 win 80.23, battery "
                "PASS under the lowered standard, S9 PASS, "
                "Gate A bit-exact (kept 396), live-rules "
                "sizing peak 1.31%; record work_rr1_norm_r9/"
                "validate/jan/VALIDATION.md")
    if _ACTIVE == SYSTEM_CYCLE85K:
        return ("cycle85k (RR 1:1 norm R8 C07 VALIDATED "
                "under the LOWERED STANDARD, sizing arm "
                "re-graded under the 2026-11-07 live-rules "
                "sizing law, user order 2026-11-07) -- February "
                "system: the cycle85e panel surface settled "
                "through the R8 C07 chain (KW base = R18C12 "
                "winner set, admG union, dyx12/trx30 "
                "excisions, daily_lockout 4, skip 3.7%), stops "
                "capped at 1xTP -- AUDIT +474.44 win 79.07, "
                "Gate A bit-exact (kept 361), live-rules "
                "sizing peak 1.36%; record work_rr1_norm_r8/"
                "validate/feb/VALIDATION.md")
    if _ACTIVE == SYSTEM_CYCLE85L:
        return ("cycle85l (RR 1:1 design R34A08, installed "
                "2026-11-09 on the user's explicit order; "
                "built on Everest, anchor proof skipped on "
                "his scoped waiver) -- February system: the "
                "incumbent lineage panel surface settled "
                "through the R34A08 threshold-ladder rule "
                "(base R3A09 + adds whose every confluence "
                "leg reaches its DISC-fitted q70 "
                "threshold, ranked by the balanced score, "
                "overlap fill), stops capped at 1xTP -- "
                "stored-frame AUDIT +1140.42 win 95.38 "
                "(grade file), NOT VALIDATED")
    if _ACTIVE == SYSTEM_CYCLE92F:
        return ("cycle92f (RR 1:1 NEW-COMBO R1 C04 "
                "VALIDATED under the FULL STANDARD, sizing "
                "arm re-graded under the 2026-11-07 live-rules "
                "sizing law, user order 2026-11-07) -- October "
                "system: the cycle92c stream surface settled "
                "through the R1 C04 chain (KW base = R18C12 "
                "winner set, adm60 union, trx15/wkx2 "
                "excisions, lockout -40, skip 3.5%), stops "
                "capped at 1xTP -- AUDIT +621.27 win 87.10, "
                "Gate A bit-exact (kept 406), live-rules "
                "sizing peak 2.04% (incumbent 3.51%); record "
                "work_rr1_newcombo_r1/validate/oct/"
                "VALIDATION.md")
    if _ACTIVE == SYSTEM_CYCLE94K:
        return ("cycle94k (RR 1:1 norm R8 C07 VALIDATED "
                "under the LOWERED STANDARD, sizing arm "
                "re-graded under the 2026-11-07 live-rules "
                "sizing law, user order 2026-11-07) -- December "
                "system: the cycle94e panel surface settled "
                "through the R8 C07 chain (KW base = R18C14 "
                "winner set, admG union, dyx12/trx30 "
                "excisions, daily_lockout 4, skip 3.7%), stops "
                "capped at 1xTP -- AUDIT +638.70 win 89.66, "
                "Gate A bit-exact (kept 431), live-rules "
                "sizing peak 1.54%; record work_rr1_norm_r8/"
                "validate/dec/VALIDATION.md")
    if _ACTIVE == SYSTEM_CYCLE94L:
        return ("cycle94l (RR 1:1 design R44A10, installed "
                "2026-11-09 on the user's explicit order; "
                "built on Everest, anchor proof skipped on "
                "his scoped waiver) -- December system: the "
                "cycle94e panel surface settled through the "
                "R44A10 disagreement-penalty rule (base "
                "R27A10 + top-14 adds by score = mean of the "
                "H1/M15/M5 legs minus the legs' range, "
                "overlap fill), stops capped at 1xTP -- "
                "stored-frame AUDIT +948.29 win 92.72 "
                "(grade file), NOT VALIDATED")
    if _ACTIVE == SYSTEM_CYCLE78E:
        return ("cycle78e (Plan E E09 IMPROVE) -- July "
                "system: cycle78d stream + CONS3 "
                "consensus fills (a check/symbol/direction "
                "key in >=3 of the 9 pool families, 20 pool "
                "walks, second-priority cascade) + CCAP "
                "100-pip symbol-day loss cap -- @2.5-pip "
                "665 picks: DISC leftover 87.26%, AUDIT "
                "leftover 73.84% (incumbent 86.66% / "
                "73.51%; LCT P 100% / q05 80.69%, MC PASS, "
                "DSR 0.9773, PBO 0.0%)")
    if _ACTIVE == SYSTEM_CYCLE78D:
        return ("cycle78d (R2 D3 IMPROVED) -- July "
                "system: cycle78 stream with 4 legs "
                "pruned (FB_AUDUSD_h17_0, FB_EURUSD_h15_0, "
                "FB_USDJPY_h15_2, the USDCAD momB carrier) "
                "+ PLANB cand1 fills at silent checks "
                "(C18 layer) + the B04 second-best "
                "cascade fills (14 pool designs) -- "
                "@2.5-pip 641 picks: DISC leftover "
                "89.11%, AUDIT leftover 77.01% (incumbent "
                "64.97%; LCT P 100% / q05 80.05%, MC flag "
                "TRUE DD p95 172.54 vs cap 188.51, PBO "
                "20% / DSR 1.0; app replay EXACT 641/641, "
                "2026-10-30). July's second-best slot is "
                "folded into this best form (B04); no "
                "separate second system")
    if _ACTIVE == SYSTEM_CYCLE67:
        return ("cycle67 (C67-04): C55-15 core frozen (hours 6/16/17 "
                "delegate to cycle55) + 8 fresh supplement legs at new "
                "hours 01:00/18:00 UTC (08:00/01:00 MMT), up to 2 "
                "entries/check -- August @2.5-pip net +331.1 pips / win "
                "96.15% / leftover 76.1% / weak 0 (11/12 checks; paired "
                "LCT P structurally capped, Muse's-decision promotion, "
                "replaced C55-15)")
    if _ACTIVE == SYSTEM_CYCLE91:
        return ("cycle91 (C91-15): C59-18 entry engine frozen (hours "
                "1/10/11 delegate to cycle59) minus 3 hour-1 FB legs "
                "+ X30B at-entry overlay (ER15(16) <= 0.25 & r1(1) "
                ">= 0 -> SL x0.85), exactly 1 entry/check -- "
                "September @2.5-pip net +285.1 pips / win 94.83% / "
                "leftover 65.26% / 2.64 entries/day (LCT middle PASS "
                "P 80.28% / p5 24.63%, Program 4 promotion, "
                "replaced C59-18)")
    if _ACTIVE == SYSTEM_CYCLE92:
        return ("cycle92 (C92-24): C69-07 entry engine frozen (hours "
                "15/17/18 delegate to cycle69) minus 4 FB legs + 7 "
                "screened fresh legs at fallback-tier scores "
                "512-506, 1 primary entry/check + Cycle 155 "
                "dual-pick second entry (non-FB, fewer than 3 "
                "open) -- October @2.5-pip net +296.7 pips / "
                "win 93.75% / leftover 62.78% / 2.09 entries/day "
                "(LCT middle+strict PASS P 100.00% / p5 70.20%, "
                "Program 4 promotion, replaced C69-07 as the app "
                "default only -- live R4A01 crons unchanged; "
                "dual-pick validated 2026-10-23 at the middle "
                "standard: EC22 17/18, LCT P 89.23%, audit "
                "leftover 67.84% / 2.48 entries/day)")
    if _ACTIVE == SYSTEM_CYCLE93:
        return ("cycle93 (C93-24): C70-07 entry engine frozen (hours "
                "9/13/15 delegate to cycle70) minus 8 of 9 FB legs "
                "and the CYB EURNZD h9 leg + FBGATE veto on the "
                "surviving FB_EURUSD_h9_0 (ATR-pct > 80 & M15 CLV "
                "< 0.50), exactly 1 entry/check -- November "
                "@2.5-pip net +318.2 pips / win 84.62% / leftover "
                "40.11% / 2.60 entries/day (LCT middle PASS P 83.42% "
                "/ p5 46.18%, Program 4 promotion, replaced C70-07)")
    if _ACTIVE == SYSTEM_CYCLE94:
        return ("cycle94 (C94-23): C71-04 entry engine frozen "
                "verbatim (hours 10/11/13 delegate to cycle71) + "
                "FB-pick gate (ATR14 percentile > 70 & M15 CLV "
                "< 0.45 -> veto, walk continues), exactly 1 "
                "entry/check -- December @2.5-pip net +490.6 pips / "
                "win 95.45% / leftover 80.81% / 2.87 entries/day "
                "(LCT middle PASS P 94.14% / p5 31.54%, Program 4 "
                "promotion, replaced C71-04)")
    if _ACTIVE == SYSTEM_CYCLE287:
        return ("cycle287 (C287 stack) -- September SECOND-BEST "
                "system: the C91-15 walk verbatim, kept only where "
                "the BRIEF18 depth-3 confirmation stack passes "
                "(M15 hammer aligned BUY & M15 pin-bar aligned BUY "
                "& RSI-reversal) -- @2.5-pip discovery n12 / leftover "
                "100.00%; audit 2024+2025 n2 / leftover 100.00% "
                "(incumbent n111 / 58.94%); integrated 2026-10-25 "
                "under the user's waiver of the chain-floor and DSR "
                "terms on very thin samples; NOT the September "
                "default (C91-15 stands)")
    if _ACTIVE == SYSTEM_CYCLE274:
        return ("cycle274 (C274 stack) -- December SECOND-BEST "
                "system: the C94-23 walk verbatim (FB gate "
                "included), kept only where the BRIEF18 depth-10 "
                "confirmation stack passes -- @2.5-pip discovery "
                "n31 / leftover 100.00%; audit 2024+2025 n5 / "
                "leftover 100.00% (incumbent n129 / 70.68%); "
                "integrated 2026-10-25 under the user's waiver of "
                "the chain-floor and DSR terms; NOT the December "
                "default (C94-23 stands)")
    if _ACTIVE == SYSTEM_CYCLE93B:
        return ("cycle93b (BRIEF21 C20a IMPROVED) -- November "
                "BEST system since 2026-10-26: C93-24 + C06 "
                "volatility-shock veto (vol_z > 1.498145894075274) "
                "+ C16 TP-continuation re-entry partner driven by "
                "the stateful walk ledger -- @2.5-pip discovery "
                "n436 / net +5128.59 / leftover 69.12%; audit "
                "n100 / net +678.37 / leftover 46.39% (BRIEF21 "
                "validated HUGE; app replay EXACT 2026-10-26). "
                "The old C93-24 (cycle93) is November's second "
                "priority in the combined layer")
    if _ACTIVE == SYSTEM_CYCLE94B:
        return ("cycle94b (BRIEF21 C20a IMPROVED) -- December "
                "BEST system since 2026-10-26: C94-23 + C06 "
                "volatility-shock veto (vol_z > 1.123626798751949) "
                "+ C16 TP-continuation re-entry partner driven by "
                "the stateful walk ledger -- @2.5-pip discovery "
                "n650 / net +4479.75 / leftover 66.20%; audit "
                "n157 / net +1135.57 / leftover 75.39% (BRIEF21 "
                "validated HUGE; app replay EXACT 2026-10-26). "
                "December's second priority in the combined "
                "layer is the C274 stack (cycle274), behind this "
                "BEST system (12-system rebuild 2026-10-27)")
    if _ACTIVE == SYSTEM_CYCLE87B:
        return ("cycle87b (BRIEF21 C20a IMPROVED) -- April "
                "BEST system since 2026-10-26: C87-24 + C12 "
                "score-gated dual-pick (score >= "
                "1000.3404785714285, cap 3 live) + C16 "
                "TP-continuation re-entry partner driven by "
                "the stateful walk ledger -- @2.5-pip discovery "
                "n710 / net +6033.02 / leftover 84.47%; audit "
                "n187 / net +1971.36 / leftover 79.06% (BRIEF21 "
                "validated HUGE; app replay EXACT 2026-10-26). "
                "The old C87-24 (cycle87) is April's second "
                "priority in the combined layer")
    if _ACTIVE == SYSTEM_CYCLE60D:
        return ("cycle60d (DIFFWAY W1 "
                "VALIDATED) -- January system: the "
                "cycle60c stream with the design "
                "mom_AUDUSD_h13 excised (15 trades) "
                "plus a stop cap at 4xTP on the "
                "EXACT basis -- @2.5 520 picks: "
                "discovery leftover 95.71%, audit "
                "leftover 100.0% (incumbent 90.04%); "
                "DD 80.73 -> 40.79, worst pair "
                "-72.92 -> -33.29, injection 3/5 "
                "-> 6/9, AUDIT net +802.05 -> "
                "+860.28 (LCT FAIL printed: battery "
                "P 0.0 / rob P 48.92 -- risk-"
                "reduction frame dual label, record "
                "in verdict; MC PASS, EC22 17/18 "
                "with only 13_lct failed, DSR "
                "0.9897 / PBO 0.0%; VALIDATED "
                "2026-11-03, record "
                "work_diffway_validate/results/"
                "jan_VALIDATION.md). January has "
                "NO second best: the combined "
                "stream is inside this form")
    if _ACTIVE == SYSTEM_CYCLE60C:
        return ("cycle60c (ROBUSTNESS-FIX D21-RC "
                "VALIDATED) -- January system: the "
                "combined cycle60b + cycle60 stream "
                "settled through an exposure-skip rule "
                "(10% of realised balance) plus a stop "
                "cap at 5xTP -- @2.5-pip discovery "
                "leftover 95.81%, audit leftover 90.04% "
                "(LCT P 100.0, MC PASS, EC22 18/18, "
                "DSR 0.9998 / PBO 0.0%; VALIDATED "
                "2026-11-03, record work_rob_validate/"
                "results/jan_VALIDATION.md). January "
                "has NO second best: the cycle60 flow "
                "is inside this form")
    if _ACTIVE == SYSTEM_CYCLE60B:
        return ("cycle60b (BRIEF23 C20_STACK IMPROVED) -- January "
                "BEST system since 2026-10-26: C60-03 + C10 FB "
                "breadth veto (breadth_m15 > 0.4) + FB SL x0.60 + "
                "conditional 24h stall cut (pat_score > 0) + C17 "
                "score-gated dual-pick (score >= 972, cap 5) -- "
                "@2.5-pip discovery n355 / net +1984.54 / win "
                "95.21% / leftover 64.23%; audit n101 / net "
                "+550.18 / leftover 67.50% (BRIEF23 validated "
                "HUGE; app replay EXACT 2026-10-26). The old "
                "C60-03 (cycle60) is January's second priority in "
                "the combined layer")
    if _ACTIVE == SYSTEM_CYCLE88N:
        return ("cycle88n (NEW8 Round-4 E07 IMPROVED) -- May "
                "BEST system since 2026-10-27: C88-03 + the E07 "
                "candidate design (18 equations on GBPCAD) under "
                "incumbent-priority occupancy -- @2.5-pip "
                "discovery leftover 93.70% -> 95.30%, audit "
                "leftover 76.58% -> 79.54%, audit net +170.74 "
                "vs C88-03 alone (user waiver promotion "
                "2026-10-27: LCT P 69.68% below the 80% middle "
                "line waived; MC PASS; app replay EXACT). The "
                "old C88-03 (cycle88) is May's second priority "
                "in the combined layer")
    if _ACTIVE == SYSTEM_CYCLE89N:
        return ("cycle89n (NEW8 Plan-B P07 IMPROVED) -- June "
                "BEST system since 2026-10-27: C89-21 + the P07 "
                "candidate design (22 equations) under "
                "incumbent-priority occupancy -- @2.5-pip "
                "discovery leftover -> 70.48%, audit leftover "
                "-> 46.23% (LCT P 87.83% / q05 59.02%, MC PASS; "
                "app replay EXACT). The old C89-21 (cycle89) is "
                "June's second priority in the combined layer")
    if _ACTIVE == SYSTEM_CYCLE91N:
        return ("cycle91n (NEW8 D26 + Plan-B P07 IMPROVED) -- "
                "September BEST system since 2026-10-27: "
                "C91-15 + the D26 design (16 equations) then "
                "the P07 design (22 equations), each under "
                "incumbent-priority occupancy -- @2.5-pip "
                "discovery leftover 50.21% -> 59.11%, audit "
                "leftover -> 67.36% (MC PASS at both steps; app "
                "replay EXACT). cycle287 stays September's "
                "second priority in the combined layer")
    if _ACTIVE == SYSTEM_CYCLE93P:
        return ("cycle93p (NEW8 Plan B-7 C02 IMPROVED) -- "
                "November system: cycle93n combined + Plan "
                "B-7 candidate C02 layer")
    if _ACTIVE == SYSTEM_CYCLE93N:
        return ("cycle93n (NEW8 Plan B-4 partner C16 IMPROVED) "
                "-- November BEST system since 2026-10-27: "
                "cycle93b (BRIEF21 C20a) + the B-4 partner "
                "design C16 (25 equations, coolv two-loss "
                "cooldown) under incumbent-priority occupancy "
                "-- @2.5-pip discovery leftover 69.03% -> "
                "73.15%, audit leftover -1.95 inside the user's "
                "-2.00 tolerance, audit net +17.62 (LCT P 100% "
                "/ q05 58.66%, MC PASS; app replay EXACT). "
                "cycle93b is November's second priority in the "
                "combined layer")
    if _ACTIVE == SYSTEM_CYCLE92E:
        return ("cycle92e (NEW8 Round-4 E07) -- October "
                "SECOND-BEST system: the standalone E07 "
                "candidate design (18 equations on "
                "GBPAUD/GBPNZD); in research pairing it added "
                "61 of its 241 walk picks over C155 (combined "
                "discovery leftover 85.07%, audit leftover "
                "-4.55 -- rejected as a best-system improvement, "
                "kept as the user-ordered second best; app "
                "replay EXACT). NOT the October default "
                "(C92-24/C155 stands)")
    if _ACTIVE == SYSTEM_CYCLE67P:
        return ("cycle67p (NEW8 Plan-B P07) -- August "
                "SECOND-BEST system: the standalone P07 "
                "candidate design (22 equations); in research "
                "pairing it added 74 of its 143 walk picks over "
                "C67-04 (app replay EXACT). NOT the August "
                "default (C67-04 stands)")
    if _ACTIVE == SYSTEM_CYCLE87C:
        return ("cycle87c (Plan B-2 Q09 non-dollar + P-VOTE "
                "C01 IMPROVED) -- April system: cycle87b + "
                "the Q09 design's 15 FX equations (its 11 "
                "dollar-index equations excluded under the "
                "2026-10-27 dollar purge; the Q09 layer's one "
                "dollar trade is the named exception) + the "
                "P-VOTE C01 vote-share design (30 equations) "
                "-- @2.5-pip combined DISC leftover 84.66%, "
                "AUDIT unchanged vs the B-2 base (LCT P "
                "81.79% / q05 75.04%, MC PASS; app replay "
                "EXACT 2026-10-28). The old C87-24 (cycle87) "
                "is April's second priority in the combined "
                "layer")
    if _ACTIVE == SYSTEM_CYCLE89P:
        return ("cycle89p (NEW8 Plan B-9 C10 IMPROVED) -- "
                "June system: cycle89n + the Plan B-9 Track "
                "A candidate design C10 (30 equations) -- "
                "@2.5-pip discovery leftover 70.48% -> "
                "70.81%, audit leftover 46.23% -> 46.65% "
                "(LCT P 96.02% / q05 59.96%, MC PASS; app "
                "replay EXACT 2026-10-28). The old C89-21 "
                "(cycle89) is June's second priority in the "
                "combined layer")
    if _ACTIVE == SYSTEM_CYCLE89R:
        return ("cycle89r (RR 1:1 R11C01 VALIDATED "
                "under the LOWERED STANDARD, user order "
                "2026-11-06) -- June system: the "
                "cycle89p stream settled through a 6% "
                "exposure-skip, stops capped at 1xTP -- "
                "path-basis EC22 failed {13_lct, "
                "14_leftover} only, AUDIT win 75.79 at "
                "the 70.0 floor, S9 PASS, Gate A "
                "bit-exact, sizing peak 58.75% <= 60% "
                "(lowered absolute arm; incumbent 89q "
                "peak was 66.03%); record "
                "work_rr1_lowered_validate/results/"
                "jun_R11C01_VALIDATION.md")
    if _ACTIVE == SYSTEM_CYCLE89Q:
        return ("cycle89q (RR 1:1 R18C14 "
                "VALIDATED) -- June system: the "
                "cycle89p stream settled through a "
                "6% exposure-skip, a fitted "
                "worst-10-day excision and a 12h "
                "currency loss-cooldown, stops "
                "capped at 1xTP -- EC22 failed "
                "{13_lct} only (a subset of 89p's "
                "own set), S9 PASS, sizing peak "
                "48.07% vs 66.03%; VALIDATED "
                "2026-11-05, record "
                "work_rr1_validate/results/"
                "jun_VALIDATION.md. June's second "
                "priority stays cycle89")
    if _ACTIVE == SYSTEM_CYCLE91P:
        return ("cycle91p (NEW8 Plan B-9 C02 + Plan C C06 "
                "IMPROVED) -- September system: cycle91n + "
                "the Plan B-9 Track A design C02 (30 "
                "equations) then the Plan C design C06 (45 "
                "equations, M15-heavy) -- @2.5-pip discovery "
                "leftover 59.11% -> 62.69%, audit leftover "
                "67.36% -> 71.50% (LCT 100% at both steps, "
                "MC PASS; app replay EXACT 2026-10-28). "
                "September's second priority in the combined "
                "layer is the Plan B-9 Track B design R14 "
                "(cycle91s, user waiver 2026-10-28)")
    if _ACTIVE == SYSTEM_CYCLE91R:
        return ("cycle91r (B-13 OfficeAlt IMPROVE "
                "HUGE) -- September system: the "
                "cycle91q stream with the office-hour "
                "check (10 UTC / 16:30 MMT) removed "
                "and the 18 UTC (00:30 MMT) slot "
                "filled by design sep_b13o02 under "
                "build_combined -- @2.5 596 picks: "
                "discovery leftover 82.73%, audit "
                "leftover 79.97% (incumbent 73.83% / "
                "72.40%; LCT-middle 94.44% / 71.52%, "
                "MC PASS, EC22 18/18; sizing N=83; "
                "second-best cycle91s kept; the "
                "candidate leg is volume-conditioned "
                "and may stay silent in live panels")
    if _ACTIVE == SYSTEM_CYCLE91T:
        return ("cycle91t (RR 1:1 R18C02 "
                "VALIDATED) -- September system: "
                "the cycle91r stream settled "
                "through an 8% exposure-skip and "
                "a fitted worst-10-day excision, "
                "stops capped at 1xTP -- EC22 "
                "failed set identical to 91r's "
                "own {13_lct, 14_leftover}, S9 "
                "PASS, sizing +1.32 pts inside "
                "the +2-pt tolerance; VALIDATED "
                "2026-11-05, record "
                "work_rr1_validate/results/"
                "sep_VALIDATION.md; second-best "
                "cycle91s kept")
    if _ACTIVE == SYSTEM_CYCLE91U:
        return ("cycle91u (RR 1:1 NEW-COMBO R4 C05 VALIDATED "
                "under the LOWERED STANDARD, user order "
                "2026-11-06) -- September system: the "
                "cycle91r panel surface settled through "
                "the R4 C05 multi-combination chain (KW "
                "base over the R18C02 winner set, admG "
                "union, wkx6 excision, windowed week "
                "repair, maxopen 26, exposure-skip 8.2%), "
                "stops capped at 1xTP -- path-basis EC22 "
                "failed {13_lct, 14_leftover, 16_win} "
                "under the recorded standard, tolerated "
                "under the lowered standard (AUDIT win "
                "73.86 >= 70.0, DSR 1.0, red weeks 0), "
                "S9 PASS, Gate A bit-exact (kept 402), "
                "sizing peak 24.27% <= 60% (lowered "
                "absolute arm); CHECK HOURS (1, 11, 18) "
                "UTC = 07:30 / 17:30 / 00:30 MMT (the "
                "02 UTC / 08:30 MMT check is dropped); "
                "record work_rr1_newcombo_r4/validate/"
                "sep/VALIDATION.md")
    if _ACTIVE == SYSTEM_CYCLE91Q:
        return ("cycle91q (R3 R04 IMPROVE) -- "
                "September system: cycle91p with the "
                "two discovery-negative FB equations "
                "dropped (FB_NZDUSD_h11_1, "
                "FB_GBPJPY_h10_2), refilled by the "
                "seven-design pool cascade (30 "
                "fills) -- @2.5 combined 680 picks: "
                "discovery leftover 73.83%, audit "
                "leftover 72.40% (incumbent 68.60% / "
                "69.49%; LCT-middle 88.35% / 65.96%, "
                "MC PASS, PBO 20% / DSR 0.9999 "
                "family-22, decay PASS; app replay "
                "EXACT 2026-10-31 slim gate: all 7 "
                "pool walks bit-exact, drop control "
                "650/650, combined 680/680). "
                "September's second priority in the "
                "combined layer remains cycle91s")
    if _ACTIVE == SYSTEM_CYCLE93Q:
        return ("cycle93q (P-BRANCH Plan C C10 IMPROVED) "
                "-- November system: cycle93p + the "
                "P-BRANCH Plan C candidate design C10 (12 "
                "OR-branch equations) -- @2.5-pip discovery "
                "leftover 73.88%, audit leftover 39.40% "
                "(LCT P 100% / q05 59.60%, MC PASS, PBO 0%; "
                "cross-lane reconciliation winner; app "
                "replay EXACT 2026-10-28). November's second "
                "priority in the combined layer is the "
                "P-BRANCH Track B design R12 (cycle93s, "
                "phase-2 install 2026-10-28)")
    if _ACTIVE == SYSTEM_CYCLE86C:
        return ("cycle86c (P-REPLACE Track A C06 "
                "IMPROVED) -- March system: cycle86b+86s "
                "combined with 11 (symbol, hour-16) slots "
                "REPLACED by the P-REPLACE candidate design "
                "C06 (30 equations) -- @2.5-pip discovery "
                "leftover 66.10% -> 78.27%, audit leftover "
                "8.84% -> 22.99% (LCT P 100%, MC PASS, PBO "
                "0%, DSR 1.0; lane reconciliation HUGE; "
                "app replay EXACT 2026-10-29). March's "
                "second priority in the combined layer "
                "remains cycle86s")
    if _ACTIVE == SYSTEM_CYCLE93R:
        return ("cycle93r (P-REPLACE Track A C04 "
                "IMPROVED) -- November system: cycle93q+93s "
                "combined + the P-REPLACE candidate design "
                "C04 (30 equations) -- @2.5-pip discovery "
                "leftover 61.60% -> 61.81%, audit leftover "
                "39.40% -> 39.78% (LCT P 99.59%, MC PASS; "
                "app replay EXACT 2026-10-29). November's "
                "second priority in the combined layer "
                "remains cycle93s")
    if _ACTIVE == SYSTEM_CYCLE93T:
        return ("cycle93t (NOV40 R2D11_COMBO IMPROVED) -- "
                "November system: the cycle93r combined "
                "stream (93q + 93s fallback + P-REPLACE C04) "
                "+ the B16_FMR_t30 candidate stream merged "
                "incumbent-priority, settled through the "
                "state-conditional cap (PVOLSIZ weighting; "
                "per-currency 3 high-vol / 4 else, total 5) "
                "-- @2.5-pip discovery leftover 77.05% -> "
                "78.31%, audit leftover 43.44% -> 47.16% "
                "(LCT P 80.72%, MC PASS, EC22 18/18; final "
                "validation 2026-10-31, install record "
                "nov40/INSTALL_R2D11.md). "
                "November has NO second best: the cycle93s "
                "flow is inside this form")
    if _ACTIVE == SYSTEM_CYCLE93AA:
        return ("cycle93aa (10CYC-R2 R1 "
                "VALIDATED) -- November system: the "
                "cycle93x stream settled through a "
                "further-tightened exposure-skip "
                "rule (6% of realised balance), "
                "stop cap 4xTP unchanged -- "
                "@2.5-pip discovery leftover "
                "94.14%, audit leftover 97.58% "
                "(incumbent 94.77%); section-9 DD "
                "p95 95.03 -> 71.63, MC PASS, EC22 "
                "17/18 with only 13_lct failed "
                "(LCT FAIL printed: battery P "
                "69.98 / rob P 59.88 -- risk-"
                "reduction frame dual label), "
                "DSR 1.0 / PBO 0.0%; VALIDATED "
                "2026-11-04, record "
                "work_r2_validate/results/"
                "nov_VALIDATION.md). November has "
                "NO second best")
    if _ACTIVE == SYSTEM_CYCLE93X:
        return ("cycle93x (NOV20-SL4 N09 "
                "VALIDATED) -- November system: the "
                "cycle93w stream settled through a "
                "tightened exposure-skip rule "
                "(7.5% of realised balance) plus a "
                "stop cap at 4xTP -- @2.5-pip "
                "discovery leftover 91.07%, audit "
                "leftover 94.77% (LCT P 96.42, MC "
                "PASS, EC22 18/18, DSR 1.0 / PBO "
                "0.0%; VALIDATED 2026-11-03, record "
                "work_nov20_sl4/results/"
                "n09_VALIDATION.md). November has "
                "NO second best")
    if _ACTIVE == SYSTEM_CYCLE93W:
        return ("cycle93w (ROBUSTNESS-FIX D21-RC "
                "VALIDATED) -- November system: the "
                "cycle93u stream settled through an "
                "exposure-skip rule (10% of realised "
                "balance) plus a stop cap at 5xTP -- "
                "@2.5-pip discovery leftover 80.68%, "
                "audit leftover 74.55% (LCT P 100.0, "
                "MC PASS, EC22 17/18, DSR 1.0 / PBO "
                "0.0%; VALIDATED 2026-11-03, record "
                "work_rob_validate/results/"
                "nov_VALIDATION.md). November has NO "
                "second best")
    if _ACTIVE == SYSTEM_CYCLE93U:
        return ("cycle93u (SL-FIX R2 T20 FULLSTACK "
                "IMPROVED) -- November system: the cycle93t "
                "form stream settled through a WIDEVOL "
                "entry filter plus DOLLAR stop caps ($15 "
                "base, $10 on CHF symbols, $10 on EURNZD "
                "equations) -- @2.5-pip discovery leftover "
                "60.00%, audit leftover 38.21% (MC PASS, "
                "DSR 1.0 / PBO 0.0%; cluster survival: "
                "worst stop $15.00, equity $20.00 after 4 "
                "injected full stops, stops-to-death 5; "
                "VALIDATED port-exact 2026-11-02, record "
                "work_nov_slfix2/results/T20_VALIDATION.md). "
                "November has NO second best")
    if _ACTIVE == SYSTEM_CYCLE94C:
        return ("cycle94c (P-REGIME Track A C07 + Plan "
                "C C07 IMPROVED) -- December system: "
                "cycle94b+94s combined + the P-REGIME "
                "Track A design C07 (30 equations) then "
                "the Plan C design C07 (30 equations) -- "
                "@2.5-pip discovery leftover 71.01%, audit "
                "leftover 69.68% (December reconciliation "
                "winner on the user's AUDIT tiebreak; app "
                "replay EXACT 2026-10-29). December's "
                "second priority in the combined layer "
                "remains cycle94s")
    if _ACTIVE == SYSTEM_CYCLE85C:
        return ("cycle85c (R2 Plan A A16 IMPROVED) -- "
                "February system: cycle85b with the "
                "FB_EURUSD_h16_1 equation vetoed pre-select "
                "(fall-through) + the PLANB cand2 partner "
                "design P38 (16 equations, d1v veto; two "
                "DOLLARIDX equations walk for occupancy "
                "only, their rows never emitted) -- @2.5 "
                "combined 480 picks: discovery leftover "
                "82.62%, audit leftover 41.21% (incumbent "
                "37.28%; LCT P 96.40% / 71.83%, MC flag "
                "TRUE DD p95 171.39 vs cap 189.56, PBO 0 "
                "/ DSR 1.0; app replay EXACT 2026-10-30: "
                "control 490, A01 435/435, walk 115/115, "
                "combined 480/480). The R2 A16+X12 combined "
                "form is HELD (X12 cascade not ported); "
                "February has no second-best system")
    if _ACTIVE == SYSTEM_CYCLE85D:
        return ("cycle85d (R2 A16+X12 combined "
                "IMPROVED) -- February system: cycle85c "
                "(A16) + the X12 second-priority cascade "
                "fills (11 pool designs, <=1 fill per "
                "check, symbol-interval combine rules; "
                "DOLLARIDX cascade picks occupy but are "
                "never emitted) -- @2.5 shippable 623 "
                "picks: DISC leftover 83.51%, AUDIT "
                "leftover 42.07% (incumbent 37.28%, A16 "
                "alone 41.21%; LCT P 95.11% / q05 81.37%, "
                "MC flag TRUE DD p95 204.33 vs cap "
                "226.07, PBO 0 / DSR 1.0; app replay "
                "EXACT: 14 walks, X12 576/576, combined "
                "631/631 research form, 2026-10-30). "
                "February has no second-best system")
    if _ACTIVE == SYSTEM_CYCLE85I:
        return ("cycle85i (10CYC-R2 R9 "
                "VALIDATED) -- February system: "
                "the cycle85g stream walked on "
                "its full grid with the 11:30 UTC "
                "check never delivered (February "
                "runs on TWO checks, 13:30 and "
                "16:30 UTC = 19:30 / 22:30 MMT), "
                "plus a stop cap at 4xTP -- "
                "@2.5-pip discovery leftover "
                "99.95%, audit leftover 99.87%; "
                "DD 88.71 -> 2.30, worst pair "
                "-69.36 -> +5.20, injection never "
                "dies (incumbent 4/5), MC PASS, "
                "EC22 17/18 with only 13_lct "
                "failed (LCT rob PASS P 87.61 / "
                "battery FAIL -- dual label), "
                "DSR 1.0 / PBO 0.0%; VALIDATED "
                "2026-11-04, record "
                "work_r2_validate/results/"
                "feb_VALIDATION.md). February has "
                "NO second best")
    if _ACTIVE == SYSTEM_CYCLE85G:
        return ("cycle85g (ROBUSTNESS-FIX D21-RC "
                "VALIDATED) -- February system: the "
                "cycle85f stream settled through an "
                "exposure-skip rule (10% of realised "
                "balance) plus a stop cap at 5xTP -- "
                "@2.5-pip discovery leftover 98.19%, "
                "audit leftover 96.45% (LCT P 87.73, "
                "MC PASS, EC22 18/18, DSR 1.0 / PBO "
                "0.0%; VALIDATED 2026-11-03, record "
                "work_rob_validate/results/"
                "feb_VALIDATION.md). February has NO "
                "second best")
    if _ACTIVE == SYSTEM_CYCLE85F:
        return ("cycle85f (RISK6 C18 IMPROVED) -- February "
                "system: cycle85e stream (713 picks) + the "
                "C18 FCAP layer: drop EURUSD picks with "
                "signal-candle atr_pct >= 0.60 (February's "
                "DISC full-stop complex), then the R2D11 "
                "state-conditional cap (total 5 weighted, "
                "cluster <= 3 high-vol / <= 4 otherwise) "
                "-- @2.5: 684 picks, DISC leftover 92.52% "
                "(incumbent 90.51), AUDIT leftover 42.50% "
                "(incumbent 38.11); ES5 -32.64; MC middle "
                "PASS DD p95 185.75 (section-9 margin "
                "16.79 -> 24.40); LCT P 70.0% / q05 82.98% "
                "-- passes the user's relaxed re-screen "
                "line exactly, below the frozen middle; "
                "DSR 1.0 / PBO 0.0 (family-9); decay "
                "WEAKENED = incumbent class; VALIDATED "
                "2026-11-01 (replay exact 684/684) and "
                "installed on the user's standing "
                "conditional order. February has no "
                "second-best system")
    if _ACTIVE == SYSTEM_CYCLE85E:
        return ("cycle85e (R3 C01 IMPROVED) -- February "
                "system: cycle85d (A16+X12 combined, 623 "
                "picks) + the C01 layer: the feb_b9cc03 "
                "standalone walk as a second-priority "
                "cascade over the combined base, NEW8 "
                "symbols only, feb_common.cascade "
                "occupancy (one fill per check; blocked "
                "only by same-symbol-at-check or open "
                "overlap) -- @2.5 combined 713 picks: "
                "DISC leftover 90.51%, AUDIT leftover "
                "38.11% (incumbent 34.85%; LCT P 86.47% "
                "/ q05 81.36%, MC middle PASS DD p95 "
                "193.36, PBO 0 / DSR 1.0, decay PASS; "
                "app replay EXACT 2026-10-31: control "
                "623/623, CC03 walk 284/284, combined "
                "713/713). Live caveat: CC03 fills "
                "condition on M15-volume composites and "
                "stay silent on the live Twelve feed "
                "until a volume-bearing feed serves "
                "those columns. February has no "
                "second-best system")
    if _ACTIVE == SYSTEM_CYCLE92C:
        return ("cycle92c (R2 C14 IMPROVED) -- October "
                "system: cycle92 + cycle92e incumbent "
                "stream (REF657) + the PLANB9 cand2 partner "
                "design C09 (30 equations, S-CLU3D) merged "
                "second-priority -- @2.5 combined 700 "
                "picks: discovery leftover 87.68%, audit "
                "leftover 73.35% (incumbent 72.41%; LCT "
                "100.00% / 81.05%, MC PASS, PBO 0 / DSR "
                "1.0; app replay EXACT 2026-10-30: control "
                "657, walk 280/280, combined 700/700). "
                "October's second priority in the "
                "combined layer remains cycle92e")
    if _ACTIVE == SYSTEM_CYCLE94D:
        return ("cycle94d (R2 D19 IMPROVED) -- December "
                "system: cycle94c combined stream screened "
                "by the PC03 M15 veto, refilled by the "
                "dec_rg / dec_rgc walks, + the PLANB12C "
                "cand1 partner design C03 (45 equations) "
                "-- @2.5 combined 908 picks: discovery "
                "leftover 80.93%, audit leftover 57.65% "
                "(incumbent 53.02% on the same form; LCT "
                "95.21% / 75.89%, MC PASS, PBO 0 / DSR 1.0 "
                "canonical; app replay EXACT 2026-10-30: "
                "controls 954/954, partner walk 261/261, "
                "combined 908/908). December's second "
                "priority in the combined layer remains "
                "cycle94s")
    if _ACTIVE == SYSTEM_CYCLE94E:
        return ("cycle94e (R3 P15 IMPROVE (SMALL)) -- "
                "December system: cycle94d combined "
                "stream + the PLANB4 cand1 partner "
                "design (30 equations) as a "
                "second-priority cascade -- @2.5 "
                "combined 913 picks: discovery "
                "leftover 81.19%, audit leftover "
                "57.96% (incumbent 80.93% / 57.65%; "
                "LCT-middle 87.92% / 76.07%, MC PASS, "
                "PBO 0 / DSR 1.0 family-41; app "
                "replay EXACT 2026-10-31 slim gate: "
                "control 908/908, partner walk "
                "114/114, combined 913/913). "
                "December's second priority in the "
                "combined layer remains cycle94s")
    if _ACTIVE == SYSTEM_CYCLE94F:
        return ("cycle94f (RISK6 C15_FCAP_MERGED "
                "IMPROVED) -- December system: cycle94e "
                "stream + an 18-design curated partner "
                "merge (32 picks) + the high-vol "
                "EURJPY/EURUSD filter + the R2D11 "
                "state-conditional cap stack -- @2.5 "
                "891 picks: discovery leftover 82.91%, "
                "audit leftover 60.49% (incumbent "
                "81.19% / 57.96%); LCT P 88.12% / q05 "
                "79.22 (frozen line passed), MC PASS "
                "(DD p95 188.20 vs 239.00), PBO 0 / "
                "DSR 1.0 family-42, ES5 -43.21; final "
                "validation replay EXACT 2026-11-01 "
                "(merged 945/945, form 891/891, "
                "streaming order identical). "
                "December's second priority in the "
                "combined layer remains cycle94s")
    if _ACTIVE == SYSTEM_CYCLE87F:
        return ("cycle87f (Plan E E04 ACCEPT) -- "
                "April system: the combined "
                "cycle87e<-87s stream + PCOL caps "
                "(1 concurrent in {EURCHF, USDCHF} "
                "and in {CADJPY, USDJPY} per "
                "direction) + CONS3 consensus fills "
                "over 43 pool designs (17 families) "
                "-- @2.5 1,156 picks: discovery "
                "leftover 94.20%, audit leftover "
                "51.53% (incumbent 73.21%: the "
                "ACCEPT arm), LCT 99.59/88.40 strict "
                "pass, MC PASS, EC22 17/18; sizing "
                "N=150; cycle87s is internalised in "
                "the form, so April has no separate "
                "second-best")
    if _ACTIVE == SYSTEM_CYCLE87I:
        return ("cycle87i (R5 T4 "
                "VALIDATED) -- April system: the "
                "cycle87h stream with its worst "
                "discovery hour (19 UTC) dropped, "
                "settled through an exposure-skip "
                "rule (10% of realised balance), "
                "outcomes repriced at the "
                "SL <= 3xTP cap on the "
                "stop-tighten-30 basis -- "
                "@2.5-pip discovery leftover "
                "93.62%, audit leftover 87.97% "
                "(incumbent 82.31%); DD 164.43 "
                "-> 102.50, MC PASS, EC22 17/18 "
                "with only 13_lct failed (LCT "
                "FAIL printed: battery P 40.69 "
                "/ rob P 47.45 -- risk-reduction "
                "frame dual label), DSR 1.0 / "
                "PBO 0.0%; VALIDATED 2026-11-04 "
                "on the DECLARED POOL basis, "
                "record work_r5_validate9/"
                "results/apr_t4_VALIDATION.md). "
                "April has NO second best")
    if _ACTIVE == SYSTEM_CYCLE87J:
        return ("cycle87j (RR 1:1 R20C09 "
                "VALIDATED) -- April system: the "
                "cycle87i stream settled through "
                "a 12h currency loss-cooldown, a "
                "fitted worst-5-day excision, and "
                "a partner union + 5% exposure "
                "re-skip, stops capped at 1xTP -- "
                "EC22 failed set identical to "
                "87i's own {13_lct, 14_leftover}, "
                "S9 PASS, sizing no-regression, "
                "Amendment-1 chain no material "
                "regression; VALIDATED 2026-11-05, "
                "record work_rr1_validate/results/"
                "apr_VALIDATION.md. April has NO "
                "second best")
    if _ACTIVE == SYSTEM_CYCLE87K:
        return ("cycle87k (RR 1:1 design R108A09, installed "
                "2026-11-09 on the user's explicit order; "
                "built on Everest, anchor proof skipped on "
                "his scoped waiver) -- April system: the "
                "cycle87i stream settled through the "
                "R108A09 worst-week shield rule (shield-"
                "quota adds, top-4 per shield band by the "
                "balanced score, + near-miss fill of empty "
                "check slots), stops capped at 1xTP -- "
                "stored-frame AUDIT +2777.48 win 95.41 "
                "(grade file), NOT VALIDATED. April has NO "
                "second best")
    if _ACTIVE == SYSTEM_CYCLE87H:
        return ("cycle87h (10CYC-R2 R1 "
                "VALIDATED) -- April system: the "
                "cycle87g stream settled through "
                "an exposure-skip rule (6% of "
                "realised balance, accounting on "
                "the stop-tighten-30 basis) -- "
                "@2.5-pip discovery leftover "
                "93.73%, audit leftover 82.31% "
                "(incumbent 72.16%); LCT-middle "
                "PASS (rob P 92.32 / battery P "
                "100.0), MC PASS, EC22 18/18 "
                "ZERO failed, DSR 1.0 / PBO "
                "0.0%; VALIDATED 2026-11-04 on "
                "the DECLARED POOL basis, record "
                "work_r2_validate/results/"
                "apr_VALIDATION.md). April has "
                "NO second best")
    if _ACTIVE == SYSTEM_CYCLE87G:
        return ("cycle87g (SL4-10CYC D6 "
                "VALIDATED) -- April system: the "
                "cycle87f E04 stream with stop-"
                "tighten 30p plus a stop cap at "
                "4xTP -- @2.5 1,156 picks: discovery "
                "leftover 85.94%, audit leftover "
                "65.52% (incumbent 51.53%); worst "
                "pair -205.00 -> -95.00, DD 205.00 "
                "-> 164.43 (LCT P 0.0 -- risk-"
                "reduction frame dual label, record "
                "in verdict; MC PASS, EC22 17/18 "
                "with only 13_lct failed, DSR 1.0 / "
                "PBO 0.0%; DECLARED POOL basis for "
                "the ratio audit -- exact covers "
                "1,108/1,156, substitute authorised "
                "by the user 2026-11-03; VALIDATED "
                "2026-11-03, record "
                "work_sl4_validate/results/"
                "apr_VALIDATION.md). April has NO "
                "second best: the combined stream "
                "is inside this form")
    if _ACTIVE == SYSTEM_CYCLE94I:
        return ("cycle94i (RISKOPT5 C2 "
                "VALIDATED) -- December system: the "
                "cycle94h stream settled through a "
                "cluster-skip rule (no same-currency "
                "entry within 12h of a kept trade) "
                "plus a stop cap at 4xTP -- @2.5-pip "
                "discovery leftover 91.67%, audit "
                "leftover 94.48% (LCT P 0.0 -- "
                "risk-reduction frame dual label, "
                "record in verdict; MC PASS, EC22 "
                "17/18 with only 13_lct failed, DSR "
                "1.0 / PBO 0.0%; VALIDATED 2026-11-03, "
                "record work_riskopt5_validate/"
                "results/dec_VALIDATION.md). December "
                "has NO second best: the combined "
                "stream is inside this form")
    if _ACTIVE == SYSTEM_CYCLE94H:
        return ("cycle94h (ROBUSTNESS-FIX D21-RC "
                "VALIDATED) -- December system: the "
                "combined cycle94g + cycle94s stream "
                "settled through an exposure-skip rule "
                "(10% of realised balance) plus a stop "
                "cap at 5xTP -- @2.5-pip discovery "
                "leftover 96.73%, audit leftover 79.84% "
                "(LCT P 100.0, MC PASS, EC22 18/18, "
                "DSR 1.0 / PBO 0.0%; VALIDATED "
                "2026-11-03, record work_rob_validate/"
                "results/dec_VALIDATION.md). December "
                "has NO second best: the cycle94s flow "
                "is inside this form")
    if _ACTIVE == SYSTEM_CYCLE94G:
        return ("cycle94g (Plan E E03 ACCEPT) -- "
                "December system: cycle94f stream + "
                "PCOL cap (1 concurrent in the "
                "{GBPJPY, USDJPY} group per direction) "
                "+ CONS3 consensus fills over 48 pool "
                "designs (20 families) -- @2.5 1,205 "
                "picks: discovery leftover 87.60%, "
                "audit leftover 45.26% (incumbent "
                "82.91% / 60.49%); LCT P 100 / q05 "
                "84.02 (strict passed), MC PASS "
                "(DD p95 228.25 vs own cap 241.11), "
                "PBO 0 / DSR 1.0 family-14; validated "
                "2026-11-01 (dec_planE_FINAL_"
                "VALIDATION.md). December's second "
                "priority in the combined layer "
                "remains cycle94s")
    if _ACTIVE == SYSTEM_CYCLE86D:
        return ("cycle86d (R2 M18 IMPROVED) -- March "
                "system: cycle86c+86s combined with the "
                "PC14 M15 veto mask (Bollinger-z / range-pos "
                "/ mom16) + the EURAUD h12 b6v slot veto, "
                "refilled from the mar_rp walk -- @2.5-pip "
                "DISC leftover 79.89%, AUDIT leftover "
                "46.52% (incumbent 22.99%; LCT P 81.72% / "
                "q05 70.70%, MC PASS, PBO 0%, DSR 1.0; app "
                "replay EXACT 557/557, 2026-10-30). March's "
                "second priority in the combined layer "
                "remains cycle86s")
    if _ACTIVE == SYSTEM_CYCLE86F:
        return ("cycle86f (RISK6 C10_EXC IMPROVED) -- March "
                "system: the cycle86e construction with "
                "FB_EURGBP_h16_2 excised at the INPUT "
                "(before the PC14 mask), so the mar_rp "
                "refill answers the freed checks (20 "
                "accepted vs 8 shipped) -- @2.5: 527 "
                "picks, DISC leftover 83.88% (incumbent "
                "83.23), AUDIT leftover 56.47% "
                "(incumbent 56.08); ES5 -35.46; MC "
                "middle PASS DD p95 139.54 (margin "
                "12.14 -> 14.21); LCT P 71.41% / q05 "
                "77.54% -- passes the user's relaxed "
                "re-screen line, below the frozen "
                "middle; DSR 1.0 / PBO 0.0 (family-9); "
                "decay WEAKENED = incumbent class; "
                "VALIDATED 2026-11-01 (control 557/557 "
                "+ 515/515, patched replay 527/527) "
                "and installed on the user's standing "
                "conditional order. Live caveat "
                "inherited from 86e: cool1 is causal "
                "in the panel form. March second-best "
                "remains cycle86s")
    if _ACTIVE == SYSTEM_CYCLE86H:
        return ("cycle86h (FIX-BLOCKED S18-M1 "
                "VALIDATED) -- March system: the "
                "cycle86g stream with its worst "
                "discovery hour (12 UTC) dropped "
                "from the reference set (month-final "
                "check days exempt), same-side "
                "partner picks added at shared entry "
                "timestamps, stop cap at 4xTP -- "
                "@2.5 446 picks: discovery leftover "
                "96.77%, audit leftover 94.62%")
    if _ACTIVE == SYSTEM_CYCLE86J:
        return ("cycle86j (RR 1:1 4-month lane R2 C02 "
                "VALIDATED under the LOWERED STANDARD, "
                "sizing NOT graded -- TRI lane no-sizing "
                "order, user order 2026-11-07) -- March "
                "system: the incumbent lineage panel "
                "surface settled through the R2 C02 chain "
                "(KW base = cycle86i winner set, h1a/m15a/"
                "m5a 0.55 unions + adm60, tfx/m5x "
                "DISCOVERY-only excisions), stops capped "
                "at 1xTP -- AUDIT +220.90 epd 2.15 win "
                "70.24, DSR 0.5622, PBO 0.0%, S9 PASS, "
                "Gate A bit-exact (kept 378); record "
                "work_rr1_4mo_r2/validate/mar/"
                "VALIDATION.md")
    if _ACTIVE == SYSTEM_CYCLE86K:
        return ("cycle86k (RR 1:1 design R34A10, installed "
                "2026-11-09 on the user's explicit order; "
                "built on Everest, anchor proof skipped on "
                "his scoped waiver) -- March system: the "
                "incumbent lineage panel surface settled "
                "through the R34A10 threshold-ladder rule "
                "(base R3A08 + adds whose every confluence "
                "leg reaches its DISC-fitted q90 "
                "threshold, ranked by the balanced score, "
                "overlap fill), stops capped at 1xTP -- "
                "stored-frame AUDIT +760.39 win 97.62 "
                "(grade file), NOT VALIDATED")
    if _ACTIVE == SYSTEM_CYCLE86G:
        return ("cycle86g (SL4-10CYC D5 "
                "VALIDATED) -- March system: the "
                "cycle86f stream settled through an "
                "exposure-skip rule (12.5% of "
                "realised balance) plus a stop cap "
                "at 4xTP on the EXACT basis -- "
                "@2.5 456 picks: discovery leftover "
                "95.91%, audit leftover 83.02% "
                "(incumbent 56.47%); DD 102.50 -> "
                "68.86, MC DD p95 145.63 -> 85.00, "
                "LCT P 99.65 strict pass, MC PASS, "
                "EC22 18/18, DSR 1.0 / PBO 0.0%; "
                "VALIDATED 2026-11-03, record "
                "work_sl4_validate/results/"
                "mar_VALIDATION.md). March is "
                "best-only: no second best")
    if _ACTIVE == SYSTEM_CYCLE86E:
        return ("cycle86e (R3 D10 IMPROVED) -- March "
                "system: cycle86d (M18, 557 picks) + "
                "veto of FB_EURGBP_h16_2 and of the "
                "W6 EURAUD h16 leg + the cool1 stateful "
                "filter (skip the next pick after a kept "
                "pick with simulated net <= 0) -- @2.5 "
                "combined 515 picks: DISC leftover "
                "83.23%, AUDIT leftover 56.08% "
                "(incumbent 46.52%; LCT P 87.07% / q05 "
                "76.47%, MC middle PASS DD p95 141.61, "
                "PBO 0 / DSR 1.0, decay PASS; app replay "
                "EXACT 2026-10-31: control 557/557, "
                "dual veto 538, cool1 515/515). Live "
                "caveat: cool1 is not live-causal -- "
                "the panel form resolves a kept pick's "
                "net by re-simulation once its 48h "
                "window closes, so live cooldown timing "
                "differs from the graded ledger rule. "
                "March second-best remains cycle86s")
    if _ACTIVE == SYSTEM_CYCLE87D:
        return ("cycle87d (R2 C19 IMPROVED) -- April "
                "system: cycle87c combined with the "
                "FB_NZDUSD_h17_0 layer vetoed, refilled "
                "from the q09/pvote/pvsb walks + the "
                "PLANB9C cand1 partner (design apr_b9c) "
                "-- @2.5-pip DISC leftover 91.24%, AUDIT "
                "leftover 76.25% (incumbent 71.26%; LCT P "
                "100% / q05 82.96%, MC PASS, PBO 0%, DSR "
                "1.0; app replay EXACT 924, 2026-10-30). "
                "April's second priority in the combined "
                "layer remains cycle87s")
    if _ACTIVE == SYSTEM_CYCLE87E:
        return ("cycle87e (R3 R01 IMPROVE (SMALL)) -- "
                "April system: cycle87d with the single "
                "discovery-negative strategy "
                "mom_EURAUD_h16 dropped, refilled by "
                "the six-design pool cascade (17 "
                "fills) -- @2.5 combined 934 picks: "
                "discovery leftover 92.19%, audit "
                "leftover 76.32% (incumbent 91.24% / "
                "76.25%; LCT-middle 99.59% / 84.83%, "
                "MC PASS (DD p95 174.76), PBO 0 / "
                "DSR 1.0 family-22, decay PASS; app "
                "replay EXACT 2026-10-31 slim gate: "
                "drop control 917/917, combined "
                "934/934). April's second priority "
                "in the combined layer remains "
                "cycle87s")
    if _ACTIVE == SYSTEM_CYCLE91S:
        return ("cycle91s (NEW8 Plan B-9 Track B R14) -- "
                "September SECOND-BEST system: the "
                "standalone R14 design (40 equations, extra "
                "check hour 2 UTC); in research pairing over "
                "cycle91p it added 47 of its 310 walk picks "
                "(combined2 677 trades; installed under the "
                "user's scoped waiver 2026-10-28 of the two "
                "failed creation items; app replay EXACT). "
                "NOT the September default (cycle91p stands)")
    if _ACTIVE == SYSTEM_CYCLE94S:
        return ("cycle94s (NEW8 Plan B-6 SB-REDO R18) -- "
                "December SECOND-BEST system: the standalone "
                "R18 design (60 equations, extra check hour "
                "14 UTC); in app pairing over cycle94b it "
                "added 142 of its 239 walk picks (combined2 "
                "949 trades; installed 2026-10-28 phase 2 on "
                "the user's order, waiving the scan's NEARLY "
                "items; app replay EXACT). NOT the December "
                "default (cycle94c stands)")
    if _ACTIVE == SYSTEM_CYCLE86S:
        return ("cycle86s (NEW8 Plan B-6 SB-REDO R17) -- "
                "March SECOND-BEST system: the standalone "
                "R17 design (40 equations, extra check hour "
                "12 UTC); in research pairing over cycle86b "
                "it added 58 of its 242 walk picks (combined2 "
                "723 trades; installed 2026-10-28 phase 2 on "
                "the user's order, waiving the scan's NEARLY "
                "items; app replay EXACT). NOT the March "
                "default (cycle86c stands)")
    if _ACTIVE == SYSTEM_CYCLE93S:
        return ("cycle93s (NEW8 P-BRANCH Track B R12) -- "
                "November SECOND-BEST system: the standalone "
                "R12 OR-branch design (12 equations, extra "
                "check hour 10 UTC); in research pairing over "
                "cycle93q it added 124 of its 220 walk picks "
                "(combined2 820 trades; installed 2026-10-28 "
                "phase 2 on the user's order, waiving the "
                "scan's NEARLY items; app replay EXACT). NOT "
                "the November default (cycle93r stands)")
    if _ACTIVE == SYSTEM_CYCLE87S:
        return ("cycle87s (NEW8 P-VOTE Track B fallback "
                "R13) -- April SECOND-BEST system: the "
                "standalone R13 vote-threshold design (40 "
                "equations, extra check hour 19 UTC); in "
                "research pairing over cycle87c it added 44 "
                "of its 124 walk picks (combined2 946 trades; "
                "installed 2026-10-28 phase 2 on the user's "
                "order, waiving the scan's NEARLY items; app "
                "replay EXACT). NOT the April default "
                "(cycle87c stands)")
    return "Cycle 60 (C60-03) -- January system"


def evaluate_signals(frames: dict, check_time_utc) -> pd.DataFrame:
    """Evaluate the ACTIVE system's equations at one check time."""
    if _ACTIVE == SYSTEM_CYCLE60:
        from core.cycle60_best import evaluate_cycle60_signals
        return evaluate_cycle60_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE85B:
        from core.cycle85b_best import evaluate_cycle85b_signals
        return evaluate_cycle85b_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE85:
        from core.cycle85_best import evaluate_cycle85_signals
        return evaluate_cycle85_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE86B:
        from core.cycle86b_best import evaluate_cycle86b_signals
        from core.cycle86_best import fetch_cycle86_m15_frames
        return evaluate_cycle86b_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle86_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE86:
        from core.cycle86_best import (evaluate_cycle86_signals,
                                       fetch_cycle86_m15_frames)
        return evaluate_cycle86_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle86_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE87:
        from core.cycle87_best import (evaluate_cycle87_signals,
                                       fetch_cycle87_m15_frames)
        return evaluate_cycle87_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle87_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE88:
        from core.cycle88_best import evaluate_cycle88_signals
        return evaluate_cycle88_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE89:
        from core.cycle89_best import (evaluate_cycle89_signals,
                                       fetch_cycle89_m15_frames)
        return evaluate_cycle89_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle89_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE78:
        from core.cycle78_best import (evaluate_cycle78_signals,
                                       fetch_cycle78_m15_frames)
        return evaluate_cycle78_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle78_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE78F:
        from core.cycle78f_best import (evaluate_cycle78f_signals,
                                        fetch_cycle78f_m15_frames)
        return evaluate_cycle78f_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle78f_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE78G:
        from core.cycle78g_best import (evaluate_cycle78g_signals,
                                        fetch_cycle78g_m15_frames)
        return evaluate_cycle78g_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle78g_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE78H:
        from core.cycle78h_best import (evaluate_cycle78h_signals,
                                        fetch_cycle78h_m15_frames)
        return evaluate_cycle78h_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle78h_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE60F:
        from core.cycle60f_best import (evaluate_cycle60f_signals,
                                        fetch_cycle60f_m15_frames)
        return evaluate_cycle60f_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle60f_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE85K:
        from core.cycle85k_best import (evaluate_cycle85k_signals,
                                        fetch_cycle85k_m15_frames)
        return evaluate_cycle85k_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle85k_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE85L:
        from core.cycle85l_best import (evaluate_cycle85l_signals,
                                        fetch_cycle85l_m15_frames)
        return evaluate_cycle85l_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle85l_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE92F:
        from core.cycle92f_best import (evaluate_cycle92f_signals,
                                        fetch_cycle92f_m15_frames)
        return evaluate_cycle92f_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle92f_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE94K:
        from core.cycle94k_best import (evaluate_cycle94k_signals,
                                        fetch_cycle94k_m15_frames)
        return evaluate_cycle94k_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle94k_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE94L:
        from core.cycle94l_best import (evaluate_cycle94l_signals,
                                        fetch_cycle94l_m15_frames)
        return evaluate_cycle94l_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle94l_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE78E:
        from core.cycle78e_best import (evaluate_cycle78e_signals,
                                        fetch_cycle78e_m15_frames)
        return evaluate_cycle78e_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle78e_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE78D:
        from core.cycle78d_best import (evaluate_cycle78d_signals,
                                        fetch_cycle78d_m15_frames)
        return evaluate_cycle78d_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle78d_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE67:
        from core.cycle67_best import evaluate_cycle67_signals
        return evaluate_cycle67_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE91:
        from core.cycle91_best import (evaluate_cycle91_signals,
                                       fetch_cycle91_m15_frames)
        return evaluate_cycle91_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle91_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE92:
        from core.cycle92_best import evaluate_cycle92_signals
        return evaluate_cycle92_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE93:
        from core.cycle93_best import (evaluate_cycle93_signals,
                                       fetch_cycle93_m15_frames)
        return evaluate_cycle93_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle93_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE94:
        from core.cycle94_best import (evaluate_cycle94_signals,
                                       fetch_cycle94_m15_frames)
        return evaluate_cycle94_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle94_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE287:
        from core.cycle287_best import (evaluate_cycle287_signals,
                                       fetch_cycle287_m15_frames)
        return evaluate_cycle287_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle287_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE274:
        from core.cycle274_best import (evaluate_cycle274_signals,
                                       fetch_cycle274_m15_frames)
        return evaluate_cycle274_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle274_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE93B:
        from core.cycle93b_best import (evaluate_cycle93b_signals,
                                       fetch_cycle93b_m15_frames)
        return evaluate_cycle93b_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle93b_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE94B:
        from core.cycle94b_best import (evaluate_cycle94b_signals,
                                       fetch_cycle94b_m15_frames)
        return evaluate_cycle94b_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle94b_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE60C:
        from core.cycle60c_best import (evaluate_cycle60c_signals,
                                        fetch_cycle60c_m15_frames)
        return evaluate_cycle60c_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle60c_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE60D:
        from core.cycle60d_best import (evaluate_cycle60d_signals,
                                        fetch_cycle60d_m15_frames)
        return evaluate_cycle60d_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle60d_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE60B:
        from core.cycle60b_best import (evaluate_cycle60b_signals,
                                        fetch_cycle60b_m15_frames)
        return evaluate_cycle60b_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle60b_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE87B:
        from core.cycle87b_best import (evaluate_cycle87b_signals,
                                        fetch_cycle87b_m15_frames)
        return evaluate_cycle87b_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle87b_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE88N:
        from core.cycle88n_best import evaluate_cycle88n_signals
        return evaluate_cycle88n_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE89N:
        from core.cycle89n_best import evaluate_cycle89n_signals
        from core.cycle89_best import fetch_cycle89_m15_frames
        return evaluate_cycle89n_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle89_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE91N:
        from core.cycle91n_best import evaluate_cycle91n_signals
        from core.cycle91_best import fetch_cycle91_m15_frames
        return evaluate_cycle91n_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle91_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE93P:
        from core.cycle93p_best import evaluate_cycle93p_signals
        return evaluate_cycle93p_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE93N:
        from core.cycle93n_best import evaluate_cycle93n_signals
        from core.cycle93b_best import fetch_cycle93b_m15_frames
        return evaluate_cycle93n_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle93b_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE92E:
        from core.cycle92e_best import evaluate_cycle92e_signals
        return evaluate_cycle92e_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE67P:
        from core.cycle67p_best import evaluate_cycle67p_signals
        return evaluate_cycle67p_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE87C:
        from core.cycle87c_best import evaluate_cycle87c_signals
        return evaluate_cycle87c_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE89P:
        from core.cycle89p_best import evaluate_cycle89p_signals
        return evaluate_cycle89p_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE89Q:
        from core.cycle89q_best import evaluate_cycle89q_signals
        return evaluate_cycle89q_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE89R:
        from core.cycle89r_best import evaluate_cycle89r_signals
        return evaluate_cycle89r_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE91P:
        from core.cycle91p_best import evaluate_cycle91p_signals
        return evaluate_cycle91p_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE91R:
        from core.cycle91r_best import evaluate_cycle91r_signals
        return evaluate_cycle91r_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE91T:
        from core.cycle91t_best import evaluate_cycle91t_signals
        return evaluate_cycle91t_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE91U:
        from core.cycle91u_best import evaluate_cycle91u_signals
        return evaluate_cycle91u_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE91Q:
        from core.cycle91q_best import evaluate_cycle91q_signals
        return evaluate_cycle91q_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE93Q:
        from core.cycle93q_best import evaluate_cycle93q_signals
        return evaluate_cycle93q_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE86C:
        from core.cycle86c_best import evaluate_cycle86c_signals
        return evaluate_cycle86c_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE93R:
        from core.cycle93r_best import evaluate_cycle93r_signals
        return evaluate_cycle93r_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE93T:
        from core.cycle93t_best import evaluate_cycle93t_signals
        return evaluate_cycle93t_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE93X:
        from core.cycle93x_best import evaluate_cycle93x_signals
        return evaluate_cycle93x_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE93AA:
        from core.cycle93aa_best import evaluate_cycle93aa_signals
        return evaluate_cycle93aa_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE93W:
        from core.cycle93w_best import evaluate_cycle93w_signals
        return evaluate_cycle93w_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE93U:
        from core.cycle93u_best import evaluate_cycle93u_signals
        return evaluate_cycle93u_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE94C:
        from core.cycle94c_best import evaluate_cycle94c_signals
        return evaluate_cycle94c_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE85C:
        from core.cycle85c_best import evaluate_cycle85c_signals
        return evaluate_cycle85c_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE85D:
        from core.cycle85d_best import evaluate_cycle85d_signals
        return evaluate_cycle85d_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE85E:
        from core.cycle85e_best import evaluate_cycle85e_signals
        return evaluate_cycle85e_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE85G:
        from core.cycle85g_best import evaluate_cycle85g_signals
        return evaluate_cycle85g_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE85I:
        from core.cycle85i_best import evaluate_cycle85i_signals
        return evaluate_cycle85i_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE85F:
        from core.cycle85f_best import evaluate_cycle85f_signals
        return evaluate_cycle85f_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE92C:
        from core.cycle92c_best import evaluate_cycle92c_signals
        return evaluate_cycle92c_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE94D:
        from core.cycle94d_best import evaluate_cycle94d_signals
        return evaluate_cycle94d_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE94E:
        from core.cycle94e_best import evaluate_cycle94e_signals
        return evaluate_cycle94e_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE94F:
        from core.cycle94f_best import evaluate_cycle94f_signals
        return evaluate_cycle94f_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE87F:
        from core.cycle87f_best import evaluate_cycle87f_signals
        return evaluate_cycle87f_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE87G:
        from core.cycle87g_best import evaluate_cycle87g_signals
        return evaluate_cycle87g_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE87H:
        from core.cycle87h_best import evaluate_cycle87h_signals
        return evaluate_cycle87h_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE87I:
        from core.cycle87i_best import evaluate_cycle87i_signals
        return evaluate_cycle87i_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE87J:
        from core.cycle87j_best import evaluate_cycle87j_signals
        return evaluate_cycle87j_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE87K:
        from core.cycle87k_best import evaluate_cycle87k_signals
        return evaluate_cycle87k_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE94I:
        from core.cycle94i_best import evaluate_cycle94i_signals
        return evaluate_cycle94i_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE94H:
        from core.cycle94h_best import evaluate_cycle94h_signals
        return evaluate_cycle94h_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE94G:
        from core.cycle94g_best import evaluate_cycle94g_signals
        return evaluate_cycle94g_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE86D:
        from core.cycle86d_best import evaluate_cycle86d_signals
        return evaluate_cycle86d_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE86E:
        from core.cycle86e_best import evaluate_cycle86e_signals
        return evaluate_cycle86e_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE86F:
        from core.cycle86f_best import evaluate_cycle86f_signals
        return evaluate_cycle86f_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE86H:
        from core.cycle86h_best import evaluate_cycle86h_signals
        return evaluate_cycle86h_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE86J:
        from core.cycle86j_best import (evaluate_cycle86j_signals,
                                        fetch_cycle86j_m15_frames)
        return evaluate_cycle86j_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle86j_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE86K:
        from core.cycle86k_best import (evaluate_cycle86k_signals,
                                        fetch_cycle86k_m15_frames)
        return evaluate_cycle86k_signals(
            frames, check_time_utc,
            m15_frames=fetch_cycle86k_m15_frames())
    if _ACTIVE == SYSTEM_CYCLE86G:
        from core.cycle86g_best import evaluate_cycle86g_signals
        return evaluate_cycle86g_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE87D:
        from core.cycle87d_best import evaluate_cycle87d_signals
        return evaluate_cycle87d_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE87E:
        from core.cycle87e_best import evaluate_cycle87e_signals
        return evaluate_cycle87e_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE91S:
        from core.cycle91s_best import evaluate_cycle91s_signals
        return evaluate_cycle91s_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE94S:
        from core.cycle94s_best import evaluate_cycle94s_signals
        return evaluate_cycle94s_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE86S:
        from core.cycle86s_best import evaluate_cycle86s_signals
        return evaluate_cycle86s_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE93S:
        from core.cycle93s_best import evaluate_cycle93s_signals
        return evaluate_cycle93s_signals(frames, check_time_utc)
    if _ACTIVE == SYSTEM_CYCLE87S:
        from core.cycle87s_best import evaluate_cycle87s_signals
        return evaluate_cycle87s_signals(frames, check_time_utc)
    raise ValueError(f"no evaluator for active system {_ACTIVE!r}")


def select_entries(signals: pd.DataFrame, open_symbols=(), k=2) -> pd.DataFrame:
    """Top-k by score, max 1 open trade per symbol (all systems)."""
    if _ACTIVE == SYSTEM_CYCLE60:
        from core.cycle60_best import select_cycle60_entries
        return select_cycle60_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE85B:
        from core.cycle85b_best import select_cycle85b_entries
        # The C19 dual cap counts live positions; the app
        # holds at most one open trade per symbol, so the
        # number of open symbols is the live count (the
        # cycle60b convention).
        return select_cycle85b_entries(
            signals, open_symbols=open_symbols,
            live_count=len({str(s).upper()
                            for s in (open_symbols or ())}))
    if _ACTIVE == SYSTEM_CYCLE85:
        from core.cycle85_best import select_cycle85_entries
        return select_cycle85_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE86B:
        from core.cycle86b_best import select_cycle86b_entries
        return select_cycle86b_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE86:
        from core.cycle86_best import select_cycle86_entries
        return select_cycle86_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE87:
        from core.cycle87_best import select_cycle87_entries
        return select_cycle87_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE88:
        from core.cycle88_best import select_cycle88_entries
        return select_cycle88_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE89:
        from core.cycle89_best import select_cycle89_entries
        return select_cycle89_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE78:
        from core.cycle78_best import select_cycle78_entries
        return select_cycle78_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE78E:
        from core.cycle78e_best import select_cycle78e_entries
        return select_cycle78e_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE78F:
        from core.cycle78f_best import select_cycle78f_entries
        return select_cycle78f_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE78G:
        from core.cycle78g_best import select_cycle78g_entries
        return select_cycle78g_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE78H:
        from core.cycle78h_best import select_cycle78h_entries
        return select_cycle78h_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE60F:
        from core.cycle60f_best import select_cycle60f_entries
        return select_cycle60f_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE85K:
        from core.cycle85k_best import select_cycle85k_entries
        return select_cycle85k_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE85L:
        from core.cycle85l_best import select_cycle85l_entries
        return select_cycle85l_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE92F:
        from core.cycle92f_best import select_cycle92f_entries
        return select_cycle92f_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE94K:
        from core.cycle94k_best import select_cycle94k_entries
        return select_cycle94k_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE94L:
        from core.cycle94l_best import select_cycle94l_entries
        return select_cycle94l_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE78D:
        from core.cycle78d_best import select_cycle78d_entries
        return select_cycle78d_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE67:
        from core.cycle67_best import select_cycle67_entries
        return select_cycle67_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE91:
        from core.cycle91_best import select_cycle91_entries
        return select_cycle91_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE92:
        from core.cycle92_best import select_cycle92_entries
        return select_cycle92_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE93:
        from core.cycle93_best import select_cycle93_entries
        return select_cycle93_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE94:
        from core.cycle94_best import select_cycle94_entries
        return select_cycle94_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE287:
        from core.cycle287_best import select_cycle287_entries
        return select_cycle287_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE274:
        from core.cycle274_best import select_cycle274_entries
        return select_cycle274_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE93B:
        from core.cycle93b_best import select_cycle93b_entries
        return select_cycle93b_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE94B:
        from core.cycle94b_best import select_cycle94b_entries
        return select_cycle94b_entries(signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE60C:
        from core.cycle60c_best import select_cycle60c_entries
        return select_cycle60c_entries(
            signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE60D:
        from core.cycle60d_best import select_cycle60d_entries
        return select_cycle60d_entries(
            signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE60B:
        from core.cycle60b_best import select_cycle60b_entries
        # The C17 dual-pick cap counts live positions; the app
        # holds at most one open trade per symbol, so the number
        # of open symbols is the live count.
        return select_cycle60b_entries(
            signals, open_symbols=open_symbols,
            live_count=len({str(s).upper()
                              for s in (open_symbols or ())}))
    if _ACTIVE == SYSTEM_CYCLE87B:
        from core.cycle87b_best import select_cycle87b_entries
        return select_cycle87b_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE88N:
        from core.cycle88n_best import select_cycle88n_entries
        return select_cycle88n_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE89N:
        from core.cycle89n_best import select_cycle89n_entries
        return select_cycle89n_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE91N:
        from core.cycle91n_best import select_cycle91n_entries
        return select_cycle91n_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE93P:
        from core.cycle93p_best import select_cycle93p_entries
        return select_cycle93p_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE93N:
        from core.cycle93n_best import select_cycle93n_entries
        return select_cycle93n_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE92E:
        from core.cycle92e_best import select_cycle92e_entries
        return select_cycle92e_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE67P:
        from core.cycle67p_best import select_cycle67p_entries
        return select_cycle67p_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE87C:
        from core.cycle87c_best import select_cycle87c_entries
        return select_cycle87c_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE89P:
        from core.cycle89p_best import select_cycle89p_entries
        return select_cycle89p_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE89Q:
        from core.cycle89q_best import select_cycle89q_entries
        return select_cycle89q_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE89R:
        from core.cycle89r_best import select_cycle89r_entries
        return select_cycle89r_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE91P:
        from core.cycle91p_best import select_cycle91p_entries
        return select_cycle91p_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE91R:
        from core.cycle91r_best import select_cycle91r_entries
        return select_cycle91r_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE91T:
        from core.cycle91t_best import select_cycle91t_entries
        return select_cycle91t_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE91U:
        from core.cycle91u_best import select_cycle91u_entries
        return select_cycle91u_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE91Q:
        from core.cycle91q_best import select_cycle91q_entries
        return select_cycle91q_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE93Q:
        from core.cycle93q_best import select_cycle93q_entries
        return select_cycle93q_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE86C:
        from core.cycle86c_best import select_cycle86c_entries
        return select_cycle86c_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE93R:
        from core.cycle93r_best import select_cycle93r_entries
        return select_cycle93r_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE93T:
        from core.cycle93t_best import select_cycle93t_entries
        return select_cycle93t_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE93X:
        from core.cycle93x_best import select_cycle93x_entries
        return select_cycle93x_entries(
            signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE93AA:
        from core.cycle93aa_best import select_cycle93aa_entries
        return select_cycle93aa_entries(
            signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE93W:
        from core.cycle93w_best import select_cycle93w_entries
        return select_cycle93w_entries(
            signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE93U:
        from core.cycle93u_best import select_cycle93u_entries
        return select_cycle93u_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE94C:
        from core.cycle94c_best import select_cycle94c_entries
        return select_cycle94c_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE85C:
        from core.cycle85c_best import select_cycle85c_entries
        return select_cycle85c_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE85D:
        from core.cycle85d_best import select_cycle85d_entries
        return select_cycle85d_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE85E:
        from core.cycle85e_best import select_cycle85e_entries
        return select_cycle85e_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE85G:
        from core.cycle85g_best import select_cycle85g_entries
        return select_cycle85g_entries(
            signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE85I:
        from core.cycle85i_best import select_cycle85i_entries
        return select_cycle85i_entries(
            signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE85F:
        from core.cycle85f_best import select_cycle85f_entries
        return select_cycle85f_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE92C:
        from core.cycle92c_best import select_cycle92c_entries
        return select_cycle92c_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE94D:
        from core.cycle94d_best import select_cycle94d_entries
        return select_cycle94d_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE94E:
        from core.cycle94e_best import select_cycle94e_entries
        return select_cycle94e_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE94F:
        from core.cycle94f_best import select_cycle94f_entries
        return select_cycle94f_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE87F:
        from core.cycle87f_best import select_cycle87f_entries
        return select_cycle87f_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE87G:
        from core.cycle87g_best import select_cycle87g_entries
        return select_cycle87g_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE87H:
        from core.cycle87h_best import select_cycle87h_entries
        return select_cycle87h_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE87I:
        from core.cycle87i_best import select_cycle87i_entries
        return select_cycle87i_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE87J:
        from core.cycle87j_best import select_cycle87j_entries
        return select_cycle87j_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE87K:
        from core.cycle87k_best import select_cycle87k_entries
        return select_cycle87k_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE94I:
        from core.cycle94i_best import select_cycle94i_entries
        return select_cycle94i_entries(
            signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE94H:
        from core.cycle94h_best import select_cycle94h_entries
        return select_cycle94h_entries(
            signals, open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE94G:
        from core.cycle94g_best import select_cycle94g_entries
        return select_cycle94g_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE86D:
        from core.cycle86d_best import select_cycle86d_entries
        return select_cycle86d_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE86E:
        from core.cycle86e_best import select_cycle86e_entries
        return select_cycle86e_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE86F:
        from core.cycle86f_best import select_cycle86f_entries
        return select_cycle86f_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE86H:
        from core.cycle86h_best import select_cycle86h_entries
        return select_cycle86h_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE86J:
        from core.cycle86j_best import select_cycle86j_entries
        return select_cycle86j_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE86K:
        from core.cycle86k_best import select_cycle86k_entries
        return select_cycle86k_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE86G:
        from core.cycle86g_best import select_cycle86g_entries
        return select_cycle86g_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE87D:
        from core.cycle87d_best import select_cycle87d_entries
        return select_cycle87d_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE87E:
        from core.cycle87e_best import select_cycle87e_entries
        return select_cycle87e_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE91S:
        from core.cycle91s_best import select_cycle91s_entries
        return select_cycle91s_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE94S:
        from core.cycle94s_best import select_cycle94s_entries
        return select_cycle94s_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE86S:
        from core.cycle86s_best import select_cycle86s_entries
        return select_cycle86s_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE93S:
        from core.cycle93s_best import select_cycle93s_entries
        return select_cycle93s_entries(signals,
                                       open_symbols=open_symbols)
    if _ACTIVE == SYSTEM_CYCLE87S:
        from core.cycle87s_best import select_cycle87s_entries
        return select_cycle87s_entries(signals,
                                       open_symbols=open_symbols)
    raise ValueError(f"no selector for active system {_ACTIVE!r}")


# ============================================================================
# Combined BEST + SECOND-BEST layer (2026-10-26, user order).
#
# Rule, exactly as ordered: at any check time, the month's BEST cycle
# has priority. The month's SECOND-BEST cycle is evaluated and its
# pick shown ONLY when the best cycle produces NO entry at that
# check time. Months without an in-app second-best module run
# best-only: their recorded second bests are research-only / not
# exactly reproducible in-app (see FIX_NOTES_20261025_WAIVER_INTEGRATION.md).
# As of 2026-10-26 the combined layer covers: September (best
# cycle91, second cycle287, 2026-10-25 waiver), November (best
# cycle93b BRIEF21 C20a, second cycle93), December (best cycle94b
# BRIEF21 C20a, second cycle274 since the 2026-10-27 12-system
# rebuild), January (best cycle60b BRIEF23 C20_STACK, second
# cycle60) and April (best cycle87b BRIEF21 C20a, second
# cycle87). October's internal C155 dual-pick is untouched.
# 29-symbol build (2026-10-27): May (best cycle88n NEW8, second
# cycle88), June (best cycle89n NEW8, second cycle89), September
# (best cycle91n NEW8, second cycle287 unchanged), August (best
# cycle67, second cycle67p NEW8), October (best cycle92, second
# cycle92e NEW8) and November (best cycle93n NEW8, second
# cycle93b) join the layer; February, March and July stay
# best-only (February/April NEW8 layers HELD BY USER ORDER --
# February best-only, April keeps cycle87 behind cycle87b).
# ============================================================================

def _evaluate_and_select_for(system_name, frames, check_time_utc,
                             open_symbols=(), m5_frames=None):
    """Evaluate + select one named system through this router.

    The router is global-state based (_ACTIVE); the named system is
    activated for the call and the caller's active system is always
    restored (finally), following the router's existing pattern.

    FIX Dec 1 (app CHECK drops the M5 panel): the real M5 panel is
    threaded through to the cycle module's panel_entries, so the
    check ranks from the same real M5 panel precheck and replay
    use. Without it every row ranks with the neutral shape score
    (sF = 0.5). Modules whose panel_entries takes no m5_frames
    keep the exact old call (signature-checked, never forced)."""
    global _ACTIVE
    previous = _ACTIVE
    try:
        set_active_system(system_name)
        if system_name in (SYSTEM_CYCLE93B,
                           SYSTEM_CYCLE94B,
                           SYSTEM_CYCLE87B,
                           SYSTEM_CYCLE88N,
                           SYSTEM_CYCLE89N,
                           SYSTEM_CYCLE91N,
                           SYSTEM_CYCLE93N,
                           SYSTEM_CYCLE93P,
                           SYSTEM_CYCLE87C,
                           SYSTEM_CYCLE89P,
                           SYSTEM_CYCLE91P,
                           SYSTEM_CYCLE91Q,
                           SYSTEM_CYCLE91R,
                           SYSTEM_CYCLE93Q,
                           SYSTEM_CYCLE86C,
                           SYSTEM_CYCLE93R,
                           SYSTEM_CYCLE93T,
                           SYSTEM_CYCLE93U,
                           SYSTEM_CYCLE93W,
                           SYSTEM_CYCLE93X,
                           SYSTEM_CYCLE93AA,
                           SYSTEM_CYCLE94C,
                           SYSTEM_CYCLE85C,
                           SYSTEM_CYCLE92C,
                           SYSTEM_CYCLE94D,
                           SYSTEM_CYCLE86D,
                           SYSTEM_CYCLE87D,
                           SYSTEM_CYCLE85D,
                           SYSTEM_CYCLE94E,
                           SYSTEM_CYCLE94F,
                           SYSTEM_CYCLE94G,
                           SYSTEM_CYCLE94H,
                           SYSTEM_CYCLE94I,
                           SYSTEM_CYCLE87F,
                           SYSTEM_CYCLE87G,
                           SYSTEM_CYCLE87H,
                           SYSTEM_CYCLE87I,
                           SYSTEM_CYCLE85F,
                           SYSTEM_CYCLE60D,
                           SYSTEM_CYCLE85G,
                           SYSTEM_CYCLE85I,
                           SYSTEM_CYCLE86F,
                           SYSTEM_CYCLE86G,
                           SYSTEM_CYCLE86H,
                           SYSTEM_CYCLE87E,
                           SYSTEM_CYCLE78D,
                           SYSTEM_CYCLE78E,
                           SYSTEM_CYCLE78F,
                           SYSTEM_CYCLE78G,
                           SYSTEM_CYCLE60F,
                           SYSTEM_CYCLE60G,
                           SYSTEM_CYCLE60H,
                           SYSTEM_CYCLE85K,
                           SYSTEM_CYCLE85L,
                           SYSTEM_CYCLE78H,
                           SYSTEM_CYCLE92F,
                           SYSTEM_CYCLE94K,
                           SYSTEM_CYCLE86J,
                           SYSTEM_CYCLE94L,
                           SYSTEM_CYCLE86K,
                           SYSTEM_CYCLE93AD,
                           SYSTEM_CYCLE93AE,
                           SYSTEM_CYCLE93AF,
                           SYSTEM_CYCLE93AG,
                           SYSTEM_CYCLE67R,
                           SYSTEM_CYCLE67S,
                           SYSTEM_CYCLE67T,
                           SYSTEM_CYCLE85M,
                           SYSTEM_CYCLE85N,
                           SYSTEM_CYCLE85O,
                           SYSTEM_CYCLE86L,
                           SYSTEM_CYCLE86M,
                           SYSTEM_CYCLE87L,
                           SYSTEM_CYCLE87M,
                           SYSTEM_CYCLE87N,
                           SYSTEM_CYCLE88P,
                           SYSTEM_CYCLE88Q,
                           SYSTEM_CYCLE88R,
                           SYSTEM_CYCLE89T,
                           SYSTEM_CYCLE89U,
                           SYSTEM_CYCLE89V,
                           SYSTEM_CYCLE78I,
                           SYSTEM_CYCLE78J,
                           SYSTEM_CYCLE78K,
                           SYSTEM_CYCLE91V,
                           SYSTEM_CYCLE91W,
                           SYSTEM_CYCLE91X,
                           SYSTEM_CYCLE92G,
                           SYSTEM_CYCLE92H,
                           SYSTEM_CYCLE92I,
                           SYSTEM_CYCLE92J,
                           SYSTEM_CYCLE94M,
                           SYSTEM_CYCLE94N,
                           SYSTEM_CYCLE94O,
                           SYSTEM_CYCLE60I,
                           SYSTEM_CYCLE85P,
                           SYSTEM_CYCLE86N,
                           SYSTEM_CYCLE87O,
                           SYSTEM_CYCLE88S,
                           SYSTEM_CYCLE89W,
                           SYSTEM_CYCLE78L,
                           SYSTEM_CYCLE67U,
                           SYSTEM_CYCLE91Y,
                           SYSTEM_CYCLE92K,
                           SYSTEM_CYCLE93AH,
                           SYSTEM_CYCLE94P,
                           SYSTEM_CYCLE60J,
                           SYSTEM_CYCLE85R,
                           SYSTEM_CYCLE86O,
                           SYSTEM_CYCLE87P,
                           SYSTEM_CYCLE88T,
                           SYSTEM_CYCLE89X,
                           SYSTEM_CYCLE78M,
                           SYSTEM_CYCLE67W,
                           SYSTEM_CYCLE91Z,
                           SYSTEM_CYCLE92L,
                           SYSTEM_CYCLE93AI,
                           SYSTEM_CYCLE94Q,
                           SYSTEM_CYCLE94R,
                           SYSTEM_CYCLE93AJ,
                           SYSTEM_CYCLE94T,
                           SYSTEM_CYCLE94U,
                           SYSTEM_CYCLE94V,
                           SYSTEM_CYCLE94Y,
                           SYSTEM_CYCLE94YFIT10,
                           SYSTEM_CYCLE94R100,
                           SYSTEM_CYCLE94B500,
                           SYSTEM_CYCLE60V,
                           SYSTEM_CYCLE85V,
                           SYSTEM_CYCLE86V,
                           SYSTEM_CYCLE87V,
                           SYSTEM_CYCLE88V,
                           SYSTEM_CYCLE89V2,
                           SYSTEM_CYCLE89Y,
                           SYSTEM_CYCLE92V,
                           SYSTEM_CYCLE92Y,
                           SYSTEM_CYCLE93V,
                           SYSTEM_CYCLE93Y,
                           SYSTEM_CYCLE78V,
                           SYSTEM_CYCLE67V,
                           SYSTEM_CYCLE67Y,
                           SYSTEM_CYCLE91V2,
                           SYSTEM_CYCLE60K,
                           SYSTEM_CYCLE85S):
            # Ledger-aware systems: the full entries for a check
            # include stateful legs (BRIEF21 C20a re-entries, or
            # the NEW8 merged-walk candidate picks), which only
            # the module's panel path can produce.
            mod = __import__(f"core.cycle{system_name[5:]}_best",
                             fromlist=["panel_entries"])
            # FIX Dec 1 (app CHECK drops the M5 panel): pass the
            # real M5 panel when the module accepts it; older
            # modules keep the exact old call.
            try:
                import inspect as _inspect
                _params = _inspect.signature(
                    mod.panel_entries).parameters
                _accepts_m5 = (
                    "m5_frames" in _params or any(
                        p.kind == _inspect.Parameter.VAR_KEYWORD
                        for p in _params.values()))
            except (TypeError, ValueError):
                _accepts_m5 = False
            if _accepts_m5:
                entries = mod.panel_entries(
                    frames, check_time_utc,
                    open_symbols=open_symbols, m5_frames=m5_frames)
            else:
                entries = mod.panel_entries(
                    frames, check_time_utc, open_symbols=open_symbols)
            if entries is None or not isinstance(entries,
                                                  pd.DataFrame):
                entries = pd.DataFrame()
            return entries
        signals = evaluate_signals(frames, check_time_utc)
        if signals is None or not isinstance(signals, pd.DataFrame):
            signals = pd.DataFrame()
        if signals.attrs.get("status"):
            return signals
        entries = select_entries(signals, open_symbols=open_symbols)
        if entries is None or not isinstance(entries, pd.DataFrame):
            entries = pd.DataFrame()
        return entries
    finally:
        _ACTIVE = previous
        _saveback_ledgers()


def _saveback_ledgers():
    """Best-effort GitHub save-back of walk-ledger state files after
    an evaluation step (core.data.github_saveback). Dormant unless a
    save-back token is configured in the app secrets; never raises
    and never blocks the signal path (pushes run on daemon
    threads)."""
    try:
        from core.data.github_saveback import saveback_walk_ledgers
        saveback_walk_ledgers()
    except Exception:
        pass


def _tag_combined(entries, system_name, is_second_best):
    """Copy `entries` and tag every row with its combined-layer source."""
    out = entries.copy()
    out["source_system"] = system_name
    out["is_second_best"] = bool(is_second_best)
    return out


def evaluate_combined_entries(month, frames, check_time_utc, open_symbols=(),
                              m5_frames=None):
    """Combined best-first entries for one month at one check time.

    Returns (entries_df, source) with source always 'BEST'
    (name kept for call-site compatibility). BEST-ONLY since the
    2026-11-06 update: the month's BEST system
    (MONTH_SYSTEMS[month]) is evaluated and its selection (possibly
    empty) is returned; no second-best system exists or is ever
    evaluated. Every returned row carries source_system and
    is_second_best (always False) columns.

    FIX Dec 1 (app CHECK drops the M5 panel): m5_frames is the
    real M5 panel, threaded to the cycle module so the check
    ranks from the same real M5 panel precheck and replay use.
    None keeps the old neutral-sF behaviour."""
    month = int(month)
    if month not in MONTH_SYSTEMS:
        raise ValueError(f"unknown month {month!r}; expected 1..12")
    best = MONTH_SYSTEMS[month]
    best_entries = _evaluate_and_select_for(
        best, frames, check_time_utc, open_symbols=open_symbols,
        m5_frames=m5_frames)
    # BEST-ONLY (2026-11-06 update): no second-best fallback exists;
    # an empty or incomplete best selection is returned as-is.
    return _tag_combined(best_entries, best, False), "BEST"


def month_combined_info(month):
    """(best_system, None) for a month number (best-only since 2026-11-06)."""
    month = int(month)
    if month not in MONTH_SYSTEMS:
        raise ValueError(f"unknown month {month!r}; expected 1..12")
    return MONTH_SYSTEMS[month], None


def active_check_hours():
    """UTC hours of the ACTIVE live-signal system.

    Entries fire at H:00 UTC (the backtest fills at the open of the
    H:00 candle); the H:30 stamp is only the signal-evaluation label."""
    if _ACTIVE == SYSTEM_CYCLE60:
        return (11, 13, 17)
    if _ACTIVE == SYSTEM_CYCLE85B:
        return (11, 13, 16)
    if _ACTIVE == SYSTEM_CYCLE85:
        return (11, 13, 16)
    if _ACTIVE == SYSTEM_CYCLE86B:
        return (11, 16, 17)
    if _ACTIVE == SYSTEM_CYCLE86:
        return (11, 16, 17)
    if _ACTIVE == SYSTEM_CYCLE87:
        return (16, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE88:
        return (10, 16, 18)
    if _ACTIVE == SYSTEM_CYCLE89:
        return (1, 15, 18)
    if _ACTIVE == SYSTEM_CYCLE78:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE78D:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE78E:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE78F:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE78G:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE78H:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE78I:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE78J:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE78K:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE78L:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE78M:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE78V:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE60F:
        return (11, 13, 17)
    if _ACTIVE == SYSTEM_CYCLE60G:
        return (11, 13, 17)
    if _ACTIVE == SYSTEM_CYCLE60H:
        return (11, 13, 17)
    if _ACTIVE == SYSTEM_CYCLE60I:
        return (11, 13, 17)
    if _ACTIVE == SYSTEM_CYCLE60J:
        return (11, 13, 17)
    if _ACTIVE == SYSTEM_CYCLE60K:
        return (11, 13, 17)
    if _ACTIVE == SYSTEM_CYCLE60V:
        return (11, 13, 17)
    if _ACTIVE == SYSTEM_CYCLE85V:
        return (11, 13, 16)
    if _ACTIVE == SYSTEM_CYCLE86V:
        return (11, 16, 17)
    if _ACTIVE == SYSTEM_CYCLE87V:
        return (16, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE88V:
        return (0, 16, 18)
    if _ACTIVE == SYSTEM_CYCLE89V2:
        return (1, 15, 18)
    if _ACTIVE == SYSTEM_CYCLE89Y:
        return (1, 15, 18)
    if _ACTIVE == SYSTEM_CYCLE92V:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE92Y:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE93V:
        return (13, 15, 17)
    if _ACTIVE == SYSTEM_CYCLE93Y:
        return (13, 15, 17)
    if _ACTIVE == SYSTEM_CYCLE85K:
        return (11, 13, 16)
    if _ACTIVE == SYSTEM_CYCLE85L:
        return (11, 13, 16)
    if _ACTIVE == SYSTEM_CYCLE85M:
        return (11, 13, 16)
    if _ACTIVE == SYSTEM_CYCLE85N:
        return (11, 13, 16)
    if _ACTIVE == SYSTEM_CYCLE85O:
        return (11, 13, 16)
    if _ACTIVE == SYSTEM_CYCLE85P:
        return (11, 13, 16)
    if _ACTIVE == SYSTEM_CYCLE85R:
        return (11, 13, 16)
    if _ACTIVE == SYSTEM_CYCLE85S:
        return (11, 13, 16)
    if _ACTIVE == SYSTEM_CYCLE92F:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE92G:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE92H:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE92I:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE92J:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE92K:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE92L:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE94K:
        return (10, 11, 13, 14)
    if _ACTIVE == SYSTEM_CYCLE94L:
        return (10, 11, 13, 14)
    if _ACTIVE == SYSTEM_CYCLE94M:
        return (11, 13, 14)
    if _ACTIVE == SYSTEM_CYCLE94N:
        return (11, 13, 14)
    if _ACTIVE == SYSTEM_CYCLE94O:
        return (11, 13, 14)
    if _ACTIVE == SYSTEM_CYCLE94P:
        return (11, 13, 14)
    if _ACTIVE == SYSTEM_CYCLE94Q:
        return (11, 13, 14)
    if _ACTIVE == SYSTEM_CYCLE94R:
        return (11, 13, 14)
    if _ACTIVE == SYSTEM_CYCLE94T:
        return (11, 13, 14)
    if _ACTIVE == SYSTEM_CYCLE94U:
        return (11,)
    if _ACTIVE == SYSTEM_CYCLE94V:
        return (11, 13, 14)
    if _ACTIVE == SYSTEM_CYCLE94Y:
        return (11, 13, 14)
    if _ACTIVE == SYSTEM_CYCLE94YFIT10:
        return (11, 13, 14)
    if _ACTIVE in (SYSTEM_CYCLE94R100, SYSTEM_CYCLE94B500):
        return (11, 13, 14)
    if _ACTIVE == SYSTEM_CYCLE67:
        return (1, 6, 16, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE67R:
        return (1, 16, 17)
    if _ACTIVE == SYSTEM_CYCLE67S:
        return (1, 16, 17)
    if _ACTIVE == SYSTEM_CYCLE67T:
        return (1, 16, 17)
    if _ACTIVE == SYSTEM_CYCLE67U:
        return (1, 16, 17)
    if _ACTIVE == SYSTEM_CYCLE67W:
        return (1, 16, 17)
    if _ACTIVE == SYSTEM_CYCLE67V:
        return (1, 16, 17)
    if _ACTIVE == SYSTEM_CYCLE67Y:
        return (1, 16, 17)
    if _ACTIVE == SYSTEM_CYCLE91:
        return (1, 10, 11)
    if _ACTIVE == SYSTEM_CYCLE92:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE93:
        return (9, 13, 15)
    if _ACTIVE == SYSTEM_CYCLE94:
        return (10, 11, 13)
    if _ACTIVE == SYSTEM_CYCLE287:
        return (1, 10, 11)
    if _ACTIVE == SYSTEM_CYCLE274:
        return (10, 11, 13)
    if _ACTIVE == SYSTEM_CYCLE93B:
        return (9, 13, 15)
    if _ACTIVE == SYSTEM_CYCLE94B:
        return (10, 11, 13)
    if _ACTIVE == SYSTEM_CYCLE60C:
        return (11, 13, 17)
    if _ACTIVE == SYSTEM_CYCLE60D:
        return (11, 13, 17)
    if _ACTIVE == SYSTEM_CYCLE60B:
        return (11, 13, 17)
    if _ACTIVE == SYSTEM_CYCLE87B:
        return (16, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE88N:
        return (10, 16, 18)
    if _ACTIVE == SYSTEM_CYCLE88P:
        return (0, 16, 18)
    if _ACTIVE == SYSTEM_CYCLE88Q:
        return (0, 16, 18)
    if _ACTIVE == SYSTEM_CYCLE88R:
        return (0, 16, 18)
    if _ACTIVE == SYSTEM_CYCLE88S:
        return (0, 16, 18)
    if _ACTIVE == SYSTEM_CYCLE88T:
        return (0, 16, 18)
    if _ACTIVE == SYSTEM_CYCLE89N:
        return (1, 15, 18)
    if _ACTIVE == SYSTEM_CYCLE91N:
        return (1, 10, 11)
    if _ACTIVE == SYSTEM_CYCLE93P:
        return (9, 13, 15)
    if _ACTIVE == SYSTEM_CYCLE93N:
        return (9, 13, 15)
    if _ACTIVE == SYSTEM_CYCLE92E:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE67P:
        return (1, 6, 16, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE87C:
        return (16, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE89P:
        return (1, 15, 18)
    if _ACTIVE == SYSTEM_CYCLE89Q:
        return (1, 15, 18)
    if _ACTIVE == SYSTEM_CYCLE89R:
        return (1, 15, 18)
    if _ACTIVE == SYSTEM_CYCLE89T:
        return (1, 15, 18)
    if _ACTIVE == SYSTEM_CYCLE89U:
        return (1, 15, 18)
    if _ACTIVE == SYSTEM_CYCLE89V:
        return (1, 15, 18)
    if _ACTIVE == SYSTEM_CYCLE89W:
        return (1, 15, 18)
    if _ACTIVE == SYSTEM_CYCLE89X:
        return (1, 15, 18)
    if _ACTIVE == SYSTEM_CYCLE91P:
        return (1, 10, 11)
    if _ACTIVE == SYSTEM_CYCLE91R:
        return (1, 2, 11, 18)
    if _ACTIVE == SYSTEM_CYCLE91T:
        return (1, 2, 11, 18)
    if _ACTIVE == SYSTEM_CYCLE91U:
        return (1, 11, 18)
    if _ACTIVE == SYSTEM_CYCLE91V:
        return (1, 11, 18)
    if _ACTIVE == SYSTEM_CYCLE91W:
        return (1, 11, 18)
    if _ACTIVE == SYSTEM_CYCLE91X:
        return (1, 11, 18)
    if _ACTIVE == SYSTEM_CYCLE91Y:
        return (1, 11, 18)
    if _ACTIVE == SYSTEM_CYCLE91Z:
        return (1, 11, 18)
    if _ACTIVE == SYSTEM_CYCLE91V2:
        return (1, 11, 18)
    if _ACTIVE == SYSTEM_CYCLE91Q:
        return (1, 2, 10, 11)
    if _ACTIVE == SYSTEM_CYCLE93Q:
        return (9, 13, 15)
    if _ACTIVE == SYSTEM_CYCLE91S:
        return (1, 2, 10, 11)
    if _ACTIVE == SYSTEM_CYCLE94S:
        return (10, 11, 13, 14)
    if _ACTIVE == SYSTEM_CYCLE86S:
        return (11, 12, 16, 17)
    if _ACTIVE == SYSTEM_CYCLE93S:
        return (9, 10, 13, 15)
    if _ACTIVE == SYSTEM_CYCLE87S:
        return (16, 17, 18, 19)
    if _ACTIVE == SYSTEM_CYCLE86C:
        return (11, 16, 17)
    if _ACTIVE == SYSTEM_CYCLE93R:
        return (9, 13, 15)
    if _ACTIVE == SYSTEM_CYCLE93X:
        return (9, 10, 13, 15)
    if _ACTIVE == SYSTEM_CYCLE93AA:
        return (9, 10, 13, 15)
    if _ACTIVE == SYSTEM_CYCLE93AD:
        return (13, 15, 17)
    if _ACTIVE == SYSTEM_CYCLE93AE:
        return (13, 15, 17)
    if _ACTIVE == SYSTEM_CYCLE93AF:
        return (13, 15, 17)
    if _ACTIVE == SYSTEM_CYCLE93AG:
        return (13, 15, 17)
    if _ACTIVE == SYSTEM_CYCLE93AH:
        return (13, 15, 17)
    if _ACTIVE == SYSTEM_CYCLE93AI:
        return (13, 15, 17)
    if _ACTIVE == SYSTEM_CYCLE93AJ:
        return (13, 15, 17)
    if _ACTIVE == SYSTEM_CYCLE93W:
        return (9, 10, 13, 15)
    if _ACTIVE == SYSTEM_CYCLE93T:
        return (9, 10, 13, 15)
    if _ACTIVE == SYSTEM_CYCLE94C:
        return (10, 11, 13)
    if _ACTIVE == SYSTEM_CYCLE85C:
        return (11, 13, 16)
    if _ACTIVE == SYSTEM_CYCLE85D:
        return (11, 13, 16)
    if _ACTIVE == SYSTEM_CYCLE85G:
        return (11, 13, 16)
    if _ACTIVE == SYSTEM_CYCLE85I:
        return (13, 16)
    if _ACTIVE == SYSTEM_CYCLE85F:
        return (11, 13, 16)
    if _ACTIVE == SYSTEM_CYCLE92C:
        return (15, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE94D:
        return (10, 11, 13)
    if _ACTIVE == SYSTEM_CYCLE94E:
        return (10, 11, 13)
    if _ACTIVE == SYSTEM_CYCLE94F:
        return (10, 11, 13)
    if _ACTIVE == SYSTEM_CYCLE87F:
        return (16, 17, 18, 19)
    if _ACTIVE == SYSTEM_CYCLE87G:
        return (16, 17, 18, 19)
    if _ACTIVE == SYSTEM_CYCLE87H:
        return (16, 17, 18, 19)
    if _ACTIVE == SYSTEM_CYCLE87I:
        return (16, 17, 18, 19)
    if _ACTIVE == SYSTEM_CYCLE87J:
        return (16, 17, 18, 19)
    if _ACTIVE == SYSTEM_CYCLE87K:
        return (16, 17, 18, 19)
    if _ACTIVE == SYSTEM_CYCLE87L:
        return (16, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE87M:
        return (16, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE87N:
        return (16, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE87O:
        return (16, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE87P:
        return (16, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE94I:
        return (10, 11, 13, 14)
    if _ACTIVE == SYSTEM_CYCLE94H:
        return (10, 11, 13, 14)
    if _ACTIVE == SYSTEM_CYCLE94G:
        return (10, 11, 13)
    if _ACTIVE == SYSTEM_CYCLE86D:
        return (11, 16, 17)
    if _ACTIVE == SYSTEM_CYCLE86F:
        return (11, 16, 17)
    if _ACTIVE == SYSTEM_CYCLE86H:
        return (11, 16, 17)
    if _ACTIVE == SYSTEM_CYCLE86J:
        return (11, 16, 17)
    if _ACTIVE == SYSTEM_CYCLE86K:
        return (11, 16, 17)
    if _ACTIVE == SYSTEM_CYCLE86L:
        return (11, 16, 17)
    if _ACTIVE == SYSTEM_CYCLE86M:
        return (11, 16, 17)
    if _ACTIVE == SYSTEM_CYCLE86N:
        return (11, 16, 17)
    if _ACTIVE == SYSTEM_CYCLE86O:
        return (11, 16, 17)
    if _ACTIVE == SYSTEM_CYCLE86G:
        return (11, 16, 17)
    if _ACTIVE == SYSTEM_CYCLE87D:
        return (16, 17, 18)
    if _ACTIVE == SYSTEM_CYCLE87E:
        return (16, 17, 18)
    return (11, 13, 17)


ENTRY_WINDOW_MINUTES = 5


def is_active_check_time(ts) -> bool:
    """True during the ENTRY window H:00:00-H:04:59 UTC, weekdays.

    The backtest enters at the H:00 UTC candle open (entry_px = open of
    the check-30min candle), so the live entry window is H:00, not H:30.
    """
    t = pd.Timestamp(ts)
    if t.tzinfo is None:
        t = t.tz_localize("UTC")
    else:
        t = t.tz_convert("UTC")
    t = t.tz_localize(None)
    return (t.weekday() < 5 and t.hour in active_check_hours()
            and t.minute < ENTRY_WINDOW_MINUTES)


def next_entry_time(now_utc=None):
    """Next H:00 UTC entry window at/after now (weekdays).

    Returns a naive UTC Timestamp, or None if none found in 8 days.
    """
    now = pd.Timestamp.now(tz="UTC") if now_utc is None else pd.Timestamp(now_utc)
    if now.tzinfo is None:
        now = now.tz_localize("UTC")
    else:
        now = now.tz_convert("UTC")
    now = now.tz_localize(None).replace(second=0, microsecond=0)
    hours = active_check_hours()
    for day_off in range(0, 8):
        day = (now + pd.Timedelta(days=day_off)).normalize()
        if day.weekday() >= 5:
            continue
        for h in sorted(hours):
            ts = day + pd.Timedelta(hours=h)
            if ts >= now:
                return ts
    return None


def entry_windows_mmt():
    """Human MMT labels for the entry windows, e.g. '16:30-16:34'."""
    out = []
    for h in sorted(active_check_hours()):
        mmt_h = h + 6
        mmt_m = 30
        if mmt_m >= 60:
            mmt_m -= 60
            mmt_h += 1
        mmt_h %= 24
        out.append(f"{mmt_h:02d}:{mmt_m:02d}-{mmt_h:02d}:{mmt_m + ENTRY_WINDOW_MINUTES - 1:02d}")
    return out
