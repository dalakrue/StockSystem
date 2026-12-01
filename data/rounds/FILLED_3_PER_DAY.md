# Filled memory — exactly 3 entries/day, precheck first

Method: no rebuild from raw data / cycle eq. Start from existing Twelve check fill picks, then fill gaps from (a) precheck delivered picks not in check fill, then (b) archive delivered picks not in check fill. Trading days = `processed` slots in the Twelve check file (about 60 slots / ~20 days per month). Baseline avg/day in earlier reports used days-with-picks as denominator; here avg/day is per processed trading day, which is the correct 3/day test.

Files:
- Filled pick list: `filled_3_per_day.json` — 1,960 fillers + 1,097 unfillable slots, source per pick (precheck / check / archive), net_source per pick (archive / twelve_m15_raw_ohlc / unknown_no_stored_net)
- May/Jun raw OHLC picks: `mayjun_ohlc.json` — 763 picks, net from Twelve M15 raw OHLC, labelled per pick
- Counts: `filled_all_months_counts_processed.json`

## Headline — NOT exactly 3/day from stored files alone

- Baseline Twelve fill: 1,972 picks, 1,676 processed trading days, 1.18/day on processed days
- Need to reach 3/day on every processed day: 3,057 filler picks
- Filled from stored files: 1,960 (634 precheck + 1,326 archive)
- Unfillable from stored files: 1,097 slots — no precheck or archive delivered pick for that slot
- After filling: 3,932 picks, 2.35/day on processed days — NOT 3.0
- Only Feb 2021 and Feb 2026 were already 3.0/day on processed days. No other month-year reaches 3.0/day from stored files alone.
- A live re-walk recording all candidate rows per slot is needed for the 1,097 unfillable slots.

## Per month table (all years 2020-2026, processed days)

| Month | Cycle | Baseline fill | Need | Filled precheck | Filled archive | Unfillable | Avg/day after fill |
|---|---|---|---|---|---|---|---|
| Jan | cycle60k | 213 | 171 | 0 | 111 | 60 | 2.53 |
| Feb | cycle85s | 337 | 20 | 0 | 20 | 0 | 3.00 |
| Mar | cycle86o | 45 | 345 | 0 | 270 | 75 | 2.42 |
| Apr | cycle87p | 71 | 340 | 0 | 254 | 86 | 2.37 |
| May | cycle88t | 0 | 450 | 360 | 79 | 11 | 2.93 |
| Jun | cycle89x | 0 | 441 | 181 | 206 | 54 | 2.63 |
| Jul | cycle78m | 427 | 23 | 7 | 8 | 8 | 2.95 |
| Aug | cycle67w | 89 | 349 | 0 | 0 | 349 | 0.61 |
| Sep | cycle91z | 351 | 113 | 16 | 49 | 48 | 2.70 |
| Oct | cycle92l | 244 | 202 | 11 | 35 | 156 | 1.96 |
| Nov | cycle93aj | 74 | 352 | 59 | 250 | 43 | 2.70 |
| Dec | cycle94t | 121 | 251 | 0 | 44 | 207 | 1.33 |
| Total | — | 1,972 | 3,057 | 634 | 1,326 | 1,097 | 2.35 |

Note on Aug/Dec/Oct: archive files are missing for many years for cycle67w (only 2015, 2016, 2017, 2020, 2021, 2024), cycle94t and cycle92l — that is why so many slots are unfillable there, not because no eq fired. Archive files stop at 2025, so 2026 has no archive fillers at all (28 unfillable in Jan 2026, 25 in Jun 2026, etc.).

## Per year — DISC 2020-2023 (baseline fill, need, filled, unfillable)

| Month | Baseline | Need | Filled pre | Filled arch | Unfillable | Baseline net |
|---|---|---|---|---|---|---|
| Jan | 120 | 69 | 0 | 64 | 5 | +696.0 |
| Feb | 172 | 5 | 0 | 5 | 0 | +1,947.5 |
| Mar | 22 | 182 | 0 | 172 | 10 | +813.0 |
| Apr | 39 | 195 | 0 | 171 | 24 | +653.5 |
| May | 0 | 255 | 195 | 56 | 4 | 0 |
| Jun | 0 | 264 | 116 | 134 | 14 | 0 |
| Jul | 231 | 14 | 5 | 8 | 1 | -212.5 |
| Aug | 31 | 215 | 0 | 0 | 215 | +124.0 |
| Sep | 190 | 75 | 10 | 35 | 30 | +486.0 |
| Oct | 144 | 100 | 5 | 23 | 72 | +345.0 |
| Nov | 38 | 205 | 30 | 168 | 7 | +885.5 |
| Dec | 83 | 166 | 0 | 44 | 122 | -97.5 |
| DISC total | 1,070 | 1,745 | 361 | 880 | 504 | +5,640.5 (precheck) / +5,230.1 (check, different fill counts) |

## May / Jun rebuilt with Twelve raw OHLC — the 0 months

Settlement used, exactly as in the cycle code (`_trade_outcome`):
- M15 bars from Twelve Data `time_series`, interval 15min, api.twelvedata.com, keys 2,3,4,5,6,8,9 (keys 1 and 7 returned 401, not used)
- Entry bar = entry_s − 900s, entry price = close of that bar
- Next 192 M15 bars (48h cap), SL-first in a bar (isl <= itp)
- May cycle88t: FIXED_SL 10, TP 30 (3×SL), win +27.5, loss −12.5, cost 2.5
- Jun cycle89x: FIXED_SL 20, TP 60 (3×SL), win +57.5, loss −22.5, cost 2.5
- No-hit in 192 bars: close at cap, gross − 2.5. Unresolved (<192 bars, no hit): net unknown.
- Net is labelled `twelve_m15_raw_ohlc` per pick in `mayjun_ohlc.json` and in `filled_3_per_day.json` for the 763 merged picks. Archive net was NOT used for these picks, as instructed.

| Month-year | Filled | Precheck | Archive | Unfillable | Net OHLC | Wins / settled | Net unknown |
|---|---|---|---|---|---|---|---|
| 2020-05 | 63 | 54 | 9 | 0 | -137.5 | 15 / 59 | 4 |
| 2021-05 | 62 | 46 | 16 | 1 | -232.5 | 12 / 57 | 5 |
| 2022-05 | 54 | 37 | 17 | 0 | -65.0 | 14 / 50 | 4 |
| 2023-05 | 68 | 58 | 10 | 1 | -387.5 | 10 / 63 | 5 |
| 2024-05 | 68 | 61 | 7 | 1 | -360.0 | 11 / 64 | 4 |
| 2025-05 | 60 | 44 | 16 | 3 | -140.0 | 14 / 56 | 4 |
| 2026-05 | 60 | 60 | 0 | 3 | -295.5 | 12 / 59 | 1 |
| 2020-06 | 50 | 25 | 25 | 1 | -361.0 | 10 / 45 | 5 |
| 2021-06 | 57 | 29 | 28 | 0 | -83.5 | 17 / 54 | 3 |
| 2022-06 | 52 | 29 | 23 | 5 | -304.5 | 11 / 51 | 1 |
| 2023-06 | 56 | 33 | 23 | 4 | -179.9 | 15 / 54 | 2 |
| 2024-06 | 47 | 20 | 27 | 1 | -413.9 | 8 / 43 | 4 |
| 2025-06 | 37 | 16 | 21 | 2 | -360.0 | 5 / 31 | 6 |
| 2026-06 | 29 | 29 | 0 | 25 | -100.4 | 9 / 29 | 0 |
| May total | 435 | 360 | 75 | 9 | -1,618.0 | 88 / 408 | 27 |
| Jun total | 328 | 181 | 153 | 38 | -1,803.2 | 75 / 307 | 21 |
| May+Jun total | 763 | 541 | 228 | 47 | -3,421.2 | 163 / 715 | 48 |

Note: May/Jun OHLC build used delivered days (147 May days + 122 Jun days), not all processed days. On processed days, May/Jun need is 450 + 441 = 891, filled from stored files 826, unfillable 65 — the 63 extra fillers are archive-only days with no Twelve delivered pick, and their net in `filled_3_per_day.json` is archive/unknown, not OHLC.

Validation vs archive: for May/Jun filler picks that also have an archive stack net, OHLC net agrees in only 238 / 446 cases. That is expected, not a bug: archive entry_px differs from Twelve entry_px (e.g. GBPCAD 2021-05-04 18:00, archive 1.70883 vs Twelve 1.71038), archive is Dukascopy data, and archive stacks contain multiple conflicting nets for the same symbol+time. Do not use archive net to override the Twelve OHLC net for these picks.

## Win% / net — filled vs baseline (caution)

- Baseline (check fill, all years): 1,972 picks, 1,793 settled, 682 wins, 38.04%, net +5,230.1
- Filled picks with a stored net: 1,477 of 1,960 have an archive net in `filled_3_per_day.json`; 483 have net unknown. So a filled win% / net for all 12 months cannot be stated honestly from stored files alone — it would require live Twelve OHLC net for all 1,960 fillers, which was done only for May/Jun (763 picks, net -3,421.2, 163 wins / 715 settled, 22.8%).
- May/Jun OHLC result is negative in every year, 2020-2026. Filling May/Jun to 3/day with these second-best / persym picks does NOT improve win rate — it adds losing picks. That is a real result from raw OHLC, not an archive artefact.

## Unfillable slots — what is needed

1,097 slots have no stored candidate at all: no precheck delivered, no check delivered, no archive delivered for that processed slot. By month: Aug 349, Dec 207, Oct 156, Apr 86, Mar 75, Jan 60, Jun 54, Sep 48, Nov 43, Feb 0, Jul 8, May 11 (processed-days basis). A live re-walk recording all candidate rows per slot (symbol, side, score, entry condition) is needed for those slots — stored files record only the picked / delivered row per slot, not the second-best row that nearly met the condition.

## What was NOT invented

- No symbol, price, TP or SL was invented. Every filler is a delivered pick from a stored precheck, check or archive file, with that file's TP/SL.
- No net was invented. Net is either a stored archive net, a Twelve M15 raw OHLC net (May/Jun only), or marked unknown.
- The earlier H1-based live net run was discarded: it used H1 bars and a per-pick window cache bug, and gave impossible nets (e.g. May 2020 -2,580). The M15 SL-first code-form above replaces it.
