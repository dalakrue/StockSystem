# ROUND R FINAL — NOV ONLY, 20-SYMBOL, LOSS-CLUSTER 3 <10%, FLOOR 80% — FLAT, STILL +1 UNSEEN

Dec 15, 3:27 PM–4:11 PM Yangon (sequential, inside max 2 hours). Proxy/unvalidated, stored M5 only, 0 live Twelve credits, nothing installed/pushed/deleted, no pickle loaded.
Scenario: 20 broker symbols (removed 8 never candidate), base = Round P final Nov DISC 237/259 91.51% / UNSEEN 52/60 86.67% / 3-loss 11.36% (needs +1 UNSEEN to 53/60 for 3-loss <10%), floor DISC/UNSEEN both >=80%, Ship85 keep, TP50–<100 SL=TP/3 RR1:3, exits TP/SL only NO 48h cap adopted (48h-cap job input, no install), cost2.5 SL-first, HIGH overfit never fielded, MIDDLE robustness PASS only, dup3=0 + dup2 2-day live-replay check. Filed basis Nov FIT2020–2025, DISC <=2023, UNSEEN 2026 machinery era, same as base.

## Nov measured (20-symbol)
| Month | DISC base→final | UNSEEN base→final | Gain DISC/UN | 3-loss base→final | Ship85 | Loss3<10 |
|---|---|---|---|---|---|---|
| Nov | 237/259 91.51% → **91.51%** | 52/60 86.67% → **86.67%** | +0/+0 | 11.36% → **11.36%** | YES | FAIL +1 UN |

Fielded 0/3. FIT 349/382 unchanged, net unchanged. Thinning plain: max UNSEEN gain any walked variant = 0.

Mining (sequential, heavy deleted — combo/pairs/ladder/revattack skipped, nov17 UNSEEN 20/20 maxed so not mined):
- Refield stack-check on RP base, 4 walks: RO candidate `fixedalt:AUDCHF:opp:roq_sym_dir_roqm5sign1681_wday1` SL33 comb 0 dUN 0 (SL30 comb −10 dUN −2 HIGH rejected); RP tied candidate `fixedalt:AUDUSD:opp:rpq_dir_rpq_score_rpq_dom1` SL33 comb 0 dUN 0 (SL30 comb −10 dUN −2 HIGH rejected). Neither stacks.
- RR-21 ALL-20 fixed-alt, ONE new disjoint rrq_ family (m5 lags 1801/1811/1823/1831, h1 lags 631/641/643/647, epx41/23, 24 combos; disjoint rpq/roq/jd91): nov15 screened 3744 qual 0, nov13 screened 3744 qual 0, walked 0.
- RR-2 rrq flip/redeal top3/slot, 6 walks: best comb +3 (nov13 flip1, dUN 0, middle, robustness PASS), nov15 best comb +2 (dUN 0, middle); all dUN 0, PASS 0.
- RR-22 ALL-20 fixed-alt, second new disjoint rsq_ family (m5 lags 1847/1861/1873/1889, h1 lags 659/661/673/677, epx47/19, 24 combos): nov15 screened 3744 qual 0, nov13 screened 3744 qual 0, walked 0.
- RR-3 rsq flip/redeal top3/slot, 6 walks: best comb +3 (nov13 flip1, dUN 0, middle), nov15 best comb +2 (dUN 0, middle); all dUN 0, PASS 0.
- Total screened 14976 fixed-alt + 384 flip/redeal candidates; walked 16 variants; gate dUN>=1 / comb>=-3 / dFIT>=-5 / dDISC>=-3, robustness H1/H2>=-4 — no candidate gained UNSEEN.

Per-slot base carried: nov15 FIT 122/128 UN 15/20 DISC 81/87, nov13 FIT 115/126 UN 17/20 DISC 77/85, nov17 FIT 112/128 UN 20/20 DISC 79/87.

## All 12 months (20-symbol; Nov measured Round R, others carried labelled, not re-mined)
| Month | DISC % | UNSEEN % | 3-loss % | Ship85 | Status |
|---|---|---|---|---|---|
| Jan | 83.33 | 92.06 | 2.74 | YES | carried Round L |
| Feb | 81.67 | 90.00 | 5.12 | YES | carried Round M |
| Mar | 82.13 | 89.39 | 6.69 | YES | carried Round O |
| Apr | 81.48 | 89.39 | 9.43 | YES | carried |
| May | 81.42 | 88.89 | 7.28 | YES | carried Round O |
| Jun | 82.80 | 89.39 | 6.69 | YES | carried Round O |
| Jul | 81.77 | 85.51 | 16.27 | YES | carried Round P |
| Aug | 93.16 | 85.71 | 14.31 | YES | carried Round P |
| Sep | 82.32 | 87.88 | 9.43 | YES | carried Round B |
| Oct | 92.19 | 78.79 | 39.12 | NO 0/+5 | carried Round O |
| Nov | 91.51 | 86.67 | 11.36 | YES | measured Round R flat |
| Dec | 91.29 | 82.50 | 26.07 | NO 0/+2 | carried Round Q |

Ship85 **10/12** unchanged (Jan, Feb, Mar, Apr, May, Jun, Jul, Aug, Sep, Nov). Loss3<10 **7/12** unchanged (Jan, Feb, Mar, Apr, May, Jun, Sep); remaining Nov +1, Aug ~+2, Jul ~+3, Dec +5, Oct +6 UNSEEN wins for loss target. Pooled UNSEEN 686/788 87.06% unchanged.

## 6 tests only (1 fail + 4 ship + 1 loss-cluster; aggregate MC seed20261214, 200k paths, TP99/SL33 cost2.5)
1. Fail Test B overall-year 4-loss <15%: **FAIL** 17.50% unchanged (pooled UNSEEN 686/788).
2. Ship DISC≥80: **PASS** Nov 91.51% (floor 80% held, no sacrifice needed).
3. Ship UNSEEN≥85: **PASS** Nov 86.67% (Ship85 kept).
4. Ship Test A middle-overfit MC: **PASS** Nov 99.98% paths ≥70%, net>0 100%.
5. Ship month 4-loss <5%: **PASS** Nov 1.55%.
6. Loss-cluster 3-loss <10%: **FAIL** Nov 11.36% unchanged (+1 UNSEEN short); overall year 77.50%.

## Verification
- Fresh base reproduce exact 3/3 (nov15 FIT122/128 UN15/20 DISC81/87, nov13 FIT115/126 UN17/20 DISC77/85, nov17 FIT112/128 UN20/20 DISC79/87; drift 0, reproduce_match True all).
- Records built fresh nov15 FIT128/UN21, nov13 FIT126/UN21, removed_rows=0 (nov17 record deleted heavy — UNSEEN maxed, cannot gain).
- Compile base carried 3/3 (changed=False all slots, fresh-process verify chunk exact, no fielded candidates).
- Check-table fresh-walked: 39 events (nov15 7, nov13 16, nov17 16), mismatches [], dup3=0, dup2=0, removed picks 0.
- Pooled re-sum DISC 237/259 UNSEEN 52/60 FIT 349/382; HIGH fielded 0; entries/day unchanged (3 slots).

## Files (roundr-nov/)
- PICKS_RR_NOV.json `ebce87ae6d506a11786c649884c8721f`
- BEST_BASE_RR_NOV.json `294d875fcde0293b837f7944d1dc93f3`
- CHECK_TABLE_RR_NOV.json `1874a0cd08a4d60f6e8b42c5ac4beb95`
- SIX_TESTS_RR_NOV.json `ed19beb4090ea09bf5dd5fc057a627fc`
- work_nov/ROUNDS_RR_NOV.json `2801b8490410b6995edd2a1be3cd57bc`
- work_nov/rrnov_main.py `0ced30e5f3721ce7fbf9ed32080ca550`
- work_nov/overlays_rrq.py `76b4a16197a0cda17db256ca9ef87959`
- work_nov/overlays_rsq.py `2cd90797b7fd62a382c19ec784ea50bd`
- work_nov/six_tests_rr_nov.py `8ef65efa887611ad245c3aab00fbd423`
