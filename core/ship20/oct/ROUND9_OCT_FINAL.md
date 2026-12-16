# ROUND 9 OCT LEG FINAL — 20-symbol (proxy/unvalidated, no install)

Finished Dec 14, 11:06 AM Yangon. Wall 6h59m from Dec 14, 04:06 AM Yangon (Jul/Apr legs parallel, RAM law never wait, 1 slot/fresh process, mmap stored M5 only, 0 credits).
Scenario: 20 broker symbols only (removed 8 never candidate), base = R4 final Oct picks reproduced fresh, candidate = R4 final + ONE new disjoint jd79_ single-step cell/combo (new binnings/lags m5 997/1031/1069/1103, h1 331/337/347/353), ALL-20 fixed-alt fill + combo/pairs + TP ladder 84/90/99 + targeted R22-R30 (next survivors, combo/pairs2, fine TP ladder) (TP 50-<100, SL=TP/3, RR 1:3), machinery eras unchanged, 48h-cap job input only, exits TP/SL grading, no install. Gate UNSEEN-first: (UNSEEN>=+1, comb>=-4, FIT>=-6) or balanced; DISC floor base-3/slot guaranteeing pooled month DISC >80%; HIGH overfit never fielded, MIDDLE robustness PASS; 3-day check dup3=0; compile fresh re-walk.

## Oct DISC/UNSEEN (base R4 fresh vs R9 final)

| Month | DISC base | DISC final | UNSEEN base | UNSEEN final | Gain DISC/UNSEEN | Wins to 80/80 | Ship |
|---|---|---|---|---|---|---|---|
| Oct | 164/192 85.42% | 171/192 89.06% | 46/66 69.70% | 51/66 77.27% | +7/+5 | +0/+2 | no |
| Oct FIT/net | FIT 279/330 | FIT 284/330 | net +13756.0 | net +14035.3 | comb gain +10 | | |

Pooled month DISC floor check: Oct final DISC 89.06% (must be >80%; per-slot floor base-3 guarantees >=155/192=80.73%).

## Per-slot

- oct15 R9-30 R9-29|R9-24|R9-10|R9-18|pairs:R9-23=jd79_sym_dir_pent79_wday:flip1;R9-21=fixedalt:EURGBP:same:jd79_sym_dir_pent79_wday1|SL30|SL30|SL30|SL32 FIT 95/110 (base 94) UN 19/22 (base 16) DISC 57/64 89.06% (base 56) gain comb +4 (FIT +1/UN +3, DISC +1) FITΔ 0.91pp UNΔ 13.64pp gap -12.73pp overfit=no robust=True TP96 SL32.0 netΔ -7.6
- oct17 R9-7 combo:R9-21=fixedalt:EURGBP:same:jd79_cur79_dir_epx37_791;R9-13=jd79_sym_dir_epx37_79_wday:flip1;R9-2=jd79_sym_dir_epx37_79:flip1 FIT 86/110 (base 86) UN 16/22 (base 15) DISC 55/64 85.94% (base 51) gain comb +1 (FIT +0/UN +1, DISC +4) FITΔ 0.00pp UNΔ 4.55pp gap -4.55pp overfit=no robust=True TP99 SL33.0 netΔ +34.8
- oct18 R9-7 combo:R9-20=jd79_dir_epx37_79_wday:flip1;R9-21=fixedalt:USDCAD:same:jd79_sym_dir_epx23_79_wday1;R9-13=jd79_sym_dir_epx37_79_wday:flip1;R9-2=jd79_sym_dir_epx37_79:flip1 FIT 103/110 (base 99) UN 16/22 (base 15) DISC 59/64 92.19% (base 57) gain comb +5 (FIT +4/UN +1, DISC +2) FITΔ 3.64pp UNΔ 4.55pp gap -0.91pp overfit=no robust=True TP99 SL33.0 netΔ +252.1

Changed 3/3: oct15, oct17, oct18. Unchanged: none.

## Verification
- Reproduce R4 base fresh: exact 3/3, drift none (graded vs fresh base).
- Compile fresh re-walk: 24 fielded candidates re-walked in fresh subprocess chunks, exact 24, passed+dup3=0+removed=0 selected UNSEEN-gain first.
- Check-table: 64 events, mismatches [], removed picks 0, dup3 violations in final walks 0 (asserted in compile gate).
- HIGH overfit fielded: 0. TP all 50-<100 RR1:3: True.
- Other months carried unchanged, labelled carried, not re-mined in this leg. No install/push/delete/crons/app/validation.

## Files (round9-nearest/)
md5 PICKS_R9_OCT.json 0612b4bd6399a8ecea5bfc8fe6560cba
md5 BEST_BASE_R9_OCT.json 44bbf214acc83b1c26d64ad0e7430771
md5 CHECK_TABLE_R9_OCT.json 40d398a6a6a1077bffcf74713e8e25a5
md5 ROUNDS_R9_OCT.json 91f129083b78fae48c4f11d594c96416
Work: work_oct/ (r9_main.py, overlays_jd79.py, finalize_r9oct.py, run_pipeline_r9oct.sh, logs).
