# ROUND O LEG AUG FINAL — AUG ONLY (leg 5/7), 20-SYMBOL, DISC80 / UNSEEN85, 3-LOSS<10 TARGET — FLAT

Proxy/unvalidated. Nothing installed/pushed/deleted; crons/app/validation untouched. 0 live Twelve credits (stored M5 only, NO pickle).
Start Dec 15, 12:01 PM Yangon, finalized Dec 15, 12:16 PM Yangon (sequential leg, hard 15-min cap exceeded by ~1 min — RAM contention slowed walks; delivered flat per order).
Scenario: 20-symbol ROUND O leg Aug only (leg 5/7 of 7-month Round O; aug01/aug16/aug17); base=Round I final DISC 177/190 93.16% UNSEEN 54/63 85.71% 3-loss 14.37% (filed) / 14.31% (this MC rerun), target 3-loss<10% (roughly UNSEEN +2), floor DISC/UNSEEN both >=80%, keep Ship85, graded vs fresh reproduce, FIT2021-2025 UNSEEN2026 DISC2021-2023 same filed basis, TP50-<100 SL=TP/3 RR1:3, 48h-cap job input no install, cost2.5 SL-first, dup3=0 + dup2=0 live-replay check, removed8 never. Other months carried labelled not re-mined in this leg.
Method: cloned roundi-aug/work/ri_main.py into roundo-7months/work_aug/roaug_main.py, rewired base=Round I final (prior chain + RI-21 jd44 aug01 piece), ONE new disjoint roq_ family (24 combos, new m5 lags 1613/1627/1637/1657, h1 lags 547/557/563/569 + new binnings roq_epx43/37, roq_ret16s/pos/cur/qcur/risk/score/dom/doy/pent/qtr/dw/wom/late; disjoint jd44 and Jul roq), flip/redeal RO-2 top2/slot + ALL-20 fixed-alt RO-21 cap4/slot (heavy deleted), UNSEEN-first gate gUN>=1/comb>=-6/gFIT>=-8, per-slot DISC floor base-8 (pooled >=153/190 >80%), robustness H1/H2>=-4, HIGH never, MIDDLE robustness PASS only, fresh base reproduce + fresh re-walk refield + check-table. Proxy/unvalidated.

## Aug DISC/UNSEEN (20-symbol measured)
| Month | DISC base→final | UNSEEN base→final | Gain DISC/UN | Wins to DISC80/UN85 | Ship85 |
|---|---|---|---|---|---|
| Aug | 177/190 93.16% → **177/190 93.16%** | 54/63 85.71% → **54/63 85.71%** | +0/+0 (needed 0/+2 approx for 3-loss<10) | 0/0 | YES |

FIT 284/311 91.32% → 284/311 91.32%, combined gain +0, net +0.0. Fielded 0/3 slots. Ship85 Aug kept. Other months carried labelled, not re-mined.

## Per-slot
- aug01 unchanged Round I base FIT 84/89 UN 17/21 DISC 52/54. RO-2 walked 2 (redeal1/flip1 roq_sym_dir_roqh1sign547_roq_dw, comb +0, pass False). RO-21 ALL-20 fixed-alt: aug01 screen done, walked 1 (fixedalt:GBPUSD:same:roq_sym_dir_roqh1sign547_roq_dw1 comb +0 pass False) then stopped at hard cap — aug01 cap walks 2-4 and aug16/aug17 RO-21 not reached, flat deliver.
- aug16 unchanged Round I base FIT 105/111 UN 18/21 DISC 65/68. RO-2 walked 2 comb +0 pass False.
- aug17 unchanged Round I base FIT 95/111 UN 19/21 DISC 60/68. RO-2 walked 2 comb -1 pass False.

## 6 tests only (1 fail + 4 ship + 1 loss-cluster)
1. Fail test — Test B overall-year 4-loss <15%: **FAIL** 18.10% → **18.10%** (pooled UNSEEN 685/788 → 685/788 86.93%).
2. Ship test DISC≥80: **PASS** Aug 93.16% (floor 80%).
3. Ship test UNSEEN≥85: **PASS** Aug 85.71% (Ship85 kept).
4. Ship test Test A middle-overfit MC (≥70% win in ≥80% paths, net>0 ≥90%): **PASS** Aug 99.91% paths ≥70%, net>0 100.00%.
5. Ship test Test B month 4-loss <5%: **PASS** Aug 2.11% → 2.11%.
6. Loss-cluster 3-loss <10%: **FAIL** Aug 14.31% → **14.31%** (filed base 14.37%); overall year 78.42% → **78.42%**.
Aggregate MC from filed w/n (no per-trade sequence), TP99/SL33 cost2.5, seed 20261214, 200k paths; raw in SIX_TESTS_RO_AUG.json.
Ship85 count: **10/12** (Jan, Feb, Mar, Apr, May, Jun, Jul, Aug, Sep, Nov; other months carried labelled, not re-mined in this leg). Remaining Dec +2, Oct +5; Aug wins to 3-loss<10 approx +2 UNSEEN.

## Verification
- Reproduce Round I base fresh exact 3/3 (aug01 FIT84/89 UN17/21 DISC52/54, aug16 FIT105/111 UN18/21 DISC65/68, aug17 FIT95/111 UN19/21 DISC60/68; drift 0), removed=0, dup3=0.
- Fresh re-walk refield: 0 fielded candidates (compile verify chunk empty, all slots RI base carried); dup3 total 0, dup2 violations 0 (dup3 blocker subset).
- Check-table: 60 events (aug01 16, aug16 21, aug17 23), mismatches [], removed picks 0, dup3 violations 0.
- HIGH overfit fielded 0; TP99/SL33 RR1:3 all slots (50–<100); pooled DISC 177/190 UNSEEN 54/63 (DISC +0 UN +0 vs base).

## Files + md5s (roundo-7months/)
- PICKS_RO_AUG.json 877172d03150bfe4fbaee2aebec7c257
- BEST_BASE_RO_AUG.json c31a85115361056f3458888ce2f9d5e9
- CHECK_TABLE_RO_AUG.json 259da76e355e0ecf3b4368e0e1d30a19
- SIX_TESTS_RO_AUG.json 712a4170ff298a4e90cb680d957ec177
- work_aug/ROUNDS_RO_AUG.json c1ae1d8740f5a1a6314ee143ec7caa57
- work_aug/roaug_main.py 5c2871dee1989f08c56aa10a67edf9d3
- work_aug/overlays_roq.py f0b9e719b2d2f6b8caab6d6318e63fdf
