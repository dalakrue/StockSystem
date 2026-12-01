# Rounds 3–6 for November + December — cycle93aj / cycle94t

**Date:** 2026-11-30. **Method:** Rounds 1–2 method (ROUND_NOV_DEC.md) —
normal rounds, entries untouched, 1-for-1 swaps only, stored evidence only,
DISC vs audit. **Stored files only. NO live Twelve API, NO API keys used,
no GitHub push, no repo edits, no live ledger writes.**
**Starting point:** R2 files (`cycle93aj_best_R2.py`, `cycle94t_best_R2.py`).
Prior scripts reused from `/tmp/novdec/` (`analyse*.py`, `build_r2.py`);
new scripts: `r3_analysis.py`, `r3_replay_survey.py`, `r3_replay_join.py`,
`r5_analysis.py`, `build_r4_r6.py`, `test_r4_r6.py`.

## THE LAW (standing, Liam)

> **NO cycle process, ever, may reduce entries per day, no matter what.
> Improve win rate ONLY without reducing entries/day.**
> **If there is no signal at a check, the second-best candidate MUST be
> considered as the main entry signal.**
> Focus priority on improving win rate.

Consequences applied here, as in Rounds 1–2: any proposal that drops/blocks
a pick without a 1-for-1 replacement at the same slot is REJECTED. Any
claimed gain must improve win% in BOTH eras (DISC and audit) on stored
evidence, or be labelled **PROXY / UNVALIDATED** and never presented as a
verified gain.

## Baselines (unchanged from Rounds 1–2 — fill basis, the official basis)

| Month | Delivered | Settled | Wins | Win% | Net | Entries/day (processed) | Days with 3 |
|---|---|---|---|---|---|---|---|
| Nov cycle93aj | 74 | 67 | 36 | 53.73% | +1,185.8 | 0.52/day (1.04 on days-with-picks) | 0, max 2 |
| Dec cycle94t | 121 | 3 | 0 | UNMEASURABLE | −97.5 | 0.98/day (1.48 on days-with-picks) | 5, max 3 |

- Nov DISC 2020–2023: 38 delivered, 36 settled, 20 wins, 55.56%, +885.5.
  Audit 2024–2026: 36 delivered, 31 settled, 16 wins, 51.61%, +300.3.
- Dec DISC: 83 delivered, 3 settled, 0 wins, −97.5. Audit: 38 delivered,
  0 settled. (Fill basis.)

## NEW in Round 3 — a second Dec measurement: the stored live_replay

The Dec memory files carry `twelve_build.live_replay`: one row per delivered
pick (slot, symbol, direction, entry/exit px, reason TP/SL/48H, gross, net),
generated at build time and stored in the file. Rounds 1–2 used only
`fill.picks` (net None for persym picks) and missed it. **Using it now uses
no live API — it is stored evidence.** It settles all 121 Dec picks:

| Basis | Delivered | Settled | Wins | Win% | Net |
|---|---|---|---|---|---|
| **Dec REPLAY basis (new)** | 121 | 121 | 70 | **57.85%** | **+2,221.2** |
| Dec replay DISC 2020–2023 | 83 | 83 | 51 | 61.45% | +1,558.1 |
| Dec replay audit 2024–2025 | 38 | 38 | 19 | 50.00% | +663.1 |
| Dec replay by hour | 11:00 34/50, 68.00%, +1,245.0 | 13:00 19/34, 55.88%, +666.8 | 14:00 17/37, 45.95%, +309.4 |
| Dec replay reasons | TP 27, SL 39, 48H 55 (of 121) |

Cross-checks for the replay (do them before trusting it):

- The 3 fill-known Dec picks (all ECE layer, −32.5 each) agree **3/3**
  with their replay rows (all SL −32.5).
- On Nov, replay vs fill per pick (same picks, slot-joined): **agree 42,
  disagree 25, replay-only 7** (the 7 fill-unsettled picks). **All 42
  agreements are TP/SL rows; all 25 disagreements are 48H rows (0/25
  agreement on 48H), with 6 win/loss sign flips.** On those 25 rows:
  replay 20/25 wins, +447.9; fill 18/25 wins, +390.8 (replay +57.1 net).
  The two settlement methods price the 48H close differently (different
  bar basis) — TP/SL outcomes are identical, 48H exits are not.
- Nov replay basis as a whole: 74 settled, 40 wins, 54.05%, +1,193.0
  (DISC 23/38, 60.53%, +873.0; audit 17/36, 47.22%, +320.0) — within
  0.3pp / +7.2 net of the fill baseline (36/67, 53.73%, +1,185.8).
  The Nov baselines agree; the Dec replay baseline is therefore usable
  **as a replay-basis measurement, with a stated 48H-method caveat**:
  55 of 121 Dec rows are 48H, and on Nov the replay is ~8pp more
  generous than fill on 48H win% (20/25 vs 18/25). The Dec fill-basis
  win% remains unknown (3 settled picks). Nothing in Rounds 3–6 treats
  the Dec replay baseline as fill-equivalent.

---

## Round 3 — the four assigned ideas

### R3(a) Wednesday wk1–3 fallback prune re-deal (Nov, 6 drops)

- Census (check = precheck, identical every year): 2020 ×0, 2021 ×1,
  2022 ×0, 2023 ×1, 2024 ×2, 2025 ×1, 2026 ×1 — **total 6**.
- **The 6 pruned picks' identities (symbol/side/slot) are NOT recoverable
  from stored files.** Only the count and years are known. Precheck
  cannot reveal them either (its census is identical to check's).
  The 6 precheck-delivered picks at Wed wk1–3 empty slots (2020-11-04
  GBPJPY, 2021-11-03 USDCHF, 2022-11-09 USDCHF, 2024-11-06 USDJPY,
  2024-11-20 GBPJPY, 2026-11-18 GBPNZD) are in **different years** than
  the 6 drops, so they are **not** the pruned picks (count coincidence
  only, 6 = 6).
- Class evidence (from the prune's own fit comment in the cycle file):
  fallback Wednesday wk1–2 picks are **0 wins in check (0/3 DISC, 0/4
  audit)** and week-3 fallback picks are also negative — the pruned
  class loses in **both eras** — while admitted-cell Wednesday picks
  are winners in unseen years (precheck unseen admitted Wed +230.0;
  check unseen admitted Wed +59.5).
- **Verdict: implementable as a re-deal, PROXY grade.** Re-dealing a
  0-win class to an admitted-cell row at the same slot is directionally
  positive in both eras, but the replacement's realised net at those 6
  slots is UNKNOWN (candidate rows are not in stored files), so the gain
  is unquantifiable. Applied in R4 (Nov only). Entries: can only ADD
  (at most 6 picks) vs R2.

### R3(b) Gate re-deal at the 326 Nov gate-dropped slots (learned EXP ranking)

- **No new code change — R2-2 already implements this.** Round 3
  quantifies what stored evidence can and cannot say:
  - **Knowable:** 326 drops (2020 ×33, 2021 ×50, 2022 ×52, 2023 ×54,
    2024 ×46, 2025 ×46, 2026 ×45). Empty slots 336 = **326 gate + 6 Wed
    + 4 slots with no candidate at all** (parb dealt nothing).
    Precheck delivered a pick at **36** empty check slots — a lower
    bound on slots with a candidate row at precheck time.
  - **Unknown:** candidate rows, their learned EXP, and their realised
    nets at the dropped slots. Stored files record only the picked row
    per slot, not the candidate pool. Coverage of the R2-2 re-deal
    (how many of the 326 slots gain a pick) is unknown until the live
    re-walk.
- **Verdict: nothing further testable from stored files. R2-2 stands.**

### R3(c) Dec settlement-carry run on stored Dec+January data

- **The carry CANNOT be run from stored bars — no January M15 bars exist
  anywhere stored:**
  - Local candle store: `candle_store` **0 rows**, `candles` **0 rows**.
  - January `cycle60k_YYYY-01.json` files (2021–2026; no 2020-01) contain
    January **picks**, not bars — they cannot settle Dec picks.
    Dec files themselves contain delivered + fill picks only, no bars.
  - `m5_twelve` is AUD-pairs-only M5, 2020–2021 — wrong timeframe,
    wrong coverage; not used.
  - `fx-data/cache_parts` was **NOT extracted** (no approval, per task).
  - Only 9 of the 118 unsettled Dec picks entered Dec 29–31 (their 48h
    windows cross into January); the other 109 entered Dec 1–28, so the
    unsettled state is a build-window artefact, not only a year-boundary
    one.
- **But the carry's purpose is already achieved from stored files:**
  `twelve_build.live_replay` settles all 121 Dec picks (see the new
  baseline above: 70 wins, 57.85%, +2,221.2). The R2 `carry_settle_dec_pick`
  function stays as the build fix for future builds; no code change in R4.
- **Verdict: carry un-runnable from stored bars; measurement obtained
  instead from stored live_replay. Dec is now measurable (replay basis).**

### R3(d) P6-Nov reconciliation: 458 candidate rows vs 36 settled DISC picks

- **RECONCILED — and it is not a bug. `sum(CELL93AJ_N) = 458` exactly.**
  DISC check evaluated parb picks = **229** = 38 delivered + 189 gate
  drops + 2 Wed drops. **458 = 2 × 229**: every DISC parb pick evaluated
  twice — once in check, once in precheck (check+precheck pooled, as the
  fit comment says). The 458 rows are candidate **evaluations**, not
  settled fill picks (36 DISC). The learned WIN/EXP values are shrunk
  toward priors over those evaluations, so they do not equal realised
  pick win rates — expected, not a contradiction.
- Precision note: pooled actual is **457**, not 458 — precheck DISC
  evaluated 228 (37 delivered + 189 + 2) vs check 229, off by **one row**
  (one DISC slot where check delivered but precheck evaluated one fewer
  pick). The count reconciles to within 1/458 (99.8%); the one-row gap
  is plausibly a rebuild difference in the precheck file, and does not
  change the conclusion.
- The gate admitting EURNZD 17 SELL (N=10 evaluations, EXP +4.415,
  WIN 0.407) while its realised fill picks are 1/6 wins is the same
  phenomenon: N=10 counts candidate evaluations, the 6 realised picks
  are a subset.
- **Verdict: no refit is justified.** The tables already encode the full
  DISC evaluated pool; refitting on 36 settled picks would be a
  different, much smaller object; and the per-row outcomes that produced
  EXP/WIN are not in stored files, so no independent re-derivation is
  possible. P6-Nov is closed as explained, not as fixed.

### Round 3 verdicts

| Month | Round 3 result | Win% change | Net change | Entries/day |
|---|---|---|---|---|
| Nov | Wed re-deal idea → R4 (PROXY, unquantifiable); gate re-deal already R2; P6 reconciled, no refit | no validated change | no validated change | ≥ baseline |
| Dec | Carry un-runnable; replay baseline established (57.85%, +2,221.2, replay basis) — measurement, not a cycle change | baseline now measurable (was unmeasurable) | +2,221.2 on replay basis (fill basis still −97.5 on 3 picks) | = baseline (121) |

---

## Round 4 — apply the best Round 3 idea(s)

### November — `cycle93aj_best_R4.py` (workspace only, PROXY-ONLY)

Verbatim copy of the R2 file + `# R4:` edits. Compiles; new behaviour
unit-tested (see verification below). Do NOT upload until a live re-walk
validates it.

- **R4-1:** Wednesday wk1–3 fallback prune RE-DEAL. A pruned fallback
  pick is re-dealt to the best admissible row at the same slot (same
  `_r2_redeal93aj` pool and ranking as R2: CELL-gate admitted, not
  itself Wednesday-pruned, not the pruned symbol; CELL93AJ_EXP desc,
  then sMC, then score). If no admissible row exists the slot stays
  empty exactly as in R2. Replacement picks carry layer `"r4-redeal"`;
  census counters `r4_redeal`, `r4_refuse_wed`, `r4_refuse_wed_no_alt`.
- No other code change. CHECK_HOURS, 28/28 gate, FIXED_SL 30 / TP 90 /
  cost 2.5, CELLS and all other tables UNCHANGED.
- **Expected gain: PROXY, unquantifiable** — the pruned class is 0/7 in
  check (0/3 DISC, 0/4 audit); the replacement's realised net at the 6
  slots is unknown. **Baseline = Round 4 on stored evidence.**
- Entries: R4 can only ADD picks (at most 6, at the Wed-pruned slots)
  vs R2. Delivered stays ≥ 74; entries/day ≥ 0.52/day processed.

### December — `cycle94t_best_R4.py` (workspace only)

**R4 = R2 copied unchanged, plus a header note saying so.** No Round 3
idea supports a Dec code change (carry un-runnable; replay is a
measurement, not a cycle change; no refit). The R2 settlement-carry
function is unchanged. Entries: 121 delivered, unchanged.

### Round 4 verification (unit tests, `/tmp/novdec/test_r4_r6.py`)

- R4 Nov: `_r2_redeal93aj` at a Wed wk1 slot (2023-11-01 17:30) picks
  the admitted USDCAD 17 SELL row, skips the Wed-pruned AUDJPY 17 BUY
  row (highest sMC/score) and the refused EURNZD row; returns None when
  only Wed-pruned rows exist; Wed prune does not fire on Thursday.
- Dec R4: `carry_settle_dec_pick` TP-in-Dec → 87.5; TP-only-in-Jan →
  87.5; SL-in-Jan → −32.5. (Test note: the Jan cases need short Dec
  bars — the 192-bar forward window only reaches January for entries
  near month-end, which is the real carry use case.)
- Module imports and compiles clean (all four R4/R6 files).

### Round 4 verdicts

| Month | Round 4 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R2 + Wed re-deal (PROXY, unquantifiable) | 0.00 validated (proxy only) | 0.0 validated (proxy only) | ≥ 0.52/day |
| Dec | R2 unchanged + note | 0.00 (no change) | 0.0 (no change) | = 0.98/day |

---

## Round 5 — different angle

### R5(a) Nov — hour/side/cell re-ranking by learned EXP (fill basis)

Full proxy swap matrix: every source cell → every destination cell at
the same hour, DISC vs audit, wins AND net must improve in both eras.
(EURNZD rows are R2's, already applied; the new findings are the rest.)

- **ONE new source cell: USDCAD 17 BUY — 2 settled picks, 0 wins,
  net −65.0 (DISC 0/1, −32.5; audit 0/1, −32.5), losing in both eras.**
  It slips through the CELL gate via the hour back-off (fine cell N=2
  < 3, so the hour decides; 17:00 EXP +0.78 admits it) although its
  fine-cell EXP is −2.296 / WIN 0.358. Destinations improving it in
  both eras (proxy): AUDCAD 17 SELL (dest 1/1 DISC, 1/1 audit),
  GBPJPY 17 BUY (1/2, 1/1), GBPNZD 17 SELL (3/4, 1/3), USDCAD 17 SELL
  (2/3, 1/1). → Applied in R6 (PROXY; source n=2, dest audit n=1).
- **The matrix's best realised proxy destination, AUDCAD 17 SELL
  (DISC 1/1, +67.0; audit 1/1, +13.3), does NOT overturn the R2
  destination order.** Its learned EXP is **−0.196 (negative)** with
  N=2 — the gate would not admit it by fine cell — so its proxy lead
  rests on n=1 per era and is contradicted by the learned table.
  EXP order stands: USDCAD +9.453 first, GBPNZD +6.180, GBPJPY +5.281
  (GBPCAD 17 BUY +18.327 would rank first if it is a candidate row at
  a slot — already handled by the EXP ranking, no code change).
  No single destination leads both eras on realised mean-net
  (DISC: GBPNZD +57.5 > GBPJPY +27.5 > USDCAD +25.8;
  audit: GBPJPY +87.5 > USDCAD +11.5 > GBPNZD +7.5); USDCAD is the only
  destination with audit win 1/1 AND DISC 2/3.
- **REJECTED: GBPNZD 17 SELL → AUDCAD 17 SELL.** It would swap a
  WINNING cell (DISC 3/4, +230.0) to an n=1-per-era destination with
  negative learned EXP. Matrix mechanics, not a justified swap.
- No other source cell loses in both eras. No 13:00/15:00 swap validates
  (USDJPY 15 SELL is 3/3 wins; CADJPY 13 BUY has no both-era
  destination). Other small-n flippers (EURCHF 17 SELL DISC 0/1 /
  audit 2/2; USDCHF 17 SELL DISC 1/1 / audit 0/1; NZDJPY 17 BUY DISC
  1/1 / audit 0/2) fail the both-era test.

### R5(b) Nov — second-best ranking at empty slots using precheck delivered

- Precheck-only delivered: **59 rows** (36 at empty check slots + 23
  same-slot different-symbol). Joined to archive picks by symbol+entry:
  **2 of 59 have a known net** (2023-11-27 EURAUD −32.5; 2024-11-18
  EURGBP +31.1). **57 of 59 are net-unknown.**
- **Verdict: win% for second-best ranking at empty Nov slots is
  UNMEASURABLE from stored files — stated plainly.** No ranking can be
  built or validated on 2 known nets. (Same conclusion as R1.4; the
  join was re-run, not assumed.)

### R5(a) Dec — re-rank PASS-3 by CELL_EXP94T; full swap matrix (replay basis)

- **Re-rank check: the current ranking already IS CELL_EXP94T ranking**
  (row `cell_exp` is the table lookup at code lines ~409–411), so
  re-ranking by the table changes **nothing** by construction.
- **Refusal-set check:** 0 fired picks sit in a refused cell (AUDUSD 0,
  NZDJPY 0, 14 BUY 0 of 121 replay picks) — PASS-3 works as designed.
  Refused cells' max EXPs: AUDUSD +8.14 (14 BUY bucket 2), NZDJPY
  +2.99, 14 BUY +10.61 — below the top admitted cells (EURAUD 14 SELL
  bucket 0 +15.58, EURAUD 13 BUY bucket 1 +14.43, AUDCAD 11 BUY bucket
  1 +14.07), so dropping the refusal *could* change a re-deal
  destination at slots where the best available candidate is refused.
  Stored raw second-best `top_candidates` (a different population —
  empty slots, not refused-main slots): at **33/207** raw slots the
  max-EXP candidate is PASS-3-refused and it realised **+188.6
  (15/33 wins, 45.5%)** vs the chosen pick **+85.9 (11/33)** — a
  −102.7 delta against the refusal. **Insufficient to remove the
  refusal:** wrong population, refused win% still below 50%, n=33,
  and the refusal was fitted on the 14,632-row main candidate stream,
  which is not in stored files. Refusal set UNCHANGED.
  (Adjacent check: raw second-best AUDUSD 7 picks, 4 wins, +64.0;
  NZDJPY 7 picks, 3 wins, +92.0; 14 BUY 31 picks, 12 wins, +109.5 —
  net-positive but mixed win%, n small, same wrong-population caveat.)
- **Full swap matrix on replay basis: NO valid swap.** The only
  both-era proxy improvers rest on destinations with n≤2 settled picks
  per era and sources that are NOT both-era losers: CADCHF 11 SELL →
  AUDNZD/GBPCHF/GBPNZD/USDCAD (source net-positive both eras, +32.5 /
  +17.6) and USDJPY 11 SELL → GBPNZD 11 BUY (source is a winning cell,
  +55.0 / +142.5; destination n=1 per era). Weakest cell GBPAUD 14 SELL
  (DISC 1/4, −10.0; audit 1/2, −11.0) has NO destination improving it
  in both eras. **All Dec swaps REJECTED.**
- **Weekday (replay, DISC vs audit):** Thursday is weakest on win% in
  both eras (DISC 8/18, 44.4%, +14.1; audit 3/8, 37.5%, +66.1) — but
  net-positive in both, and **no mechanism exists to fix a weekday by
  same-slot re-deal** (the slot stays Thursday; only the symbol
  changes). Wednesday is best both eras (DISC 16/24, 66.7%, +833.4;
  audit 5/7, 71.4%, +278.8). No weekday rule installed.
- **ISO week (replay):** no week loses in both eras. wk48 DISC 3/8,
  37.5%, +3.1 (no audit picks); wk53 DISC 1/3 (no audit); wk51 DISC
  70.8% / audit 41.7% (net positive both); wk52 DISC 60.0% / audit
  36.4% (net positive both). No week rule installed.
- **Hour (replay):** 14:00 audit 3/12, 25.0%, −68.6 flips from DISC
  14/25, 56.0%, +378.0; 11:00 best both eras (70.6% / 62.5%). No hour
  rule installed.

### R5(b) Dec — second-best ranking at empty slots using precheck delivered

- **0 candidates.** Precheck is identical to check. Nothing to rank.
  (Confirmed again in Round 3.)

### Round 5 verdicts

| Month | Round 5 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | New source USDCAD 17 BUY → R6 (PROXY); AUDCAD lead rejected as small-n artefact; precheck second-best unmeasurable (57/59 unknown) | 0.00 validated (proxy only) | 0.0 validated (proxy only) | ≥ baseline |
| Dec | No valid swap; no weekday/week/hour rule; PASS-3 already EXP-ranked; refusal set unchanged on insufficient evidence | 0.00 (no change) | 0.0 (no change) | = baseline (121) |

---

## Round 6 — apply the best Round 5 idea(s)

### November — `cycle93aj_best_R6.py` (workspace only, PROXY-ONLY)

Verbatim copy of the R4 file + `# R6:` edits. Compiles; new behaviour
unit-tested. Do NOT upload until a live re-walk validates it.

- **R6-1:** refuse-and-redeal **USDCAD 17 BUY** (Round 5a finding above).
  Refuse set is now `(sym, hour, side)` pairs:
  `_R6_REFUSE93AJ = (("EURNZD", 17, -1), ("USDCAD", 17, 1))`.
  Same R2 mechanism: best admissible 17:00 row by CELL93AJ_EXP desc,
  then sMC, then score; original KEPT if no admissible row exists.
  Separate census counter `r6_refuse_usdcad_buy`; replacement layer
  stays `"r2-redeal"`.
- **R6-2/3:** destination order UNCHANGED (AUDCAD lead rejected, see
  R5(a)); GBPNZD→AUDCAD rejected; no 13:00/15:00 change.
- **Expected gain (PROXY arithmetic only, not a result):** if the 2
  USDCAD-BUY picks were re-dealt to USDCAD 17 SELL (the EXP-first
  destination): DISC +0.67 wins / +58.3 net (1 pick: 0 wins / −32.5 →
  proxy 0.67 wins / +25.8); audit +1.0 wins / +44.0 (1 pick: 0 / −32.5
  → 1.0 / +11.5). Total proxy: **+1.67 wins, +102.3 net** on 2 picks —
  Nov fill win% 53.73% → 56.22% (**+2.49pp**), net +1,185.8 → +1,288.1.
  **PROXY / UNVALIDATED:** source n=2, destination audit n=1,
  candidate availability at the 2 slots unknown. Baseline = Round 6 on
  stored evidence until the live re-walk validates it.
- Entries: 1-for-1 swaps at the same slot (2 picks stay 2); R4 Wed
  re-deal can only ADD. Delivered stays ≥ 74; entries/day ≥ 0.52/day.

### December — `cycle94t_best_R6.py` (workspace only)

**R6 = R4 copied unchanged, plus a header note saying so.** No Round 5
idea validates for Dec. Entries: 121 delivered, unchanged.

### Round 6 verification

- R6 Nov: `_r2_refuse93aj` True for EURNZD 17 SELL and USDCAD 17 BUY;
  False for USDCAD 17 SELL, EURNZD 17 BUY, USDCAD 13 BUY, GBPNZD 17 SELL.
  R4 file correctly does NOT refuse USDCAD 17 BUY. Re-deal ranking
  unchanged (USDCAD first). Compiles and imports clean.
- Dec R6: carry helper re-tested (TP-Dec 87.5, TP-Jan 87.5, SL-Jan
  −32.5). Compiles and imports clean.

### Round 6 verdicts

| Month | Round 6 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R4 + USDCAD 17 BUY refuse-and-redeal (PROXY) | 0.00 validated; +2.49pp proxy-only (see arithmetic above) | 0.0 validated; +102.3 proxy-only | ≥ 0.52/day |
| Dec | R4 unchanged + note | 0.00 (no change) | 0.0 (no change) | = 0.98/day |

---

## Consolidated entries/day proof (all rounds, both months)

| Month | Baseline delivered | R2 | R3 | R4 | R5 | R6 | Final entries/day |
|---|---|---|---|---|---|---|---|
| Nov cycle93aj | 74 (0.52/day processed, 0 days with 3) | 74 (6 swapped 1-for-1; gate re-deal can only add) | 74 (no change) | ≥ 74 (Wed re-deal can only add, max +6) | ≥ 74 (no change) | ≥ 74 (2 swapped 1-for-1) | ≥ 0.52/day, never below baseline |
| Dec cycle94t | 121 (0.98/day processed, 5 days with 3) | 121 (carry settles only) | 121 (replay measures only) | 121 | 121 | 121 | = 0.98/day |

No round in Rounds 3–6 removes a pick in either month. Every change is a
1-for-1 swap at the same slot or an addition at an otherwise-empty slot.

## Ideas tested and REJECTED in Rounds 3–6 (do not re-do)

**November**
- Gate re-deal as a *new* Round 3 change — already R2-2; only the
  knowable/unknown quantification is new.
- Identifying the 6 Wed-pruned picks from stored files — impossible
  (census counts only; precheck census identical; the 6 precheck Wed
  picks are in different years).
- Refitting CELL93AJ from settled picks (P6) — the tables already encode
  the full 458-row DISC evaluated pool; a 36-pick refit would be a
  different, smaller object.
- Re-ranking R2 destinations by realised mean-net toward AUDCAD 17 SELL
  — n=1 per era, learned EXP −0.196 contradicts it.
- GBPNZD 17 SELL → AUDCAD 17 SELL — swapping a winning cell on n=1.
- Any weekday / ISO-week block (Rounds 1–2 rejection stands; Round 5
  Dec analysis does not create a Nov one).
- Second-best ranking at empty Nov slots from precheck delivered —
  57/59 net-unknown, unmeasurable.

**December**
- Running the settlement carry from stored bars — no January M15 bars
  exist anywhere stored (candle store empty, Jan files are picks,
  cache_parts not extracted without approval).
- Any eq/cell swap on fill basis — 3 settled picks, unmeasurable.
- Any swap on replay basis — destinations n≤2/era, sources not
  both-era losers; weakest cell GBPAUD 14 SELL has no both-era improver.
- Thursday / ISO-week / hour rules on replay basis — Thu net-positive
  both eras and unfixable by same-slot re-deal; no week or hour loses
  in both eras.
- Re-ranking PASS-3 by CELL_EXP94T — it already is EXP ranking.
- Removing the PASS-3 refusal set (AUDUSD/NZDJPY/14 BUY) — the only
  stored challenge (33 raw slots, refused-top +188.6 vs chosen +85.9)
  is the wrong population (empty slots, not refused-main slots),
  refused win% 45.5%, n=33: insufficient.
- Second-best ranking at empty Dec slots — 0 candidates exist.

## What still needs doing (not done here, no live API used)

1. **Live re-walk to validate the Nov R2/R4/R6 files** (build_memory Nov
   2020–2026 on throwaway state): confirm (a) a destination cell is a
   candidate at the 6 EURNZD slots, the 2 USDCAD-BUY slots, and the 6
   Wed-pruned slots, and its realised net there; (b) how many of the
   326 gate-dropped slots gain a pick via re-deal; (c) entries/day does
   not fall. Only then consider upload. Needs live Twelve API and
   Liam's permission.
2. **Dec settlement carry**: still needs January M15 bars — Git reuse
   first (fx-data / StockSystem), live Twelve only with permission.
   Until then, the Dec replay baseline (57.85%) is the measurement to
   use, with its 48H-method caveat.
3. **Resolve the 48H settlement-method gap**: Nov replay vs fill differ
   on every 48H exit (0/25 agreement, 6 sign flips). Until the cause
   (bar basis of the 48H close) is pinned down, Dec replay-basis
   win% (57.85%) and fill-basis win% (unmeasurable) must not be mixed,
   and no Dec swap should be judged on replay alone without a margin
   that survives the gap.
4. **Dec P6-equivalent**: CELL_EXP94T (504 cells, 14,632 candidate rows)
   cannot be re-derived from stored files either (stored files record
   only picked rows). Same standing item as Jan/Nov P6; no refit
   attempted.
5. **Nov raw second-best evidence**: Nov was not attempted in the
   stopped live re-walk (0 raw fills). The 43 still-unfillable Nov
   slots (33 in 2026-11) have no stored OHLC source; the Dec 1 M5 run
   covers Nov (43 slots) — its results will complete the Nov
   second-best test. (Pre-existing item from Rounds 1–2.)

## Files

- Report: `~/workspace/stock-system/ROUND_NOV_DEC_R3_R6.md` (this file)
- Round 4 Nov (workspace only, proxy-only):
  `~/workspace/stock-system/cycle93aj_best_R4.py`
- Round 4 Dec (workspace only, R2 unchanged + note):
  `~/workspace/stock-system/cycle94t_best_R4.py`
- Round 6 Nov (workspace only, proxy-only):
  `~/workspace/stock-system/cycle93aj_best_R6.py`
- Round 6 Dec (workspace only, R4 unchanged + note):
  `~/workspace/stock-system/cycle94t_best_R6.py`
- Analysis scripts (not deliverables, kept for audit):
  `/tmp/novdec/r3_analysis.py`, `/tmp/novdec/r3_replay_survey.py`,
  `/tmp/novdec/r3_replay_join.py`, `/tmp/novdec/r5_analysis.py`,
  `/tmp/novdec/build_r4_r6.py`, `/tmp/novdec/test_r4_r6.py`,
  `/tmp/novdec/cycle93aj_replay.json`, `/tmp/novdec/cycle94t_replay.json`
- Sources read: `ROUND_NOV_DEC.md`, `core/cycle93aj_best.py`,
  `core/cycle94t_best.py`, `data/twelve_memory/` (Nov + Dec check and
  precheck files, Jan `cycle60k_YYYY-01` files), `filled_3_per_day.json`,
  `raw_ohlc_fill.json`, local SQLite candle store (read-only: 0 rows).
- No repo edits, no GitHub push, no live ledger writes, no live API,
  no API keys used in these rounds. (The clone's `git status` shows
  pre-existing MT5-fix modifications from earlier work, not from this
  task.)
