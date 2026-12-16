# ROUND P LEG NOV FINAL — NOV ONLY, 20-SYMBOL, LOSS-CLUSTER 3 <10%, FLOOR DISC/UNSEEN >=80%, Ship85 KEEP — +1 UNSEEN, 3-LOSS STILL FAIL

Proxy/unvalidated. Nothing installed/pushed/deleted; crons/app/validation untouched. 0 live Twelve credits (stored M5 only, NO pickle).
Start Dec 15, 1:35 PM Yangon, finalized Dec 15, 2:11 PM Yangon (sequential leg only, max ~35 min, slight overrun from low free RAM + one service restart during record build; heavy work deleted).
Scenario: 20-symbol ROUND P leg Nov only (nov15 weakest first, then nov13, then nov17); base=Round O flat = NR1 final DISC 237/259 91.51% UNSEEN 51/60 85.00% 3-loss 15.52% FAIL (needs about UNSEEN +2/+3 for <10%), floor DISC/UNSEEN both >=80% (pooled DISC>=228/259, UNSEEN>=51/60 Ship85 keep), graded vs fresh reproduce, Nov FIT2020-2025 DISC<=2023 UNSEEN2026 same filed basis, TP50-<100 SL=TP/3 RR1:3, exits TP/SL only NO 48h cap adopted (48h-cap job input, no install), cost2.5 SL-first, dup3=0 + dup2=0 live-replay check, removed8 never candidate. Other months carried labelled not re-mined in this leg. Jul/Aug Round P flat, so pooled UNSEEN before this leg 685/788.
Method: cloned roundo-7months/work_nov into NEW roundp-3months/work_nov/ (Round O files untouched), base=NR1 final (R8 chain + NR1-21 jd91 nov15 piece), nov15 base record reused stored (same base), nov13/nov17 records built fresh (Round O cap had only nov15), (1) fresh refield of Round O walked-pass candidate `fixedalt:AUDCHF:opp:roq_sym_dir_roqm5sign1681_wday1` at SL30+SL33, (2) ONE new disjoint rpq_ family single-step (new m5 lags 1753/1763/1777/1787, h1 lags 607/613/617/619, disjoint Nov roq m5 1663/1681/1697/1709 h1 571/577/587/593, jd91, Jul rpq m5 1151/1163/1171/1181 h1 389/397/401/409, Aug rpq m5 1711/1723/1733/1741 h1 577/587/593/601; new binnings rpq_epx37/27, rpq_ret16s/pos/cur/qcur/risk/score/dom/doy/pent/qtr/dw/wom/late; 24 combos), ALL-20 fixed-alt RP-21 cap4 nov15 / cap4 nov13 / cap2 nov17 (3744 screened/slot, fixed-alt reached all 3 slots; Round O only nov15 reached) + flip/redeal RP-2 top3 nov13 (96 screened; nov15/nov17 flip/redeal deleted for cap, nov17 UNSEEN 20/20 cannot gain), heavy deleted (combo/pairs/ladder/revattack skipped), UNSEEN-first gate dUN>=1/comb>=-3/dFIT>=-5/dDISC>=-3 per slot (pooled DISC>=228/259 guaranteed), robustness H1/H2>=-4, HIGH never fielded, MIDDLE robustness PASS only, fresh base reproduce + fresh re-walk refield + fresh check-table + pooled re-sum. Proxy/unvalidated.

## Nov DISC/UNSEEN (20-symbol measured)
| Month | DISC base→final | UNSEEN base→final | Gain DISC/UN | 3-loss base→final | Ship85 |
|---|---|---|---|---|---|
| Nov | 237/259 91.51% → **237/259 91.51%** | 51/60 85.00% → **52/60 86.67%** | +0/+1 (needed 0/+2 to +3 approx for 3-loss<10; still +1 UNSEEN short) | 15.52% → **11.36% FAIL** | YES |

FIT 348/382 91.10% → 349/382 91.36%, combined gain +2, net +76.1. Fielded 1/3 slots (nov15). Ship85 Nov kept, floor kept. Other months carried labelled, not re-mined.

## Per-slot (fielded / walked)
- nov15 **CHANGED** FIT 121/128→122/128 UN 14/20→**15/20** DISC 81/87→81/87. Fielded `RP-21 fixedalt:AUDUSD:opp:rpq_sym_dir_rpqm5sign1763_wday1` TP99/SL33, dUN+1 dFIT+1 dDISC+0 comb+2 net+76.1, overfit=no (FIT wp +0.78, UN wp +5.00, gap -4.22), robustness PASS (H1+0/H2+1). Walked: refield 2 + RP-21 4 (screened 3744, qual 40), PASS 5/6 walks (all dUN+1; best comb+2 AUDUSD variants, tied `rpq_dir_rpq_score_rpq_dom1` also fresh-verified exact).
  - Round O candidate refield fresh: `fixedalt:AUDCHF:opp:roq_sym_dir_roqm5sign1681_wday1` SL33 comb+1 dUN+1 dDISC+0 pass=True overfit=no (SL30 comb-9 dUN-1 pass=False high) — refield PASS confirmed, but NOT final pick: rpq AUDUSD comb+2 same dUN+1 ranked above it at compile (single-step, not stacked).
- nov13 unchanged NR1 base FIT 115/126 UN 17/20 DISC 77/85. Fielded 0. RP-21 walked 0 screened 3744 qual 0; RP-2 flip/redeal walked 3 screened 93 PASS 0 (best `rpq_sym_dir_rpq_epx27_rpq_pent:flip1` comb+3 dFIT+3 dDISC+3 but dUN 0, middle, fails dUN>=1 gate).
- nov17 unchanged NR1 base FIT 112/128 UN 20/20 DISC 79/87. Fielded 0. RP-21 walked 0 screened 3744 qual 0 (UNSEEN maxed 20/20, no dUN>=1 qualifier).
- Total walked 9 (refield 2 + RP-21 4 + RP-2 3) vs Round O 1; fixed-alt screened all 3 slots.

## 6 tests only (1 fail + 4 ship + 1 loss-cluster)
1. Fail test — Test B overall-year 4-loss <15%: **FAIL** 18.10% → **17.50%** (pooled UNSEEN 685/788 → 686/788 87.06%).
2. Ship test DISC≥80: **PASS** Nov 91.51% (floor 80%, pooled 237/259 >= 228/259).
3. Ship test UNSEEN≥85: **PASS** Nov 86.67% (Ship85 kept).
4. Ship test Test A middle-overfit MC (≥70% win in ≥80% paths, net>0 ≥90%): **PASS** Nov 99.98% paths ≥70%, net>0 100.00%.
5. Ship test Test B month 4-loss <5%: **PASS** Nov 2.43% → 1.55%.
6. Loss-cluster 3-loss <10%: **FAIL** Nov 15.52% → **11.36%** (still +1 UNSEEN short, 53/60 needed approx); overall year 78.42% → **77.50%**.
Aggregate MC from filed w/n (no per-trade sequence), TP99/SL33 cost2.5, seed 20261214, 200k paths; raw in SIX_TESTS_RP_NOV.json.
Ship85 count: **10/12** (Jan, Feb, Mar, Apr, May, Jun, Jul, Aug, Sep, Nov; other months carried labelled, not re-mined in this leg). Remaining Dec +2, Oct +5; Nov wins to 3-loss<10 approx +1 more UNSEEN.

## Verification
- Reproduce NR1 base fresh exact 3/3 (nov15 FIT121/128 UN14/20 DISC81/87, nov13 FIT115/126 UN17/20 DISC77/85, nov17 FIT112/128 UN20/20 DISC79/87; drift 0), removed=0, dup3=0. Records: nov13 FIT126 UN21, nov17 FIT128 UN21 built fresh, removed_rows=0 (one service restart killed first nov17 record attempt; rerun completed).
- Fresh re-walk refield: Round O roq candidate PASS at SL33 (above); compile fresh-process re-walk exact=True passed=True for both top nov15 rpq candidates (comb+2 each), fielded 1; dup3 total 0, dup2 violations 0.
- Check-table fresh-walked (not carried): 39 events (nov15 7, nov13 16, nov17 16), mismatches [], removed picks 0, dup3 violations 0, dup2 violations 0.
- Pooled re-sum: DISC 237/259 UNSEEN 52/60 FIT 349/382 (DISC +0 UN +1 vs base; floors DISC>=228/259 UNSEEN>=51/60 PASS); HIGH overfit fielded 0; TP99/SL33 fielded, base TP90/99 RR1:3 all slots (50–<100).

## Files + md5s (roundp-3months/)
- PICKS_RP_NOV.json 4c6c0a28cbba5323b79d4dd4b3f6f8b1
- BEST_BASE_RP_NOV.json 1d966665697f21a7f12a342fa2f6cd10
- CHECK_TABLE_RP_NOV.json 57b6f8136572e5b320b91ed173995dfd
- SIX_TESTS_RP_NOV.json bfd5502734ea42ff71377ac6c52b2576
- work_nov/ROUNDS_RP_NOV.json 4b595ca1f14e354e33930a72336f1fbc
- work_nov/rpnov_main.py c17462a810ee23d9fa8bdd0a47099a00
- work_nov/overlays_rpq.py 37960e9c7851e63100a9f4c39900ce2f
- work_nov/six_tests_rp_nov.py 007f8b39f70db8f9dd2a11730732e954
dup2 (2-day live-replay check) violations 0.
