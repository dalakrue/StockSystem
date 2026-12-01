# StockSystem 1-round test — cycle60k, January 2021

**Run:** 2026-11-30, confirmed by Liam ("Yes, run Jan 2021 / cycle60k")
**Test:** cycle60k, January 2021, check hours 11, 13, 17 UTC
**Nature:** stored-data replay comparison only — see §7. No live check was executed.
**Full study:** [STUDY.md](sandbox://workspace/stock-system/STUDY.md)

## 1. Verdict — provisional numbers

| Provisional claim | Verdict | Verified figure |
|---|---|---|
| Archive Jan 2021: 0 wins / 40 picks | **CONFIRMED** | 0 wins / 40 settled, 0.00% win rate, net −1,300.0 pips |
| Twelve Jan 2021: 43 delivered, 15 wins / 39 settled | **CONFIRMED** | 43 delivered, 39 settled, 15 wins, 24 losses, 4 unsettled, win rate 38.46% of settled (34.88% of delivered), net +47.0 pips |
| Overlap on check+symbol: 0 | **CONFIRMED** | 0 overlapping check+symbol pairs; 0 overlapping check+symbol+direction pairs |
| Stored slot compare: match 0, differ 32, only-Twelve 11, only-archive 8 | **CONFIRMED independently** | Same counts reproduced from the delivered lists (see §6) |
| January overall lowest at 7.45% (38/510 settled, cycle60k, all years) | **NOT re-verified in this round** | Only the Jan 2021 files were parsed here. That all-years figure was not recomputed. |
| July lowest in Twelve-memory ranking (30.05%) | **NOT re-verified in this round** | Only Jan 2021 files were parsed here. |

**Headline:** the two memories for the *same* month disagree completely. The archive (layer `ece`, 13 symbols) lost every pick (−1,300 pips). The Twelve build (layer `first`, only 4 symbols: EURUSD, EURGBP, GBPCHF, GBPUSD) won 15 of 39 settled (+47.0 pips). They share **no** check+symbol pick.

## 2. Live GitHub verification

Both files were checked on live GitHub (`dalakrue/StockSystem`, commit `6d64bb0b…`) via the GitHub MCP `get_file_contents`.

| File | Local size | Live size | Match? |
|---|---|---|---|
| `data/twelve_memory/cycle60k_2021-01.json` | 62,476 bytes | 62,476 bytes | Yes — git blob SHA `e3caf70059e959b698619313d79a4dece14bbaf8` matches the live file exactly |
| `data/walk_ledgers_hist/cycle60k_2021.json` | 22,344 bytes | 22,344 bytes | Yes (size + content spot-check: first/last picks match the local copy) |

Local copies used for analysis were in `/home/hatch/workspace/repos/StockSystem/` (partial clone, stopped part-way — see STUDY.md caveat). The size + SHA match above means the Jan 2021 numbers in this report are **not** an artefact of that partial clone, at least for these two files. Working copies were copied to a temp directory (`/tmp/round_jan2021/`) for parsing; no repo file was modified.

## 3. Cycle definition — confirmed

- `core/signal_mode.py:259` `MONTH_SYSTEMS`: `1: SYSTEM_CYCLE60K` — January's live cycle is `cycle60k`.
- `core/signal_mode.py:125`: `SYSTEM_CYCLE60K = "cycle60k"` — EXT9 JSTACK install 2026-11-19, check triple 17:30/19:30/23:30 MMT = **(11, 13, 17) UTC**.
- `core/cycle60k_best.py:130-131`: `CHECK_HOURS = (11, 13, 17)` UTC; `CYCLE60K_CHECK_HOURS = CHECK_HOURS`.
- `CYCLE_PROGRAMME.md` §1–2: slots Mon–Fri at HH:30 UTC; for a check at T, signal candle closes at T−30 min, entry at T−30 min, M15 entry bar at T−15 min.
- **28/28 gate:** a slot is evaluated only when data is ready for all 28 symbols; anything less is **DATA ERROR** — never NOSIGNAL, never a guessed signal.
- **Precheck:** evaluation on a snapshot clone of the walker's in-progress state, frames cut at signal close (T−30), entry candle synthesised; read at check −30 and check −10 min; **never written to memory**. Only the check step advances state.
- **Validation:** full-way validation at check −35 min (whole signal chain end to end).
- **Memory Building (Twelve):** `core/twelve_memory_section.py` — the walk runs on a throwaway state file in a temp directory, started empty; live ledgers (`data/walk_ledgers_new8/`) are never touched. A slot with a data hole is healed first (one fresh Twelve re-fetch, then M5→M15 assembly); a slot that still cannot be completed is recorded DATA ERROR and the walk continues in order.

## 4. File structures

### Twelve — `data/twelve_memory/cycle60k_2021-01.json`

- Top keys: `system`, `cycle`, `year`, `month`, `mode`, `data_basis`, `delivered`, `processed`, `fill`, `twelve_build`
- `system`/`cycle`: `cycle60k`; `year`: 2021; `month`: 1; `mode`: `CHECK`; `data_basis`: "Twelve Data (local M5 + derived M15/H1, no API)"
- `delivered`: 43 picks. Each: `check`, `symbol`, `direction`, `entry_candle`, `entry_time`, `entry_px`, `tp_pips` (90.0), `sl_pips` (30.0), `exit_time`, `mult`, `layer` (`first`, all 43), `system`.
- `processed`: 60 slots, `2021-01-04 11:30:00` → `2021-01-29 17:30:00` (Mon–Fri, 3/day, no Jan 1 — market closed).
- `fill.picks`: 43, joined to `delivered` by symbol + entry_time (all 43 join exactly once). Each has `net` (None for 4 unsettled picks).
- `twelve_build`: `slots_total` 63, `slots_walked` 60, `picks` 43, `check_picks` 43, `data_error_slots` 3, `skipped` = the 3 Jan 1 slots (11:30 / 13:30 / 17:30, H1/M15 candles missing), `healed_slots` [], `compared_against`: `cycle60k_2021.json`, `compare`: match 0 / differ 32 / only_built 11 / only_past 8 / similarity 0.0%.
- Settlement (`core/twelve_memory_section.py:_settle_picks`): entry at check −30 min at the pick's entry price; TP +90 / SL −30, first touch wins, a bar touching both settles as SL; **net = gross − 2.5 per pick** (so a TP win nets +87.5, an SL loss nets −32.5); 48h close if still open.

### Archive — `data/walk_ledgers_hist/cycle60k_2021.json`

- Top keys: `system`, `fill`, `delivered`, `processed`
- `system`: `cycle60k` (no year/month keys at top level; the year is in the filename).
- `delivered`: 40 picks, same shape as Twelve (layer `ece`, all 40; `mult` 2.0, all 40).
- `processed`: 60 slots, identical list to the Twelve file (`2021-01-04 11:30:00` → `2021-01-29 17:30:00`).
- `fill.picks`: 40, all with a `net` (all −32.5), joined to `delivered` by symbol + entry_time (all 40 join exactly once). `source`: `ECE`.

## 5. Summary — both files

| File | Delivered | Settled | Unsettled | Wins | Losses | Win % (settled) | Win % (delivered) | Net (pips) |
|---|---|---|---|---|---|---|---|---|
| Twelve cycle60k_2021-01 | 43 | 39 | 4 | 15 | 24 | 38.46% | 34.88% | 47.0 |
| Archive cycle60k_2021 | 40 | 40 | 0 | 0 | 40 | 0.00% | 0.00% | -1300.0 |

Net pips = sum of `fill.picks[].net` over settled picks only. Win = net > 0.

**⚠️ `fill.run_net` does NOT equal the sum of pick nets — do not use it as net pips.** Twelve: `fill.run_net` = `{"2021-01": -32.5}` vs sum +47.0. Archive: `fill.run_net` = `{"2021-01": -357.5, "2021-02": -357.5, …}` vs Jan sum −1,300.0. `run_net` appears to be a different (per-run / per-chunk) figure; its meaning was not established in this round.

### Per check-hour

| File | Hour (UTC) | Delivered | Settled | Wins | Losses | Win % (settled) | Net (pips) |
|---|---|---|---|---|---|---|---|
| Twelve | 11 | 11 | 10 | 5 | 5 | 50.00% | 102.0 |
| Twelve | 13 | 20 | 18 | 7 | 11 | 38.89% | 20.5 |
| Twelve | 17 | 12 | 11 | 3 | 8 | 27.27% | -75.5 |
| Archive | 11 | 15 | 15 | 0 | 15 | 0.00% | -487.5 |
| Archive | 13 | 14 | 14 | 0 | 14 | 0.00% | -455.0 |
| Archive | 17 | 11 | 11 | 0 | 11 | 0.00% | -357.5 |

### Per symbol

| File | Symbol | Delivered | Settled | Wins | Losses | Win % (settled) | Net (pips) |
|---|---|---|---|---|---|---|---|
| Twelve | EURGBP | 12 | 11 | 6 | 5 | 54.55% | 128.0 |
| Twelve | EURUSD | 12 | 11 | 3 | 8 | 27.27% | -75.5 |
| Twelve | GBPCHF | 11 | 10 | 5 | 5 | 50.00% | 102.0 |
| Twelve | GBPUSD | 8 | 7 | 1 | 6 | 14.29% | -107.5 |
| Archive | AUDCHF | 1 | 1 | 0 | 1 | 0.00% | -32.5 |
| Archive | AUDJPY | 2 | 2 | 0 | 2 | 0.00% | -65.0 |
| Archive | AUDUSD | 3 | 3 | 0 | 3 | 0.00% | -97.5 |
| Archive | CADJPY | 1 | 1 | 0 | 1 | 0.00% | -32.5 |
| Archive | EURAUD | 9 | 9 | 0 | 9 | 0.00% | -292.5 |
| Archive | EURCAD | 3 | 3 | 0 | 3 | 0.00% | -97.5 |
| Archive | EURNZD | 4 | 4 | 0 | 4 | 0.00% | -130.0 |
| Archive | EURUSD | 2 | 2 | 0 | 2 | 0.00% | -65.0 |
| Archive | GBPAUD | 2 | 2 | 0 | 2 | 0.00% | -65.0 |
| Archive | GBPCAD | 6 | 6 | 0 | 6 | 0.00% | -195.0 |
| Archive | GBPJPY | 1 | 1 | 0 | 1 | 0.00% | -32.5 |
| Archive | GBPNZD | 4 | 4 | 0 | 4 | 0.00% | -130.0 |
| Archive | GBPUSD | 2 | 2 | 0 | 2 | 0.00% | -65.0 |

### Twelve unsettled picks (net = None, exit = None)

4 picks, all late-January entries (28–29 Jan), source `MAIN`, layer `first`:

| Entry | Symbol | Direction |
|---|---|---|
| 2021-01-28 11:00 | GBPCHF | BUY |
| 2021-01-28 13:00 | EURGBP | SELL |
| 2021-01-29 11:00 | GBPUSD | BUY |
| 2021-01-29 13:00 | EURUSD | BUY |

These are excluded from the settled win rate and from net pips. If they had settled at TP/SL they would move the Twelve net by +87.5 / −32.5 each.

## 6. Comparison — Jan 2021, Twelve vs Archive

Both files walked the **same 60 processed slots** (identical `processed` lists).

### Slot-level (reproduced independently; matches the stored `twelve_build.compare`)

| Outcome | Slots |
|---|---|
| Both have a pick, different pick (DIFFERENT) | 32 |
| Only Twelve has a pick | 11 |
| Only Archive has a pick | 8 |
| No pick in either | 9 |
| **Match (same pick)** | **0** |
| **Total processed slots** | **60** |

### Pick-level (on check+symbol)

| Measure | Count |
|---|---|
| Twelve delivered picks | 43 |
| Archive delivered picks | 40 |
| Overlapping check+symbol pairs | **0** |
| Overlapping check+symbol+direction pairs | **0** |
| Overlapping check+symbol+direction+layer+entry_px | **0** |
| Only in Twelve (check+symbol) | 43 |
| Only in Archive (check+symbol) | 40 |

**Why they differ:** different layers and different symbol universes. Twelve picks are all layer `first`, only 4 symbols (EURUSD 12, EURGBP 12, GBPCHF 11, GBPUSD 8), mult 2.0/3.0, source `MAIN`. Archive picks are all layer `ece`, 13 symbols (EURAUD 9, GBPCAD 6, EURNZD 4, GBPNZD 4, EURCAD 3, AUDUSD 3, EURUSD 2, GBPUSD 2, GBPAUD 2, AUDJPY 2, CADJPY 1, AUDCHF 1, GBPJPY 1), mult 2.0, source `ECE`. The only shared symbols are EURUSD and GBPUSD, and even there the checks never coincide.

## 7. What was NOT done

- **No live Twelve Data fetch.** No API keys exist in this environment, and none were requested. The Twelve file's `data_basis` is "Twelve Data (local M5 + derived M15/H1, no API)" — this round compared stored files only.
- **No Streamlit run.** `core/twelve_memory_section.py` was read, not executed; the app was not started.
- **No live ledger writes.** Nothing was written to `data/walk_ledgers_new8/` or to either repo. Working copies were parsed in `/tmp/round_jan2021/` only.
- **No live check / precheck executed.** The −35 min validation, −30/−10 min precheck and check-at-T steps in §3 are documented rules, not steps run here. This is a stored-data replay comparison, not a live re-fetch or a re-walk of January 2021.
- **No re-verification of all-years / all-months rankings.** The January-overall 7.45% and July Twelve-memory 30.05% figures were not recomputed here.

## 8. Pick lists

### Twelve — cycle60k_2021-01.json (43 picks)

| Check (UTC) | Symbol | Direction | Layer | Mult | Entry px | Net (pips) |
|---|---|---|---|---|---|---|
| 2021-01-04T13:30:00 | GBPUSD | BUY | first | 3.0 | 1.36545 | -32.5 |
| 2021-01-04T17:30:00 | EURUSD | BUY | first | 2.0 | 1.22545 | 87.5 |
| 2021-01-05T13:30:00 | EURGBP | SELL | first | 3.0 | 0.9034 | -32.5 |
| 2021-01-06T11:30:00 | GBPCHF | BUY | first | 3.0 | 1.1972 | -32.5 |
| 2021-01-06T13:30:00 | EURGBP | SELL | first | 3.0 | 0.90630001 | 55.0 |
| 2021-01-07T13:30:00 | GBPUSD | BUY | first | 3.0 | 1.3604 | -32.5 |
| 2021-01-07T17:30:00 | EURUSD | BUY | first | 2.0 | 1.22635 | -32.5 |
| 2021-01-08T11:30:00 | GBPCHF | BUY | first | 3.0 | 1.20355 | -32.5 |
| 2021-01-08T13:30:00 | EURGBP | SELL | first | 3.0 | 0.90055001 | -32.5 |
| 2021-01-11T11:30:00 | GBPCHF | BUY | first | 3.0 | 1.2012 | 87.5 |
| 2021-01-11T13:30:00 | EURGBP | SELL | first | 3.0 | 0.90235001 | 87.5 |
| 2021-01-11T17:30:00 | EURUSD | BUY | first | 2.0 | 1.21685 | -32.5 |
| 2021-01-12T11:30:00 | GBPCHF | BUY | first | 3.0 | 1.2086 | 36.0 |
| 2021-01-12T13:30:00 | EURGBP | SELL | first | 3.0 | 0.89415002 | 42.0 |
| 2021-01-12T17:30:00 | EURUSD | BUY | first | 2.0 | 1.2168 | -32.5 |
| 2021-01-13T13:30:00 | GBPUSD | BUY | first | 3.0 | 1.3675 | -32.5 |
| 2021-01-14T11:30:00 | GBPCHF | BUY | first | 3.0 | 1.21245 | -32.5 |
| 2021-01-14T13:30:00 | EURGBP | SELL | first | 3.0 | 0.8897 | -10.5 |
| 2021-01-14T17:30:00 | EURUSD | BUY | first | 2.0 | 1.2156 | -32.5 |
| 2021-01-15T13:30:00 | GBPUSD | BUY | first | 3.0 | 1.3623 | -32.5 |
| 2021-01-15T17:30:00 | EURUSD | BUY | first | 2.0 | 1.2098 | -32.5 |
| 2021-01-18T11:30:00 | GBPCHF | BUY | first | 3.0 | 1.20595 | 87.5 |
| 2021-01-18T13:30:00 | EURGBP | SELL | first | 3.0 | 0.8908 | 54.5 |
| 2021-01-19T13:30:00 | GBPUSD | BUY | first | 3.0 | 1.3608 | 87.5 |
| 2021-01-19T17:30:00 | EURUSD | BUY | first | 2.0 | 1.21245 | -32.5 |
| 2021-01-20T11:30:00 | GBPCHF | BUY | first | 3.0 | 1.21855 | -32.5 |
| 2021-01-20T13:30:00 | EURGBP | SELL | first | 3.0 | 0.88510001 | -32.5 |
| 2021-01-20T17:30:00 | EURUSD | BUY | first | 2.0 | 1.211 | 65.0 |
| 2021-01-21T11:30:00 | GBPCHF | BUY | first | 3.0 | 1.21875 | -32.5 |
| 2021-01-21T13:30:00 | EURGBP | SELL | first | 3.0 | 0.88564998 | -32.5 |
| 2021-01-22T11:30:00 | GBPCHF | BUY | first | 3.0 | 1.2091 | 40.0 |
| 2021-01-22T13:30:00 | EURGBP | SELL | first | 3.0 | 0.89034998 | 24.5 |
| 2021-01-22T17:30:00 | EURUSD | BUY | first | 2.0 | 1.21775 | -32.5 |
| 2021-01-25T13:30:00 | GBPUSD | BUY | first | 3.0 | 1.36845 | -32.5 |
| 2021-01-25T17:30:00 | EURUSD | BUY | first | 2.0 | 1.2137 | -32.5 |
| 2021-01-26T11:30:00 | GBPCHF | BUY | first | 3.0 | 1.2145 | 13.5 |
| 2021-01-26T13:30:00 | EURGBP | SELL | first | 3.0 | 0.88695002 | 5.0 |
| 2021-01-27T13:30:00 | GBPUSD | BUY | first | 3.0 | 1.3703 | -32.5 |
| 2021-01-27T17:30:00 | EURUSD | BUY | first | 2.0 | 1.21005 | 32.0 |
| 2021-01-28T11:30:00 | GBPCHF | BUY | first | 3.0 | 1.2161 | — |
| 2021-01-28T13:30:00 | EURGBP | SELL | first | 3.0 | 0.88620001 | — |
| 2021-01-29T13:30:00 | GBPUSD | BUY | first | 3.0 | 1.37275 | — |
| 2021-01-29T17:30:00 | EURUSD | BUY | first | 2.0 | 1.2135 | — |

### Archive — cycle60k_2021.json (40 picks)

| Check (UTC) | Symbol | Direction | Layer | Mult | Entry px | Net (pips) |
|---|---|---|---|---|---|---|
| 2021-01-04T11:30:00 | EURAUD | SELL | ece | 2.0 | 1.58936 | -32.5 |
| 2021-01-04T13:30:00 | EURNZD | BUY | ece | 2.0 | 1.70733 | -32.5 |
| 2021-01-04T17:30:00 | EURAUD | BUY | ece | 2.0 | 1.60058 | -32.5 |
| 2021-01-05T11:30:00 | EURAUD | SELL | ece | 2.0 | 1.59095 | -32.5 |
| 2021-01-05T17:30:00 | EURCAD | BUY | ece | 2.0 | 1.56141 | -32.5 |
| 2021-01-06T11:30:00 | CADJPY | BUY | ece | 2.0 | 81.379 | -32.5 |
| 2021-01-06T13:30:00 | EURUSD | BUY | ece | 2.0 | 1.23401 | -32.5 |
| 2021-01-07T13:30:00 | EURNZD | SELL | ece | 2.0 | 1.69058 | -32.5 |
| 2021-01-08T11:30:00 | GBPCAD | SELL | ece | 2.0 | 1.72212 | -32.5 |
| 2021-01-08T13:30:00 | EURUSD | SELL | ece | 2.0 | 1.22486 | -32.5 |
| 2021-01-08T17:30:00 | AUDUSD | BUY | ece | 2.0 | 0.77765 | -32.5 |
| 2021-01-11T11:30:00 | GBPUSD | BUY | ece | 2.0 | 1.34962 | -32.5 |
| 2021-01-11T13:30:00 | AUDCHF | BUY | ece | 2.0 | 0.68695 | -32.5 |
| 2021-01-12T11:30:00 | GBPCAD | SELL | ece | 2.0 | 1.73138 | -32.5 |
| 2021-01-12T13:30:00 | AUDUSD | BUY | ece | 2.0 | 0.7728 | -32.5 |
| 2021-01-12T17:30:00 | GBPAUD | BUY | ece | 2.0 | 1.76332 | -32.5 |
| 2021-01-13T13:30:00 | EURCAD | BUY | ece | 2.0 | 1.54911 | -32.5 |
| 2021-01-13T17:30:00 | EURNZD | BUY | ece | 2.0 | 1.69123 | -32.5 |
| 2021-01-14T11:30:00 | EURCAD | BUY | ece | 2.0 | 1.54169 | -32.5 |
| 2021-01-14T17:30:00 | GBPNZD | BUY | ece | 2.0 | 1.89471 | -32.5 |
| 2021-01-15T11:30:00 | GBPCAD | BUY | ece | 2.0 | 1.73319 | -32.5 |
| 2021-01-15T13:30:00 | EURAUD | SELL | ece | 2.0 | 1.56764 | -32.5 |
| 2021-01-20T11:30:00 | GBPJPY | BUY | ece | 2.0 | 142.237 | -32.5 |
| 2021-01-20T13:30:00 | GBPAUD | BUY | ece | 2.0 | 1.76929 | -32.5 |
| 2021-01-20T17:30:00 | GBPNZD | BUY | ece | 2.0 | 1.90715 | -32.5 |
| 2021-01-21T11:30:00 | GBPNZD | BUY | ece | 2.0 | 1.90269 | -32.5 |
| 2021-01-21T13:30:00 | EURAUD | SELL | ece | 2.0 | 1.56239 | -32.5 |
| 2021-01-22T11:30:00 | EURAUD | SELL | ece | 2.0 | 1.57723 | -32.5 |
| 2021-01-22T13:30:00 | GBPCAD | BUY | ece | 2.0 | 1.73555 | -32.5 |
| 2021-01-22T17:30:00 | GBPCAD | SELL | ece | 2.0 | 1.73946 | -32.5 |
| 2021-01-25T17:30:00 | GBPNZD | BUY | ece | 2.0 | 1.90027 | -32.5 |
| 2021-01-26T11:30:00 | EURAUD | BUY | ece | 2.0 | 1.575 | -32.5 |
| 2021-01-27T11:30:00 | AUDUSD | BUY | ece | 2.0 | 0.77296 | -32.5 |
| 2021-01-27T13:30:00 | EURNZD | SELL | ece | 2.0 | 1.68176 | -32.5 |
| 2021-01-27T17:30:00 | GBPUSD | SELL | ece | 2.0 | 1.36874 | -32.5 |
| 2021-01-28T11:30:00 | GBPCAD | BUY | ece | 2.0 | 1.75707 | -32.5 |
| 2021-01-28T13:30:00 | AUDJPY | SELL | ece | 2.0 | 79.356 | -32.5 |
| 2021-01-29T11:30:00 | EURAUD | BUY | ece | 2.0 | 1.58467 | -32.5 |
| 2021-01-29T13:30:00 | AUDJPY | SELL | ece | 2.0 | 80.232 | -32.5 |
| 2021-01-29T17:30:00 | EURAUD | SELL | ece | 2.0 | 1.584 | -32.5 |
