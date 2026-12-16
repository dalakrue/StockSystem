# ROUND 9 JUL LEG FINAL — 20-symbol (proxy/unvalidated, no install)

Finished Dec 14, 08:36 AM Yangon. Wall 4h28m from Dec 14, 04:07 AM Yangon (Oct/Apr legs parallel, RAM law never wait, 1 slot/fresh process, mmap stored M5 only, 0 credits).
Scenario: 20 broker symbols only (removed 8 never candidate), base = R4 final Jul picks carried R5-R8, reproduced fresh, candidate = R4 final + ONE new disjoint jd79_ single-step cell/combo (new binnings/lags m5 967/991/1013/1039, h1 331/337/347/353), ALL-20 fixed-alt fill + combo/pairs + TP ladder 84/90/99 (TP 50-<100, SL=TP/3, RR 1:3), machinery eras FIT 2021-2025 UNSEEN 2026 DISC 2021-2023, 48h-cap job input only, exits TP/SL grading, no install. Jul needed +8 DISC/+4 UNSEEN BOTH sides, sacrifice neither; gate robust (g_un>=0,H1/H2>=-4,disc>=-2) and (disc>=+1,comb>=0) or (g_un>=+1,disc>=-2,comb>=-2,ship>=3) or balanced; sacrifice only while pooled side >=80; ranking ship_score=disc_gain+2*g_unseen; HIGH never, MIDDLE robustness PASS; 3-day check dup3=0; compile fresh re-walk.

## Jul DISC/UNSEEN (base R4 fresh vs R9 final)

| Month | DISC base | DISC final | UNSEEN base | UNSEEN final | Gain DISC/UNSEEN | Wins to 80/80 | Ship |
|---|---|---|---|---|---|---|---|
| Jul | 146/192 76.04% | 157/192 81.77% | 52/69 75.36% | 59/69 85.51% | +11/+7 | +0/+0 | YES |
| Jul FIT/net | FIT 261/330 | FIT 278/330 | net +11629.6 | net +13909.0 | comb gain +24 | | |

Both-sides check: Jul final DISC 81.77% UNSEEN 85.51% (ship both >=80%; base 76.04/75.36, needed +8/+4).

## Per-slot

- jul15 R9-8 pairs:R9-20=jd79_dir_week_epx29_79:flip1;R9-21=fixedalt:GBPUSD:opp:jd79_sym_dir_epx29_79_wday1 FIT 82/110 (base 76) UN 21/23 (base 15) DISC 45/64 70.31% (base 40) gain comb +12 (FIT +6/UN +6, DISC +5) FITΔ 5.45pp UNΔ 26.09pp gap -20.64pp overfit=no robust=True TP99 SL33.0 netΔ +841.1
- jul17 R9-7 combo:R9-21=fixedalt:USDCHF:same:jd79_dir_dom79_wday1;R9-20=jd79_sym_dir_epx29_79_wday:flip1;R9-2=jd79_sym_dir_epx29_79:flip1;R9-13=jd79_sym_dir_epx29_79_wday:flip1 FIT 99/110 (base 95) UN 18/23 (base 17) DISC 57/64 89.06% (base 54) gain comb +5 (FIT +4/UN +1, DISC +3) FITΔ 3.64pp UNΔ 4.35pp gap -0.71pp overfit=no robust=True TP99 SL33.0 netΔ +728.8
- jul18 R9-21 fixedalt:EURAUD:same:jd79_dir_week_epx29_791 FIT 97/110 (base 90) UN 20/23 (base 20) DISC 55/64 85.94% (base 52) gain comb +7 (FIT +7/UN +0, DISC +3) FITΔ 6.36pp UNΔ 0.00pp gap 6.36pp overfit=middle robust=True TP99 SL33.0 netΔ +709.5

Changed 3/3: jul15, jul17, jul18. Unchanged: none.

## Verification
- Reproduce R4 base fresh: exact 3/3, drift none (graded vs fresh base).
- Compile fresh re-walk: 22 fielded candidates re-walked in fresh subprocess, exact 22, selected among passed+dup3=0+removed=0 by ship_score (1 candidate re-graded not passed, excluded).
- Check-table: 58 events, mismatches [], removed picks 0, dup3 violations in final walks 0 (asserted in compile gate).
- HIGH overfit fielded: 0. TP all 50-<100 RR1:3: True.
- Other months carried unchanged, labelled carried, not re-mined in this leg. No install/push/delete/crons/app/validation.

## Files (round9-nearest/)
md5 PICKS_R9_JUL.json e776cd19779d740134097636592f4bea
md5 BEST_BASE_R9_JUL.json ab26840eaa4293457046a3c91626cec9
md5 CHECK_TABLE_R9_JUL.json eacf7c1ebc0288f35124ac624468304f
md5 ROUNDS_R9_JUL.json c7eb0aa165a13d8cf8035429fd1752c1
Work: work_jul/ (r9jul_main.py, overlays_jd79.py, logs).
