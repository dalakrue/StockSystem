# ROUND U OCT LEG FINAL — OCT ONLY, 20-SYMBOL, DISC80/UNSEEN90, 3-LOSS<10 + 2-LOSS LOWER<80 — FLAT

Proxy/unvalidated. Nothing installed/pushed/deleted; crons/app/validation untouched. 0 live Twelve credits (stored M5 only, NO pickle).
Start Dec 15, 5:53 PM Yangon, finalized Dec 15, 6:12 PM Yangon (inside max 25 min; heavy work deleted, caps trimmed).
Scenario: 20 broker symbols only (removed8 never candidate), Oct leg only (oct15/oct17/oct18); base = Round O Oct DISC 177/192 92.19% UNSEEN 52/66 78.79% 3-loss 39.12%. Target ship DISC80/UNSEEN90, sacrifice DISC floor 80% pooled, month 3-loss<10%, 2-loss lower standard <80% (strict <50% sensitivity shown), FIT2020-2025 UNSEEN as filed, TP50-<100 SL=TP/3 RR1:3 (TP99/SL33 fielded base), exits TP/SL only NO 48h cap, cost2.5 SL-first, dup3=0 + dup2 check. Other months carried labelled, not re-mined in this leg.
Method: cloned Round O work_oct machinery into roundu-octdec/work_oct (ruoct_main.py + overlays_jd88.py verbatim for base chain, base records reused as stored tables), ONE new disjoint ruq_ family single-step (24 combos, m5 lags 1847/1859/1871/1877, h1 lags 631/641/647/653, new binnings ruq_epx31/43, shifted ret16 thresholds, remapped cur/qcur/risk/dw/late; disjoint jd88, Round O roq 1723-1777/599-613, Round S Nov ruq 1961-1999/719+), flip/redeal RU-2 top3/slot + ALL-20 fixed-alt RU-21 cap3/slot, sacrifice gate gUN>=1 / comb>=-12 / gFIT>=-14 / disc_g>=-7 per slot (pooled DISC>=156/192, above 80% floor), robustness H1/H2>=-6, HIGH never fielded, MIDDLE robustness PASS only, fresh reproduce + compile + check-table + pooled re-sum. Proxy/unvalidated.
10x improve target: NOT met, measured gain +0 UNSEEN wins vs +8 needed for UNSEEN90 — reported measured, no 10x claim. Thinning plain: max UN gain any walked variant = 0, fixed-alt screen qualified 0 even at the widened sacrifice gate, so the large DISC sacrifice room (177/192 vs 154/192 floor) had nothing to buy.

## Oct DISC/UNSEEN (20-symbol measured, month only)
| Month | DISC base→final | UNSEEN base→final | Gain DISC/UN | Ship80/90 | Ship85 | 3-loss month | 2-loss month |
|---|---|---|---|---|---|---|---|
| Oct | 177/192 92.19% → **177/192 92.19%** | 52/66 78.79% → **52/66 78.79%** | +0/+0 | NO, +8 UN wins (60/66) | NO, +5 (57/66) | 39.12% FAIL, +6 wins (58/66 → ~9.59%) | 92.22% FAIL lower<80 and strict<50; +5 wins (57/66 → ~66.34% lower PASS), +7 (59/66 → ~48.74% strict PASS) |

FIT 294/330 89.09% → 294/330 89.09%, combined gain +0, net +0.0. Fielded 0/3 slots. Pooled UNSEEN year unchanged 686/788 87.06%.

## Per-slot
- oct15 unchanged base FIT 101/110 UN 19/22 DISC 60/64 93.75%. RU-2 walked 3 (best comb -1, gUN 0, pass=False); RU-21 ALL-20 fixed-alt screen tried 3744, qual 0 at sacrifice gate, walked 0.
- oct17 unchanged base FIT 88/110 UN 17/22 DISC 56/64 87.50%. RU-2 walked 3 (best comb +1, gFIT +1, gUN 0, middle robustness PASS, pass=False — no UNSEEN gain); RU-21 screen tried 3744, qual 0, walked 0.
- oct18 unchanged base FIT 105/110 UN 16/22 DISC 61/64 95.31%. RU-2 walked 3 (comb 0, variants never fired, gUN 0); RU-21 screen tried 3744, qual 0, walked 0.
Total walked 9, screened RU-2 279 + RU-21 11223, max gUN 0, HIGH fielded 0.

## 6 tests + 2-loss (month vs year clear)
1. Fail test — overall-YEAR 4-loss <15% (all 12 months pooled, NOT Oct alone): **FAIL** 17.50% → 17.50% (pooled UNSEEN 686/788 87.06% unchanged).
2. Ship test DISC≥80 month: **PASS** Oct 92.19%.
3. Ship test UNSEEN≥90 month (Round U bar): **FAIL** Oct 78.79% (+8 wins; +1 to 80% floor, +5 Ship85).
4. Ship test Test A middle-overfit MC month (≥70% win in ≥80% paths, net>0 ≥90%): **PASS** Oct 94.65% paths ≥70%, net>0 100.00%.
5. Ship test month 4-loss <5%: **FAIL** Oct 9.68% → 9.68%.
6. Loss-cluster month 3-loss <10%: **FAIL** Oct 39.12% → 39.12%. Overall-YEAR 3-loss 77.50% (year, not month).
7. 2-loss month lower standard <80% / strict <50% sensitivity: **FAIL both** Oct 92.22%. Overall-YEAR 2-loss 100.00% (year, not month).
Aggregate MC from filed w/n, TP99/SL33 cost2.5, seed 20261214, 200k paths; raw in TESTS_RU_OCT.json.

## Verification
- Fresh base reproduce exact 3/3 (oct15 FIT101/110 UN19/22 DISC60/64, oct17 FIT88/110 UN17/22 DISC56/64, oct18 FIT105/110 UN16/22 DISC61/64; drift 0 vs Round O base), removed=0, dup3=0.
- Compile fresh re-walk: 0 fielded candidates (flat; verify chunk ran, survivor set empty), all 3 slots changed=False base carried.
- Check-table fresh: 60 events (oct15 20, oct17 30, oct18 10), count_mismatches [], removed picks 0, dup3 scan 0, dup2 scan 0, counts_match True all slots.
- Pooled re-sum: DISC 177/192, UNSEEN 52/66, FIT 294/330 (DISC +0 UN +0 vs base); HIGH overfit fielded 0; TP99 SL33 RR1:3 all slots (50–<100).

## Files + md5s (roundu-octdec/)
- PICKS_RU_OCT.json de84555ded26d6ccf10446411726e21c
- BEST_BASE_RU_OCT.json d7d0dbec2d87218cc1acbb03f09fd867
- CHECK_TABLE_RU_OCT.json 5ec78c17025f78feb9560e650af7df17
- TESTS_RU_OCT.json 2f358d49be5348dbe9988de819328539
- ROUNDS_RU_OCT.json c11e8276fd04028b7029fecf45801e6f
- work_oct/ruoct_main.py bd21cc49111608bf06aff719f096019c
- work_oct/overlays_ruq.py e3f77607d20ad1827879037aa4616382
- work_oct/tests_ru_oct.py 5a699fa4dc04ae0aae81696018173879
dup2 (2-day live-replay check) violations 0.
