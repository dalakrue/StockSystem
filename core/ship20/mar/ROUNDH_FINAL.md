# ROUND H FINAL — MAR ONLY, 20-SYMBOL, DISC80 / UNSEEN85

Proxy/unvalidated. Nothing installed/pushed/deleted; crons/app/validation untouched. 0 live Twelve credits (stored M5 only, +11h machinery).
Start Dec 15, 6:26 AM Yangon, finalized Dec 15, 6:48 AM Yangon (sequential, inside max 2 hours).
Scenario: 20-symbol ROUND H Mar only (mar11/mar16/mar17), max2h sequential; base=Round G Mar final filed DISC 170/207 82.13% UNSEEN 54/66 81.82% needs UNSEEN85 +3 (57/66) DISC sacrifice pooled>80 (>=166/207), graded vs fresh reproduce (drift reported), FIT2021-2025 UNSEEN2026 DISC2021-2023 same filed basis, TP50-<100 SL=TP/3 RR1:3, 48h-cap job input no install, cost2.5 SL-first, 3-day dup3=0 + 2-day dup2=0, removed8 never. Other months carried labelled not re-mined.
Method: Round G Mar final + ONE new disjoint rh2q_ cell single-step (new lags 809/1709/2711/5209/947/3301/431/1009/2549/1399/569/401 + dw2/wom2/dom4/clusdw2/quarter/dommod3/wdmod3 cluster terms, decile edges on Round-G-final FIT, cell must contain rh2q_; pairs/triples flip + ALL-20 fixed-alt), UNSEEN-first gate dUN>=1/dDISC>=-3 per slot/comb>=0/dFIT>=-2, pooled DISC>=166/207 (sacrifice DISC>80), robustness H1/H2>=0, HIGH never, MIDDLE robustness PASS only, survivor verify sequential (mar11 walked 5, mar16 4, mar17 3; screen dUN overstated, exact walks HIGH-rejected except fielded), fresh base reproduce + fresh re-walk refield. Proxy/unvalidated.

## Mar DISC/UNSEEN (20-symbol measured)
| Month | DISC base→final | UNSEEN base→final | Gain DISC/UN | Wins to DISC80/UN85 | Ship |
|---|---|---|---|---|---|
| Mar | 170/207 82.13% → **170/207 82.13%** | 54/66 81.82% → **57/66 86.36%** | +0/+3 (needed 0/+3 vs filed base) | 0/0 | YES |

FIT 254/333 76.28% → 255/333 76.58%, combined gain +4, net +246.5 (+16335.9 total). Fielded 2/3 slots. Ship Mar DISC80/UNSEEN85: YES. Other months carried labelled, not re-mined.

## Per-slot
- mar11 unchanged Round G base FIT 87/111 UN 21/22 DISC 55/69. Walked 5 PASS 0.
  Mining mar11: tried 2489895 qual 0 alt_tried 33018840 alt_qual 53487.
- mar16 fixedalt1_sl33 `rh2q_wom2=1&ll_rsi7=0` alt=EURGBP/opp FIT 77→78/111, UN 17→18/22, DISC 53→53/69 76.81%, comb +2, FITΔ +0.90pp UNΔ +4.55pp gap -3.65pp overfit=no robust=True TP99/SL33 netΔ +53.9. Walked 4, PASS 1.
  Mining mar16: tried 2666982 qual 4522 alt_tried 35380000 alt_qual 235324.
- mar17 fixedalt2_sl33 `rh2q_rng947=8&kk_symgrp=0` alt=USDCAD/opp FIT 90→90/111, UN 16→18/22, DISC 62→62/69 89.86%, comb +2, FITΔ +0.00pp UNΔ +9.09pp gap -9.09pp overfit=no robust=True TP99/SL33 netΔ +192.6. Walked 3, PASS 3.
  Mining mar17: tried 2690208 qual 3808 alt_tried 35689680 alt_qual 179775.

## 6 tests only (1 fail + 4 ship + 1 loss-cluster)
1. Fail test — Test B overall-year 4-loss <15%: **FAIL** 30.16% → **27.71%** (pooled UNSEEN 668/788 → 671/788 85.15%).
2. Ship test DISC≥80: **PASS** Mar 82.13% (12/12 carried).
3. Ship test UNSEEN≥85: **PASS** Mar 86.36% (9/12).
4. Ship test Test A middle-overfit MC (≥70% win in ≥80% paths, net>0 ≥90%): **PASS** Mar 99.97% paths ≥70%, net>0 100.00%.
5. Ship test Test B month 4-loss <5%: **PASS** Mar 5.50% → 1.90%.
6. Loss-cluster 3-loss next-year P(at least one run): Mar 27.37% → **13.29%**; overall year 90.64% → **89.04%**.
Aggregate MC from filed w/n (no per-trade sequence), TP99/SL33 cost2.5, seed 20261214, 200k paths; raw in SIX_TESTS_RH_MAR.json.
Ship85 count: **9/12** (Jan, Feb, Apr, Jun, Jul, Sep, Nov, May, Mar; other months carried labelled from Round G, not re-mined). Remaining Aug +1, Dec +2, Mar +0, Oct +5.

Note: RG decile edges intentionally not loaded during walks — loading them re-bins old rgq_ chain terms and drifted mar16 base -3/-2; without them base reproduce exact 3/3.

## Verification
- Reproduce Round G base fresh exact 3/3 (mar11=True, mar16=True, mar17=True), drift fresh-minus-filed {'mar11': {'FIT': 0, 'UNSEEN': 0, 'DISC': 0, 'combined': 0}, 'mar16': {'FIT': 0, 'UNSEEN': 0, 'DISC': 0, 'combined': 0}, 'mar17': {'FIT': 0, 'UNSEEN': 0, 'DISC': 0, 'combined': 0}}, graded vs fresh, removed=0, dup3=0.
- Fresh re-walk refield match: mar11=None, mar16=True, mar17=True; dup3 total 0.
- Check-table: 43 triggers, mismatches [], removed picks 0, dup3 violations 0.
- HIGH overfit fielded 0; TP all 50–<100 RR1:3; pooled DISC 170/207 UNSEEN 57/66 (pooled UNSEEN floor 54/66, DISC +0 UN +3).

## Files + md5s (roundh-mar/)
- PICKS_RH_MAR.json a9f969efcb36a0d495dd2a261d50ceba
- BEST_BASE_RH_MAR.json 5dcab0d3300b659d1f510f6a5047c671
- CHECK_TABLE_RH_MAR.json 50b2198ac22a1d89525b4bc14c5203c0
- SIX_TESTS_RH_MAR.json bbfd2fbe26bbabf2f24e0703fce8a2bf
- work_mar/rhmar_main.py 5b3e18acb85f3ba8cc2ba5965bdbdaf0
- work_mar/rhmar_assemble.py e1c2bb9dc3f06e7d6fc91d836df2ee04
dup2 (2-day live-replay check) violations 0.
