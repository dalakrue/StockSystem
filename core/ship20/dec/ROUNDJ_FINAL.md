# ROUND J FINAL — DEC ONLY, 20-SYMBOL, DISC80 / UNSEEN85

Dec 15, 7:05 AM–8:00 AM Yangon (sequential, inside max 2 hours). Proxy/unvalidated, stored M5 only, 0 live Twelve credits, nothing installed/pushed/deleted.
Scenario: 20 broker symbols (removed 8 never candidate), base = Round F Dec final 90.53/82.50, new disjoint jd33 family (24 new feature combos on jd99 machinery, incl. m5sign2954 lag1607, m5sign2966 lag1621, h1sign909 lag587, h1sign913 lag593), UNSEEN-first, DISC sacrifice allowed pooled >80% (none needed, DISC rose), TP50–<100 SL=TP/3 RR1:3, HIGH overfit never fielded, MIDDLE robustness PASS only, dup3=0 + 2-day live-replay check table before final. Filed basis same as base (Dec FIT2020–2024, UNSEEN Dec2025+2026wk1 never fitted; 48h-cap job input, no install). Exits: TP/SL only in grading machinery, NO 48h cap adopted.

| Month | DISC base→final | UNSEEN base→final | Gain DISC/UN | Wins to DISC80/UN85 | Ship85 |
|---|---|---|---|---|---|
| Dec | 239/264 90.53% → **241/264 91.29%** | 66/80 82.50% → **66/80 82.50%** | +2/+0 | 0/2 | NO |

Fielded 1/3, TP99/SL33, robustness PASS:
- 94w RJ-36 winpattern `jd33_dir_pos99_moon99_wom99:flip1`: FIT 98→100/109, DISC 77→79/88, UNSEEN 24/26 unchanged, overfit middle (FIT gain, UNSEEN flat), fresh re-walk exact.
- 94u unchanged carried (FIT102/109 UN22/27), 94x unchanged carried (FIT95/109 UN20/27).
Mining: 13 sub-rounds RJ-20/21/23/2/13/26/22/25/34/17/18/35/36, walked 63 variants sequential (revattack + ALL-20 fixed-alt qual=0 all slots + losscell + winpattern; combo/pairs walked 0, only 1 fielded piece); max UNSEEN gain any walked variant = 0 — thinning, Dec still +2 UNSEEN. Heavy TP ladder and extra sub-rounds deleted.

## All 12 months (20-symbol; Dec measured Round J, others carried labelled, not re-mined)
| Month | DISC % | UNSEEN % | Ship85 | Status |
|---|---|---|---|---|
| Jan | 82.29 | 85.71 | YES | carried |
| Feb | 81.11 | 85.00 | YES | carried |
| Mar | 82.13 | 86.36 | YES | carried |
| Apr | 81.48 | 89.39 | YES | carried |
| May | 81.42 | 85.71 | YES | carried |
| Jun | 82.26 | 86.36 | YES | carried |
| Jul | 81.77 | 85.51 | YES | carried |
| Aug | 93.16 | 85.71 | YES | carried |
| Sep | 82.32 | 87.88 | YES | carried |
| Oct | 92.19 | 78.79 | NO 0/+5 | carried |
| Nov | 91.51 | 85.00 | YES | carried |
| Dec | 91.29 | 82.50 | NO 0/+2 | measured Round J |

Ship85 count unchanged **10/12** (Jan, Feb, Mar, Apr, May, Jun, Jul, Aug, Sep, Nov). Remaining Dec +2, Oct +5.

## 6 tests only (1 fail + 4 ship + 1 loss-cluster)
1. Fail test — Test B overall-year 4-loss <15%: **FAIL** 27.04% → **27.04%** (unchanged; pooled UNSEEN 672/788 85.28%).
2. Ship test DISC≥80: **PASS** Dec 91.29% (12/12 carried).
3. Ship test UNSEEN≥85: **FAIL** Dec 82.50%, +2 wins short (10/12).
4. Ship test Test A middle-overfit MC (≥70% win in ≥80% paths, net>0 ≥90%): **PASS** Dec 99.41% paths ≥70%, net>0 100%.
5. Ship test Test B month 4-loss <5%: **FAIL** Dec 5.08% (just over gate).
6. Loss-cluster 3-loss next-year P(at least one run): Dec 26.07% → **26.07%**; overall year 88.42% → **88.42%**.
Aggregate MC from filed w/n (no per-trade sequence), TP99/SL33 cost2.5, seed 20261214, 200k paths, Dec n=69; raw in SIX_TESTS_RJ_DEC.json.

## Verification
- Base reproduce fresh exact 3/3 (94u FIT102/109 UN22/27 DISC84/88, 94w FIT98/109 UN24/26 DISC77/88, 94x FIT95/109 UN20/27 DISC78/88; drift 0).
- Compile fresh re-walk exact=True passed=True 94w; 94u/94x base carried.
- Check-table: 37 events, mismatches [], dup3=0, removed8=0.
- HIGH fielded 0; entries/day unchanged (3 slots); TP99/SL33 RR1:3.

## Files (roundj-dec/)
- PICKS_RJ_DEC.json md5 `ccc703e5686ea90416fcb135ab425401`
- BEST_BASE_RJ_DEC.json md5 `d8ce706ca428f515beed9c7996f1eb21`
- CHECK_TABLE_RJ_DEC.json md5 `736aa9eb8776225acc4121a7e3fa22ba`
- SIX_TESTS_RJ_DEC.json md5 `f33cb33a692bafdd5c184de297754070`
- ROUNDS_RJ_DEC.json md5 `f0d355a55a96e4f832f28e6fe1133af7`
- work/rj_main.py, work/overlays_jd99.py, logs
