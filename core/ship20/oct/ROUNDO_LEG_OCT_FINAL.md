# ROUND O LEG OCT FINAL — OCT ONLY (leg 7/7 LAST), 20-SYMBOL, DISC80 / UNSEEN85, 3-LOSS<10 TARGET — FLAT

Proxy/unvalidated. Nothing installed/pushed/deleted; crons/app/validation untouched. 0 live Twelve credits (stored M5 only, NO pickle).
Start Dec 15, 12:29 PM Yangon, finalized Dec 15, 12:46 PM Yangon (sequential leg 7/7 LAST, hard 18-min wall; heavy work deleted, delivered flat per order).
Scenario: 20-symbol ROUND O leg Oct only (leg 7/7 of 7-month Round O; oct15/oct17/oct18); base=R21 final Oct DISC 177/192 92.19% UNSEEN 52/66 78.79% 3-loss 39.12% filed (this MC rerun 39.12%), floor DISC/UNSEEN both >=80% (UNSEEN below floor, needs +1 to floor, +5 Ship85, ~+6 for 3-loss<10), target 3-loss<10% aggregate MC seed20261214, graded vs fresh reproduce, Oct machinery FIT2020-2025 basis DISC<=2023 UNSEEN2026 same filed basis, TP50-<100 SL=TP/3 RR1:3, 48h-cap job input no install, cost2.5 SL-first, dup3=0 + dup2=0 live-replay check, removed8 never. Other months carried labelled not re-mined in this leg.
Method: cloned round21-oct/work_oct/r21_main.py (matches base; R11-final chain flat through R21) into roundo-7months/work_oct/rooct_main.py (+ overlays_jd88.py verbatim for base chain), ONE new disjoint roq_ family (24 combos, new m5 lags 1723/1741/1753/1777, h1 lags 599/601/607/613 + new binnings roq_epx29/41, roq_ret16s/pos/cur/qcur/risk/score/dom/doy/pent/qtr/dw/wom/late; disjoint jd88 and prior RO roq Jul/Aug/Nov), flip/redeal RO-2 top2/slot + ALL-20 fixed-alt RO-21 cap2/slot, weakest slot first (oct18 UN16/22, then oct17 UN17/22; oct15 mining not reached under hard cap, killed at pair completion to protect compile/check-table), UNSEEN-first gate dUN>=1/dDISC>=-3/comb>=0/dFIT>=-2, pooled DISC>=154/192, robustness H1/H2>=-2, HIGH never, MIDDLE robustness PASS only, fresh base reproduce + refield compile + check-table. Proxy/unvalidated.

## Oct DISC/UNSEEN (20-symbol measured)
| Month | DISC base→final | UNSEEN base→final | Gain DISC/UN | Wins to DISC80/UN85 | Ship85 |
|---|---|---|---|---|---|
| Oct | 177/192 92.19% → **177/192 92.19%** | 52/66 78.79% → **52/66 78.79%** | +0/+0 (needed +0/+1 floor, +5 Ship85, ~+6 3-loss<10) | 0/+5 | NO |

FIT 294/330 89.09% → 294/330 89.09%, combined gain +0, net +0.0. Fielded 0/3 slots. Ship85 Oct not reached. Other months carried labelled, not re-mined.

## Per-slot
- oct18 (weakest, mined first) unchanged R21 base FIT 105/110 UN 16/22 DISC 61/64 95.31%. RO-2 walked 2 (`roq_sym_dir_roqm5sign1741_wday:redeal1/redeal` comb +0, dUN 0, overfit no, pass=False); RO-21 ALL-20 fixed-alt screen tried 3744, qual 0, walked 0.
- oct17 unchanged R21 base FIT 88/110 UN 17/22 DISC 56/64 87.50%. RO-2 walked 2 (best `roq_sym_dir_roqm5sign1741_wday:redeal1` comb +1, dFIT +1, dUN 0, middle robustness PASS, pass=False — no UNSEEN gain); RO-21 screen tried 3744, qual 0, walked 0.
- oct15 unchanged R21 base FIT 101/110 UN 19/22 DISC 60/64 93.75%. Mining not reached (hard cap; reproduce/record/compile/check-table fresh). Thinning plain: max UN gain any walked variant = 0.

## 6 tests only (1 fail + 4 ship + 1 loss-cluster)
1. Fail test — Test B overall-year 4-loss <15%: **FAIL** 18.10% → **18.10%** (pooled UNSEEN 685/788 → 685/788 86.93%).
2. Ship test DISC≥80: **PASS** Oct 92.19% (floor 80%).
3. Ship test UNSEEN≥85: **FAIL** Oct 78.79% (below 80% floor too; +1 floor, +5 Ship85).
4. Ship test Test A middle-overfit MC (≥70% win in ≥80% paths, net>0 ≥90%): **PASS** Oct 94.65% paths ≥70%, net>0 100.00%.
5. Ship test Test B month 4-loss <5%: **FAIL** Oct 9.68% → 9.68%.
6. Loss-cluster 3-loss <10%: **FAIL** Oct 39.12% → **39.12%** (filed base ~39.12%); overall year 78.42% → **78.42%**.
Aggregate MC from filed w/n (no per-trade sequence), TP99/SL33 cost2.5, seed 20261214, 200k paths; raw in SIX_TESTS_RO_OCT.json.
Ship85 count: **10/12** (Jan, Feb, Mar, Apr, May, Jun, Jul, Aug, Sep, Nov; other months carried labelled, not re-mined in this leg). Remaining Dec +2, Oct +5 (Oct +1 to 80% floor, ~+6 to 3-loss<10).

## Verification
- Reproduce R21 base fresh exact 3/3 (oct18 FIT105/110 UN16/22 DISC61/64, oct17 FIT88/110 UN17/22 DISC56/64, oct15 FIT101/110 UN19/22 DISC60/64; drift 0 vs R21 final), removed=0, dup3=0. Record fresh 3/3 (FIT110 UN22 each, removed_rows=0).
- Fresh re-walk refield compile: 0 fielded candidates (flat; verify chunk ran, survivor set empty), dup3 total 0, dup2 violations 0.
- Check-table fresh: 60 events (oct15 20, oct17 30, oct18 10), mismatches [], removed picks 0, dup3 scan 0, dup2 scan 0.
- HIGH overfit fielded 0; TP99 SL33 RR1:3 all slots (50–<100); pooled DISC 177/192 UNSEEN 52/66 (DISC +0 UN +0 vs base).

## Files + md5s (roundo-7months/)
- PICKS_RO_OCT.json 0b301192e657d765e0173038d4c14cb0
- BEST_BASE_RO_OCT.json 3702ff0bb24b398b3f76dd72f79e21ab
- CHECK_TABLE_RO_OCT.json bee54f3455bff532b3e696370bcf99f0
- SIX_TESTS_RO_OCT.json 6625766474a1934bf2538760cd470031
- ROUNDS_RO_OCT.json b77508eed3902b4cff55449f33628a13
- work_oct/rooct_main.py 6af632cb9b384ee31deb85316c84fbf3
- work_oct/overlays_roq.py a4b1edee2f5cef12192378e88b99ce1f
- work_oct/overlays_jd88.py 58e03f7ea6dfadefb4b6ceb2668045c6
- work_oct/six_tests_ro_oct.py 38562145881ace7eb6e1d5c5b1831775
dup2 (2-day live-replay check) violations 0.
