# ROUND O LEG MAY FINAL — MAY ONLY (leg 2/7), 20-SYMBOL, DISC80 / UNSEEN85, 3-LOSS<10 TARGET

Proxy/unvalidated. Nothing installed/pushed/deleted; crons/app/validation untouched. 0 live Twelve credits (stored M5 only, +11h machinery).
Start Dec 15, 11:10 AM Yangon, finalized Dec 15, 11:25 AM Yangon (sequential leg, hard 15-min cap).
Scenario: 20-symbol ROUND O leg May only (leg 2/7 of 7-month Round O Mar May Jun Jul Aug Nov Oct; may00/may16/may18), hard 15-min leg; base=Round C May final filed DISC 149/183 81.42% UNSEEN 54/63 85.71% 3-loss 14.39% target 3-loss<10% (needs roughly UNSEEN +2), floor DISC and UNSEEN both >=80% (sacrifice only above floor, pooled DISC>=147/183), Ship85 already YES keep it, graded vs fresh reproduce (drift reported), FIT2021-2025 UNSEEN2026 DISC2021-2023 same filed basis, TP50-<100 SL=TP/3 RR1:3, 48h-cap job input no install, cost2.5 SL-first, 3-day dup3=0 + 2-day dup2=0 live-replay check, removed8 never. Other months carried labelled not re-mined in this leg.
Method: Round C May final + ONE new disjoint roq_ cell single-step (new lags 647/1357/2417/4657/1093/3797/331/1399/3067/1693/487/353 + dw4/wom4/dom7/clusdw4/seventh/dommod5/wdmod5 cluster terms, decile edges on Round-C-final FIT, cell must contain roq_; pairs/triples flip + ALL-20 fixed-alt), UNSEEN-first gate dUN>=1/dDISC>=-3 per slot/comb>=0/dFIT>=-2, pooled DISC>=147/183, robustness H1/H2>=0, HIGH never, MIDDLE robustness PASS only, survivor verify cap2/slot (heavy work deleted for 15-min cap), fresh base reproduce + fresh re-walk refield + check-table. Proxy/unvalidated.

## May DISC/UNSEEN (20-symbol measured)
| Month | DISC base→final | UNSEEN base→final | Gain DISC/UN | Wins to DISC80/UN85 | Ship |
|---|---|---|---|---|---|
| May | 149/183 81.42% → **149/183 81.42%** | 54/63 85.71% → **56/63 88.89%** | +0/+2 (needed 0/+2 for 3-loss<10 vs filed base) | 0/0 | YES |

FIT 238/310 76.77% → 239/310 77.10%, combined gain +3, net +393.5 (+12585.8 total). Fielded 1/3 slots. Ship May DISC80/UNSEEN85: YES. Other months carried labelled, not re-mined.

## Per-slot
- may00 unchanged Round C base FIT 68/88 UN 20/21 DISC 43/51. Walked 2 PASS 0.
  Mining may00: tried 1737370 qual 876 alt_tried 34519520 alt_qual 23595.
- may16 fixedalt2_sl33 `roq_h1mom353=0&jj_ret96=2` alt=AUDJPY/same FIT 81→82/111, UN 14→16/21, DISC 53→53/66 80.30%, comb +3, FITΔ +0.90pp UNΔ +9.52pp gap -8.62pp overfit=no robust=True TP99/SL33 netΔ +393.5. Walked 2, PASS 1.
  Mining may16: tried 1769036 qual 1890 alt_tried 35147440 alt_qual 267210.
- may18 unchanged Round C base FIT 89/111 UN 20/21 DISC 53/66. Walked 2 PASS 0.
  Mining may18: tried 1792864 qual 0 alt_tried 35624000 alt_qual 29031.

## 6 tests only (1 fail + 4 ship + 1 loss-cluster)
1. Fail test — Test B overall-year 4-loss <15%: **FAIL** 20.68% → **19.29%** (pooled UNSEEN 681/788 → 683/788 86.68%).
2. Ship test DISC≥80: **PASS** May 81.42% (floor 80%).
3. Ship test UNSEEN≥85: **PASS** May 88.89% (10/12).
4. Ship test Test A middle-overfit MC (≥70% win in ≥80% paths, net>0 ≥90%): **PASS** May 100.00% paths ≥70%, net>0 100.00%.
5. Ship test Test B month 4-loss <5%: **PASS** May 2.11% → 0.81%.
6. Loss-cluster 3-loss <10%: **PASS** May 14.31% → **7.28%**; overall year 81.92% → **80.32%**.
Aggregate MC from filed w/n (no per-trade sequence), TP99/SL33 cost2.5, seed 20261214, 200k paths; raw in SIX_TESTS_RO_MAY.json.
Ship85 count: **10/12** (Jan, Feb, Mar, Apr, May, Jun, Jul, Aug, Sep, Nov; other months carried labelled, not re-mined in this leg). Remaining Dec +2, Oct +5; May wins to 3-loss<10 approx +0 UNSEEN.

## Verification
- Reproduce Round C base fresh exact 3/3 (may00=True, may16=True, may18=True), drift fresh-minus-filed {'may00': {'FIT': 0, 'UNSEEN': 0, 'DISC': 0, 'combined': 0}, 'may16': {'FIT': 0, 'UNSEEN': 0, 'DISC': 0, 'combined': 0}, 'may18': {'FIT': 0, 'UNSEEN': 0, 'DISC': 0, 'combined': 0}}, graded vs fresh, removed=0, dup3=0.
- Fresh re-walk refield match: may00=None, may16=True, may18=None; dup3 total 0.
- Check-table: 26 triggers, mismatches [], removed picks 0, dup3 violations 0.
- HIGH overfit fielded 0; TP all 50–<100 RR1:3; pooled DISC 149/183 UNSEEN 56/63 (pooled UNSEEN floor 54/63 Ship85 base / 51/63 for 80%, DISC +0 UN +2).

## Files + md5s (roundo-7months/)
- PICKS_RO_MAY.json e55e3700a47f69fbbbb7110cef229ee1
- BEST_BASE_RO_MAY.json 5e6f25cf9e8352103fad71397f5bdd4c
- CHECK_TABLE_RO_MAY.json bb9c563838d8125ebc9b18a986051a7f
- SIX_TESTS_RO_MAY.json e8315bf8a27ed11c5ad1d3cee08e91a8
- work_may/romay_main.py 71539769020800689ea8a1d434ec9065
- work_may/romay_assemble.py 95e87edc5381802b64f791933bc31798
dup2 (2-day live-replay check) violations 0.
