# ROUND 10 — 20-SYMBOL — APRIL leg FINAL

Proxy/unvalidated. No install/push/delete/crons/app/validation. April only (apr16/apr17/apr18); other months carried labelled, not re-mined here; Oct/Feb legs parallel, untouched. Ship target DISC + UNSEEN both 80% (DISC priority, UNSEEN sacrifice allowed while pooled Apr UNSEEN >80%).

Base = R9 Apr final chain exact-wrap reproduced fresh first (removed 8 never candidate). Candidate = R9 Apr final + ONE new disjoint r10q_ cell single-step (decile binning, new lags, edges mined on R9-final Apr records, cell must contain an r10q_ term; flip + ALL-20 fixed-alt fill), TP dynamic 51–99 ladder SL=TP/3 RR 1:3, FIT 2021–2025, UNSEEN 2026, DISC 2021–2023, 48h-cap job input no install, 3-day check table dup3=0. Gate: DISC-first dDISC>=+1 / comb>=-4 / UNSEEN per slot >=17/22 / pooled Apr UNSEEN >=53/66, OR balanced comb>=+2 / dFIT>=0 / dUN>=0; DISC gain ranking first, then combined. Adapted robustness H1>=0, H2>=0, UN floor; HIGH-overfit never fielded, MIDDLE only robustness PASS.

## April DISC / UNSEEN (20-symbol) vs R9 + wins to 80/80

| | FIT | UNSEEN | DISC | Combined | Net |
|---|---|---|---|---|---|
| R9 filed Apr final | 245/321 76.32% | 59/66 89.39% | 154/189 81.48% | 304/387 78.55% | +12234.2 |
| R9 fresh-walk base | 245/321 76.32% | 59/66 89.39% | 154/189 81.48% | 304/387 78.55% | +12234.2 |
| R10 Apr final | 252/321 78.50% | 60/66 90.91% | 159/189 84.13% | 312/387 80.62% | +12941.3 |

Gains vs fresh R9 base: DISC +5, FIT +7, UNSEEN +1, combined +8 wins, net +707.1. Fielded 3/3. Overfit fielded: middle 2, no 1.

| Month | Base DISC | Base UNSEEN | Final DISC | Final UNSEEN | Wins to 80 DISC | Wins to 80 UNSEEN | Wins to 85 DISC/UNSEEN | Ship 80/80 |
|---|---|---|---|---|---|---|---|---|
| Apr | 154/189 81.48% | 59/66 89.39% | 159/189 84.13% | 60/66 90.91% | 0 | 0 | 2 / 0 | YES |

## Per-slot final

| Slot | Base DISC | Base UNSEEN | Final FIT | Final UNSEEN | Final DISC | Final comb | dDISC/dFIT/dUN/comb | TP/SL | Fielded variant (new cell) | Overfit |
|---|---|---|---|---|---|---|---|---|---|---|
| apr16 | 52/63 82.54% | 19/22 86.36% | 85/107 79.44% | 19/22 86.36% | 53/63 84.13% | 104/129 80.62% | +1/+3/+0/+3 | 99/33 | fixedalt24_sl33 (z1q_wom3=3&nn_vol12=2 alt=EURUSD/opp) | middle |
| apr17 | 55/63 87.30% | 20/22 90.91% | 90/107 84.11% | 21/22 95.45% | 56/63 88.89% | 111/129 86.05% | +1/+1/+1/+2 | 99/33 | fixedalt6_sl33 (z1q_wdmod4=3&ccc_ret36=4 alt=NZDCAD/same) | no |
| apr18 | 47/63 74.60% | 20/22 90.91% | 77/107 71.96% | 20/22 90.91% | 50/63 79.37% | 97/129 75.19% | +3/+3/+0/+3 | 99/33 | fixedalt1_sl33 (z1q_dommod4=3&jjj_ret420=4 alt=EURCHF/opp) | middle |

Mining per slot: apr16 tried 844551 qual 7202 alt_tried 16758720 alt_qual 212547 walked 24 PASS 6; apr17 tried 864945 qual 2979 alt_tried 17166600 alt_qual 143392 walked 8 PASS 8; apr18 tried 864675 qual 11480 alt_tried 17161200 alt_qual 335484 walked 8 PASS 5.

## Ship verdict: YES — Apr DISC and UNSEEN both over 80%
Apr DISC 159/189 84.13% (wins to 80: 0), UNSEEN 60/66 90.91% (wins to 80: 0, pooled >80% kept).

## Verification

- Fresh R9 Apr base reproduce exact vs R9 fielded walks: 3/3 (apr16=True, apr17=True, apr18=True). Drift fresh-minus-filed: none.
- Fresh re-walk refield match (fielded): apr16=True, apr17=True, apr18=True; dup3 total 0.
- Check-table triggers (final walks): 27; trigger-count assert PASS (== sum final_per_year triggers per slot/year/pooled). dup3=0.
- Removed 8 in final walks: none (387 trades, 20 symbols only, asserted in assemble). Fielded cells all contain an r10q_ term; UNSEEN per fielded slot >=17/22, pooled Apr UNSEEN 60/66 90.91% (>80%).
- Stored M5 only, 0 live credits. RAM law: sequential small chunks, mmap exact f64 bars (28-symbol bars for cross-symbol features like R9 — walk/candidates 20 only, removed 8 never candidate), Oct/Feb legs parallel untouched.

## Speed / wall

- Start 11:08 AM Yangon, finish see file mtime Yangon (Dec 14, 2026).

## Files + md5s

- PICKS_Z1_APR.json md5 4685d8324c1df5c6041a2e16b21fa4bb
- BEST_BASE_Z1_APR.json md5 1b775c5c0a3dd377336189ea3fb2706a
- CHECK_TABLE_Z1_APR.json md5 998b9430df9e05ced6c01aff8280f0d9
- work_apr/r10apr_main.py md5 5e3c69b76e8780943d915a38e4840372
- work_apr/r10apr_assemble.py md5 b01b8b0768ef06e1d0238662322bc327
