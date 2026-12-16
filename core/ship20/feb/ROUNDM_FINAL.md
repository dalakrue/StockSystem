# ROUND M FINAL — FEB ONLY, 20-SYMBOL, LOSS-CLUSTER 3 <10%, FLOOR DISC/UNSEEN 80

Proxy/unvalidated. Nothing installed/pushed/deleted; crons/app/validation untouched. 0 live Twelve credits (stored M5 only, +11h machinery).
Start Dec 15, 9:25 AM Yangon, finalized Dec 15, 9:39 AM Yangon (sequential, inside max 2 hours).
Scenario: 20-symbol ROUND M Feb only (feb11/feb13/feb16), max2h sequential, loss-cluster focus; base=NR1 Feb final filed DISC 146/180 81.11% UNSEEN 51/60 85.00%, 3-loss MC 15.51% consistent aggregate (n=60 p=51/60 seed20261214), target 3-loss <10% needs UNSEEN>=53/60 (+2), floor DISC/UNSEEN both >=80% (pooled DISC>=144/180), graded vs fresh reproduce (drift reported), rebuild fresh NO pickle load, FIT2021-2025 UNSEEN2026 DISC2021-2023 same filed basis, TP50-<100 SL=TP/3 RR1:3, 48h-cap job input no install, cost2.5 SL-first, 3-day dup3=0 + 2-day dup2 check, removed8 never. Other months carried labelled not re-mined.
Method: NR1 Feb final + ONE new disjoint rmq_ cell single-step (new lags 557/1499/2309/4421/887/2819/359/911/2141/1181/491/347 + dw/wom/dom6/clusdw/third/dompar/wdpar cluster terms, decile edges on NR1-final FIT, cell must contain rmq_; pairs/triples flip + ALL-20 fixed-alt), UNSEEN-first gate dUN>=1/dDISC>=-2 per slot/comb>=0/dFIT>=-2, pooled DISC>=144/180 floor80, robustness H1/H2>=0, HIGH never, MIDDLE robustness PASS only, survivor verify cap18/slot, fresh base reproduce (sets rebuilt, no pickle) + fresh re-walk refield. Proxy/unvalidated.

## Feb DISC/UNSEEN (20-symbol measured)
| Month | DISC base→final | UNSEEN base→final | Gain DISC/UN | Wins to DISC80/UN85 | Ship |
|---|---|---|---|---|---|
| Feb | 146/180 81.11% → **147/180 81.67%** | 51/60 85.00% → **54/60 90.00%** | +1/+3 (needed UNSEEN +2 for 3-loss<10 vs filed base) | 0/0 | YES |

FIT 238/303 78.55% → 242/303 79.87%, combined gain +7, net +481.0 (+10223.5 total). Fielded 3/3 slots. Ship85 Feb DISC80/UNSEEN85: YES. Other months carried labelled, not re-mined.

## Per-slot
- feb11 flip1_sl33 `rmq_rng2819=5&lll_vol708=2` FIT 88→90/101, UN 17→18/20, DISC 53→54/60 90.00%, comb +3, FITΔ +1.98pp UNΔ +5.00pp gap -3.02pp overfit=no robust=True TP99/SL33 netΔ +210.8. Walked 15, PASS 4.
  Mining feb11: tried 1674172 qual 1531 alt_tried 33252320 alt_qual 81550.
- feb13 flip1_sl33 `rmq_ret4421=3&ppp_rng1183=0` FIT 75→76/101, UN 17→18/20, DISC 45→45/60 75.00%, comb +2, FITΔ +0.99pp UNΔ +5.00pp gap -4.01pp overfit=no robust=True TP99/SL33 netΔ +135.6. Walked 15, PASS 1.
  Mining feb13: tried 1652284 qual 5425 alt_tried 32814560 alt_qual 131458.
- feb16 fixedalt2_sl33 `rmq_dompar=1&jj_seq=3` alt=NZDUSD/same FIT 75→76/101, UN 17→18/20, DISC 48→48/60 80.00%, comb +2, FITΔ +0.99pp UNΔ +5.00pp gap -4.01pp overfit=no robust=True TP99/SL33 netΔ +134.6. Walked 12, PASS 4.
  Mining feb16: tried 1651802 qual 2891 alt_tried 32804920 alt_qual 106655.

## All 12 months (20-symbol; Feb measured Round M, others carried labelled, not re-mined)
| Month | DISC % | UNSEEN % | Ship85 | Status |
|---|---|---|---|---|
| Jan | 83.33 | 92.06 | YES | carried |
| Feb | 81.67 | 90.00 | YES | measured Round M |
| Mar | 82.13 | 86.36 | YES | carried |
| Apr | 81.48 | 89.39 | YES | carried |
| May | 81.42 | 85.71 | YES | carried |
| Jun | 82.26 | 86.36 | YES | carried |
| Jul | 81.77 | 85.51 | YES | carried |
| Aug | 93.16 | 85.71 | YES | carried |
| Sep | 82.32 | 87.88 | YES | carried |
| Oct | 92.19 | 78.79 | NO 0/+5 | carried |
| Nov | 91.51 | 85.00 | YES | carried |
| Dec | 91.29 | 82.50 | NO 0/+2 | carried |

Ship85 count **10/12** unchanged (Feb already Ship85, now stronger; Jan, Mar, Apr, May, Jun, Jul, Aug, Sep, Nov). Remaining Dec +2, Oct +5.

## 6 tests only (1 fail + 4 ship + 1 loss-cluster)
1. Fail test — Test B overall-year 4-loss <15%: **FAIL** 24.11% → **21.92%** (pooled UNSEEN 676/788 → 679/788 86.17%).
2. Ship test DISC≥80: **PASS** Feb 81.67% (12/12 carried).
3. Ship test UNSEEN≥85: **PASS** Feb 90.00% (10/12).
4. Ship test Test A middle-overfit MC (≥70% win in ≥80% paths, net>0 ≥90%): **PASS** Feb 100.00% paths ≥70%, net>0 100.00%.
5. Ship test Test B month 4-loss <5%: **PASS** Feb 2.43% → 0.49%.
6. Loss-cluster 3-loss next-year P(at least one run), target <10%: Feb 15.52% → **5.12%**; overall year 85.75% → **83.53%**.
Aggregate MC from filed w/n (no per-trade sequence), TP99/SL33 cost2.5, seed 20261214, 200k paths; raw in SIX_TESTS_RM_FEB.json.
Ship85 count: **10/12** unchanged (Jan, Feb, Mar, Apr, May, Jun, Jul, Aug, Sep, Nov; other months carried labelled from Round L, not re-mined). Remaining Dec +2, Oct +5. Feb 3-loss target <10%: PASS.

## Verification
- Reproduce NR1 base fresh exact 3/3 (feb11=True, feb13=True, feb16=True), drift fresh-minus-filed {'feb11': None, 'feb13': None, 'feb16': None}, graded vs fresh, removed=0, dup3=0.
- Fresh re-walk refield match: feb11=True, feb13=True, feb16=True; dup3 total 0.
- Check-table: 44 triggers, mismatches [], removed picks 0, dup3 violations 0.
- HIGH overfit fielded 0; TP all 50–<100 RR1:3; pooled DISC 147/180 UNSEEN 54/60 (pooled DISC floor 144/180, DISC +1 UN +3).

## Files + md5s (roundm-feb/)
- PICKS_RM_FEB.json 448b717158ccad67927ffea892a15fe4
- BEST_BASE_RM_FEB.json 7eba0d8db438ee95af391b6e7ed3eecb
- CHECK_TABLE_RM_FEB.json bcace4e565f82682ba5789521eb01c11
- SIX_TESTS_RM_FEB.json 4014892189e7560ec7d6ad056c566999
- work_feb/rmfeb_main.py 2194ad320c66a89203619c2972eaf004
- work_feb/rmfeb_assemble.py 85afa8b7f580976ec65aa3677532afa2
dup2 (2-day live-replay check) violations 0.
