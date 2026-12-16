# ROUND G FINAL — MAR ONLY, 20-SYMBOL, DISC80 / UNSEEN85

Proxy/unvalidated. Nothing installed/pushed/deleted; crons/app/validation untouched. 0 live Twelve credits (stored M5 only, +11h machinery).
Start Dec 15, 5:50 AM Yangon, finalized Dec 15, 6:25 AM Yangon (sequential, inside max 2 hours).
Scenario: 20-symbol ROUND G Mar only (mar11/mar16/mar17), max2h sequential; base=R17 Mar final filed DISC 169/207 81.64% UNSEEN 53/66 80.30% needs UNSEEN85 +4 (57/66) DISC pooled>=80, graded vs fresh reproduce (drift reported), FIT2021-2025 UNSEEN2026 DISC2021-2023 same filed basis, TP50-<100 SL=TP/3 RR1:3, 48h-cap job input no install, cost2.5 SL-first, 3-day dup3=0 + 2-day dup2=0, removed8 never. Other months carried labelled not re-mined.
Method: R17 Mar final + ONE new disjoint rgq_ cell single-step (new lags 541/1543/2377/4621/839/2939/359/907/2203/1193/487/347 + dw/wom/dom5/clusdw/third/dompar/wdpar cluster terms, decile edges on R17-final FIT, cell must contain rgq_; pairs/triples flip + ALL-20 fixed-alt), UNSEEN-first gate dUN>=1/dDISC>=-3 per slot/comb>=0/dFIT>=-2, pooled DISC>=166/207, robustness H1/H2>=0, HIGH never, MIDDLE robustness PASS only, survivor verify sequential extra batches (mar11 walked 9, mar16 15, mar17 15 incl. flip-only batch; screen dUN overstated, exact walks HIGH-rejected except mar11), fresh base reproduce + fresh re-walk refield. Proxy/unvalidated.

## Mar DISC/UNSEEN (20-symbol measured)
| Month | DISC base→final | UNSEEN base→final | Gain DISC/UN | Wins to DISC80/UN85 | Ship |
|---|---|---|---|---|---|
| Mar | 169/207 81.64% → **170/207 82.13%** | 53/66 80.30% → **54/66 81.82%** | +1/+1 (needed 0/+4 vs filed base) | 0/3 | NO |

FIT 253/333 75.98% → 254/333 76.28%, combined gain +2, net +326.0 (+16089.4 total). Fielded 1/3 slots. Ship Mar DISC80/UNSEEN85: NO. Other months carried labelled, not re-mined.

## Per-slot
- mar11 fixedalt4_sl33 `rgq_mom2377=1&uuu_ret993=3` alt=EURNZD/same FIT 86→87/111, UN 20→21/22, DISC 54→55/69 79.71%, comb +2, FITΔ +0.90pp UNΔ +4.54pp gap -3.64pp overfit=no robust=True TP99/SL33 netΔ +326.0. Walked 9, PASS 2.
  Mining mar11: tried 3127194 qual 0 alt_tried 41454000 alt_qual 92901.
- mar16 unchanged R17 base FIT 77/111 UN 17/22 DISC 53/69. Walked 15 PASS 0.
  Mining mar16: tried 3160620 qual 4973 alt_tried 41899680 alt_qual 306453.
- mar17 unchanged R17 base FIT 90/111 UN 16/22 DISC 62/69. Walked 15 PASS 0.
  Mining mar17: tried 3182304 qual 3826 alt_tried 42188800 alt_qual 192763.

## 6 tests only (1 fail + 4 ship + 1 loss-cluster)
1. Fail test — Test B overall-year 4-loss <15%: **FAIL** 30.94% → **30.04%** (pooled UNSEEN 667/788 → 668/788 84.77%).
2. Ship test DISC≥80: **PASS** Mar 82.13% (12/12 carried).
3. Ship test UNSEEN≥85: **FAIL** Mar 81.82% (8/12), +3 wins short.
4. Ship test Test A middle-overfit MC (≥70% win in ≥80% paths, net>0 ≥90%): **PASS** Mar 98.80% paths ≥70%, net>0 100.00%.
5. Ship test Test B month 4-loss <5%: **FAIL** Mar 7.38% → 5.59%.
6. Loss-cluster 3-loss next-year P(at least one run): Mar 33.07% → **27.59%**; overall year 91.14% → **90.72%**.
Aggregate MC from filed w/n (no per-trade sequence), TP99/SL33 cost2.5, seed 20261214, 200k paths; raw in SIX_TESTS_RG_MAR.json.
Ship85 count: **8/12** (Jan, Feb, Apr, Jun, Jul, Sep, Nov, May; other months carried labelled from Round F, not re-mined). Remaining Aug +1, Dec +2, Mar +3, Oct +5.

Note: rgq_ prefix also exists in stored feature rows from an earlier family; fielded cell uses new rgq_mom2377 lag, old-family rgq candidates walked were all HIGH-rejected, none fielded.

## Verification
- Reproduce R17 base fresh exact 3/3 (mar11=True, mar16=True, mar17=True), drift fresh-minus-filed {'mar11': {'FIT': 0, 'UNSEEN': 0, 'DISC': 0, 'combined': 0}, 'mar16': {'FIT': 0, 'UNSEEN': 0, 'DISC': 0, 'combined': 0}, 'mar17': {'FIT': 0, 'UNSEEN': 0, 'DISC': 0, 'combined': 0}}, graded vs fresh, removed=0, dup3=0.
- Fresh re-walk refield match: mar11=True, mar16=None, mar17=None; dup3 total 0.
- Check-table: 47 triggers, mismatches [], removed picks 0, dup3 violations 0.
- HIGH overfit fielded 0; TP all 50–<100 RR1:3; pooled DISC 170/207 UNSEEN 54/66 (pooled UNSEEN floor 53/66, DISC +1 UN +1).

## Files + md5s (roundg-mar/)
- PICKS_RG_MAR.json 7be90f22b25e0ec71941b20e08e1eb0e
- BEST_BASE_RG_MAR.json a30ce08efc4822e9f8ead1f21c10a4af
- CHECK_TABLE_RG_MAR.json 99e0c32f0bffc8421c1170e0e8a98487
- SIX_TESTS_RG_MAR.json 7f0711b6e78d288ffb54359df782c795
- work_mar/rgmar_main.py 1e22d9f1a0a9842ffd17a053c029407d
- work_mar/rgmar_assemble.py 4931c62da600d309004e999b70f352ca
dup2 (2-day live-replay check) violations 0.
