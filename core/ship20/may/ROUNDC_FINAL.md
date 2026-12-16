# ROUND C FINAL — MAY ONLY, 20-SYMBOL, DISC80 / UNSEEN85 ✅ SHIP85

Dec 15, 2:09 AM–2:23 AM Yangon (sequential, inside max 2 hours). Proxy/unvalidated, stored M5 only, 0 live Twelve credits, nothing installed/pushed/deleted.
Scenario: 20 broker symbols (removed 8 never candidate), base = R20 May final 80.33/82.54 (Round A May flat), new disjoint rcq_ family (lags 719/2027/3109/5471/1277/3821/509/1361/2861/1621/701/461, decile edges on R20 FIT), UNSEEN-first, DISC sacrifice only pooled >80% (base 147/183 = floor, so pooled dDISC>=0; none needed, DISC rose), TP50–<100 SL=TP/3 RR1:3, HIGH overfit never fielded, MIDDLE robustness PASS only, dup3=0 per-slot + 2-day live-replay check table before final. Filed basis same as base (May FIT2021–2025, UNSEEN2026, DISC2021–2023; 48h-cap job input, no install).

| Month | DISC base→final | UNSEEN base→final | Gain DISC/UN | Wins to DISC80/UN85 | Ship85 |
|---|---|---|---|---|---|
| May | 147/183 80.33% → **149/183 81.42%** | 52/63 82.54% → **54/63 85.71%** | +2/+2 | 0/0 | **YES** |

Fielded 2/3, both TP99/SL33, overfit **no**, robustness PASS:
- may00 fixedalt GBPUSD/opp `rcq_ret2027=5&xx_mom276=1`: DISC 42→43/51, UNSEEN 19→20/21, FIT +1.13pp / UNSEEN +4.76pp, gap −3.63pp, H1 +1 H2 0.
- may16 fixedalt EURCHF/opp `rcq_pos1621=1&eee_mom408=0`: DISC 52→53/66, UNSEEN 13→14/21, FIT +0.90pp / UNSEEN +4.77pp, gap −3.87pp, H1 0 H2 +1.
- may18 unchanged carried (screen qual flip 0; not walked, ship already met by may00+may16).
Screen: may16 tried 973,578 qual 3,841, alt tried 19,345,200 qual 194,189, walked 8 PASS 8 (exact dUN +1, screen +2 overstated); may00 tried 989,838 qual 631, alt 19,670,400/27,145, walked 8 PASS 5; may18 tried 1,002,178 qual 0, alt 19,917,200/15,867.
Ship85 count update: May joins Jan, Feb, Apr, Jun, Jul, Sep, Nov → **8/12** (other months carried labelled from Round B, not re-mined). Remaining Aug/Dec +2, Mar +4, Oct +5.

## 6 tests only (1 fail + 4 ship + 1 loss-cluster)
1. Fail test — Test B overall-year 4-loss <15%: **FAIL** 33.88% (Round B) → **31.68%** (improved; pooled UNSEEN 664→666/788 84.52%).
2. Ship test DISC≥80: **PASS** May 81.42% (12/12 carried).
3. Ship test UNSEEN≥85: **PASS** May 85.71% (8/12).
4. Ship test Test A middle-overfit MC (≥70% win in ≥80% paths, net>0 ≥90%): **PASS** May 99.90% paths ≥70%, net>0 100%.
5. Ship test Test B month 4-loss <5%: **PASS** May 4.49% → **2.17%**.
6. Loss-cluster 3-loss next-year P(at least one run): May 23.83% → **14.39%**; overall year 92.31% → **91.64%**.
Aggregate MC from filed w/n (no per-trade sequence), TP99/SL33 cost2.5, seed 20261214, 200k paths; raw in SIX_TESTS_RC_MAY.json.

## Verification
- Base reproduce: stored Round A fresh-exact reproduce reused (drift 0, 3/3); fielded refield fresh re-walk match=True both slots.
- Check-table: 373 events, 28 threeday triggers, mismatches [], per-slot dup3=0 dup2=0, removed8=0; pooled cross-slot repeats 67 (base) → 63 (final), improved.
- HIGH fielded 0; entries/day unchanged (3 slots); TP99/SL33 RR1:3.

## Files (roundc-may/)
- PICKS_RC_MAY.json md5 `a0c5ddaca999b7efdb1f4faba7184f09`
- BEST_BASE_RC_MAY.json md5 `6208ecff3b67205c74276fbce34b787d`
- CHECK_TABLE_RC_MAY.json md5 `01ad3b982c18e8aeef5d3de4ef130357`
- SIX_TESTS_RC_MAY.json md5 `185bc5dd7b92e1bd779e68a9acb25fd1`
- work/rcmay_main.py, work/assemble_rc.py, work/VERIFY_RCMAY_*.json, logs
