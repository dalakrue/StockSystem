# ROUND 8 AUG+NOV LEG FINAL — 20-symbol (proxy/unvalidated, no install)

Finished Dec 14, 04:05 AM Yangon. Wall 3h35m from Dec 14, 12:30 AM Yangon (Jun leg parallel, RAM law never wait, 1 slot/fresh process, mmap stored M5 only, 0 credits).
Scenario: 20 broker symbols only (removed 8 never candidate), base = R4 final Aug/Nov picks reproduced fresh, candidate = R4 final + ONE new disjoint jd78_ single-step cell/combo (new binnings/lags m5 853/877/911/953, h1 307/311/313/317), ALL-20 fixed-alt fill + combo/pairs + TP ladder 84/90/99 (TP 50-<100, SL=TP/3, RR 1:3), machinery eras unchanged, 48h-cap job input only, exits TP/SL grading, no install. Gate UNSEEN-first: (UNSEEN>=+1, comb>=-4, FIT>=-6) or balanced; DISC floor base-5 Aug / base-7 Nov guaranteeing pooled month DISC >80%; HIGH overfit never fielded, MIDDLE robustness PASS; 3-day check dup3=0; compile fresh re-walk.

## Aug & Nov DISC/UNSEEN (base R4 fresh vs R8 final)

| Month | DISC base | DISC final | UNSEEN base | UNSEEN final | Gain DISC/UNSEEN | Wins to 80/80 | Ship |
|---|---|---|---|---|---|---|---|
| Aug | 169/190 88.95% | 173/190 91.05% | 46/63 73.02% | 51/63 80.95% | +4/+5 | +0/+0 | YES |
| Aug FIT/net | FIT 271/311 | FIT 278/311 | net +12380.1 | net +13241.1 | comb gain +12 | | |
| Nov | 229/259 88.42% | 237/259 91.51% | 43/60 71.67% | 50/60 83.33% | +8/+7 | +0/+0 | YES |
| Nov FIT/net | FIT 336/382 | FIT 348/382 | net +17527.8 | net +19084.1 | comb gain +19 | | |

Pooled month DISC floor check: Aug final DISC 91.05%, Nov 91.51% (both must be >80%).

## Per-slot

- aug01 R8-20 jd78_sym_dir_pent78_wday:flip1 FIT 83/89 (base 83) UN 16/21 (base 15) DISC 52/54 96.30% (base 52) gain comb +1 (FIT +0/UN +1, DISC +0) FITΔ 0.00pp UNΔ 4.76pp gap -4.76pp overfit=no robust=True TP99 SL33.0 netΔ +54.5
- aug16 R8-7 combo:R8-20=jd78_sym_dir_pos78_wday:redeal1;R8-21=fixedalt:CHFJPY:opp:jd78_sym_dir_epx29_78_wday1;R8-2=jd78_sym_dir_epx29_78:redeal1;R8-13=jd78_sym_dir_pos78_wday:redeal1 FIT 103/111 (base 99) UN 17/21 (base 16) DISC 63/68 92.65% (base 61) gain comb +5 (FIT +4/UN +1, DISC +2) FITΔ 3.60pp UNΔ 4.76pp gap -1.16pp overfit=no robust=True TP99 SL33.0 netΔ +539.2
- aug17 R8-8 pairs:R8-20=jd78_sym_dir_epx29_78_wday:flip1;R8-13=jd78_sym_dir_dom78_phase:flip1 FIT 92/111 (base 89) UN 18/21 (base 15) DISC 58/68 85.29% (base 56) gain comb +6 (FIT +3/UN +3, DISC +2) FITΔ 2.70pp UNΔ 14.29pp gap -11.59pp overfit=no robust=True TP99 SL33.0 netΔ +267.3
- nov13 R8-21 fixedalt:CHFJPY:same:jd78_sym_dir_epx29_78_wday1 FIT 115/126 (base 107) UN 17/20 (base 17) DISC 77/85 90.59% (base 70) gain comb +8 (FIT +8/UN +0, DISC +7) FITΔ 6.35pp UNΔ 0.00pp gap 6.35pp overfit=middle robust=True TP99 SL33.0 netΔ +737.5
- nov15 R8-7 combo:R8-20=jd78_sym_dir_pent78_wday:flip1;R8-21=fixedalt:USDCHF:same:jd78_dir_dom78_wday1;R8-2=jd78_sym_dir_epx29_78:flip1;R8-13=jd78_sym_dir_pos78_wday:flip1 FIT 121/128 (base 118) UN 13/20 (base 9) DISC 81/87 93.10% (base 81) gain comb +7 (FIT +3/UN +4, DISC +0) FITΔ 2.34pp UNΔ 20.00pp gap -17.66pp overfit=no robust=True TP99 SL33.0 netΔ +651.9
- nov17 R8-7 combo:R8-20=jd78_sym_dir_epx29_78_wday:flip1;R8-21=fixedalt:AUDNZD:same:jd78_sym_dir_h1sign729_wday1 FIT 112/128 (base 111) UN 20/20 (base 17) DISC 79/87 90.80% (base 78) gain comb +4 (FIT +1/UN +3, DISC +1) FITΔ 0.78pp UNΔ 15.00pp gap -14.22pp overfit=no robust=True TP90 SL30.0 netΔ +166.9

Changed 6/6: aug01, aug16, aug17, nov13, nov15, nov17. Unchanged: none.

## Verification
- Reproduce R4 base fresh: exact 6/6, drift none (graded vs fresh base).
- Compile fresh re-walk: 39 fielded candidates re-walked in fresh subprocess chunks, exact 39, passed+dup3=0+removed=0 selected UNSEEN-gain first.
- Check-table: 101 events, mismatches [], removed picks 0, dup3 violations in final walks 0 (asserted in compile gate).
- HIGH overfit fielded: 0. TP all 50-<100 RR1:3: True.
- Other months carried unchanged, labelled carried, not re-mined in this leg. No install/push/delete/crons/app/validation.

## Files (round8-nearest/)
md5 PICKS_R8_AUGNOV.json d35702ae9ba305cc24e481a312e043d3
md5 BEST_BASE_R8_AUGNOV.json ea911ab8970270aec3c5f690641af8c4
md5 CHECK_TABLE_R8_AUGNOV.json 301ed0bff43b5fa37c855f56f466effb
md5 ROUNDS_R8_AUGNOV.json 54895535b3caf3302a90bd4bdada7d12
Work: work_augnov/ (r8_main.py, overlays_jd78.py, logs).
