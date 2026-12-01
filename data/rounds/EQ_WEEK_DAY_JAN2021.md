# StockSystem cycle60k — January 2021 losses by week / day pattern

**Purpose:** prepare equation changes for Liam. **Proposals only — nothing was edited, no repo file was changed, no live API was called, no live ledger was written.**
**Sources (local copies, read-only):** `core/cycle60k_best.py` (3,436 lines), `data/walk_ledgers_hist/cycle60k_2021.json` (archive), `data/twelve_memory/cycle60k_2021-01.json` (Twelve), plus `STUDY.md` and `ROUND_JAN2021.md`.
**Method:** python in `/tmp` only (`/tmp/eqjan/analyse.py`), joining `delivered` to `fill.picks` by symbol + entry_time, net = sum of `fill.picks[].net` (settled only), win = net > 0. ISO week = `isocalendar()[1]` of the check date, weekday = Mon–Fri of the check date, hour = check hour UTC (11/13/17).
**Cross-check (added, not in the original brief):** the same breakdown was run on the other January Twelve files already on disk (`cycle60k_2022-01` … `cycle60k_2026-01`, 213 picks total, 200 settled) before proposing any weekday/week rule, because a rule fitted on one month (39 settled picks) is almost certainly overfit. That check changes the answer — see §6.

## 0. What "eq" means here, in plain terms

An **"eq" (equation / cell)** is one fitted rule in the `CELLS` table: a combination of
**symbol + check hour + side (BUY/SELL) + volatility tercile (0/1/2, from H1 ATR14) + step (mult 2.0 or 3.0)**,
with Discovery-era statistics attached: `(N1 eligible, N2 eligible, cond_n, cond_exp, cond_win)`.

Example: `GBPCHF 11:00 BUY tercile 1 x3.0` = cell key `17|11|1|1|3.0`, `(1, 1, 97, 8.53, 65.98)` — it passed both nominators, on 97 Discovery rows, expectancy +8.53 pips, win 66%.

- **CELLS has 27 entries** (not 28). All 27 are N1-eligible; 19 are also N2-eligible. By hour: 11:00 ×5, 13:00 ×10, 17:00 ×12. By side: BUY ×21, SELL ×6.
- **The "28-equation flag 15/28"** in the header / `STATUS_LABEL` is per-symbol: **15 of the 28 symbols have at least one CELLS entry**. The 13 symbols with no cell at all: AUDCAD, AUDCHF, AUDJPY, CADJPY, CHFJPY, EURCHF, GBPAUD, NZDCAD, NZDCHF, NZDJPY, NZDUSD, USDCHF, USDJPY. Any pick on those symbols can only ever be an ECE fallback pick, never a fitted cell pick.
- **DSTAR has 28 entries** — the D1W re-chosen step per cell (`symidx|hour|side|tercile -> step`). One DSTAR entry has **no CELLS entry**: `18|11|1|1` (GBPJPY 11:00 BUY tercile 1, step 2.0). So that cell is step-chosen but ineligible.
- **LOSE_WEEKS has 23 entries**, keyed by `cell_key` (an integer hash of symbol/hour/side/step/tercile, computed in `_slot_rows` at line 2397). Its values are **ISO week numbers (1–5), not weekdays**: e.g. `10005: (1, 5)` means the EURGBP 13:00 SELL tercile-0 x3.0 cell lost in Discovery ISO weeks 1 and 5. 4 of the 27 CELLS have no LOSE_WEEKS entry at all (cell_keys 4084 AUDUSD 17 BUY t1 x3.0, 12721 EURUSD 17 BUY t1 x2.0, 15100 GBPCHF 11 BUY t1 x3.0, 17906 GBPUSD 17 BUY t2 x2.0) — for those, the WDIV overlap is always 0.
- **Weekday is NOT a dimension in the code.** The word "weekday" appears once in the whole file, in the comment "January weekdays at UTC hours (11, 13, 17)". There is no weekday gate, no weekday table, no Monday/Friday rule. ISO week **is** a dimension, but only inside `FillState`: `_weeknum(ts)` = ISO week number; `run_net[week]` accumulates net per ISO week, and the WDIV-NAME re-sort orders candidates by `overlap = |LOSE_WEEKS[cell] ∩ currently-losing ISO weeks|`, ascending (lowest overlap first — cells whose Discovery losing weeks overlap the book's currently-losing weeks are deprioritised, not boosted).
- **FillState / WDIV, in short:** per slot, two nominator lists are built (N1 ranked by cell win/exp, N2 by cell exp/n). Both orderings ("off" = champion order, "name" = WDIV re-sort) are run on scratch copies; agree → N2's row, disagree → N1's row, and at agreement slots a second pick may be admitted. **PROTECTION (clause P):** if the calendar year's running win rate is ≤ T_FRACTION (51/83 = 61.45%) and the two orderings differ, the NAME list is refused whenever it would leave the year's win rate lower than the OFF list would.
- **JanStackNFillState** wraps FillState and adds the composed layer: if the inner fill makes no pick, the **ECE fallback** (`_ece_pick`, "every-check-entry") takes the best N1-ranked row on a free symbol. ECE picks are recorded with `layer: "ece"`. A pick whose exit is not yet resolvable blocks its symbol until `resolve_pending` settles it (1-open-per-symbol law).
- **LEARNED_WIN / LEARNED_EXP (18 entries, fitted 2026-11-29, §2124):** the cycle's own settled CHECK picks of Jan 2021–2023 (185 picks, 75 wins, net +822.5, Twelve OHLC only). `_learned_admit` admits a cell only if `LEARNED_WIN >= 0.5`. It is applied in `_slot_rows` (N1/N2 zeroed if not admitted) **and** in `_ece_pick` (ECE may only fire on learned-admitted cells). The comment there says it plainly: *"the ECE fallback (which produced every original loss) may only fire on cells the cycle won in 2021-2023"*.

## 1. Headline — the archive losses are not a CELLS problem

| File | Delivered | Settled | Wins | Losses | Win % (settled) | Net (pips, sum of pick nets) |
|---|---|---|---|---|---|---|
| Archive `cycle60k_2021.json` | 40 | 40 | 0 | 40 | 0.00% | −1,300.0 |
| Twelve `cycle60k_2021-01.json` | 43 | 39 | 15 | 24 | 38.46% | +47.0 (4 unsettled) |

**Archive: all 40 picks are layer `ece`, all tercile −1, all `cell_key −1`, all mult 2.0.** Not one of them is a CELLS pick. Tercile −1 means the H1 ATR tercile could not be computed (the `_bars_from_frame` bug fixed 2026-11-29: H1 bars were unreadable, ATR tercile was −1 for every symbol, `cond_key −1` matches no filed cell, so the inner fill never fired and every pick was ECE-fallback). So the archive's Jan 2021 is a **data/tercile failure + ECE fallback** story, not a "which cell lost on which day" story. Any week/day pattern in the archive is a pattern of the fallback, not of the equations.

**Twelve: all 43 picks are layer `first`, only 5 distinct cells, only 4 symbols** — EURGBP 13 SELL t0 x3.0 (12 picks), EURUSD 17 BUY t1 x2.0 (12), GBPCHF 11 BUY t1 x3.0 (11), GBPUSD 13 BUY t1 x3.0 (5), GBPUSD 13 BUY t2 x3.0 (3). All 5 cells are in CELLS and all 5 pass today's `_learned_admit` (LEARNED_WIN ≥ 0.5).

**Learned-gate check (computed here):** `_learned_admit` ≥ 0.5 would pass **0 of 40 archive picks** (their tercile −1 keys are absent from LEARNED_WIN, so they read 0.0) and **43 of 43 Twelve picks**. In current code, the archive month would be 0 picks / 0 net instead of −1,300 pips. That gate already exists — proposal P1 is to harden/verify it, not to invent it.

**Caution (from ROUND_JAN2021, confirmed here):** `fill.run_net` does **not** equal the sum of pick nets. Twelve: `fill.run_net = {"2021-01": −32.5}` vs pick-net sum +47.0. Archive: `fill.run_net = {"2021-01": −357.5, "2021-02": −357.5, "2021-03": −260.0, "2021-04": −325.0}` — those keys are ISO-week strings (`YYYY-WW`, from `_week_key`), and they do sum to −1,300.0. Do not use `run_net` as net pips. Twelve's `twelve_build.live_replay.totals` also disagrees (net +113.0, TP 5 / SL 21 / 48H 17) — a different settlement run; pick-net sums are used throughout this report, as in ROUND_JAN2021.

## 2. Breakdown by ISO week

### Archive (all ECE, all −32.5 per pick — week totals are just pick counts × −32.5)

| ISO week | Dates (Jan 2021) | Picks | Wins | Net |
|---|---|---|---|---|
| 1 | 4–8 Jan | 11 | 0 | −357.5 |
| 2 | 11–15 Jan | 11 | 0 | −357.5 |
| 3 | 18–22 Jan | 8 | 0 | −260.0 |
| 4 | 25–29 Jan | 10 | 0 | −325.0 |

Worst: weeks 1 and 2 tied (−357.5 each). No week won anything, so there is no "losing week" signal in the archive beyond volume: weeks 1–2 simply had more ECE picks (11 each).

### Twelve

| ISO week | Picks | Settled | Wins | Win % (settled) | Net |
|---|---|---|---|---|---|
| 1 | 9 | 9 | 2 | 22.2% | −85.0 |
| 2 | 12 | 12 | 4 | 33.3% | +15.0 |
| 3 | 12 | 12 | 6 | 50.0% | +164.0 |
| 4 | 10 | 6 | 3 | 50.0% | −47.0 (4 unsettled, 28–29 Jan) |

Best: week 3 (+164.0). Worst: week 1 (−85.0). Week 4's net is understated — its 4 unsettled picks (28–29 Jan, GBPCHF/EURGBP/GBPUSD/EURUSD) are excluded.

## 3. Breakdown by weekday (Mon–Fri)

### Archive

| Weekday | Picks | Wins | Net | Sides |
|---|---|---|---|---|
| Mon | 6 | 0 | −195.0 | BUY 5 / SELL 1 |
| Tue | 6 | 0 | −195.0 | BUY 4 / SELL 2 |
| Wed | 10 | 0 | −325.0 | BUY 8 / SELL 2 |
| Thu | 7 | 0 | −227.5 | BUY 4 / SELL 3 |
| Fri | 11 | 0 | −357.5 | BUY 4 / SELL 7 |

Worst: **Friday (11 picks, −357.5, SELL-heavy 7/11)**, then Wednesday (10 picks, −325.0, BUY-heavy 8/10). Again, this is ECE volume, not cell behaviour — Friday simply had the most fallback picks.

### Twelve

| Weekday | Picks | Settled | Wins | Win % (settled) | Net |
|---|---|---|---|---|---|
| Mon | 9 | 9 | 5 | 55.6% | **+274.5** |
| Tue | 8 | 8 | 5 | 62.5% | +86.5 |
| Wed | 8 | 8 | 3 | 37.5% | −10.5 |
| Thu | 9 | 7 | **0** | **0.0%** | **−205.5** |
| Fri | 9 | 7 | 2 | 28.6% | −98.0 |

**Thursday is the standout in Jan 2021: 0 wins in 7 settled picks, −205.5 pips, and it lost in every ISO week** (wk1 Thu 0/2 −65.0, wk2 0/3 −75.5, wk3 0/2 −65.0, wk4 0 settled / 2 unsettled). It lost across **all 4 cells** (EURGBP 0/2 −43.0, EURUSD 0/2 −65.0, GBPCHF 0/2 −65.0, GBPUSD t2 0/1 −32.5) and **all 3 hours** (11:00 0/2 −65.0, 13:00 0/3 −75.5, 17:00 0/2 −65.0). Monday is the mirror image (+274.5, 5/9), driven by GBPCHF 11 BUY (Mon 2/2 +175.0) and EURGBP 13 SELL (Mon 2/2 +142.0).

**But see §6 before acting on Thursday:** in Jan 2022–2026 Thursday is 16/34 settled, net +202.8, and it was the best weekday in 2022 (+121.5) and 2024 (+79.7). Jan 2021 Thursday looks like noise, not a rule.

## 4. Breakdown by week + weekday

### Archive — worst cells (all −32.5 per pick, so worst = most picks)

| Week+day | Picks | Net | Symbols |
|---|---|---|---|
| wk1 Fri, wk1 Mon, wk3 Fri, wk3 Wed, wk4 Fri, wk4 Wed | 3 each | −97.5 each | EURAUD/GBPCAD heavy; wk3 Wed all BUY (GBPAUD, GBPJPY, GBPNZD) |

No week+day won anything in the archive. The only structure is volume: Friday and Wednesday recur as the heaviest days in weeks 1, 3 and 4.

### Twelve — best and worst week+day

| Week+day | Picks | Wins / settled | Net |
|---|---|---|---|
| wk2 Mon | 3 | 2/3 | +142.5 |
| wk3 Mon | 2 | 2/2 | +142.0 |
| wk1 Mon | 2 | 1/2 | +55.0 |
| wk3 Tue | 2 | 1/2 | +55.0 |
| wk2 Tue | 3 | 2/3 | +45.5 |
| wk3 Fri | 3 | 2/3 | +32.0 |
| wk2 Thu | 3 | 0/3 | −75.5 |
| wk1 Thu | 2 | 0/2 | −65.0 |
| wk2 Fri | 2 | 0/2 | −65.0 |
| wk3 Thu | 2 | 0/2 | −65.0 |
| wk4 Mon | 2 | 0/2 | −65.0 |
| wk1 Fri | 2 | 0/2 | −65.0 |

Monday wins in weeks 1–3 and loses in week 4; Thursday loses in weeks 1–3 and is unsettled in week 4. No week+day cell has more than 3 picks — every week+day conclusion here rests on 2–3 picks.

## 5. Breakdown by check hour, symbol, and cell

### Check hour

| Hour (UTC) | Archive picks / net | Twelve picks | Twelve settled wins | Twelve net |
|---|---|---|---|---|
| 11:00 | 15 / −487.5 | 11 (all GBPCHF BUY) | 5/10 | +102.0 |
| 13:00 | 14 / −455.0 | 20 (EURGBP SELL 12, GBPUSD BUY 8) | 7/18 | +20.5 |
| 17:00 | 11 / −357.5 | 12 (all EURUSD BUY) | 3/11 | −75.5 |

Archive: 11:00 worst by volume. Twelve: 11:00 is the **only winning hour** (+102.0, GBPCHF only); 17:00 is the only losing hour (−75.5, EURUSD only) — hour and symbol are perfectly confounded in Twelve Jan 2021 (each hour = one symbol).

### Symbol / cell — Twelve (the only place cells exist in Jan 2021)

| Cell (symbol hour side tercile x step) | Cell key | Picks | Settled wins | Net | LOSE_WEEKS (DISC) |
|---|---|---|---|---|---|
| EURGBP 13 SELL t0 x3.0 | 10005 | 12 | 6/11 | **+128.0** | (1, 5) |
| GBPCHF 11 BUY t1 x3.0 | 15100 | 11 | 5/10 | **+102.0** | — (none) |
| EURUSD 17 BUY t1 x2.0 | 12721 | 12 | 3/11 | −75.5 | — (none) |
| GBPUSD 13 BUY t1 x3.0 | 17764 | 5 | 1/5 | −42.5 | (1,) |
| GBPUSD 13 BUY t2 x3.0 | 17765 | 3 | 0/2 | −65.0 | (1, 2) |

### Symbol — Archive (all ECE, tercile −1)

| Symbol | Picks | Net | Worst side |
|---|---|---|---|
| EURAUD | 9 | −292.5 | SELL 6/9 |
| GBPCAD | 6 | −195.0 | BUY 3 / SELL 3 |
| EURNZD | 4 | −130.0 | BUY 2 / SELL 2 |
| GBPNZD | 4 | −130.0 | BUY 4/4 |
| EURCAD | 3 | −97.5 | BUY 3/3 |
| AUDUSD | 3 | −97.5 | BUY 3/3 |
| Others (AUDCHF, AUDJPY, CADJPY, EURUSD, GBPAUD, GBPJPY, GBPUSD) | 1–2 each | −32.5 to −65.0 | — |

**No cell is "consistently losing on a specific weekday or ISO week" in Jan 2021 in the archive** — there are no cells there at all. In Twelve, the closest thing is **EURUSD 17 BUY (cell 12721): it lost on Tue (0/2 −65.0), Thu (0/2 −65.0) and Fri (0/2 −65.0), and won only on Wed (2/2 +97.0) and Mon (1/3 +22.5)**. GBPUSD 13 BUY (both terciles) lost on Mon (0/2 −65.0), Wed (0/2 −65.0) and Fri (0/1 −32.5), and won only on Tue (1/1 +87.5, tercile 1).

### What the in-sample "fixes" would have done to Jan 2021 (all in-sample — see §6 for why that matters)

| Rule (applied to Jan 2021 only) | Twelve net: +47.0 → | Archive net: −1,300.0 → |
|---|---|---|
| Block Thursday | **+252.5** (15 wins / 32 settled) | −1,072.5 (33 picks) |
| Block Friday | +145.0 (13/32) | −942.5 (29 picks) |
| Block Thu + Fri | +350.5 (13/25) | −715.0 (22 picks) |
| Drop GBPUSD entirely | +154.5 (14/32) | −1,235.0 |
| Drop EURUSD 17 BUY | +122.5 (12/28) | −1,300.0 (no such cell in archive) |
| EURUSD 17 BUY, Thu/Fri only | +177.0 (15/35) | −1,300.0 |
| Drop GBPUSD tercile-2 x3.0 only | +112.0 (15/37) | −1,300.0 |
| Block ISO week 1 | +132.0 (13/30) | −942.5 (29 picks) |
| Mon + Tue only | +361.0 (10/17) | −390.0 (12 picks, still 0 wins) |
| **Block ECE / tercile −1 (P1)** | +47.0 (unchanged — no ECE picks) | **0.0 (0 picks)** |

## 6. Out-of-sample check — Jan 2022–2026 Twelve (213 picks, 200 settled, +627.1 net)

This was run because every rule above is fitted on 39 settled picks. The check kills most of them:

| Pattern | Jan 2021 | Jan 2022–2026 | 2021–2026 total |
|---|---|---|---|
| **Thursday** | 0/7, −205.5 | 16/34, **+202.8** | 16/41, −2.7 — flat. **Do not block Thursday.** |
| Friday | 2/7, −98.0 | 12/26, +181.1 | 14/33, +83.1 — mixed |
| Monday | 5/9, +274.5 | 15/33, +230.7 | 20/42, +505.2 |
| Tuesday | 5/8, +86.5 | 17/37, +234.7 | 22/45, +321.2 |
| Wednesday | 3/8, −10.5 | 8/31, −269.2 | **11/39, −279.7 — worst weekday overall** |
| ISO week 1 | 2/9, −85.0 | 17/27, +523.2 | 19/36, +438.2 — **do not block week 1** |
| ISO week 2 | 4/12, +15.0 | 10/34, −192.4 | 14/46, −177.4 |
| ISO week 3 | 6/12, +164.0 | 17/39, +266.5 | 23/51, +430.5 |
| ISO week 4 | 3/6, −47.0 | 20/43, +254.4 | 23/49, +207.4 |
| **ISO week 5** | (no picks — Jan ends 29 Jan, wk4) | **4/18, −271.6** | 4/18, −271.6 — worst week, but n=18 and only in years where 29–31 Jan fall in wk5 |
| Mon+Tue vs Wed–Fri | +361.0 vs −314.0 | +465.1 vs +162.0 | +826.1 vs −200.0 — holds in 2021, 2022, 2024; **fails in 2023, 2025, 2026** |
| **EURUSD 17 BUY t1 x2.0 (12721)** | 3/11, −75.5 | 14/44, −99.0 | **17/55, −174.5 — the only consistently losing cell** |
| GBPCHF 11 BUY t1 x3.0 (15100) | 5/10, +102.0 | 17/38, +314.5 | 22/48, **+416.5 — best cell** |
| GBPUSD 13 BUY (both terciles) | 1/7, −107.5 | 13/28, +432.0 | 14/35, +324.5 — Jan 2021 was the exception, not the rule |
| EURGBP 13 SELL t0 x3.0 (10005) | 6/11, +128.0 | 24/51, −67.4 | 30/62, +60.6 |

**Conclusion:** the only week/day/cell patterns that survive out-of-sample are (a) **Wednesday is the worst weekday** (11/39, −279.7 over 6 Jans; worst in 2021 is mild, worst in 2025 is 0/7 −211.5), (b) **ISO week 5 is the worst week** (4/18, −271.6), and (c) **EURUSD 17 BUY is the only consistently losing cell**. Thursday, Friday, week 1 and Mon+Tue-only are all Jan-2021 artefacts.

## 7. Candidate equation changes — proposals for Liam to approve, NOT applied

Nothing below has been edited into any repo file. Each proposal names the exact code location it would change.

### P1 — Hard-block tercile −1 / ECE picks (highest value, lowest risk)
- **Current eq/cell:** `_slot_rows` (line ~2397) sets `cell_key = −1` when `tercile < 0`; `JanStackNFillState.process_slot` → `_ece_pick` fires the every-check-entry fallback when the inner fill makes no pick. The 2026-11-29 learned gate in `_ece_pick` / `_slot_rows` already blocks ECE unless `LEARNED_WIN ≥ 0.5` — and that gate passes 0/40 archive picks.
- **Proposed change:** make tercile −1 a hard refusal in both places: in `_slot_rows`, skip rows with `tercile < 0` entirely (no row, no ECE candidate); in `_ece_pick`, refuse any row with `tercile < 0` even if it somehow passes the learned gate. Log it as DATA ERROR / no-pick, not as a pick.
- **What it would block/add:** all 40 archive Jan 2021 losses (−1,300.0 → 0 picks). Twelve Jan 2021 unchanged (no tercile −1 picks).
- **Risk:** if the H1 ATR feed breaks again, the month goes silent instead of picking ECE — that is the intended trade, but it means a feed bug now looks like "no signal" rather than a visible loss. Mitigate by alerting on tercile −1 rate per slot (e.g. if >50% of symbols are tercile −1 at a slot, raise DATA ERROR loudly instead of silently taking no pick).
- **Status:** partly already in code via the learned gate — verify it is live in the walk path before treating P1 as done.

### P2 — Demote EURUSD 17:00 BUY tercile 1 x2.0 (cell 12721, cell_key 12721)
- **Current eq/cell:** `CELLS["14|17|1|1|2.0"] = (1, 1, 87, 4.91, 63.22)` — N1+N2 eligible, DISC cond_win 63.2%. `DSTAR` keeps it at 2.0.
- **Proposed change:** remove it from `CELLS` (or set its N1/N2 to `(0, 0, …)`), so it can never be a nominator pick; alternatively keep it in CELLS but require it to be a **second pick only** (agreement slots only, never first pick).
- **What it would block/add:** Jan 2021 Twelve: removes 12 picks, 3 wins, −75.5 → net +47.0 → +122.5. Over Jan 2021–2026 it removes the only consistently losing cell (60 picks, 17/55, −174.5).
- **Risk:** DISC says this cell is good (63.2% cond win, expectancy +4.91) — Jan 2021–2026 Twelve may be the noisy sample and DISC the truer one. It is also the **only** 17:00 cell that ever fires in Twelve (all 12 Jan 2021 17:00 picks are this cell), so dropping it empties the 17:00 hour entirely. Check it against the Dukascopy archive before dropping — the archive's EURUSD 17:00 picks are only 2 (both ECE, both lost), so there is no archive support either way.

### P3 — Wednesday gate (new weekday eq)
- **Current eq/cell:** none — weekday is not a dimension anywhere in `cycle60k_best.py`.
- **Proposed change:** add a weekday gate in `_slot_rows` / `process_slot`: on Wednesday, a first pick requires **both nominators to agree** (no single-nominator pick, no ECE, no second pick). A softer version: on Wednesday, raise the learned gate from `LEARNED_WIN ≥ 0.5` to `≥ 0.6` (that would admit only EURUSD 17 BUY t1 0.60, GBPUSD 13 BUY t1 1.00 and GBPUSD 13 BUY t2 0.60 in Jan 2021 — note that admits the two worst Jan 2021 cells, so the agree-only form is better than the 0.6 form).
- **What it would block/add:** Jan 2021 Twelve Wed: 8 picks, 3 wins, −10.5 → agree-only would have blocked most of them (only the Wed EURUSD 17 BUY 2/2 +97.0 was an agreement-type win — see §5). Over 2021–2026, Wednesday is 11/39, −279.7, the worst weekday.
- **Risk:** Wednesday was +63.5 in Jan 2023 and the pattern is fitted on 39 settled picks in 2021 and 39 in 2021–2026. A whole-weekday gate is a blunt instrument — it throws away the Wednesday winners too. Validate on Feb–Dec cycles (do their Wednesdays lose as well?) before applying to January only, let alone to other months.

### P4 — ISO week 5 gate (late-January)
- **Current eq/cell:** `LOSE_WEEKS` already lists ISO week 5 as a losing week for 10 cells (10005, 11663, 11732, 12725, 14308, 15965, 16034, 16181, 17905, 22102), but WDIV only **deprioritises** those cells (ascending overlap sort) — it never blocks a week.
- **Proposed change:** add a week gate in `process_slot`: in ISO week 5, require both nominators to agree **and** `LEARNED_WIN ≥ 0.5` for the cell; otherwise no pick. (Week 5 in January is only 29–31 Jan, so this affects at most 9 slots per year.)
- **What it would block/add:** Jan 2021 has no week-5 picks, so it changes nothing there. Jan 2022–2026 week 5: 25 picks, 4/18 settled wins, −271.6 — the gate would have removed most of that loss.
- **Risk:** n=18 settled, and week 5 exists only in some years (2022–2026, not 2021). It may be a small-sample artefact of the Jan 29–31 weekend effect. Also, week 5 is already partially handled by WDIV — measure whether the gate adds anything over WDIV alone before applying it.

### P5 — New learned week/day tables (the systematic "add more eq" — recommended as the next step, not a one-off block)
- **Current eq/cell:** `LEARNED_WIN` / `LEARNED_EXP` (18 cells, fitted on Jan 2021–2023, gate `LEARNED_WIN ≥ 0.5` in `_learned_admit`).
- **Proposed change:** add two tables in the same shape, fitted on the Jan 2021–2026 Twelve walks (213 picks, 200 settled — the files already exist in `data/twelve_memory/cycle60k_202*-01.json`):
  - `WEEKDAY_WIN["cell|weekday"]` and `ISOWEEK_WIN["cell|iso_week"]` — settled win rate per cell per weekday / per ISO week, with a minimum-n floor (e.g. n ≥ 3) below which the table reads "no data" and the gate does not fire.
  - A new gate `_weekday_admit(cell, weekday, iso_week)` in `_slot_rows` and `_ece_pick`, alongside `_learned_admit`: a cell is admitted on a given weekday only if its weekday win rate (where n ≥ 3) is ≥ 0.5, and likewise for ISO week. Where there is no data, fall back to the existing `LEARNED_WIN` gate (do not block on absence).
  - This is the correct form of "add more eq for a specific week and day pattern": it is a table, not a hard-coded weekday, and it can be refitted when more memory is created.
- **What it would block/add:** on Jan 2021 it would have blocked the Thursday picks of EURUSD/EURGBP/GBPCHF/GBPUSD (their Thursday win rates in 2021–2023 are low) while keeping Monday GBPCHF/EURGBP — but see the risk: Thursday's 2021–2023 weekday rate is dragged down by Jan 2021 itself, so fit the tables on 2021–2023 and **test on 2024–2026** before trusting them.
- **Risk:** fitting and testing on the same 213 picks is circular. The tables must be fitted on one era (e.g. 2021–2023) and validated on a held-out era (2024–2026) with the whole-cycle replay (§8) before any live use. A weekday table with n=2–3 per cell-weekday will be mostly "no data" — the floor matters more than the threshold.

### Explicitly NOT proposed
- **Thursday block:** Jan 2021 says 0/7 −205.5; Jan 2022–2026 says 16/34 +202.8. Do not block Thursday.
- **ISO week 1 block:** Jan 2021 says −85.0; Jan 2022–2026 says +523.2. Do not block week 1.
- **Mon+Tue only:** +361.0 in Jan 2021, but it fails in 2023, 2025 and 2026. Do not restrict the month to Mon/Tue.
- **Dropping GBPUSD 13 BUY:** Jan 2021 says −107.5; Jan 2022–2026 says +432.0. Jan 2021 was the exception.

## 8. What "run the whole cycle" means

"Round" as used in the previous report meant **one month-year replay** (Jan 2021, 60 slots). "Run the whole cycle" means something bigger, and it has two different senses — do not confuse them:

### (a) Whole cycle = the full January system, all years
- **Walk which months/years:** January only, cycle60k, **every year the memory covers** — Jan 2016–2026 in the historical archive (`data/walk_ledgers_hist/cycle60k_2016.json` … `cycle60k_2025.json`, 10 files) and Jan 2021–2026 in Twelve memory (`data/twelve_memory/cycle60k_2021-01.json` … `cycle60k_2026-01.json`, 6 files). That is the "whole cycle" for January.
- **On what data:** Twelve Data H1/M15/M5 fetched live via `core/twelve_memory_section.py:build_memory(month=1, year=YYYY)`, or — for a stored-data replay — the already-downloaded Twelve frames / local candle store (`data/multi_symbol_field10_20260701.sqlite3`, restored from `dalakrue/fx-data` `cache_parts/`). Every slot is gated 28/28; incomplete slots are healed (one fresh Twelve re-fetch, then M5→M15 assembly) or recorded DATA ERROR, and the walk continues in order.
- **With what state file:** a **throwaway state file in a temp directory** (`tempfile.mkdtemp(prefix="twelve_memory_")` in `build_memory`), started empty. Live ledgers (`data/walk_ledgers_new8/cycle60k.json`) are **never** touched by a memory build. The walk's own state is the `FillState` / `JanStackNFillState` in memory, persisted only into the build output (below). Precheck (check −30 / −10 min) is read-only and never writes memory; only the check step advances state.
- **What "create more memory" means:** each `build_memory` run writes a new **Twelve Memory Building output file**: `data/twelve_memory/<cycle>_<YYYY>-<MM>.json` (e.g. `cycle60k_2021-01.json`) plus a `_precheck.json` companion when run in PRECHECK mode, plus an XLSX export. "More memory" = more of those files — more month-years walked on Twelve data, so future `_past_ledger` comparisons and `LEARNED_*` / `WEEKDAY_*` fittings have more settled picks to learn from. The files already present are Jan 2021–2026 for cycle60k; "more" would mean Jan 2016–2020 (not yet built for cycle60k on Twelve), or the same for the other 11 monthly cycles.

### (b) Whole cycle = all 12 monthly cycles
- **Walk which months/years:** all 12 live cycles in `core/signal_mode.py:259` `MONTH_SYSTEMS` — Jan cycle60k (11, 13, 17 UTC), Feb cycle85s (11, 13, 16), Mar cycle86o (11, 16, 17), Apr cycle87p (16, 17, 18), May cycle88t (0, 16, 18), Jun cycle89x (1, 15, 18), Jul cycle78m (15, 17, 18), Aug cycle67w (1, 16, 17), Sep cycle91z (1, 11, 18), Oct cycle92l (15, 17, 18), Nov cycle93aj (13, 15, 17), Dec cycle94t (11, 13, 14) — each for the years its memory covers (historical archive: 110 files + `index.json`; Twelve memory: per-cycle `cycleXX_YYYY-MM.json` files, e.g. cycle67w Aug 2020–2026, cycle78m Jul 2020–2026).
- **On what data / state:** same as (a), one `build_memory(month, year)` per month-year, each on its own throwaway state file. This is 12× the work of (a) and needs Twelve Data quota (9-key pool, 8 credits/key/min, daily limit 800) — it is a multi-day job, not one run.
- **For the equation work in this report, sense (a) is the right scope first:** finish January 2016–2026 on Twelve, refit `LEARNED_*` + the proposed `WEEKDAY_*` / `ISOWEEK_*` tables on 2021–2023, validate on 2024–2026, and only then consider sense (b) to test whether Wednesday / week-5 / EURUSD-17 patterns hold in other months.

### What a "whole cycle" run would cost / need
- Twelve Data keys (9-key pool, in Streamlit Secrets — **not available in this environment**, which is why this report is a stored-data analysis, not a live re-walk).
- No live trading: ADX Quant Pro is a regime-ranking dashboard, not a live-trading app. A memory build is a replay.
- Per month-year, `build_memory` downloads that month's H1/M15/M5 for all 28 symbols plus lead-in, in ≤5000-bar calls, 2 s pacing, ≤6 chunks, then walks ~60 slots in order.

## 9. Caveats

- All Jan 2021 numbers use `fill.picks[].net` (settled only), as in ROUND_JAN2021. `fill.run_net` and `twelve_build.live_replay.totals` disagree with those sums (see §1) — their meanings were not established here.
- Week/day cells have n=2–3 picks in Jan 2021 and n=18–51 in 2021–2026. Every weekday/week rule in §7 is a hypothesis fitted on small n. The out-of-sample check in §6 is the minimum before any of them is applied.
- The local copies used here are from the partial clone at `~/workspace/repos/StockSystem/` (stopped part-way, see STUDY.md). The two Jan 2021 files were verified against live GitHub in ROUND_JAN2021 (Twelve: 62,476 bytes, blob SHA `e3caf700…` matches; Archive: 22,344 bytes, spot-check matches). The Jan 2022–2026 files used in §6 were **not** re-verified against live GitHub in this analysis.
- No repo file was edited. No live API was called. No live ledger was written.
