# Round 3 — January cycle60k, whole discovery years (2016–2023): NORMAL round, entries untouched

**Status:** stored-files analysis only. **No repo edits, no revised cycle file, no GitHub upload, no live API, no live ledger writes.**
**Liam's correction (2026-11-30):** do NOT touch entries. Do not add or remove any eq that reduces entries per day. Ignore Round 2's drops/blocks. Round 3 is a normal round again — focus only on win rate, with current entries per day unchanged. Any change must be a 1-for-1 swap at the same slot, never a drop and never an added slot.
**Headline answer: no 1-for-1 swap improves win% in both DISC and audit on stored evidence. Round 3 win% = baseline. This is stated plainly, not hidden — see §4.**

## 0. Method

- Net = sum of `fill.picks[].net`, settled only (net not null), win = net > 0, win% = wins / settled.
- DISC = slot year ≤ 2023 (`cycle60k_best.py:2850-2851`); audit = 2024–2026.
- Files: `data/twelve_memory/cycle60k_2021-01.json` … `2026-01.json` (Twelve), local partial clone, read via `/tmp/round3/analyse.py` (importing `core/cycle60k_best.py` for its CELLS / DSTAR / LEARNED_WIN tables). Only the two Jan 2021 files were verified against live GitHub (ROUND_JAN2021); all other files used here were **not** re-verified.
- **What stored files cannot do:** each stored file records only the ONE row that was picked at each slot. It does not record the other candidate rows at that slot, their terciles, or their realised nets. The local candle store is empty (`data/multi_symbol_field10_20260701.sqlite3`: `candles` 0 rows, `candle_store` 0 rows) and the fx-data repo is not in this local clone, so a swapped cell's realised outcome at a given slot cannot be recomputed here. A swap can therefore only be tested (a) against the module's own fitted tables (CELLS cond_win/cond_exp, LEARNED_WIN) and (b) against the realised Twelve stats of cells that actually fired. A candidate that never fired has realised n = 0 in both eras — its win% is unmeasurable, not zero.

## 1. The entry-count lock — baseline, verified

| Set | Delivered | Settled | Wins | Win% | Net (pips) | Days | Avg/day | Days with 3 | Max/day |
|---|---|---|---|---|---|---|---|---|---|
| Twelve DISC 2021–2023 | 120 | 112 | 48 | 42.86% | +696.0 | 62 | 1.94 | 11 | 3 |
| Twelve audit 2024–2026 | 93 | 88 | 35 | 39.77% | −68.9 | 55 | 1.69 | 8 | 3 |
| **Twelve overall 2021–2026** | **213** | **200** | **83** | **41.50%** | **+627.1** | **117** | **1.82** | **19** | **3** |
| Jan 2021 only | 43 | 39 | 15 | 38.46% | +47.0 | 20 | 2.15 | 5 | 3 |

- **213 picks = 213 distinct slots, max 1 pick per slot.** Per-hour slots: 11:00 ×50, 13:00 ×103, 17:00 ×60. There is no slot with 2 picks and no empty-slot record to fill — a "swap" is the only entry-neutral change possible, and it must replace the pick at one of these 213 slots with a different cell at that same slot.
- **Round 3 entry count: 213 delivered, 117 days, 1.82/day, 19 days with 3 — identical to baseline by construction.** Every candidate in §3 was tested as a 1-for-1 replacement at the same slot; none of them drops or adds a slot.

## 2. Ignored from Round 2 — explicitly

| Round 2 item | Why it is ignored here |
|---|---|
| P2 full drop of EURUSD 17 BUY (60 picks) | Drops entries — 17:00 empties, days with 3 go 19 → 0. |
| P4 block ISO week 5 (25 picks) | Drops entries. |
| P1 hard-block tercile −1 / ECE as a drop | Drops entries in the archive (421 picks → 0). On Twelve it changes nothing (0 ECE picks), so it is entry-neutral there, but it is not a win-rate swap and is not counted as a Round 3 gain. |
| Wednesday / Thursday / week-1 blocks, Mon+Tue-only | Drops entries; all already failed whole-DISC and/or audit (EQ_WHOLE_DISC_JAN §4). |
| P6 GBPUSD-t1-only gate (admit 1 of 5 cells) | Drops entries (DISC 120 → 12 picks) and cuts net −474.5 DISC, audit win% −6.44pp. |
| Round 2 replacement (`_r2_replacement_pick`) | It only restores slots that Round 2 first emptied; with no drops there is nothing to replace. |
| `cycle60k_best_R2.py` | Not used, not edited, not uploaded. Round 3 proposes no revised file. |

## 3. Swap candidates tested — every one fails, or is unmeasurable

Only **5 cells ever fire** in Twelve Jan 2021–2026 (same 5 in DISC and audit). Any swap must start from one of them.

| Firing cell | CELLS (n1, n2, cond_n, cond_exp, cond_win) | LEARNED_WIN | Realised DISC | Realised audit | Realised overall |
|---|---|---|---|---|---|
| GBPCHF 11 BUY t1 x3.0 | (1, 1, 97, 8.53, 65.98) | 0.529 | 16/33, +370.0 | 6/15, +46.5 | 22/48, +416.5 |
| GBPUSD 13 BUY t1 x3.0 | (1, 1, 78, 4.74, 60.26) | 1.000 | 6/11, +221.5 | 5/15, +35.5 | 11/26, +257.0 |
| GBPUSD 13 BUY t2 x3.0 | (1, 1, 73, 7.27, 60.27) | 0.600 | 2/7, +12.5 | 1/2, +55.0 | 3/9, +67.5 |
| EURGBP 13 SELL t0 x3.0 | (1, 1, 117, 2.87, 60.68) | 0.533 | 14/33, +6.5 | 16/29, +54.1 | 30/62, +60.6 |
| EURUSD 17 BUY t1 x2.0 | (1, 1, 87, 4.91, 63.22) | 0.600 | 10/28, +85.5 | 7/27, −260.0 | 17/55, −174.5 |

**A structural fact that kills most swaps before they start:** the 5 cells with `LEARNED_WIN ≥ 0.5` are *exactly* these 5 firing cells. The learned gate (`_learned_admit`, `cycle60k_best.py:2179`) admits a cell only at ≥ 0.5, so **no other CELLS entry can fire at all under the current code**. Of the 27 CELLS entries, 22 never fired in Twelve 2021–2026.

### S1 — Step swap (DSTAR 2.0 ↔ 3.0, same symbol/hour/side/tercile)

| Firing cell | Step-alt in CELLS? |
|---|---|
| GBPCHF 11 BUY t1 x3.0 → x2.0 | No |
| GBPUSD 13 BUY t1 x3.0 → x2.0 | No |
| GBPUSD 13 BUY t2 x3.0 → x2.0 | No |
| EURGBP 13 SELL t0 x3.0 → x2.0 | No |
| EURUSD 17 BUY t1 x2.0 → x3.0 | No |

**Verdict: not a swap at all.** No step-alt exists in CELLS for any firing cell, so the alternative row is ineligible under both nominators (`_cell` returns (0, 0, 0, 0.0, 0.0) for an absent key). And even if it were eligible, it would change nothing: `_trade_outcome` is always called with `dist = FIXED_SL × pip` and `mult = FIXED_SL / atr` (`_slot_rows` ~line 2396; `FillState.resolve_pending` ~line 2537) — the row's own mult never reaches settlement. Net depends only on symbol, side, entry bar and the forward bars. A step swap is an eligibility-label change with an identical outcome. **Win% change: 0.00pp by construction.**

### S2 — Side swap (BUY ↔ SELL, same symbol/hour/tercile/step)

| Firing cell | Side-alt in CELLS? |
|---|---|
| GBPCHF 11 BUY t1 x3.0 → SELL | No |
| GBPUSD 13 BUY t1/t2 x3.0 → SELL | No / No |
| EURGBP 13 SELL t0 x3.0 → BUY | No |
| EURUSD 17 BUY t1 x2.0 → SELL | No |

**Verdict: not a swap at all.** No side-alt exists in CELLS for any firing cell. A side swap would also be a different trade (mirrored SL/TP), so its outcome is not the firing cell's outcome — but there is no fitted cell to swap to. **No measurable effect.**

### S3 — Symbol swap, same hour / side / tercile / step

| Firing cell | Symbol-alts in CELLS (cond_win, LEARNED_WIN, realised n) |
|---|---|
| GBPCHF 11 BUY t1 x3.0 | **None.** It is the sole CELLS entry for 11:00 / BUY / t1 / x3.0. |
| GBPUSD 13 BUY t1 x3.0 | GBPCAD 13 BUY t1 x3.0 (61.29, LEARNED 0.389, realised 0); GBPJPY 13 BUY t1 x3.0 (59.46, LEARNED absent, realised 0) |
| GBPUSD 13 BUY t2 x3.0 | GBPNZD 13 BUY t2 x3.0 (56.55, LEARNED absent, realised 0) |
| EURGBP 13 SELL t0 x3.0 | **None.** Sole CELLS entry for 13:00 / SELL / t0 / x3.0. |
| EURUSD 17 BUY t1 x2.0 | GBPUSD 17 BUY t1 x2.0 (60.47, LEARNED 0.200, realised 0) — lower cond_win than EURUSD (63.22) |

**Verdict: unmeasurable, and not admissible.** Every alternative has realised n = 0 in DISC *and* in audit, and every one fails the learned gate (LEARNED_WIN < 0.5 or absent). Swapping to one would need the learned gate relaxed first — a new eq, untested, not a Round 3 swap. The one alt with a lower DISC cond_win than the firing cell (GBPUSD 17 BUY, 60.47 < 63.22) fails even on the fitted proxy.

### S4 — Hour-top swap (best CELLS cell at that hour, by cond_win / cond_exp)

| Hour | Firing cell(s) | Hour-top cond_win | Hour-top cond_exp |
|---|---|---|---|
| 11:00 | GBPCHF (65.98 / 8.53) | **GBPCHF itself** (65.98) — already the pick | **GBPCHF itself** (8.53) — already the pick |
| 13:00 | GBPUSD t1 (60.26 / 4.74), GBPUSD t2 (60.27 / 7.27), EURGBP (60.68 / 2.87) | GBPCAD 13 BUY t1 (61.29, LEARNED 0.389, realised 0) | GBPUSD t2 (7.27) — already fires |
| 17:00 | EURUSD (63.22 / 4.91) | AUDUSD 17 BUY t1 x3.0 (64.71, LEARNED 0.467, realised 0) | EURJPY 17 BUY t2 x3.0 (10.71, LEARNED 0.333, realised 0) |

**Verdict: no validated gain.** At 11:00 the pick is already the hour-top on both keys. At 13:00 / 17:00 the hour-tops are cells that never fired, fail the learned gate, and have zero realised picks in either era — see S7 for why their fitted numbers do not count as a gain.

### S5 — Firing ↔ firing swap at 13:00 (the only measurable swaps; realised rates as proxy)

13:00 is the only hour with more than one firing cell. The proxy below applies the *destination* cell's realised win rate to the *source* cell's settled picks. It is a proxy, not a re-walk — and it is further limited because the swap crosses terciles (t0/t1/t2), and tercile is set by the market's H1 ATR at the slot, not chosen by the system: a t0 cell cannot be picked on a t2 slot.

| Swap | DISC delta (expected wins) | Audit delta (expected wins) | Passes both eras? |
|---|---|---|---|
| EURGBP t0 → GBPUSD t1 | +4.0 (14/33 → 18.0) | **−6.3** (16/29 → 9.7) | **No — fails audit** |
| EURGBP t0 → GBPUSD t2 | −4.6 | −1.5 | No — fails both |
| GBPUSD t1 → EURGBP t0 | −1.3 | +3.3 | No — fails DISC |
| GBPUSD t1 → GBPUSD t2 | −2.9 | +2.5 (dest. n=2) | No — fails DISC |
| GBPUSD t2 → EURGBP t0 | +1.0 (2/7 → 3.0) | +0.1 (1/2 → 1.1) | Nominally yes, **but noise** — see below |
| GBPUSD t2 → GBPUSD t1 | +1.8 | −0.3 | No — fails audit |

**The one nominally-positive row is not a proposal.** GBPUSD t2 → EURGBP is +1.0 expected wins in DISC and +0.1 in audit, on n = 7 DISC / n = 2 audit picks — a +1.35-win effect over all 9 t2 picks overall (3 → 4.35 expected wins), well inside noise, and it requires picking a t0 cell on a t2 slot, which the market tercile does not allow. It is recorded here so it is not hidden, and **not** proposed.
At 11:00 and 17:00 there is no second firing cell at the same hour, so there is no measurable swap at all.

### S6 — Re-rank nominators (N1 ↔ N2)

N1 ranks by cell_win (cond_win), N2 by cell_exp. Among *learned-admitted* cells at 13:00, EURGBP has the top cond_win (60.68) and GBPUSD t2 the top cond_exp (7.27) — both already fire. Re-ranking only re-orders these same three cells, i.e. it is exactly the S5 swaps, which fail (or are noise). At 11:00 GBPCHF is top on both keys; at 17:00 the only admitted cell is EURUSD. **No additional gain from re-ranking.**

### S7 — The one number that looks like a gain, and why it does not count

Swap all EURUSD 17 BUY picks (55 settled, 17 wins, −174.5) to AUDUSD 17 BUY t1 x3.0, the 17:00 hour-top by cond_win (64.71%, cond_exp +6.83):

- Proxy win%: (83 − 17 + 55 × 0.6471) / 200 = **50.80%** (vs 41.50% baseline, +9.30pp)
- Proxy net: 55 × 6.83 = +375.6 vs −174.5, delta **+550.1 pips**

**This is not a Round 3 proposal, because it fails every validation test in the task:**
1. It is circular — cond_win / cond_exp *are* the DISC fit; using them as the expected realised rate assumes the fit is true.
2. Realised n = 0 in DISC and n = 0 in audit for AUDUSD 17 BUY. There is no audit check at all.
3. LEARNED_WIN = 0.467 < 0.5, so the cell cannot fire under the current gate; admitting it needs a new eq.
4. The same proxy logic would "improve" any cell by picking the hour-top — including EURJPY 17 BUY t2 (cond_exp 10.71, LEARNED 0.333, realised 0). Fitted tables cannot validate themselves.
The honest reading: AUDUSD / EURJPY at 17:00 are *candidates for a live re-walk*, not validated swaps. That re-walk is §5, not this round.

## 4. Round 3 headline — win% = baseline, entries unchanged

| Set | Baseline win% / net | Round 3 win% / net | Δ win% | Δ net | Picks | Avg/day | Days with 3 |
|---|---|---|---|---|---|---|---|
| DISC 2021–2023 | 42.86% (48/112) / +696.0 | 42.86% (48/112) / +696.0 | **0.00pp** | 0.0 | 120 | 1.94 | 11 |
| Audit 2024–2026 | 39.77% (35/88) / −68.9 | 39.77% (35/88) / −68.9 | **0.00pp** | 0.0 | 93 | 1.69 | 8 |
| **Overall 2021–2026** | **41.50% (83/200) / +627.1** | **41.50% (83/200) / +627.1** | **0.00pp** | **0.0** | **213** | **1.82** | **19** |
| Jan 2021 only | 38.46% (15/39) / +47.0 | 38.46% (15/39) / +47.0 | 0.00pp | 0.0 | 43 | 2.15 | 5 |

- **Entries/day unchanged: YES** — 213 picks, 117 days, 1.82/day, 19 days with 3, max 3, exactly as baseline.
- **Win-rate improvement from a 1-for-1 swap on stored evidence: none found.** No swap in §3 improves win% in DISC *and* does not hurt audit. The only nominally-positive measurable swap (GBPUSD t2 → EURGBP) is +1.35 expected wins overall on n = 9, crosses terciles, and is noise — not proposed.
- **Top swap proposals: none that pass the test.** The nearest candidates, for a live re-walk only, are AUDUSD 17 BUY t1 x3.0 and EURJPY 17 BUY t2 x3.0 at 17:00 (S7) — unvalidated, not proposed as Round 3 changes.

## 5. What would be needed to find a real entry-neutral gain

1. **A live re-walk with candidate rows.** `build_memory(month=1, year)` for Jan 2016–2026 with the R2-style file *minus* its drops, i.e. a version that at each slot records all candidate rows and their realised nets, then re-ranks / swaps within the slot. Stored files cannot do this — they keep only the picked row. The local candle store is empty, so this needs live Twelve Data (all 9 keys are now connected, per MEMORY.md) and the app environment, on throwaway state files.
2. **P7 first:** build Twelve memory for Jan 2016–2020 (the missing half of DISC) so any swap table is fitted on more than 120 picks / 5 cells.
3. **P6 first:** reconcile the filed `LEARNED_WIN`/`LEARNED_EXP` (185 picks, 75 wins, +822.5) with the stored Twelve DISC walk (120 picks, 48 wins, +696.0) — the learned gate currently admits exactly the 5 firing cells, so no other cell can even be tested until this is resolved.
4. **July round separately:** July/cycle78m is the Twelve-lowest month (28.89% DISC); January's cells do not transfer there.

## 6. Caveats

1. Stored-filter / fitted-table analysis, **not a re-walk**. Blocking or swapping a pick changes later fill state (1-open-per-symbol, second-pick gate, protection), so a live re-walk will differ.
2. All firing↔firing swap deltas in S5 are proxies using the destination cell's realised rate on the source cell's slots — the destination row's eligibility (tercile, learned gate) at those slots is unknown from stored files.
3. Small n throughout: GBPUSD t2 has 9 settled picks overall; audit cells have 2–29 settled picks. A ±1-win delta is noise.
4. Files not re-verified vs live GitHub except the two Jan 2021 files. Jan 2026 Twelve file is partial (20 picks / 63 slots).
5. No repo file was edited. No revised cycle file was built for Round 3 (a file that drops picks would violate the brief; a file that swaps picks cannot be validated from stored files). No live API was called. No live ledger was written.
