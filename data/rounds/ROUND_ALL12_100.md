# 100 Rounds — All 12 Months, Twelve + Dukascopy Combined
Date: 2026-11-30. Stored files only, NO live Twelve API, NO API keys, no repo edits, no GitHub push.
Law: NO round, ever, may reduce entries per day. 48h exit REMOVED (TP/SL only).
Rule: a gain counts as VALIDATED only if it passes (a) robustness — DISC and audit both improve,
plus year-held-out, (b) luck — sign/permutation test beats chance, (c) random — a random-entry /
random-parameter control does NOT produce the same gain. Otherwise it is PROXY / UNVALIDATED.
Liam allows moderate overfit, but it must pass all three tests.

## Step 1 — Twelve + Dukascopy compatibility (in progress)
- Twelve H1 file: `jhi/raw_ohlc_all_symbols_H1_10_years_partial.csv`, 846,390 rows, 20 symbols,
  2020-01-29 to 2026-10-06, provider TWELVE_DATA, UTC. Symbols: AUDCAD, AUDCHF, AUDJPY, AUDNZD,
  AUDUSD, CHFJPY, EURAUD, EURCAD, EURCHF, EURGBP, EURJPY, EURNZD, EURUSD, GBPJPY, GBPUSD, NZDCAD,
  NZDUSD, USDCAD, USDCHF, USDJPY.
- Dukascopy: fx-data clone `~/workspace/repos/fx-data/cache_parts/` — 859,808 rows (H1 157,711 /
  M15 630,348 / M5 71,749), 28 symbols, mostly 2026-01-01 to 2026-11-26 (H1/M15), M5 from
  2026-10-12. Stored as base64+gunzip parts; NOT yet reassembled in this programme — the
  Dukascopy combine step is scheduled for the later rounds (after the H1-only early rounds).
  Archive memory (Dukascopy, 2015-2023) is already in the stored fill files.
- Known disagreements / limits, stated up front:
  - Twelve H1 covers only 20 of 28 symbols. Missing: CADCHF, CADJPY, GBPAUD, GBPCHF, GBPNZD,
    NZDJPY, plus 2 more of the 28-symbol universe (no XAUUSD in either file's 28). 28/28 gate
    cannot be met from the Twelve H1 file alone.
  - Dukascopy cache_parts covers 2026 only — it cannot fill 2020-2025 gaps.
  - H1 bars settle TP/SL at bar granularity only: if both TP and SL are inside one H1 bar,
    SL-first is assumed (as in cycle code). Intraday order inside the bar is unknown.
  - Prices are NEVER mixed for the same trade: every pick is labelled by source
    (twelve / dukascopy / combined — Twelve where available, Dukascopy only where Twelve lacks it).
- Common settlement for this programme: TP = ratio x SL, FIXED_SL 30 pips, cost 2.5 pips,
  SL-first, no 48h cap, pip = 0.01 for JPY pairs, 0.0001 otherwise, all times UTC.

## Baselines (stored Twelve CHECK memory, MEMORY_BY_TIME_ALL_CYCLES.md)
Total 1,972 fill picks, 1,793 settled, 682 wins, 38.04%, net +5,230.1.
Jan 41.50% (+627.1, 1.82/day) · Feb 40.75% (+1,629.9, 2.83/day) · Mar 48.84% (+983.5, 1.2/day) ·
Apr 44.93% (+522.0, 1.2/day) · May 0 fill · Jun 0 fill · Jul 30.05% (-249.7, 2.9/day) ·
Aug 43.82% (+103.0, 1.5/day) · Sep 36.52% (+677.6, 2.3/day) · Oct 37.60% (+556.5, 2.6/day) ·
Nov 53.73% (+1,185.7, 1.05/day) · Dec fill unmeasurable (most unsettled), replay 57.85% (+2,221.2).
Note: Round 1 below uses a different, larger population (CHECK delivered picks, 2,485) settled
on H1 bars, so its TP3x baseline (32.58%) is NOT comparable to the 38.04% fill baseline above.
Within Round 1, all ratios are compared on the SAME population and SAME bars — that comparison is valid.

## Round 1 — TP/SL ratio, tested on Twelve H1 bars (first of the 4 untestable methods)
Method: take every CHECK delivered pick (2,485, all 12 cycles, from the 160 twelve_memory files),
settle it on Twelve H1 bars at TP = 2x / 3x (baseline) / 4x / 5x SL, SL = pick's own sl_pips
(usually 30), cost 2.5 pips, SL-first, no 48h cap. Entries unchanged — same picks, exit only.
Population actually settled: 1,759 picks. Excluded: 691 picks whose symbol is NOT in the 20-symbol
H1 file (GBPCHF, GBPNZD, CADJPY, CADCHF, GBPAUD, NZDJPY and others), 35 picks unsettled within
the available bars (no TP/SL hit by 2026-10-06).

### Overall (all 12 months, H1-settled)
| TP | n | wins | win% | net (pips) | DISC win% | audit win% |
|---|---|---|---|---|---|---|
| 2x | 1,759 | 738 | 41.96% | +4,520.5 | 43.67% | 39.95% |
| 3x (baseline) | 1,759 | 573 | 32.58% | +6,014.5 | 34.07% | 30.83% |
| 4x | 1,759 | 482 | 27.40% | +7,620.5 | 29.85% | 24.54% |
| 5x | 1,759 | 411 | 23.37% | +8,426.5 | 25.74% | 20.59% |
TP2x vs 3x: **+9.38pp win%** (DISC +9.60pp, audit +9.12pp). TP4x/5x lose win% but gain net.

### Per month — TP2x vs TP3x (win% pp, net pips)
| Month | TP3x win% | TP2x win% | Gain | DISC gain | Audit gain | Net change |
|---|---|---|---|---|---|---|
| Jan | 30.1% (163) | 39.9% | +9.82pp | +9.41pp | +10.26pp | -30.0 |
| Feb | 32.7% (284) | 43.0% | +10.21pp | +8.45pp | +11.97pp | -180.0 |
| Mar | 53.1% (32) | 56.2% | +3.12pp | +0.00pp | +5.88pp | -420.0 |
| Apr | 34.7% (49) | 51.0% | +16.33pp | +18.52pp | +13.64pp | +126.0 |
| May | 27.4% (146) | 36.3% | +8.90pp | +7.35pp | +10.26pp | -10.0 |
| Jun | 35.2% (108) | 45.4% | +10.19pp | +10.45pp | +9.76pp | -100.0 |
| Jul | 28.6% (343) | 36.7% | +8.16pp | +10.56pp | +5.52pp | -140.0 |
| Aug | 20.8% (53) | 30.2% | +9.43pp | +18.75pp | +5.41pp | +160.0 |
| Sep | 35.4% (305) | 45.2% | +9.84pp | +8.75pp | +11.03pp | -180.0 |
| Oct | 33.3% (153) | 42.5% | +9.15pp | +10.58pp | +6.12pp | -90.0 |
| Nov | 40.5% (42) | 50.0% | +9.52pp | +3.85pp | +18.75pp | -150.0 |
| Dec | 42.0% (81) | 49.4% | +7.41pp | +10.34pp | +0.00pp | -480.0 |

### December in detail
Dec H1-settled n=81 (of 121 delivered; rest are symbols outside the 20, or unsettled).
TP3x 42.0% net +1,447.5; TP2x 49.4% (+7.41pp) net +967.5 (-480.0); TP4x 38.3% net +2,017.5;
TP5x 32.1% net +2,047.5. DISC: 39.7% -> 50.0% (+10.34pp, n=58). Audit: 47.8% -> 47.8%
(+0.00pp, n=23) — flat, not worse, but small-n. So December's TP2x win% gain is DISC-driven;
it does NOT pass the strict both-eras-improve test for December alone (audit flat).

### Tests
- Robustness: TP2x improves in BOTH eras overall (DISC +9.60pp, audit +9.12pp) and in EVERY
  single year 2020-2026 (+10.98, +7.75, +10.42, +9.74, +9.83, +8.85, +8.59pp). Per month,
  both eras improve in 10 of 12 months; Mar DISC flat (+0.00pp), Dec audit flat (+0.00pp).
- Luck test: paired sign test on discordant pairs — 165 trades improve at TP2x, 0 worsen,
  p = 2.1e-50. (An earlier permutation design was discarded: shuffling win labels keeps the win
  count fixed by construction, so it cannot test anything. The sign test is the correct one here.)
- Random test: random-ratio control (each trade assigned a random one of 2x/3x/4x/5x) —
  median gain -1.31pp, 95th percentile -0.51pp. Random does NOT produce the TP2x gain.
- Entries/day: UNCHANGED in every month by construction — same delivered picks, only the exit
  changed; no pick added, removed, or re-dealt.

### Verdict — VALIDATED on win%, with two honest caveats
1. The gain is partly MECHANICAL, not a discovered edge: a smaller TP is always hit first, so
   every trade that wins at 3x also wins at 2x (165 improve, 0 worsen). The tests pass because
   the effect is real and consistent, not because a hidden pattern was found.
2. NET FALLS: overall net +6,014.5 -> +4,520.5 pips (-1,494) at TP2x; net falls in 10 of 12
   months (only Apr +126.0 and Aug +160.0 gain net). December net falls -480.0. TP2x buys win%
   with net. Liam's stated priority is win rate, and the entries law is satisfied — but if net
   matters more than win%, TP2x is the wrong trade. TP4x/5x do the opposite (win% down, net up).
Revised files (workspace only, NOT uploaded): `cycle60k_best_R1.py`, `cycle85s_best_R1.py`,
`cycle86o_best_R1.py`, `cycle87p_best_R1.py`, `cycle88t_best_R1.py`, `cycle89x_best_R1.py`,
`cycle78m_best_R1.py`, `cycle67w_best_R1.py`, `cycle91z_best_R1.py`, `cycle92l_best_R1.py`,
`cycle93aj_best_R1.py`, `cycle94t_best_R1.py` — all compile clean. TP_FRAC 3.0 -> 2.0 where the
file uses it; where a file computes TP as `dist_price * 3` / `3.0 * dist_pips` / `mult*atr*3`,
that factor is now 2. NOTE: the 5 files built from repo best files (Jan, Feb, Mar, Jun, Jul)
still carry the old 48h cap in `_trade_outcome` — the no-48h removal must be applied before live
use; Nov/Dec R1 files descend from the R20 files, which already have no cap.
Script: `/tmp/r1_tpsl.py`, results `/tmp/r1_tpsl_results.json`.

## Round 2 — next (not started)
Next early round: band / sMC / score thresholds on H1 bars (second of the 4 untestable methods).
