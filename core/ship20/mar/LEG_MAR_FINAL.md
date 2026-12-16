# ROUND O LEG MAR FINAL — MAR ONLY (leg 1/7), 20-SYMBOL, DISC80 / UNSEEN85, 3-LOSS<10 TARGET

Proxy/unvalidated. Nothing installed/pushed/deleted; crons/app/validation untouched. 0 live Twelve credits (stored M5 only, +11h machinery).
Start Dec 15, 10:56 AM Yangon, finalized Dec 15,  Yangon (sequential, inside max 2 hours).
Scenario: 20-symbol ROUND O leg Mar only (leg 1/7 of 7-month Round O Mar May Jun Jul Aug Nov Oct; mar11/mar16/mar17), hard 15-min leg; base=Round H Mar final filed DISC 170/207 82.13% UNSEEN 57/66 86.36% 3-loss 13.29% target 3-loss<10% (needs roughly UNSEEN +2), floor DISC and UNSEEN both >=80% (sacrifice only above floor, pooled DISC>=166/207), Ship85 already YES keep it, graded vs fresh reproduce (drift reported), FIT2021-2025 UNSEEN2026 DISC2021-2023 same filed basis, TP50-<100 SL=TP/3 RR1:3, 48h-cap job input no install, cost2.5 SL-first, 3-day dup3=0 + 2-day dup2=0 live-replay check, removed8 never. Other months carried labelled not re-mined in this leg.
Method: Round H Mar final + ONE new disjoint roq_ cell single-step (new lags 613/1289/2311/4409/1031/3607/317/1327/2903/1601/461/337 + dw3/wom3/dom6/clusdw3/sixth/dommod4/wdmod4 cluster terms, decile edges on Round-H-final FIT, cell must contain roq_; pairs/triples flip + ALL-20 fixed-alt), UNSEEN-first gate dUN>=1/dDISC>=-3 per slot/comb>=0/dFIT>=-2, pooled DISC>=166/207, robustness H1/H2>=0, HIGH never, MIDDLE robustness PASS only, survivor verify cap3/slot (heavy work deleted for 15-min cap), fresh base reproduce + fresh re-walk refield + check-table. Proxy/unvalidated.

## Mar DISC/UNSEEN (20-symbol measured)
| Month | DISC base→final | UNSEEN base→final | Gain DISC/UN | Wins to DISC80/UN85 | Ship |
|---|---|---|---|---|---|
| Mar | 170/207 82.13% → **170/207 82.13%** | 59/66 89.39% → **61/66 92.42%** | +0/+2 (needed 0/+2 for 3-loss<10 vs filed base) | 0/0 | YES |

FIT 255/333 76.58% → 257/333 77.18%, combined gain +4, net +605.3 (+17215.7 total). Fielded 1/3 slots. Ship Mar DISC80/UNSEEN85: YES. Other months carried labelled, not re-mined.

## Per-slot
- mar11 unchanged Round H base FIT 87/111 UN 21/22 DISC 55/69. Walked 3 PASS 0.
  Mining mar11: tried 1852668 qual 0 alt_tried 36786240 alt_qual 70006.
- mar16 unchanged Round H base FIT 78/111 UN 18/22 DISC 53/69. Walked 3 PASS 0.
  Mining mar16: tried 1861268 qual 5178 alt_tried 36958240 alt_qual 206163.
- mar17 fixedalt1_sl33 `z1q_vol1597=1&ccc_ret36=4` alt=CHFJPY/same FIT 90→92/111, UN 20→22/22, DISC 62→62/69 89.86%, comb +4, FITΔ +1.80pp UNΔ +9.09pp gap -7.29pp overfit=no robust=True TP99/SL33 netΔ +605.3. Walked 2, PASS 2.
  Mining mar17: tried 1877516 qual 1405 alt_tried 37283200 alt_qual 51191.

## Verification
- Reproduce Round H base fresh exact 3/3 (mar11=True, mar16=True, mar17=True), drift fresh-minus-filed {'mar11': {'FIT': 0, 'UNSEEN': 0, 'DISC': 0, 'combined': 0}, 'mar16': {'FIT': 0, 'UNSEEN': 0, 'DISC': 0, 'combined': 0}, 'mar17': {'FIT': 0, 'UNSEEN': 0, 'DISC': 0, 'combined': 0}}, graded vs fresh, removed=0, dup3=0.
- Fresh re-walk refield match: mar11=None, mar16=None, mar17=True; dup3 total 0.
- Check-table: 44 triggers, mismatches [], removed picks 0, dup3 violations 0.
- HIGH overfit fielded 0; TP all 50–<100 RR1:3; pooled DISC 170/207 UNSEEN 61/66 (pooled UNSEEN floor 57/66 base / 53/66 for 80%, DISC +0 UN +2).

## Files + md5s (roundo-7months/)
- PICKS_Z1_MAR.json ad0dc180f7c9365a6d474f52d2572f5e
- BEST_BASE_Z1_MAR.json df5ce51ec76bbc7b5164f94b1dad5675
- CHECK_TABLE_Z1_MAR.json dae7d1d05a48ff991331b3b9e939b760
- work_mar/romar_main.py 21f1ae9ce5797c719fb80330a532b3bc
- work_mar/romar_assemble.py e8e8be3e192ca298a62d5fa8d9ed7a04
dup2 (2-day live-replay check) violations 0.
