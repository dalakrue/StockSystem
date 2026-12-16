# ROUND D FINAL — AUG ONLY, 20-SYMBOL, DISC80 / UNSEEN85

Dec 15, 2:23 AM–3:36 AM Yangon (sequential, inside max 2 hours). Proxy/unvalidated, stored M5 only, 0 live Twelve credits, nothing installed/pushed/deleted.
Scenario: 20 broker symbols (removed 8 never candidate), base = New Round 1 Aug final 92.11/82.54, new disjoint jd77 family (24 new feature combos on jd99 feature machinery), UNSEEN-first, DISC sacrifice allowed pooled >80% (none needed, DISC rose), TP50–<100 SL=TP/3 RR1:3, HIGH overfit never fielded, MIDDLE robustness PASS only, dup3=0 + 2-day live-replay check table before final. Filed basis same as base (Aug FIT2021–2025, UNSEEN2026, DISC2021–2023; 48h-cap job input, no install).

| Month | DISC base→final | UNSEEN base→final | Gain DISC/UN | Wins to DISC80/UN85 | Ship85 |
|---|---|---|---|---|---|
| Aug | 175/190 92.11% → **177/190 93.16%** | 52/63 82.54% → **53/63 84.13%** | +2/+1 | 0/1 | NO |

Fielded 2/3, both TP99/SL33, robustness PASS:
- aug16 RD-25 fixedalt EURGBP/same `jd77_qcur99_dir_wday_moon991`: DISC 63→65/68, UNSEEN 18/21 unchanged, overfit middle (FIT +1.80pp / UNSEEN +0.00pp, gap 1.80pp), net +148.0.
- aug17 RD-34 revattack `jd77_dir_qtr99_wday_moon99:flip1`: DISC 60/68 unchanged, UNSEEN 18→19/21, overfit no (FIT +0.00pp / UNSEEN +4.76pp, gap −4.76pp).
- aug01 unchanged carried (best walked comb +1, UNSEEN gain 0; fixed-alt screen qual 177, screen dUNSEEN max 0).
Mining: 20 sub-rounds RD-20/21/22/2/13/23/25/33/26/34/7/8/35/36/37/38/18/17/41/42, walked 162 variants sequential; aug17 second UNSEEN piece (RD-37) and combo/pairs (RD-17/18) hit the same UNSEEN win, no second UNSEEN gain found — thinning. TP ladder RD-31 deleted heavy (UNSEEN +0 all rungs walked).
Ship85 count unchanged **8/12** (Jan, Feb, Apr, Jun, Jul, Sep, Nov, May; other months carried labelled, not re-mined). Remaining Aug +1, Dec +2, Mar +4, Oct +5.

## 6 tests only (1 fail + 4 ship + 1 loss-cluster)
1. Fail test — Test B overall-year 4-loss <15%: **FAIL** 31.68% (Round C) → **30.86%** (improved; pooled UNSEEN 666→667/788 84.64%).
2. Ship test DISC≥80: **PASS** Aug 93.16% (12/12 carried).
3. Ship test UNSEEN≥85: **FAIL** Aug 84.13%, +1 win short (8/12).
4. Ship test Test A middle-overfit MC (≥70% win in ≥80% paths, net>0 ≥90%): **PASS** Aug 99.65% paths ≥70%, net>0 100%.
5. Ship test Test B month 4-loss <5%: **PASS** Aug 4.49% → **3.23%**.
6. Loss-cluster 3-loss next-year P(at least one run): Aug 23.83% → **18.96%**; overall year 91.64% → **91.15%**.
Aggregate MC from filed w/n (no per-trade sequence), TP99/SL33 cost2.5, seed 20261214, 200k paths; raw in SIX_TESTS_RD_AUG.json.

## Verification
- Base reproduce fresh exact 3/3 (aug01 83/89 UN16/21, aug16 103/111 UN18/21, aug17 95/111 UN18/21; drift 0).
- Compile fresh re-walk exact=True, passed=True both fielded slots.
- Check-table: 61 events, mismatches [], dup3=0, removed8=0.
- HIGH fielded 0; entries/day unchanged (3 slots); TP99/SL33 RR1:3.

## Files (roundd-aug/)
- PICKS_RD_AUG.json md5 `667bdfcbc54051a84d55d7d2eebb29ca`
- BEST_BASE_RD_AUG.json md5 `e8fd80bda2969eaf495501e75fc79b78`
- CHECK_TABLE_RD_AUG.json md5 `58b57251917bd7b2e524a235a691d9e3`
- SIX_TESTS_RD_AUG.json md5 `66d1451edeeac277ecb9d7a2b8f71403`
- ROUNDS_RD_AUG.json md5 `efcafe26dc050a3711d28545236fb7fe`
- work/rd_main.py, work/overlays_jd99.py, logs
