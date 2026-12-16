# ROUND 8 — 20-SYMBOL — JUNE leg FINAL

Proxy/unvalidated. No install/push/delete/crons/app/validation. June only (jun01/jun15/jun18); other months carried labelled, not re-mined here; Aug/Nov leg parallel, untouched. Ship target DISC + UNSEEN both 80% (DISC priority, UNSEEN sacrifice allowed while pooled Jun UNSEEN >80%).

Base = R4 Jun final chain exact-wrap reproduced fresh first (removed 8 never candidate). Candidate = R4 Jun final + ONE new disjoint r8q_ cell single-step (octile binning, new lags, edges mined on R4-final Jun records, cell must contain an r8q_ term; flip + ALL-20 fixed-alt fill), TP dynamic 51–99 ladder SL=TP/3 RR 1:3, FIT 2021–2025, UNSEEN 2026, DISC 2021–2023, 48h-cap job input no install, 3-day check table dup3=0. Gate: DISC-first dDISC>=+1 / comb>=-4 / UNSEEN per slot >=17/22 / pooled Jun UNSEEN >=53/66, OR balanced comb>=+2 / dFIT>=0 / dUN>=0; DISC gain ranking first, then combined. Adapted robustness H1>=0, H2>=0, UN floor; HIGH-overfit never fielded, MIDDLE only robustness PASS.

## June DISC / UNSEEN (20-symbol) vs R4 + wins to 80/80

| | FIT | UNSEEN | DISC | Combined | Net |
|---|---|---|---|---|---|
| R4 filed Jun final | 227/300 75.67% | 56/66 84.85% | 143/186 76.88% | 283/366 77.32% | +10721.7 |
| R4 fresh-walk base | 227/300 75.67% | 56/66 84.85% | 143/186 76.88% | 283/366 77.32% | +10721.7 |
| R8 Jun final | 236/300 78.67% | 57/66 86.36% | 153/186 82.26% | 293/366 80.05% | +11627.4 |

Gains vs fresh R4 base: DISC +10, FIT +9, UNSEEN +1, combined +10 wins, net +905.7. Fielded 3/3. Overfit fielded: middle 2, no 1.

| Month | Base DISC | Base UNSEEN | Final DISC | Final UNSEEN | Wins to 80 DISC | Wins to 80 UNSEEN | Wins to 85 DISC/UNSEEN | Ship 80/80 |
|---|---|---|---|---|---|---|---|---|
| Jun | 143/186 76.88% | 56/66 84.85% | 153/186 82.26% | 57/66 86.36% | 0 | 0 | 6 / 0 | YES |

## Per-slot final

| Slot | Base DISC | Base UNSEEN | Final FIT | Final UNSEEN | Final DISC | Final comb | dDISC/dFIT/dUN/comb | TP/SL | Fielded variant (new cell) | Overfit |
|---|---|---|---|---|---|---|---|---|---|---|
| jun01 | 40/54 74.07% | 19/22 86.36% | 68/86 79.07% | 19/22 86.36% | 43/54 79.63% | 87/108 80.56% | +3/+3/+0/+3 | 99/33 | fixedalt4_sl33 (r8q_ret311=0&oo_rng36=4 alt=AUDJPY/opp) | middle |
| jun15 | 55/66 83.33% | 19/22 86.36% | 93/107 86.92% | 20/22 90.91% | 59/66 89.39% | 113/129 87.60% | +4/+3/+1/+4 | 99/33 | fixedalt1_sl33 (r8q_pos743=7&lll_h1ret312=3 alt=EURGBP/opp) | no |
| jun18 | 48/66 72.73% | 18/22 81.82% | 75/107 70.09% | 18/22 81.82% | 51/66 77.27% | 93/129 72.09% | +3/+3/+0/+3 | 99/33 | fixedalt4_sl33 (r8q_rng523=7&qqq_h1mom425=1 alt=CHFJPY/same) | middle |

Mining per slot: jun01 tried 797346 qual 5750 alt_tried 15818400 alt_qual 247001 walked 14 PASS 12; jun15 tried 816396 qual 2874 alt_tried 16199400 alt_qual 190995 walked 10 PASS 10; jun18 tried 778078 qual 6436 alt_tried 15433040 alt_qual 447186 walked 14 PASS 11.

## Verification

- Fresh R4 Jun base reproduce exact vs R4 fielded walks: 3/3 (jun01=True, jun15=True, jun18=True). Drift fresh-minus-filed: none.
- Fresh re-walk refield match (fielded): jun01=True, jun15=True, jun18=True; dup3 total 0.
- Check-table triggers (final walks): 39; trigger-count assert PASS (== sum final_per_year triggers per slot/year/pooled). dup3=0.
- Removed 8 in final walks: none (366 trades, 20 symbols only, asserted in assemble). Fielded cells all contain an r8q_ term; UNSEEN per fielded slot >=17/22, pooled Jun UNSEEN 57/66 86.36% (>80%).
- Stored M5 only, 0 live credits. RAM law: sequential small chunks, allowed-20 bars only, Aug/Nov leg parallel untouched.

## Speed / wall

- Start 12:29 AM Yangon, finish 12:40 AM Yangon (Dec 14, 2026).

## Files + md5s

- PICKS_R8_JUN.json md5 e20dbf3c792aeec598e79d6d6be6795b
- BEST_BASE_R8_JUN.json md5 f44bdf8886dfe1e06b505872560342e0
- CHECK_TABLE_R8_JUN.json md5 8e2434607285a1b57cd79fcac85d4459
- work_jun/r8jun_main.py md5 01c968ce0c92e6dd871ff71d1195e95f
- work_jun/r8jun_assemble.py md5 ca5f55d572d00d49a1a981deee54d7d9
