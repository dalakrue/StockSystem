# ROUND 10 OCT LEG FINAL — 20-symbol (proxy/unvalidated, no install)

Finished Dec 14, 06:53 PM Yangon. Wall 7h44m from Dec 14, 11:09 AM Yangon (Apr/Feb legs parallel, RAM law never wait, 2 slot processes parallel, mmap stored M5 only, 0 credits). Narrow finish per Liam Dec 14, 06:41 PM order: heavy rounds R10-34(partial, discarded)/35/36/32 deleted, compile verify survivor-only top3/slot (9 walks vs 24), check-table parallel; compile+check+finalize 06:43-06:53 PM Yangon (10 min).
Scenario: 20 broker symbols only (removed 8 never candidate), base = R9 final Oct picks reproduced fresh, candidate = R9 final + ONE new disjoint jd83_ single-step cell/combo (new binnings/lags m5 1123/1151/1171/1193, h1 359/367/373/379), ALL-20 fixed-alt fill + combo/pairs + TP ladder 84/90/99, targeted next-survivor rounds only if ship not reached (TP 50-<100, SL=TP/3, RR 1:3), machinery eras unchanged, 48h-cap job input only, exits TP/SL grading, no install. Gate UNSEEN-first: (UNSEEN>=+1, comb>=-4, FIT>=-6) or balanced; DISC floor base-3/slot guaranteeing pooled month DISC >80% (floor >=162/192); HIGH overfit never fielded, MIDDLE robustness PASS; 3-day check dup3=0; compile fresh re-walk.

## Oct DISC/UNSEEN (base R9 fresh vs R10 final)

| Month | DISC base | DISC final | UNSEEN base | UNSEEN final | Gain DISC/UNSEEN | Wins to 80/80 | Ship |
|---|---|---|---|---|---|---|---|
| Oct | 171/192 89.06% | 175/192 91.15% | 51/66 77.27% | 52/66 78.79% | +4/+1 | +0/+1 | no |
| Oct FIT/net | FIT 284/330 | FIT 290/330 | net +14035.3 | net +14755.7 | comb gain +7 | | |

Pooled month DISC floor check: Oct final DISC 91.15% (must be >80%; per-slot floor base-3 guarantees  >=162/192=84.38%).

## Per-slot

- oct15 R10-21 fixedalt:EURAUD:opp:jd83_sym_dir_epx41_831 FIT 97/110 (base 95) UN 19/22 (base 19) DISC 58/64 90.62% (base 57) gain comb +2 (FIT +2/UN +0, DISC +1) FITΔ 1.82pp UNΔ 0.00pp gap 1.82pp overfit=middle robust=True TP99 SL33.0 netΔ +295.0
- oct17 R10-18 pairs:R10-21=fixedalt:EURAUD:same:jd83_score83_dir_wday1;R10-22=fixedalt:NZDUSD:opp:jd83_cur83_dir_pos83_wday1 FIT 88/110 (base 86) UN 17/22 (base 16) DISC 56/64 87.50% (base 55) gain comb +3 (FIT +2/UN +1, DISC +1) FITΔ 1.82pp UNΔ 4.55pp gap -2.73pp overfit=no robust=True TP99 SL33.0 netΔ +237.4
- oct18 R10-21 fixedalt:EURJPY:opp:jd83_sym_dir_epx41_831 FIT 105/110 (base 103) UN 16/22 (base 16) DISC 61/64 95.31% (base 59) gain comb +2 (FIT +2/UN +0, DISC +2) FITΔ 1.82pp UNΔ 0.00pp gap 1.82pp overfit=middle robust=True TP99 SL33.0 netΔ +188.0

Changed 3/3: oct15, oct17, oct18. Unchanged: none.

## Verification
- Reproduce R9 base fresh: exact 3/3, drift none (graded vs fresh base).
- Compile fresh re-walk: 9 fielded candidates re-walked in fresh subprocess chunks, exact 9, passed+dup3=0+removed=0 selected UNSEEN-gain first.
- Check-table: 61 events, mismatches [], removed picks 0, dup3 violations in final walks 0 (asserted in compile gate).
- HIGH overfit fielded: 0. TP all 50-<100 RR1:3: True.
- Other months carried unchanged, labelled carried, not re-mined in this leg. No install/push/delete/crons/app/validation.

## Files (round10-nearest/)
md5 PICKS_R10_OCT.json d273f77ed5e2a6ca974d3d96a3c613bc
md5 BEST_BASE_R10_OCT.json a1bfe8194ab547879f4e8ded87d59ec5
md5 CHECK_TABLE_R10_OCT.json 40f8122d16cda6ad8aefc7fd0cb750c1
md5 ROUNDS_R10_OCT.json c09146ee41fce4c2e73e07133b3c2894
Work: work_oct/ (r10_main.py, overlays_jd83.py, finalize_r10oct.py, run_pipeline_r10oct.sh, logs).
