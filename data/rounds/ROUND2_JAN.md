# Round 2 — January cycle60k, whole discovery years (2016–2023)

**Status:** stored-data replay + revised cycle file built. **No live re-walk, no live ledger writes, no GitHub upload/push, repo copy untouched.**
**Revised file:** `~/workspace/stock-system/cycle60k_best_R2.py` (workspace copy only — NOT the live main file)
**Priority:** win rate first, and do not reduce average entries per day.
**Headline answer: Round 2 as coded improves win rate but does NOT restore entries per day.** See §4 — the 17:00 hour cannot be replaced under the filed learned table, so days with 3 entries stay at 0. That is the decision Liam has to make; it is not hidden in the tables.

## 0. Method

- Net = sum of `fill.picks[].net`, settled only (net not null), win = net > 0, win% = wins / settled.
- Avg entries/day = delivered picks / days with at least one pick (the definition used in Round 1). Max 3/day = one per check hour (11, 13, 17 UTC).
- DISC = slot year ≤ 2023 (`cycle60k_best.py:2850-2851`); audit = 2024–2026.
- Files: `data/walk_ledgers_hist/cycle*_YYYY.json` (archive) and `data/twelve_memory/cycle*_YYYY-MM.json` (Twelve), local partial clone. Only the two Jan 2021 files were verified against live GitHub (ROUND_JAN2021); all other files used here were **not** re-verified.
- Twelve Data keys: MEMORY.md now records Twelvedata, Twelvedata2 and Twelvedata3 connected on 2026-11-30 (boxes 3–9 also sent). This round is stored-data only and does not use them; a live re-walk would.

## 1. Lowest win-rate month — confirmed: January

### Archive DISC 2016–2023 (walk_ledgers_hist, settled picks only)

| Month | Cycle | Years | Delivered | Settled | Wins | Win% | Net |
|---|---|---|---|---|---|---|---|
| **January** | **cycle60k** | 8 | 421 | 421 | 31 | **7.36%** | −9,962.5 |
| March | cycle86o | 8 | 501 | 491 | 84 | 17.11% | −6,769.5 |
| December | cycle94t | 4 | 250 | 18 | 4 | 22.22% | −105.0 |
| November | cycle93aj | 8 | 488 | 473 | 172 | 36.36% | +1,876.8 |
| February | cycle85s | 8 | 484 | 463 | 184 | 39.74% | +3,664.0 |
| April | cycle87p | 8 | 464 | 451 | 188 | 41.69% | +3,613.6 |
| September | cycle91z | 5 | 308 | 304 | 139 | 45.72% | +1,760.0 |
| July | cycle78m | 7 | 461 | 453 | 218 | 48.12% | +3,057.5 |
| October | cycle92l | 5 | 242 | 239 | 151 | 63.18% | +3,034.3 |
| August | cycle67w | 4 | 0 | 0 | 0 | n/a | 0.0 |
| May | cycle88t | 8 | 0 | 0 | 0 | n/a | 0.0 |
| June | cycle89x | 8 | 0 | 0 | 0 | n/a | 0.0 |

- **January is the lowest archive-DISC month by a wide margin** (7.36%, next March 17.11%). December's 22.22% rests on only 18 settled of 250 delivered — unreliable, not a contender.
- May, June and August are **unrankable, not lowest**: 0 delivered / 0 settled picks in the archive files (and 0 in Twelve too for May/June). No data, not a low win rate.
- Archive all-years (2015–2025, for context): January 7.45% (38/510) still lowest, March next at 16.57% (110/664).

### Twelve DISC, year ≤ 2023 (twelve_memory) — a different answer, and why it does not change the month

| Month | Cycle | Years | Delivered | Settled | Wins | Win% | Net |
|---|---|---|---|---|---|---|---|
| December | cycle94t | 4 | 83 | 3 | 0 | 0.00% | −97.5 |
| **July** | **cycle78m** | 4 | 231 | 225 | 65 | **28.89%** | −212.5 |
| October | cycle92l | 4 | 144 | 142 | 53 | 37.32% | +345.0 |
| September | cycle91z | 4 | 190 | 186 | 70 | 37.63% | +486.0 |
| **January** | **cycle60k** | 3 | 120 | 112 | 48 | **42.86%** | +696.0 |
| February | cycle85s | 3 | 172 | 163 | 76 | 46.63% | +1,947.5 |
| August | cycle67w | 4 | 31 | 31 | 16 | 51.61% | +124.0 |
| November | cycle93aj | 4 | 38 | 36 | 20 | 55.56% | +885.5 |
| April | cycle87p | 4 | 39 | 39 | 23 | 58.97% | +653.5 |
| March | cycle86o | 3 | 22 | 20 | 13 | 65.00% | +813.0 |
| May / June | cycle88t / 89x | 4 | 0 | 0 | 0 | n/a | 0.0 |

- December's 0.00% is **3 settled picks out of 83 delivered** (2020: 0 settled, 2021: 1, 2022: 2, 2023: 0) — meaningless as a ranking, not a lowest month.
- Among well-settled Twelve months, **July is lowest at 28.89%** (225 settled), January is 42.86%. Twelve overall (2020–2026): July 30.05% (125/416) still lowest well-settled month.
- **Round 2 still uses January, cycle60k**, for three reasons: (1) the original lowest-win-rate criterion was the archive walk, where January is lowest by 10pp with 421 settled picks; (2) all the eq proposals (P1/P2/P4, LEARNED_WIN, LOSE_WEEKS) were fitted for January/cycle60k and do not transfer to July/cycle78m without refitting; (3) Round 1 was January, so Round 2 is comparable. **July/cycle78m is the correct next round if Liam wants the Twelve-lowest month** — it needs its own eq analysis first.

## 2. Revised cycle file — Round 2

**File:** [cycle60k_best_R2.py](sandbox://workspace/stock-system/cycle60k_best_R2.py) — 3,710 lines (source 3,436 + 274 net).
**Source:** `/home/hatch/workspace/repos/StockSystem/core/cycle60k_best.py`, copied verbatim, edited only in the workspace copy.
**Verification:** `python3 -m py_compile` → OK. Unified diff vs source: 285 added lines, 11 removed (420 diff lines, 15 hunks). 19 `# R2:` comment markers. Repo copy md5 unchanged (`f98f0da8…`).
**Unchanged:** `CHECK_HOURS` (11, 13, 17 UTC), `MAX_HOLD`, `COST_PIPS`, and all `CELLS` / `DSTAR` / `LOSE_WEEKS` / `LEARNED_WIN` values.

### Changes, each marked `# R2:` in the code

| Change | Where | What it does |
|---|---|---|
| P1 hard-block tercile −1 / ECE | `_slot_rows`, `_ece_pick`, `_R2_TERCILE_MINUS1` counter | Rows with tercile < 0 are skipped entirely; `_ece_pick` refuses any tercile −1 row. If >50% of symbols at a slot are tercile −1, a loud `DATA ERROR [R2 P1] …` alert goes to stderr and a counter is kept — a feed break looks like an alert, not silent "no signal". |
| P2 EURUSD 17 BUY agree-only | `_r2_is_eurusd_cell`, `_r2_eurusd_allowed`, `FillState._slot_picks`, `_ece_pick` | Cell `14\|17\|1\|1\|2.0` (cell_key 12721) may never be a **first** pick on its own. It may fire only when both nominators agree on it, or as a second pick at an agreement slot. Evidence: +85.5 DISC, −260.0 audit, 17/55 overall, −174.5. |
| P4 ISO week 5 agree-only | `_r2_week5_allowed`, `FillState._slot_picks`, `_ece_pick` | In ISO week 5, a first pick requires both nominators to agree **and** `LEARNED_WIN ≥ 0.5` for that cell; otherwise no pick. Evidence: archive DISC week 5 (42 picks, 2 wins, 4.76%), audit week 5 (4/16, −206.6). |
| REPLACEMENT | `_r2_replacement_pick`, `FillState._slot_picks`, `FillState._ev`, `JanStackNFillState` census | See §2.1. Replacement picks are labelled `layer: "r2-replacement"` and counted (`r2_replacements`, `r2_blocked_p2`, `r2_blocked_week5`). |

### 2.1 Replacement rule, in plain words

When the first pick at a check hour is blocked by P2 or P4, the slot does not go empty: walk the nominators' ranked lists in order (N1's list first, then N2's) and take the first row that (a) is not tercile −1, (b) passes the learned gate, (c) is on a symbol not already open and not the blocked symbol, and (d) is not itself P2- or week-5-blocked. It fires inside `FillState._slot_picks`, where the first pick is chosen, so it works for both the "name" and "off" orderings and the PROTECTION comparison still sees it.

**Two limits found while building it (documented in the file header, not hidden):**
1. **Replacement is nearly vacuous at 17:00.** Under the filed `LEARNED_WIN` table, the EURUSD cell is the *only* learned-admitted cell at hour 17, so a P2-blocked 17:00 slot has no eligible replacement and empties. Replacement works at 11:00/13:00 (week-5 cases). This is a property of the filed tables, not an implementation gap.
2. **Scope boundary:** the BMR/WIDE/MRP loss-replacement tiers in `JanStackNFillState.process_slot` were *not* gated — they replace losing picks, not first picks, so the EURUSD cell could still appear there with layer `bmr`/`wide`/`mrp`. The ECE fallback can still fill an otherwise-empty slot with a *different* learned-admitted row (layer `ece`). The week-5 gate reads `LEARNED_WIN` as filed, whose 185-pick claim does not reproduce from stored files (P6, unresolved) — verify live before trusting it.
3. One real bug found and fixed during smoke tests: after a replacement, the blocked row came back as the second pick. Fixed — a week-5-blocked row can no longer return as second pick; the P2 cell *can* return as second pick at an agreement slot, which is its explicitly allowed form.

Smoke tests (synthetic rows, `/tmp/r2_test.py`, all passed): P1 with H1 missing → 0 rows + stderr alert; P2 EURUSD top of N1 only → slot empty, blocked counted; both nominators' tops = EURUSD → allowed; EURUSD as second pick at agreement slot → allowed; week-5 agree slot with top cell learned 0.389 → blocked, replaced by GBPUSD 13 BUY (learned 1.0) as `r2-replacement`; week-5 disagree slot → empty, no replacement; `_ece_pick` refuses the EURUSD cell and refuses everything in week 5.

## 3. Replay results — win rate first

All Twelve picks are layer `first`, source `MAIN` — **no second picks and no agreement flag are recorded in the stored files**. So P2/P4 "agree-only" cannot be measured from stored files: we do not know which EURUSD / week-5 picks were agreement picks. Round 2 is therefore reported as a **range**, not a point estimate:
- **F (no replacement)** = full drop of EURUSD + block week 5. This is the lower bound on picks / upper bound on win% for the agree-only rule (it assumes 0% of blocked picks were agreement picks).
- **R2-realistic** = F + replacement of the only slots the code can actually replace (week-5 non-EURUSD slots, §4), at the other-cells rate. This is the central estimate for the file as built.
- **R2-optimistic** = F + replacement of *every* blocked slot at the other-cells rate. The file build proves this is **unattainable at 17:00** under the filed learned table — it is shown only to bound the upside.

Replacement proxy used for the bounded estimates: the other 4 firing cells in Twelve overall — 145 settled, 66 wins, **45.52% win, +5.53 pips/pick mean** (DISC 45.24% / +7.27, audit 45.90% / +3.13). Floor proxy: replacement picks as bad as EURUSD itself (30.9% win, −3.17 mean).

### Twelve — baseline vs F vs R2

| Set | Baseline win% / net | F (no repl.) win% / net | R2-realistic win% / net | R2-optimistic win% / net |
|---|---|---|---|---|
| DISC 2021–23 | 42.86% (48/112) / +696.0 | 46.34% (38/82) / +675.5 | **46.32% (38.9/84) / +686.6** | 46.12% (51.7/112) / +841.4 |
| Audit 2024–26 | 39.77% (35/88) / −68.9 | 48.00% (24/50) / +235.2 | **47.55% (29.0/61) / +296.0** | 46.93% (41.3/88) / +445.3 |
| **Overall 2021–26** | **41.50% (83/200) / +627.1** | **46.97% (62/132) / +910.7** | **46.84% (67.9/145) / +982.5** | **46.48% (93.0/200) / +1,286.7** |
| Jan 2021 only | 38.46% (15/39) / +47.0 | 42.86% (12/28) / +122.5 | **42.86% (12/28) / +122.5** | 43.61% (17.0/39) / +183.3 |

- **Round 2 win-rate improvement (realistic, overall): 41.50% → 46.84%, +5.34pp, net +627.1 → +982.5 (+355.4 pips).** Audit is where it pays: 39.77% → 47.55%, +7.78pp, net −68.9 → +296.0.
- R2-realistic is slightly *below* F on win% (−0.13pp overall) because replacement picks dilute the kept set, but *above* F on net (+71.8 pips) — the replacements add average-cell profit.
- Floor check (replacements as bad as EURUSD): overall 45.53% / +869.4 — still above baseline on both win% and net. If replacements were worse than EURUSD, R2 would fall back toward baseline; that is the risk the live re-walk must test.
- Jan 2021 realistic = F exactly: Jan 2021 has no week-5 picks, and all 12 blocked picks are EURUSD 17:00 with no replacement. Its R2-optimistic number (43.61%) is unattainable as coded.

### Blocked sets (Twelve overall)

| Blocked set | Delivered | Settled | Wins | Net |
|---|---|---|---|---|
| EURUSD 17 BUY (all 17:00) | 60 | 55 | 17 | −174.5 |
| ISO week 5 (all hours) | 25 | 18 | 4 | −271.6 |
| Overlap (EURUSD + week 5) | 9 | 5 | — | — |
| **Blocked, total (F)** | **76** | **68** | **21** | **—** |
| Replaceable as coded (week-5 non-EURUSD, 11:00/13:00 only) | 16 | 13 | 4 | −109.1 |
| Not replaceable as coded (EURUSD 17:00) | 60 | 55 | 17 | −174.5 |

### Archive DISC 2016–2023

| Set | Win% | Net | Picks |
|---|---|---|---|
| Baseline | 7.36% (31/421) | −9,962.5 | 421 delivered, 168 days, 2.51/day, 103 days with 3 |
| **P1 (R2)** | — (0 picks, win% undefined) | **0.0** | **0 picks** |

All 421 archive DISC picks are ECE, tercile −1 — P1 removes the whole −9,962.5 loss by not trading on the broken feed. That is not a win-rate improvement; it is a loss removal. Twelve is unchanged by P1 (0 ECE picks there).

## 4. Entries per day — the condition Round 2 does NOT meet as coded

| Set | Baseline delivered / avg/day / days-3 / max | F delivered / avg/day / days-3 / max | R2-realistic delivered / avg/day / days-3 / max |
|---|---|---|---|
| DISC | 120 / **1.94** / 11 / 3 | 87 / 1.55 / 0 / 2 | 89 / 1.53 / 0 / 2 |
| Audit | 93 / **1.69** / 8 / 3 | 50 / 1.25 / 0 / 2 | 64 / 1.25 / 0 / 2 |
| **Overall** | **213 / 1.82 / 19 / 3** | **137 / 1.43 / 0 / 2** | **153 / 1.40 / 0 / 2** |
| Jan 2021 | 43 / **2.15** / 5 / 3 | 31 / 1.55 / 0 / 2 | 31 / 1.55 / 0 / 2 |

- **R2-realistic restores only 16 of 76 blocked slots.** Avg/day stays ~1.40 (vs baseline 1.82, vs F 1.43 — the small dip vs F is a days-count quirk: replacements add picks on 13 extra low-count days), and **days with 3 entries stay at 0, max/day stays at 2**, because every 17:00 slot is EURUSD and has no eligible replacement under the filed learned table.
- R2-optimistic (replace every blocked slot) *would* restore baseline (213 delivered, 1.82/day, 19 days with 3) — but the file build proves it cannot happen as coded at 17:00.
- **What would restore 3/day:** admit a 17:00 replacement cell — e.g. EURUSD 17 BUY t2 x3.0 (DISC cond_win 59.6%, exp +7.27), AUDUSD 17 BUY t1 x3.0 (64.7%, +6.83), or EURJPY 17 BUY t2 x3.0 (61.5%, +10.71) — by relaxing the learned gate at 17:00, or adding a new 17:00 eq. None of those 11 other 17:00 CELLS ever fired in Twelve 2021–2026, so their realised win/net is unknown; this is untested and needs a live re-walk. It is **not** in the R2 file.
- **Decision for Liam:** (a) accept fewer entries/day (max 2, ~1.40/day) in exchange for +5.34pp win rate, or (b) add a 17:00 replacement eq first, then re-walk, or (c) keep EURUSD as a first pick (no P2) — then the win-rate gain shrinks toward baseline. Round 2 as built is option (a).

## 5. Caveats — read before quoting these numbers

1. **In-sample filter effects, NOT a re-walk.** Blocking a pick changes later fill state (1-open-per-symbol, second-pick gate, protection), so a real re-walk will differ. DISC numbers are fitted on the same data they are measured on; audit is the honest test.
2. **Agree-only cannot be measured from stored files.** All stored picks are layer `first`, source `MAIN`; no agreement flag exists. F is the 0%-agreement bound; the true R2 (with agreement survivors + replacement) lies between F and baseline on picks, and between F and the optimistic bound on win%.
3. **Replacement quality is assumed, not observed.** No replacement cell ever fired in Twelve 2021–2026. The central estimate assumes replacements behave like the other firing cells (45.52% / +5.53); the floor assumes they behave like EURUSD (30.9% / −3.17).
4. **P1 on archive = 0 picks.** Report as "0 picks / 0 net", never as a win%.
5. **Win% and net can move opposite ways** (DISC: F win% +3.48pp but net −20.5 vs baseline). Judge Round 2 on win% *and* net *and* audit, not on DISC win% alone.
6. **Small n.** DISC week 5 is 4 picks (2 settled); audit week 5 is 21 picks. Jan 2026 Twelve file is partial (20 picks / 63 slots).
7. **Files not re-verified vs live GitHub** except the two Jan 2021 files. The 2016–2020 / 2022–2026 files used here come from the partial local clone.
8. **P6 unresolved:** the code's `LEARNED_WIN`/`LEARNED_EXP` (185 picks, 75 wins, +822.5) does not reproduce from stored Twelve DISC (120 picks, 48 wins, +696.0). The R2 gates read the filed tables as-is; resolve P6 before trusting the learned gate live.

## 6. Next steps (not done in this round)

1. **Live re-walk (the true test):** `build_memory(month=1, year)` for Jan 2016–2026 with the R2 file, on throwaway state files, comparing new memory files pick-for-pick against the stored ones. Needs Twelve Data keys — Twelvedata, Twelvedata2 and Twelvedata3 are now connected; the 9-key pool is still not full.
2. **P7:** build Twelve memory for Jan 2016–2020 (the missing half of DISC) so week/day tables can be fitted on more than 120 picks.
3. **P6:** reconcile the filed `LEARNED_WIN`/`LEARNED_EXP` with the stored Twelve DISC walk before refitting any learned table.
4. **July round:** if Liam wants the Twelve-lowest month, July/cycle78m needs its own eq analysis (28.89% DISC, 30.05% overall) — do not reuse January's P2/P4 there.
5. **Upload/replace main:** only after the live re-walk confirms the win-rate gain *and* Liam decides on the entries/day trade-off in §4. The R2 file is a workspace proposal copy only.
