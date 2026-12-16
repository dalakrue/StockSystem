# ROUND O LEG JUL FINAL — JUL ONLY (leg 4/7), 20-SYMBOL, DISC80 / UNSEEN85, 3-LOSS<10 TARGET

Proxy/unvalidated. Nothing installed/pushed/deleted; crons/app/validation untouched. 0 live Twelve credits (stored M5 only, +11h machinery, NO pickle).
Start Dec 15, 11:35 AM Yangon, finalized Dec 15, 12:00 PM Yangon (sequential leg, hard 15-min cap exceeded — walks/RAM contention + one base-rewire bug fixed; delivered even if flat).
Scenario: 20-symbol ROUND O leg Jul only (leg 4/7 of 7-month Round O Mar May Jun Jul Aug Nov Oct; jul15/jul17/jul18); base=Round 9 Jul final filed DISC 157/192 81.77% UNSEEN 59/69 85.51% 3-loss ~17.28% target 3-loss<10% (needs roughly UNSEEN +3), floor DISC and UNSEEN both >=80% (pooled DISC>=154/192, UNSEEN>=59/69 Ship85 keep), graded vs fresh reproduce, FIT2021-2025 UNSEEN2026 DISC2021-2023 same filed basis, TP50-<100 SL=TP/3 RR1:3, 48h-cap job input no install, cost2.5 SL-first, 3-day dup3=0 + 2-day dup2=0 live-replay check, removed8 never. Other months carried labelled not re-mined in this leg.
Method: cloned round9-nearest/work_jul/r9jul_main.py + overlays_jd79.py into roundo-7months/work_jul/rojul_main.py + overlays_roq.py, rewired base=R9 final (R4+R9 jd79 piece), ONE new disjoint roq_ cell single-step (new m5 lags 1061/1087/1103/1129, h1 lags 359/367/373/379 + new binnings roq_epx41/29, roq_ret16s, roq_pos, roq_cur/qcur/risk/score/dom/doy/pent/qtr/dw/wom; flip/redeal RO-2 top2/slot + ALL-20 fixed-alt RO-21 cap2/slot, heavy deleted: revattack/combo/ladder skipped for cap), UNSEEN-first gate dUN>=1/dDISC>=-3/comb>=0/dFIT>=-2, pooled DISC>=154/192, robustness H1/H2>=-2, HIGH never, MIDDLE robustness PASS only, fresh base reproduce + fresh re-walk refield + check-table. Proxy/unvalidated.

## Jul DISC/UNSEEN (20-symbol measured)
| Month | DISC base→final | UNSEEN base→final | Gain DISC/UN | Wins to DISC80/UN85 | Ship |
|---|---|---|---|---|---|
| Jul | 157/192 81.77% → **157/192 81.77%** | 59/69 85.51% → **59/69 85.51%** | +0/+0 (needed 0/+3 for 3-loss<10 vs filed base) | 0/0 | YES |

FIT 278/330 84.24% → 278/330 84.24%, combined gain +0, net +0.0 (+13909.0 total). Fielded 0/3 slots. Ship Jul DISC80/UNSEEN85: YES. Other months carried labelled, not re-mined.

## Per-slot
- jul15 unchanged Round 9 base FIT 82/110 UN 21/23 DISC 45/64. Walked 4 PASS 0.
  Mining jul15 RO-2: walked 2 screened 38.
  Mining jul15 RO-21: walked 2 screened 1714 tried 1716 qual 15.
- jul17 unchanged Round 9 base FIT 99/110 UN 18/23 DISC 57/64. Walked 2 PASS 0.
  Mining jul17 RO-2: walked 2 screened 38.
  Mining jul17 RO-21: walked 0 screened 1714 tried 1716 qual 0.
- jul18 unchanged Round 9 base FIT 97/110 UN 20/23 DISC 55/64. Walked 1 PASS 0 (RO-2 roq_dir_epx41_wday:redeal1 comb -2 high, then 900s timeout under RAM contention; RO-21 jul18 not reached — flat deliver).

## 6 tests only (1 fail + 4 ship + 1 loss-cluster)
1. Fail test — Test B overall-year 4-loss <15%: **FAIL** 18.09% → **18.00%** (pooled UNSEEN 685/788 → 685/788 86.93%).
2. Ship test DISC≥80: **PASS** Jul 81.77% (floor 80%).
3. Ship test UNSEEN≥85: **PASS** Jul 85.51% (10/12).
4. Ship test Test A middle-overfit MC (≥70% win in ≥80% paths, net>0 ≥90%): **PASS** Jul 99.94% paths ≥70%, net>0 100.00%.
5. Ship test Test B month 4-loss <5%: **PASS** Jul 2.48% → 2.50%.
6. Loss-cluster 3-loss <10%: **FAIL** Jul 16.24% → **16.27%**; overall year 78.43% → **78.48%**.
Aggregate MC from filed w/n (no per-trade sequence), TP99/SL33 cost2.5, seed 20261214, 200k paths; raw in SIX_TESTS_RO_JUL.json.
Ship85 count: **10/12** (Jan, Feb, Mar, Apr, May, Jun, Jul, Aug, Sep, Nov; other months carried labelled, not re-mined in this leg). Remaining Dec +2, Oct +5; Jul wins to 3-loss<10 approx +3 UNSEEN.

## Verification
- Reproduce Round 9 base fresh exact 3/3 (jul15=True, jul17=True, jul18=True), drift fresh-minus-filed DISC +0 UNSEEN +0 FIT +0, graded vs fresh, removed=0, dup3=0.
- Fresh re-walk refield match: jul15=None, jul17=None, jul18=None; dup3 total 0.
- Check-table: 58 triggers, mismatches [], removed picks 0, dup3 violations 0.
- HIGH overfit fielded 0; TP all 50–<100 RR1:3; pooled DISC 157/192 UNSEEN 59/69 (DISC +0 UN +0 vs base).

## Files + md5s (roundo-7months/)
- PICKS_RO_JUL.json d72fc96ecd979648a3b19be8b4a09955
- BEST_BASE_RO_JUL.json 181fd6852303795b6c0c8b5d7f8457fd
- CHECK_TABLE_RO_JUL.json 3eecf87018d30d8134ab7348b7e189a5
- SIX_TESTS_RO_JUL.json d3b1751635694def5e9ac2a5bb014962
- work_jul/rojul_main.py 799d3921dce2a303017ec04ddd286015
- work_jul/overlays_roq.py 522cffa24d47fc0968ccb4fc6c024f80
- work_jul/rojul_assemble.py 813dd193f679bf1f51c6b1d4c0270be1
dup2 (2-day live-replay check) violations 0.
