# Raw OHLC fill — 3 entries/day (FINAL, Dec 1 2026 run)

**Status: 1058 of 1,097 unfillable slots filled from raw OHLC (1058 against the target list, 0 calendar-only extras). 43 slots still unfillable.**

## Method (this run)

- Git/local reuse first: 19 symbols x 84 months of Twelve M5 already saved locally in `twelve_raw_m5/` (identical to what GitHub holds as base64 parts); GitHub held nothing beyond the local files for the 9 missing symbols, so no API saving there.
- Live Twelve API keys 2, 3, 4, 5, 6, 8, 9 only (1 and 7 are 401 invalid). M5 only, 2 calls per symbol-month (1st-16th, 16th-1st), 1 credit per call, 8 credits/key/min respected by round-robin + 1.5s global throttle (added mid-run after 3x per-minute 429s from burst retries).
- Every M5 bar saved to `twelve_raw_m5/<SYMBOL>_<YYYY-MM>.csv.gz` immediately, before any filling. M15 = 3xM5, H1 = 12xM5 (open first, high max, low min, close last); a derived bar is emitted only when all its M5 bars are present. Derivation verified exact vs live Twelve M15/H1 (AUDCAD 2023-08-01..03: 288/288 M15, 72/72 H1).
- Filler choice identical to the earlier live build: the cycle's own `_slot_rows` re-walk, FillState validation, second-best admitted row else best non-admitted row by entry-condition value (never by realized net). Settlement as in cycle code `_trade_outcome`, SL-first, TP=3xSL, cost 2.5 pips. Net label `twelve_raw_ohlc_live`.
- Feb, Oct, Dec were already at 3.00/day and were NOT redone. The 6 Aug months were re-attempted (retry-only) for their 26 `no_rows` slots; all other Aug picks kept as-is.

## Totals

- Baseline Twelve check fill: 1,972 picks, 1,793 settled, 682 wins, 38.04%, net +5,230.1
- Stored fillers: 1,960 (634 precheck + 1,326 archive)
- Raw-OHLC fillers this run + earlier: 1058 picks, 1058 settled, 343 wins, 32.42% of settled, net -3690.2
- Combined: 4990 picks on 1669 processed days, 2.99/day, 4597 settled, 1475 wins, 32.09%, net -6591.7
- Still unfillable: 43 failed hours, all reason no_rows. Date-level: 39 dates remain below 3 picks/day, short by 39 pick(s) in total (each short date has exactly 2 picks — the missing one is the Monday 00:00/01:00 slot). The other 4 failed hours sit on dates that reached 3/day through another hour.

## Why the remaining slots cannot be filled from Twelve data

- 42 of the 43 failed hours are Monday 00:00/01:00 checks. Twelve's M5 week opens late on Mondays in 2020-2025 data (first bar 07:00 in 2022-2023, 09:00 in 2024-2025), so there is no entry bar at 00:45/23:45 and the cycle's `_slot_rows` returns no rows. The live build hit the same wall, and the saved-M5 re-walk confirms it. In 2026 data the week opens at 00:00, so 2026 Monday early slots fill normally.
- 1 of the 43 is 2026-11-09 15:00 (cycle93aj): full bars exist, but no symbol's band position was inside the entry band that hour, so no candidate row was produced.
- No other source is used: the app is Twelve-only by Liam's order (Dukascopy fallback removed), so these slots stay unfilled rather than being filled from a different feed.

## Per-cycle final

| cycle | picks | days | entries/day | settled | wins | win% | net | raw fillers | still unfillable |
|---|---|---|---|---|---|---|---|---|---|
| cycle60k | 384 | 128 | 3.00 | 371 | 105 | 28.30 | -2599.1 | 60 | 0 |
| cycle67w | 416 | 146 | 2.85 | 416 | 160 | 38.46 | -1844.4 | 327 | 26 |
| cycle78m | 450 | 147 | 3.06 | 432 | 132 | 30.56 | -169.7 | 8 | 0 |
| cycle85s | 357 | 119 | 3.00 | 337 | 135 | 40.06 | +1496.2 | 0 | 0 |
| cycle86o | 390 | 130 | 3.00 | 382 | 85 | 22.25 | -3571.6 | 75 | 0 |
| cycle87p | 411 | 137 | 3.00 | 400 | 150 | 37.50 | +1706.8 | 86 | 0 |
| cycle88t | 449 | 150 | 2.99 | 420 | 91 | 21.67 | -1648.0 | 10 | 1 |
| cycle89x | 439 | 147 | 2.99 | 413 | 103 | 24.94 | -2456.6 | 52 | 2 |
| cycle91z | 451 | 151 | 2.99 | 429 | 157 | 36.60 | +867.6 | 35 | 13 |
| cycle92l | 446 | 148 | 3.01 | 433 | 151 | 34.87 | +559.3 | 156 | 0 |
| cycle93aj | 425 | 142 | 2.99 | 353 | 139 | 39.38 | +2081.1 | 42 | 1 |
| cycle94t | 372 | 124 | 3.00 | 211 | 67 | 31.75 | -1013.3 | 207 | 0 |

Note: cycle78m (3.06/day) and cycle92l (3.01/day) exceed 3.00 because the baseline check fill itself enters 4-5 picks on a few dates (multi-layer picks in those cycles), not because of the raw fill.

## Per month-year final

| cycle | month | picks | days | entries/day | settled | wins | win% | net | raw | still |
|---|---|---|---|---|---|---|---|---|---|---|
| cycle60k | 2021-01 | 60 | 20 | 3.00 | 56 | 15 | 26.79 | -505.5 | 2 | 0 |
| cycle60k | 2022-01 | 63 | 21 | 3.00 | 60 | 17 | 28.33 | -498.0 | 2 | 0 |
| cycle60k | 2023-01 | 66 | 22 | 3.00 | 65 | 19 | 29.23 | -183.0 | 1 | 0 |
| cycle60k | 2024-01 | 66 | 22 | 3.00 | 64 | 17 | 26.56 | -649.1 | 11 | 0 |
| cycle60k | 2025-01 | 66 | 22 | 3.00 | 64 | 17 | 26.56 | -470.0 | 1 | 0 |
| cycle60k | 2026-01 | 63 | 21 | 3.00 | 62 | 20 | 32.26 | -293.5 | 43 | 0 |
| cycle67w | 2020-08 | 58 | 21 | 2.76 | 58 | 23 | 39.66 | -591.5 | 48 | 5 |
| cycle67w | 2021-08 | 55 | 20 | 2.75 | 55 | 16 | 29.09 | -435.0 | 47 | 5 |
| cycle67w | 2022-08 | 64 | 23 | 2.78 | 64 | 27 | 42.19 | -230.0 | 54 | 5 |
| cycle67w | 2023-08 | 51 | 18 | 2.83 | 51 | 25 | 49.02 | +45.1 | 48 | 3 |
| cycle67w | 2024-08 | 64 | 22 | 2.91 | 64 | 19 | 29.69 | -250.3 | 44 | 4 |
| cycle67w | 2025-08 | 61 | 21 | 2.90 | 61 | 24 | 39.34 | -244.5 | 43 | 4 |
| cycle67w | 2026-08 | 63 | 21 | 3.00 | 63 | 26 | 41.27 | -138.2 | 43 | 0 |
| cycle78m | 2020-07 | 65 | 21 | 3.10 | 64 | 17 | 26.56 | -120.0 | 0 | 0 |
| cycle78m | 2021-07 | 54 | 18 | 3.00 | 52 | 16 | 30.77 | -10.0 | 0 | 0 |
| cycle78m | 2022-07 | 64 | 21 | 3.05 | 59 | 21 | 35.59 | +102.5 | 0 | 0 |
| cycle78m | 2023-07 | 62 | 20 | 3.10 | 59 | 16 | 27.12 | -97.5 | 1 | 0 |
| cycle78m | 2024-07 | 72 | 23 | 3.13 | 71 | 24 | 33.80 | +72.5 | 0 | 0 |
| cycle78m | 2025-07 | 63 | 21 | 3.00 | 59 | 20 | 33.90 | +62.5 | 4 | 0 |
| cycle78m | 2026-07 | 70 | 23 | 3.04 | 68 | 18 | 26.47 | -179.7 | 3 | 0 |
| cycle85s | 2021-02 | 60 | 20 | 3.00 | 59 | 32 | 54.24 | +822.5 | 0 | 0 |
| cycle85s | 2022-02 | 57 | 19 | 3.00 | 54 | 23 | 42.59 | +587.5 | 0 | 0 |
| cycle85s | 2023-02 | 60 | 20 | 3.00 | 55 | 21 | 38.18 | +375.0 | 0 | 0 |
| cycle85s | 2024-02 | 60 | 20 | 3.00 | 55 | 24 | 43.64 | +153.7 | 0 | 0 |
| cycle85s | 2025-02 | 60 | 20 | 3.00 | 57 | 19 | 33.33 | -143.7 | 0 | 0 |
| cycle85s | 2026-02 | 60 | 20 | 3.00 | 57 | 16 | 28.07 | -298.8 | 0 | 0 |
| cycle86o | 2021-03 | 69 | 23 | 3.00 | 67 | 15 | 22.39 | -727.9 | 1 | 0 |
| cycle86o | 2022-03 | 69 | 23 | 3.00 | 66 | 13 | 19.70 | -756.2 | 3 | 0 |
| cycle86o | 2023-03 | 66 | 22 | 3.00 | 64 | 11 | 17.19 | -856.6 | 6 | 0 |
| cycle86o | 2024-03 | 57 | 19 | 3.00 | 56 | 11 | 19.64 | -751.6 | 0 | 0 |
| cycle86o | 2025-03 | 63 | 21 | 3.00 | 63 | 10 | 15.87 | -1000.9 | 4 | 0 |
| cycle86o | 2026-03 | 66 | 22 | 3.00 | 66 | 25 | 37.88 | +521.6 | 61 | 0 |
| cycle87p | 2020-04 | 60 | 20 | 3.00 | 58 | 24 | 41.38 | +539.0 | 7 | 0 |
| cycle87p | 2021-04 | 60 | 20 | 3.00 | 58 | 21 | 36.21 | +64.5 | 6 | 0 |
| cycle87p | 2022-04 | 60 | 20 | 3.00 | 60 | 23 | 38.33 | +426.0 | 9 | 0 |
| cycle87p | 2023-04 | 54 | 18 | 3.00 | 52 | 24 | 46.15 | +458.6 | 2 | 0 |
| cycle87p | 2024-04 | 51 | 17 | 3.00 | 49 | 13 | 26.53 | -103.1 | 3 | 0 |
| cycle87p | 2025-04 | 60 | 20 | 3.00 | 58 | 23 | 39.66 | +442.9 | 4 | 0 |
| cycle87p | 2026-04 | 66 | 22 | 3.00 | 65 | 22 | 33.85 | -121.1 | 55 | 0 |
| cycle88t | 2020-05 | 63 | 21 | 3.00 | 59 | 15 | 25.42 | -137.5 | 0 | 0 |
| cycle88t | 2021-05 | 63 | 21 | 3.00 | 58 | 12 | 20.69 | -245.0 | 1 | 0 |
| cycle88t | 2022-05 | 60 | 20 | 3.00 | 54 | 16 | 29.63 | -35.0 | 2 | 0 |
| cycle88t | 2023-05 | 69 | 23 | 3.00 | 64 | 10 | 15.62 | -400.0 | 1 | 0 |
| cycle88t | 2024-05 | 68 | 23 | 2.96 | 64 | 11 | 17.19 | -360.0 | 0 | 1 |
| cycle88t | 2025-05 | 63 | 21 | 3.00 | 59 | 15 | 25.42 | -137.5 | 3 | 0 |
| cycle88t | 2026-05 | 63 | 21 | 3.00 | 62 | 12 | 19.35 | -333.0 | 3 | 0 |
| cycle89x | 2020-06 | 66 | 22 | 3.00 | 58 | 11 | 18.97 | -567.5 | 4 | 0 |
| cycle89x | 2021-06 | 66 | 22 | 3.00 | 63 | 21 | 33.33 | -145.3 | 0 | 0 |
| cycle89x | 2022-06 | 65 | 22 | 2.95 | 64 | 13 | 20.31 | -437.0 | 5 | 1 |
| cycle89x | 2023-06 | 65 | 22 | 2.95 | 63 | 17 | 26.98 | -222.4 | 3 | 1 |
| cycle89x | 2024-06 | 60 | 20 | 3.00 | 55 | 12 | 21.82 | -385.3 | 1 | 0 |
| cycle89x | 2025-06 | 51 | 17 | 3.00 | 44 | 7 | 15.91 | -537.9 | 2 | 0 |
| cycle89x | 2026-06 | 66 | 22 | 3.00 | 66 | 22 | 33.33 | -161.2 | 37 | 0 |
| cycle91z | 2020-09 | 67 | 22 | 3.05 | 64 | 27 | 42.19 | +280.0 | 1 | 0 |
| cycle91z | 2021-09 | 66 | 22 | 3.00 | 59 | 21 | 35.59 | +102.5 | 0 | 0 |
| cycle91z | 2022-09 | 64 | 22 | 2.91 | 61 | 23 | 37.70 | +157.5 | 16 | 4 |
| cycle91z | 2023-09 | 60 | 21 | 2.86 | 59 | 18 | 30.51 | -6.5 | 5 | 4 |
| cycle91z | 2024-09 | 66 | 21 | 3.14 | 63 | 26 | 41.27 | +252.5 | 0 | 0 |
| cycle91z | 2025-09 | 58 | 21 | 2.76 | 55 | 20 | 36.36 | +86.1 | 10 | 5 |
| cycle91z | 2026-09 | 70 | 22 | 3.18 | 68 | 22 | 32.35 | -4.5 | 3 | 0 |
| cycle92l | 2020-10 | 57 | 19 | 3.00 | 56 | 13 | 23.21 | -180.0 | 14 | 0 |
| cycle92l | 2021-10 | 57 | 19 | 3.00 | 57 | 21 | 36.84 | +127.5 | 27 | 0 |
| cycle92l | 2022-10 | 63 | 21 | 3.00 | 57 | 37 | 64.91 | +767.5 | 0 | 0 |
| cycle92l | 2023-10 | 67 | 22 | 3.05 | 67 | 21 | 31.34 | +2.5 | 31 | 0 |
| cycle92l | 2024-10 | 70 | 23 | 3.04 | 68 | 16 | 23.53 | -210.0 | 22 | 0 |
| cycle92l | 2025-10 | 66 | 22 | 3.00 | 65 | 23 | 35.38 | +97.8 | 31 | 0 |
| cycle92l | 2026-10 | 66 | 22 | 3.00 | 63 | 20 | 31.75 | -46.0 | 31 | 0 |
| cycle93aj | 2020-11 | 51 | 17 | 3.00 | 43 | 15 | 34.88 | +163.7 | 2 | 0 |
| cycle93aj | 2021-11 | 63 | 21 | 3.00 | 55 | 22 | 40.00 | +562.7 | 1 | 0 |
| cycle93aj | 2022-11 | 63 | 21 | 3.00 | 56 | 20 | 35.71 | +444.4 | 2 | 0 |
| cycle93aj | 2023-11 | 66 | 22 | 3.00 | 53 | 17 | 32.08 | +3.7 | 2 | 0 |
| cycle93aj | 2024-11 | 63 | 21 | 3.00 | 52 | 24 | 46.15 | +398.7 | 1 | 0 |
| cycle93aj | 2025-11 | 60 | 20 | 3.00 | 51 | 21 | 41.18 | +133.1 | 2 | 0 |
| cycle93aj | 2026-11 | 59 | 20 | 2.95 | 43 | 20 | 46.51 | +374.8 | 32 | 1 |
| cycle94t | 2020-12 | 66 | 22 | 3.00 | 1 | 0 | 0.00 | -32.5 | 0 | 0 |
| cycle94t | 2021-12 | 60 | 20 | 3.00 | 39 | 12 | 30.77 | -305.0 | 38 | 0 |
| cycle94t | 2022-12 | 63 | 21 | 3.00 | 49 | 13 | 26.53 | -250.0 | 47 | 0 |
| cycle94t | 2023-12 | 60 | 20 | 3.00 | 37 | 10 | 27.03 | -200.2 | 37 | 0 |
| cycle94t | 2024-12 | 57 | 19 | 3.00 | 40 | 11 | 27.50 | -366.6 | 40 | 0 |
| cycle94t | 2025-12 | 66 | 22 | 3.00 | 45 | 21 | 46.67 | +141.0 | 45 | 0 |

## Slots still unfillable

| cycle | month | date | hour | slot | reason | rows |
|---|---|---|---|---|---|---|
| cycle67w | 2020-08 | 2020-08-03 | 1 | 2020-08-03 01:30:00 | no_rows | 0 |
| cycle67w | 2020-08 | 2020-08-10 | 1 | 2020-08-10 01:30:00 | no_rows | 0 |
| cycle67w | 2020-08 | 2020-08-17 | 1 | 2020-08-17 01:30:00 | no_rows | 0 |
| cycle67w | 2020-08 | 2020-08-24 | 1 | 2020-08-24 01:30:00 | no_rows | 0 |
| cycle67w | 2020-08 | 2020-08-31 | 1 | 2020-08-31 01:30:00 | no_rows | 0 |
| cycle67w | 2021-08 | 2021-08-02 | 1 | 2021-08-02 01:30:00 | no_rows | 0 |
| cycle67w | 2021-08 | 2021-08-09 | 1 | 2021-08-09 01:30:00 | no_rows | 0 |
| cycle67w | 2021-08 | 2021-08-16 | 1 | 2021-08-16 01:30:00 | no_rows | 0 |
| cycle67w | 2021-08 | 2021-08-23 | 1 | 2021-08-23 01:30:00 | no_rows | 0 |
| cycle67w | 2021-08 | 2021-08-30 | 1 | 2021-08-30 01:30:00 | no_rows | 0 |
| cycle67w | 2022-08 | 2022-08-01 | 1 | 2022-08-01 01:30:00 | no_rows | 0 |
| cycle67w | 2022-08 | 2022-08-08 | 1 | 2022-08-08 01:30:00 | no_rows | 0 |
| cycle67w | 2022-08 | 2022-08-15 | 1 | 2022-08-15 01:30:00 | no_rows | 0 |
| cycle67w | 2022-08 | 2022-08-22 | 1 | 2022-08-22 01:30:00 | no_rows | 0 |
| cycle67w | 2022-08 | 2022-08-29 | 1 | 2022-08-29 01:30:00 | no_rows | 0 |
| cycle67w | 2023-08 | 2023-08-07 | 1 | 2023-08-07 01:30:00 | no_rows | 0 |
| cycle67w | 2023-08 | 2023-08-21 | 1 | 2023-08-21 01:30:00 | no_rows | 0 |
| cycle67w | 2023-08 | 2023-08-28 | 1 | 2023-08-28 01:30:00 | no_rows | 0 |
| cycle67w | 2024-08 | 2024-08-05 | 1 | 2024-08-05 01:30:00 | no_rows | 0 |
| cycle67w | 2024-08 | 2024-08-12 | 1 | 2024-08-12 01:30:00 | no_rows | 0 |
| cycle67w | 2024-08 | 2024-08-19 | 1 | 2024-08-19 01:30:00 | no_rows | 0 |
| cycle67w | 2024-08 | 2024-08-26 | 1 | 2024-08-26 01:30:00 | no_rows | 0 |
| cycle67w | 2025-08 | 2025-08-04 | 1 | 2025-08-04 01:30:00 | no_rows | 0 |
| cycle67w | 2025-08 | 2025-08-11 | 1 | 2025-08-11 01:30:00 | no_rows | 0 |
| cycle67w | 2025-08 | 2025-08-18 | 1 | 2025-08-18 01:30:00 | no_rows | 0 |
| cycle67w | 2025-08 | 2025-08-25 | 1 | 2025-08-25 01:30:00 | no_rows | 0 |
| cycle88t | 2024-05 | 2024-05-20 | 0 | 2024-05-20 00:30:00 | no_rows | 0 |
| cycle89x | 2022-06 | 2022-06-20 | 1 | 2022-06-20 01:30:00 | no_rows | 0 |
| cycle89x | 2023-06 | 2023-06-05 | 1 | 2023-06-05 01:30:00 | no_rows | 0 |
| cycle91z | 2022-09 | 2022-09-05 | 1 | 2022-09-05 01:30:00 | no_rows | 0 |
| cycle91z | 2022-09 | 2022-09-12 | 1 | 2022-09-12 01:30:00 | no_rows | 0 |
| cycle91z | 2022-09 | 2022-09-19 | 1 | 2022-09-19 01:30:00 | no_rows | 0 |
| cycle91z | 2022-09 | 2022-09-26 | 1 | 2022-09-26 01:30:00 | no_rows | 0 |
| cycle91z | 2023-09 | 2023-09-04 | 1 | 2023-09-04 01:30:00 | no_rows | 0 |
| cycle91z | 2023-09 | 2023-09-11 | 1 | 2023-09-11 01:30:00 | no_rows | 0 |
| cycle91z | 2023-09 | 2023-09-18 | 1 | 2023-09-18 01:30:00 | no_rows | 0 |
| cycle91z | 2023-09 | 2023-09-25 | 1 | 2023-09-25 01:30:00 | no_rows | 0 |
| cycle91z | 2025-09 | 2025-09-01 | 1 | 2025-09-01 01:30:00 | no_rows | 0 |
| cycle91z | 2025-09 | 2025-09-08 | 1 | 2025-09-08 01:30:00 | no_rows | 0 |
| cycle91z | 2025-09 | 2025-09-15 | 1 | 2025-09-15 01:30:00 | no_rows | 0 |
| cycle91z | 2025-09 | 2025-09-22 | 1 | 2025-09-22 01:30:00 | no_rows | 0 |
| cycle91z | 2025-09 | 2025-09-29 | 1 | 2025-09-29 01:30:00 | no_rows | 0 |
| cycle93aj | 2026-11 | 2026-11-09 | 15 | 2026-11-09 15:30:00 | no_rows | 0 |

## Files

- Checkpoint: `raw_ohlc_fill.json` (per-month stats, all raw fills, still-unfillable list)
- Filled memory: `upload_ready/filled_memory_3_per_day.json` (mirrored to StockSystem `data/filled_memory/` on upload)
- Raw M5 bars: `twelve_raw_m5/<SYMBOL>_<YYYY-MM>.csv.gz` (this run: keys 2-9 manifest `twelve_raw_m5_manifest_keys2_9.json`)

