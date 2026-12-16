# ROUND O LEG JUN FINAL — JUN ONLY (leg 3/7), 20-SYMBOL, DISC80 / UNSEEN85, 3-LOSS<10 TARGET

Proxy/unvalidated. Nothing installed/pushed/deleted; crons/app/validation untouched. 0 live Twelve credits (stored M5 only, +11h machinery).
Start Dec 15, 11:25 AM Yangon, finalized Dec 15, 11:35 AM Yangon (sequential leg, hard 15-min cap).
Scenario: 20-symbol ROUND O leg Jun only (leg 3/7 of 7-month Round O Mar May Jun Jul Aug Nov Oct; jun01/jun15/jun18), hard 15-min leg; base=Round 8 Jun final filed DISC 153/186 82.26% UNSEEN 57/66 86.36% 3-loss ~14.39% target 3-loss<10% (needs roughly UNSEEN +2), floor DISC and UNSEEN both >=80% (sacrifice only above floor, pooled DISC>=149/186), Ship85 already YES keep it, graded vs fresh reproduce (drift reported), FIT2021-2025 UNSEEN2026 DISC2021-2023 same filed basis, TP50-<100 SL=TP/3 RR1:3, 48h-cap job input no install, cost2.5 SL-first, 3-day dup3=0 + 2-day dup2=0 live-replay check, removed8 never. Other months carried labelled not re-mined in this leg.
Method: Round 8 Jun final + ONE new disjoint roq_ cell single-step (new lags 683/1429/2549/4793/1123/3907/359/1447/3181/1789/503/367 + dw6/wom3/dom6/clusdw3/sixth/dommod4/wdmod4 cluster terms, decile edges on Round-8-final FIT, cell must contain roq_; pairs/triples flip + ALL-20 fixed-alt), UNSEEN-first gate dUN>=1/dDISC>=-3 per slot/comb>=0/dFIT>=-2, pooled DISC>=149/186, robustness H1/H2>=0, HIGH never, MIDDLE robustness PASS only, survivor verify cap2/slot (heavy work deleted for 15-min cap), fresh base reproduce + fresh re-walk refield + check-table. Proxy/unvalidated.

## Jun DISC/UNSEEN (20-symbol measured)
| Month | DISC base→final | UNSEEN base→final | Gain DISC/UN | Wins to DISC80/UN85 | Ship |
|---|---|---|---|---|---|
| Jun | 153/186 82.26% → **154/186 82.80%** | 57/66 86.36% → **59/66 89.39%** | +1/+2 (needed 0/+2 for 3-loss<10 vs filed base) | 0/0 | YES |

FIT 236/300 78.67% → 237/300 79.00%, combined gain +3, net +201.6 (+11829.0 total). Fielded 2/3 slots. Ship Jun DISC80/UNSEEN85: YES. Other months carried labelled, not re-mined.

## Per-slot
- jun01 fixedalt1_sl33 `roq_wick359=0&zzz_h1ret463=1` alt=EURCAD/opp FIT 68→69/86, UN 19→20/22, DISC 43→44/54 81.48%, comb +2, FITΔ +1.16pp UNΔ +4.55pp gap -3.39pp overfit=no robust=True TP99/SL33 netΔ +191.2. Walked 2, PASS 1.
  Mining jun01: tried 1624731 qual 2213 alt_tried 32218680 alt_qual 106280.
- jun15 fixedalt1_sl33 `roq_atr503=0&jj_ret96=0` alt=AUDUSD/same FIT 93→93/107, UN 20→21/22, DISC 59→59/66 89.39%, comb +1, FITΔ +0.00pp UNΔ +4.54pp gap -4.54pp overfit=no robust=True TP99/SL33 netΔ +10.4. Walked 2, PASS 2.
  Mining jun15: tried 1681302 qual 786 alt_tried 33343800 alt_qual 61829.
- jun18 unchanged Round 8 base FIT 75/107 UN 18/22 DISC 51/66. Walked 2 PASS 0.
  Mining jun18: tried 1645612 qual 1578 alt_tried 32630000 alt_qual 114799.

## 6 tests only (1 fail + 4 ship + 1 loss-cluster)
1. Fail test — Test B overall-year 4-loss <15%: **FAIL** 19.35% → **18.00%** (pooled UNSEEN 683/788 → 685/788 86.93%).
2. Ship test DISC≥80: **PASS** Jun 82.80% (floor 80%).
3. Ship test UNSEEN≥85: **PASS** Jun 89.39% (10/12).
4. Ship test Test A middle-overfit MC (≥70% win in ≥80% paths, net>0 ≥90%): **PASS** Jun 100.00% paths ≥70%, net>0 100.00%.
5. Ship test Test B month 4-loss <5%: **PASS** Jun 1.87% → 0.71%.
6. Loss-cluster 3-loss <10%: **PASS** Jun 13.26% → **6.69%**; overall year 80.19% → **78.53%**.
Aggregate MC from filed w/n (no per-trade sequence), TP99/SL33 cost2.5, seed 20261214, 200k paths; raw in SIX_TESTS_RO_JUN.json.
Ship85 count: **10/12** (Jan, Feb, Mar, Apr, May, Jun, Jul, Aug, Sep, Nov; other months carried labelled, not re-mined in this leg). Remaining Dec +2, Oct +5; Jun wins to 3-loss<10 approx +0 UNSEEN.

## Verification
- Reproduce Round 8 base fresh exact 3/3 (jun01=True, jun15=True, jun18=True), drift fresh-minus-filed {'jun01': {'FIT': 0, 'UNSEEN': 0, 'DISC': 0, 'combined': 0}, 'jun15': {'FIT': 0, 'UNSEEN': 0, 'DISC': 0, 'combined': 0}, 'jun18': {'FIT': 0, 'UNSEEN': 0, 'DISC': 0, 'combined': 0}}, graded vs fresh, removed=0, dup3=0.
- Fresh re-walk refield match: jun01=True, jun15=True, jun18=None; dup3 total 0.
- Check-table: 38 triggers, mismatches [], removed picks 0, dup3 violations 0.
- HIGH overfit fielded 0; TP all 50–<100 RR1:3; pooled DISC 154/186 UNSEEN 59/66 (pooled UNSEEN floor 57/66 Ship85 base / 53/66 for 80%, DISC +1 UN +2).

## Files + md5s (roundo-7months/)
- PICKS_RO_JUN.json 854f0ee56d5446b22d7ee3d0b4ea3fe3
- BEST_BASE_RO_JUN.json a20034229d0ac839196ece82749557f1
- CHECK_TABLE_RO_JUN.json d83c0011aaf967617525a6b124928bfa
- SIX_TESTS_RO_JUN.json fbeb96a29a4712e327761d92998b5076
- work_jun/rojun_main.py 1ff0a740a2626b9af915f4de38bfaa1d
- work_jun/rojun_assemble.py 181d9f9e7e96234f7f78b9dd6be412df
dup2 (2-day live-replay check) violations 0.
