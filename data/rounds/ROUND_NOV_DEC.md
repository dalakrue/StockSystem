# Rounds for November + December — cycle93aj / cycle94t

**Date:** 2026-11-30. **Method:** Jan Round 3 method (ROUND3_JAN.md) — normal round,
entries untouched, 1-for-1 swaps only, stored evidence only, DISC vs audit.
**Stored files only. NO live Twelve API, NO API keys used today.**

## THE LAW (standing, Liam)

> **NO cycle process, ever, may reduce entries per day, no matter what.
> Improve win rate ONLY without reducing entries/day.**
> **If there is no signal at a check, the second-best candidate MUST be
> considered as the main entry signal.**
> Focus priority on improving win rate.

Consequences applied in this report: any proposal that drops/blocks a pick
without a 1-for-1 replacement at the same slot is REJECTED, not uploaded,
not included. Any claimed gain must improve win% in BOTH eras (DISC and
audit) on stored evidence, or be labelled PROXY / UNVALIDATED and never
presented as a verified gain.

## Memory sources used (ALL memory, self-learning mode)

Per Liam's addition: this round uses every memory source, not check-only.

| Source | Nov cycle93aj | Dec cycle94t |
|---|---|---|
| Twelve CHECK fill (`data/twelve_memory/cycle*_YYYY-MM.json`) | 74 delivered, 67 settled, 36 wins, 53.73%, net +1,185.8 | 121 delivered, 3 settled, 0 wins, net −97.5 |
| Twelve PRECHECK fill (`*_precheck.json`, read-only) | fill picks identical to check: 38 DISC fill, 36 settled, 20 wins, +885.5 | fill picks identical to check: 83 DISC fill, 3 settled, 0 wins, −97.5 |
| Precheck delivered (second-best candidates) | 74 delivered; 59 not in check delivered (36 at empty check slots + 23 same slot, different symbol) | identical to check: **0** second-best candidates |
| Archive (`data/walk_ledgers_hist/`, Dukascopy, stack picks) | 664 picks, 639 settled, 231 wins, 36.2%, net +2,007.0 | 320 picks, 36 settled, 13 wins, 36.1%, net +390.0 (only 2015/2017–2020 files exist) |
| Filled 3/day (`filled_3_per_day.json`) | 309 fillers: archive 250 (242 net-known, 83 wins, 34.3%, +460.8), precheck 59 (57 net-unknown) | 44 fillers, all archive, 43 net-unknown, 1 known (−32.5) |
| Raw OHLC checkpoint (`raw_ohlc_fill.json`, live-labelled, stopped 2026-11-30 19:53) | 0 filled (Nov not attempted in the re-walk) | 207 filled, 67 wins, 32.4%, net −883.4 |
| Learned tables in code | CELL93AJ_EXP / CELL93AJ_WIN / CELL93AJ_N (147 cells, 458 candidate rows), HOUR93AJ_EXP/WIN | CELL_WIN94T / CELL_EXP94T (504 cells, 14,632 candidate rows), PASS-3 re-deal |
| WEEKDAY_WIN / ISOWEEK_WIN | **Do NOT exist** in cycle93aj_best.py or cycle94t_best.py (Jan Round 3 proposals P5, never code). Fitted here from pooled memory, DISC-fit → audit-validate (R1.5 below) | Same — do not exist; Dec has no settled base to fit them on (3 settled picks) |
| Memory-by-time (`MEMORY_BY_TIME_ALL_CYCLES.md`) | Nov 1.04/day on days-with-picks | Dec 1.48/day on days-with-picks |

**All-memory combined baselines (known-net picks only):**

- Nov: check 67 settled (36 wins, +1,185.8) + fillers 244 net-known
  (84 wins, +459.4) = **311 settled, 120 wins, 38.59%, net +1,645.2**.
  The combined win% is BELOW the check-only 53.73% — second-best
  fillers are measurably worse than first picks.
- Dec: check 3 settled (0 wins, −97.5) + archive filler 1 (−32.5) +
  raw live 207 (67 wins, −883.4) = **211 settled, 67 wins, 31.75%,
  net −1,013.4**.

---

## Baseline — November, cycle93aj (13, 15, 17 UTC)

Stored Twelve CHECK, 2020–2026. Join of `fill.picks` to `delivered` by
(symbol, entry_s) is 100% in every year, 0 unmatched.

- **All: 74 delivered, 67 settled, 36 wins, 53.73%, net +1,185.8.**
  71 days with picks, 1.04/day on days-with-picks, **0 days with 3,
  max 2/day.** Processed slots 410, pick-slots 74, **empty slots 336**.
  Processed days ~142, so entries/day on processed days = 0.52/day.
- **DISC 2020–2023: 38 delivered, 36 settled, 20 wins, 55.56%, net
  +885.5. Audit 2024–2026: 36 delivered, 31 settled, 16 wins, 51.61%,
  net +300.3.** Win rate is stable across eras, unlike Jan.
- Per year: 2020 10/9 settled/5 wins/+159.0; 2021 10/10/7/+387.0;
  2022 9/9/2/−52.5; 2023 9/8/6/+392.0; 2024 15/13/6/−12.8;
  2025 8/7/4/+178.6; 2026 13/11/6/+134.4.
- Per hour (all): 13:00 6 picks, 3 wins, +132.8; 15:00 3 picks, 3 wins,
  100%, +122.3; **17:00 65 picks, 58 settled, 30 wins, 51.72%,
  +930.7** — Nov is 17:00-dominated. DISC 17:00: 33 picks, 16 wins,
  +641.5; audit 17:00: 32 picks, 14 wins, +289.2.
- Layer: all 74 picks are layer `win`.
- Gate census (stack): `cell_gate_drop` 33 (2020), 50 (2021), 52 (2022),
  54 (2023), 46 (2024), 46 (2025), 45 (2026) — **total 326 dropped
  candidates** vs 74 delivered picks. Wednesday wk1–3 fallback drops: 6.

## Baseline — December, cycle94t (11, 13, 14 UTC)

Stored Twelve CHECK, 2020–2025 (no 2026-12 file).

- **All: 121 delivered, only 3 settled, 0 wins, net −97.5.**
  82 days with picks, 1.48/day on days-with-picks, **5 days with 3,
  max 3/day.** Processed slots 349, pick-slots 121, **empty slots 228**.
  Processed days ~124, entries/day on processed days ≈ 0.98/day.
- **DISC 2020–2023: 83 delivered, 3 settled, 0 wins, −97.5. Audit
  2024–2025: 38 delivered, 0 settled, net 0.0.**
- **Dec Twelve win% is UNMEASURABLE from stored check files.** The 118
  other picks are layer `persym`, net None, `exit` None, `rec_exit`
  mostly `'inf'`. Only the 3 layer `ece` picks ever settle (all losses,
  −32.5 each). The Dec build's persym picks never resolve within the
  Dec data window — their exits cross into January and are not recorded
  in the Dec file. No win-rate swap can be validated for Dec on Twelve
  stored evidence, because there is no settled win rate to improve.
- Per hour: 11:00 50 picks, 1 settled, −32.5; 13:00 34 picks, 0 settled;
  14:00 37 picks, 2 settled, −65.0. Weekday/ISO-week breakdowns are
  meaningless on 3 settled picks and must not be used as rules.
- Dec precheck files are **identical to check files** (delivered and
  fill picks identical in every year except 2022, where the
  (check, symbol) set is still identical): **0 precheck picks at empty
  check slots, 0 at the same slot with a different symbol.** Precheck
  cannot supply second-best candidates for Dec. This also explains
  FILLED_3_PER_DAY Dec precheck filled 0.

---

## Round 1 — November analysis

### R1.1 Cells (symbol+hour+side, n≥3 settled, stored Twelve check)

| Cell | n | wins | win% | net | DISC | Audit |
|---|---|---|---|---|---|---|
| GBPNZD 17 SELL | 7 | 4 | 57.1% | +252.5 | 4 picks, 3 wins, +230.0 | 3 picks, 1 win, +22.5 |
| **EURNZD 17 SELL** | **6** | **1** | **16.7%** | **−75.0** | **5 picks, 1 win, −42.5** | **1 pick, 0 wins, −32.5** |
| USDCAD 17 SELL | 4 | 3 | 75.0% | +89.0 | 3 picks, 2 wins, +77.5 | 1 pick, 1 win, +11.5 |
| AUDCAD 17 SELL | 4 | 2/2 settled | 100% | +80.3 | — | — |
| EURCHF 17 SELL | 4 | 2/3 settled | 66.7% | +13.7 | — | — |
| CADJPY 13 BUY | 3 | 1 | 33.3% | +22.5 | — | — |
| EURAUD 17 BUY | 3 | 1/2 settled | 50.0% | +78.4 | — | — |
| USDJPY 15 SELL | 3 | 3 | 100% | +122.3 | — | — |
| USDCHF 17 SELL | 3 | 1/2 settled | 50.0% | +55.0 | — | — |
| GBPJPY 17 BUY | 3 | 2 | 66.7% | +142.5 | 2 picks, 1 win, +55.0 | 1 pick, 1 win, +87.5 |
| NZDJPY 17 BUY | 3 | 1 | 33.3% | −45.5 | — | — |

**EURNZD 17 SELL is the only cell losing in both eras.** Every other
measurable cell is positive in at least one era or too small to judge.

### R1.2 Weekday / ISO week — check-only (superseded by pooled, R1.5)

Check-only: Mon 21 picks, 14 wins, 66.67%, +710.8 (DISC 13 picks,
10 wins, 76.92%, +673.5; audit 8 picks, 4 wins, +37.3); Tue 14, 6 wins,
42.86%, +186.0; Wed 8, 3 wins, 37.50%, +24.0; Thu 13, 10 settled,
5 wins, 50.00%, +102.5; Fri 18, 14 settled, 8 wins, 57.14%, +162.5.
ISO week (all): wk44 8, 2 wins, 25.00%, −107.0; wk45 9, 3 wins, 33.33%,
+90.9; **wk46 21, 15 wins, 71.43%, +764.4**; **wk47 19, 13 wins, 68.42%,
+467.5**; wk48 17, 10 settled, 3 wins, 30.00%, −30.0 (7 unsettled of
17 — caution). Monday DISC is the strongest weekday signal in Nov
on check-only — but see R1.5: archive memory contradicts it.

### R1.3 Archive (Dukascopy, stack picks — different data, different layer mix)

DISC 2016–2023: 488 picks, 473 settled, 172 wins, 36.4%, net +1,876.8;
audit 2024–2025: 117 picks, 111 settled, 43 wins, 38.7%, +256.7;
all 2015–2025: 664 picks, 639 settled, 231 wins, 36.2%, +2,007.0.
Archive weekday (settled): Mon 130, 52 wins, +754.1 (**DISC +1,029.6,
audit −275.5 — Monday flips in audit**); Tue 126, 46 wins, +614.8;
Wed 134, 47 wins, +152.9; Thu 127, 38 wins, −316.9 (DISC −317.5,
audit +0.6); Fri 122, 48 wins, +802.1. Archive ISO week: wk44 +237.9,
wk45 +764.5, wk46 +925.7, wk47 −293.4, wk48 +404.8, wk49 1 pick, −32.5.

### R1.4 Filled 3/day + raw OHLC (Nov)

- Filled 3/day Nov: 309 fillers. Archive fillers 250 (242 net-known,
  83 wins, **34.3%**, +460.8; DISC 30.7% / +78.0, audit 41.8% /
  +382.8). Precheck fillers 59, but **57 of 59 have unknown net** —
  their win% is unmeasurable from stored files (only 2 have an archive
  net: 1 win, −1.4). After fill: 2.70/day on processed days; 43 slots
  still unfillable (33 of them in 2026-11 — no archive files for 2026).
- Raw OHLC checkpoint Nov: **0 filled** — Nov was not attempted in the
  stopped live re-walk. No raw second-best evidence exists for Nov.
- Net conclusion for Nov second-best: the only measured second-best
  source (archive fillers, 34.3% win) is far below the check baseline
  (53.73%). Filling empty Nov slots raises entries/day but would
  LOWER win% if those picks were counted. Second-best filling is not
  a win-rate improvement for Nov on stored evidence.

### R1.5 Self-learning: fitted weekday / ISO-week tables (pooled check+archive)

Fitted on DISC, validated on audit, pooled check+archive settled picks
(564 DISC settled, 142 audit settled). Win% / net per weekday:

| Weekday | DISC pooled | Audit pooled | Validates? |
|---|---|---|---|
| Mon | 45.8%, +1,703.1 (n=120) | 35.5%, **−238.2** (n=31) | **No — net flips** |
| Tue | 34.9%, +406.8 (n=109) | 45.2%, +394.0 (n=31) | Positive both, but DISC win% below archive baseline |
| Wed | 35.4%, +314.9 (n=113) | 34.5%, −138.0 (n=29) | **No — net flips** |
| Thu | 30.1%, −237.5 (n=113) | 37.5%, +23.1 (n=24) | **No — DISC worst, audit positive** |
| Fri | 37.6%, +448.5 (n=109) | 55.6%, +516.1 (n=27) | Positive both, but no loser to block |

ISO week pooled: wk44 DISC 37.3% / +195.4, audit 33.3% / −64.5 (n=3,
flips); wk45 DISC 34.6% / +482.4, audit 42.9% / +373.0; wk46 DISC
40.3% / +1,526.5, audit 46.2% / +163.6; wk47 DISC 36.4% / +163.9,
audit 41.0% / +10.2; wk48 DISC 36.0% / +300.1, audit 34.6% / +74.7.
**No ISO week is a consistent loser in pooled memory.** The check-only
wk48 signal (−30.0) is contradicted by pooled memory (positive both
eras). **No weekday or ISO-week rule validates in both eras — none is
installed.** (The check-only Monday signal is an artefact of the small
check sample; archive Monday flips in audit.)

### R1.6 Self-learning: the Nov learned CELL gate vs realised picks

- CELL93AJ tables: 147 cells, fitted on **458 candidate rows** at gate
  evaluation (check+precheck pooled, 2020–2023), shrunk toward a prior.
  HOUR93AJ: 17:00 EXP +0.78 / WIN 0.368 (only hour admitted by the
  hour back-off); 13:00 EXP −4.34, 15:00 EXP −5.55.
- **P6-Nov (non-reproduction, same pattern as Jan P6): the 458 fit rows
  are candidate rows, NOT settled fill picks.** DISC settled fill picks
  are 36 (check; precheck fill picks are identical to check), not 458.
  Learned WIN values (0.22–0.49) do not equal realised pick win rates.
- **The gate ADMITS the losing cell:** EURNZD 17 SELL, key
  `13|17|-1|1.75`, N=10, CELL93AJ_EXP **+4.415**, CELL93AJ_WIN **0.407
  ≥ 0.38** — passes — while its realised fill picks are 1/6 wins,
  −75.0. The gate cannot distinguish the loser from the winners:
  USDCAD 17 SELL +9.453/0.469, GBPNZD 17 SELL +6.180/0.434, GBPJPY 17
  BUY +5.281/0.410, EURNZD 17 SELL +4.415/0.407. The learned EXP
  ranking is the only in-code signal that orders them correctly.
- Structural finding: the Nov gate **DROPS** refused picks (326 drops,
  empty slots) while Dec's PASS-3 **RE-DEALS** them. Nov's drop is
  what leaves 336 empty slots; under the law, a refused pick must be
  re-dealt, not dropped. That is the R2 mechanism.

### R1.7 Swap proxies (same hour only, destination realised win%/mean-net applied to source settled picks)

The only source cell improving in **both** eras on wins and net is
EURNZD 17 SELL:

| Destination | DISC gain (vs source 1 win / −42.5) | Audit gain (vs source 0 wins / −32.5) |
|---|---|---|
| → GBPNZD 17 SELL | +2.8 wins / +330.0 net (dest 4 picks, 3 wins, 75.0%, mean +57.5) | +0.3 wins / +40.0 net (dest 3 picks, 1 win, 33.3%, mean +7.5) |
| → USDCAD 17 SELL | +2.3 wins / +171.7 net (dest 3 picks, 2 wins, 66.7%, mean +25.8) | +1.0 wins / +44.0 net (dest 1 pick, 1 win, 100%, mean +11.5) |
| → GBPJPY 17 BUY | +1.5 wins / +180.0 net (dest 2 picks, 1 win, 50.0%, mean +27.5) | +1.0 wins / +120.0 net (dest 1 pick, 1 win, 100%, mean +87.5) |

**Audit support for all three destinations is n=1 settled pick —
extremely thin, not a validated gain.** All other measurable swaps fail
at least one era. Stored files record only the picked row per slot, not
other candidates, so it is UNKNOWN whether GBPNZD/USDCAD/GBPJPY was
even a candidate at the 6 EURNZD slots, or its realised net there.
The proxy is a ranking argument, not a verified gain.

### R1.8 Proposals tested and REJECTED (Nov)

- **Drop/block EURNZD 17 SELL without replacement** — reduces entries
  (6 picks lost). REJECTED by the law.
- **Any weekday block** (e.g. Thursday, worst DISC pooled) — fails audit
  validation (Thursday audit is positive). REJECTED.
- **ISO week 48 block** (check-only −30.0) — contradicted by pooled
  memory (positive both eras). REJECTED.
- **Monday-only / week 46–47-only trading** — would cut entries on all
  other days/weeks. REJECTED by the law.
- **Second-best filling of the 336 empty slots as a win-rate
  improvement** — measured archive fillers win 34.3% vs check 53.73%;
  filling lowers win%. REJECTED as a win-rate tool (it remains an
  entries/day tool only, and only where a net can be measured).
- **Tightening the CELL gate WIN floor** (e.g. 0.38 → 0.42, which would
  refuse EURNZD at 0.407) without re-deal — drops picks, reduces
  entries. REJECTED; with re-deal it is the same as the R2 proposal.

---

## Round 1 — December analysis

### R1.1 Cells

Firing cells (n≥3): EURAUD 14 SELL 8, GBPCHF 14 SELL 7, GBPAUD 14 SELL
6 (1 settled, −32.5), AUDCAD 11 BUY 5, CADCHF 11 SELL 5, EURAUD 13 BUY
5, USDJPY 11 SELL 5, GBPCHF 11 BUY 4, AUDCHF 14 SELL 4, AUDNZD 11 BUY
4 — **all 0 settled except GBPAUD/EURCAD (1 settled each, −32.5)**.
No cell has a measurable win rate from stored Twelve files.

### R1.2 Archive (Dukascopy — heavily selected subset)

Archive Dec files exist only for 2015, 2017, 2018, 2019, 2020 (2016 and
2021–2025 missing — Dec archive files were among the Dukascopy ledgers
deleted 2026-11-29). 320 picks, **only 36 settled (11%), 13 wins,
36.1%, net +390.0**; DISC 2016–2023 (only 2017–2020 present): 250
picks, 18 settled, 4 wins, 22.2%, −105.0. Settled by layer: `ece` 24
settled, 1 win, −660.0; `persym` 12 settled, **12 wins, +1,050.0**
(all 12 settled persym picks are TP wins, +87.5 each) — a heavily
selected subset (only the persym picks that happened to settle inside
the archive window), not a win rate for the cycle. Settled by side:
BUY 18 settled, 6 wins, +135.0; SELL 18 settled, 7 wins, +255.0.
Archive cannot validate a Dec eq swap: 89% of its picks are unsettled
too.

### R1.3 Filled 3/day + raw OHLC (Dec) — the second-best test, measured

- Filled 3/day Dec: 44 archive fillers, **43 with unknown net**, 1 known
  (−32.5). After fill: 1.33/day; 207 slots still unfillable (2021–2025,
  no archive files). Precheck filled 0.
- **Raw OHLC live second-best at the 207 empty Dec slots: 207 picks,
  67 wins, 32.4%, net −883.4.** By year: 2021 −272.5 (31.6%), 2022
  −185.0 (27.7%), 2023 −200.2 (27.0%), 2024 −366.7 (27.5%), **2025
  +141.0 (46.7%)** — negative in 4 of 6 years (2020: 0 filled, slots
  already filled by stored files).
- By weekday (raw live, all years): Mon 25.0% / −185.8, Tue 33.3% /
  −262.9, Wed 37.1% / −118.6, Thu 36.1% / −59.3, Fri 31.1% / −256.7 —
  **every weekday loses net.**
- By ISO week (raw live): wk48 20.0% / −186.0, wk49 30.6% / −249.6,
  wk50 33.3% / **+107.9** (only positive week), wk51 35.6% / −188.4,
  wk52 36.6% / −81.2, wk1 21.4% / −286.0.
- By hour × era (raw live): 11:00 DISC 26.3% / −411.7, audit 32.0% /
  −324.3 (loses both); 13:00 DISC 19.5% / −563.0, audit 41.9% / +147.4
  (**flips**); 14:00 DISC 39.5% / +317.0, audit 37.9% / −48.7
  (**flips**). No hour validates in both eras.
- By symbol (raw live, n≥5): AUDJPY 60.0% / +395.0 and AUDNZD 75.0% /
  +201.8 look best overall, but AUDJPY flips (DISC 25.0% / −10.0,
  audit 83.3% / +405.0, n=4/6); AUDNZD is positive both eras (DISC
  80.0% / +175.0 n=5, audit 66.7% / +26.8 n=3) — n too small to be a
  rule, and it is a second-best filler symbol, not a cycle pick.
  GBPCAD flips (DISC +285.0, audit −97.5).
- **Dec second-best verdict: filling empty Dec slots with the
  cycle's own learned-gate second-best LOSES overall (−883.4, 32.4%).
  No weekday / week / hour / symbol slice of it validates in both
  eras.** Second-best as main at empty Dec slots is an entries/day
  tool, not a win-rate improvement, on the only measured evidence.
  (Same pattern as May/Jun raw fill: −3,421.2, 22.8% wins.)

### R1.4 Self-learning: Dec learned tables

- CELL_EXP94T / CELL_WIN94T: 504 cells, fitted on Dec's OWN dense
  candidate stream, Dec 2020–2023, **14,632 candidate rows, Twelve M15,
  settled TP 90 / SL 30 / 48h**, shrunk k=10 toward global priors
  (win 0.3096 / net −3.3313). 150 of 504 cells admitted (EXP > 0).
  This candidate stream is NOT in stored memory files — stored files
  record only the picked row. The tables are the strongest Dec evidence
  source, and they are already in the cycle (gate + PASS-3 ranking).
- PASS-3 re-deal (fitted 2026-11-29, Dec 2020–2023 only) is the existing
  in-code form of "second-best as main": refused picks (14:30 BUY +
  AUDUSD + NZDJPY) are RE-DEALT, not dropped, ranked by learned cell
  expectancy desc, then sMC, then score. Census `p3fill_no_cand`: 1
  (2020), 0 (2021), 3 (2022), 1 (2023), 3 (2024), 2 (2025) — re-deal
  usually found a candidate. Nothing in stored evidence contradicts
  PASS-3 or suggests a better refusal set: the refused symbols/hours
  have no settled picks to re-measure.
- The fired Dec picks sit in admitted cells (e.g. EURAUD 14 SELL
  admitted in all buckets, EXP +15.58/+0.73/+1.17; GBPAUD 14 SELL
  admitted in buckets 0/1) — consistent with the gate admitting them.
  No contradiction to exploit.

### R1.5 Proposals tested and REJECTED (Dec)

- **Any eq/cell swap** — no settled win rate exists to improve; any swap
  would be an unvalidated guess. REJECTED.
- **Second-best fill at empty slots as a win-rate improvement** —
  measured 32.4% win, −883.4 net. REJECTED as a win-rate tool.
- **Weekday / week / hour gates from raw-live slices** — every slice
  flips in one era (14:00, 13:00, AUDJPY all flip). REJECTED.
- **Any drop/block without re-deal** — reduces entries/day. REJECTED
  by the law.

---

## Round 2 — result

### November — `cycle93aj_best_R2.py` (workspace only, PROXY-ONLY)

File: `~/workspace/stock-system/cycle93aj_best_R2.py` (verbatim copy of
`core/cycle93aj_best.py` + `# R2:` edits; compiles; new functions unit-
tested — see verification below). **Do NOT upload / replace main until
a live re-walk reproduces the expected effects.**

Changes:
- **R2-1:** refuse EURNZD 17 SELL (only cell losing in both eras) and
  RE-DEAL the slot to the best admissible 17:00 row (CELL gate admitted,
  not Wednesday-fallback-pruned, not EURNZD), ranked by CELL93AJ_EXP
  desc, then sMC desc, then score desc (Dec PASS-3 pattern ported to
  Nov). If no admissible replacement row exists at that slot, the
  ORIGINAL EURNZD pick is KEPT — never dropped.
- **R2-2:** the same re-deal path applies when the CELL gate itself
  refuses the parb pick (326 gate drops in stored memory): re-deal
  instead of returning [] (empty slot); only if no admissible row exists
  does the slot stay empty (no entry existed to lose).
- CHECK_HOURS, 28/28 gate, FIXED_SL 30 / TP 90 / cost 2.5, CELLS and all
  other tables UNCHANGED. Census counters added: `r2_redeal`,
  `r2_refuse_eurnzd`, `r2_refuse_no_alt`. Replacement picks carry layer
  `"r2-redeal"`.

Verification on stored evidence (proxy only):
- EURNZD 17 SELL: 6 picks, 1 win, −75.0 (DISC 5/1/−42.5; audit 1/0/−32.5).
- Proxy gain if re-dealt (destination realised win%/mean-net applied to
  the 6 source picks): → GBPNZD DISC +2.8 wins / +330.0, audit +0.3 /
  +40.0; → USDCAD DISC +2.3 / +171.7, audit +1.0 / +44.0; → GBPJPY
  DISC +1.5 / +180.0, audit +1.0 / +120.0. The R2 ranking picks USDCAD
  first (highest learned EXP +9.453), then GBPNZD (+6.180), then GBPJPY
  (+5.281).
- **This is NOT a verified gain.** Audit support is n=1 settled pick per
  destination, and stored files do not record whether any destination
  cell was a candidate at the 6 EURNZD slots. **Baseline = Round 2 on
  stored evidence until the live re-walk validates it** — same verdict
  as Jan Round 3 (baseline, no validated improvement).
- Unit tests (2026-11-30): `_r2_refuse93aj` True for EURNZD 17 SELL,
  False for GBPNZD 17 SELL and EURNZD 13 SELL; `_r2_redeal93aj` on
  synthetic rows picks USDCAD (highest CELL EXP); returns None when
  only EURNZD is available (original kept); gate confirmed to admit
  EURNZD 17 SELL (the problem the R2 layer fixes). Module imports and
  compiles clean.

### December — `cycle94t_best_R2.py` (workspace only)

File: `~/workspace/stock-system/cycle94t_best_R2.py` (verbatim copy of
`core/cycle94t_best.py` + `# R2:` edits; compiles; helper unit-tested).
**Do NOT upload / replace main until the settlement carry has been run
and its results checked.**

Change — **R2-1, settlement carry (the only Dec change stored evidence
supports): NO eq change.** EQUATIONS, EQUATIONS_PHC, CELL_WIN94T /
CELL_EXP94T, PASS-3, CHECK_HOURS, 28/28 gate, FIXED_SL 30 / TP 90 /
cost 2.5 are ALL UNCHANGED. New function `carry_settle_dec_pick(pick,
bars_dec, bars_jan)` resolves a Dec pick whose exit crosses into
January by replaying it over Dec+January M15 bars with the same
`_trade_outcome` (SL-first, TP = 3×SL, 48h cap, cost 2.5). It is a
BUILD change, not an eq change: it settles picks that already exist, it
does not add or remove picks. Until it is run, Dec win rate cannot be
measured at all — and no eq swap may be proposed. After the carry is
run, re-do Round 1 on settled Dec picks and only then propose a swap.

Unit tests (2026-11-30, synthetic numpy bars): TP inside Dec bars →
exit/net (87.5); TP only in Jan bars → resolves via carry (87.5);
SL in Jan bars → −32.5. Module imports and compiles clean.

### Entries/day proof

| Month | Baseline delivered | Baseline entries/day (processed days) | Days with 3 | R2 delivered | R2 entries/day |
|---|---|---|---|---|---|
| Nov cycle93aj | 74 | 0.52/day (1.04/day on days-with-picks) | 0, max 2 | 74 (6 swapped 1-for-1; gate re-deal can only ADD at otherwise-empty slots) | ≥ baseline, never below |
| Dec cycle94t | 121 | 0.98/day (1.48/day on days-with-picks) | 5, max 3 | 121 (carry settles, does not add/remove) | = baseline |

No R2 change removes a pick. Nov gate re-deal replaces a drop with a
pick wherever an admissible row exists; the count of such slots is
unknown until the live re-walk (stored files do not record candidate
rows at dropped slots). Dec carry changes settled count (3 → up to 121
once carried), not delivered count.

### Verdict (same form as Jan Round 3)

- **Nov: no swap improves win% in both eras on stored evidence at a
  validated level. The EURNZD re-deal is the best proposal available,
  proxy-positive in both eras, but audit support is n=1 and candidate
  availability at those slots is unknown. Round 2 = baseline + the
  proxy-only R2 file, pending live re-walk validation.**
- **Dec: no win-rate change is possible on stored evidence — win% is
  unmeasurable. Round 2 = baseline + the settlement-carry build fix.
  No eq change.**

---

## What still needs doing (not done here, no live API used)

1. **Live re-walk to validate the Nov R2 file** (build_memory Nov
   2020–2026 on throwaway state): confirm (a) a destination cell is a
   candidate at the 6 EURNZD slots and its realised net there, (b) how
   many of the 326 gate-dropped slots gain a pick via re-deal, (c)
   entries/day does not fall. Only then consider upload. This is a
   candidate for the scheduled Dec 1 06:30 Yangon M5 run's validation
   step — it needs live Twelve API and Liam's permission, which that
   run has only for the M5 download scope; do not fold it in without
   asking.
2. **Dec settlement carry**: run `carry_settle_dec_pick` over the 118
   unsettled persym picks using December + January M15 OHLC (stored
   January data where available; live Twelve only with permission),
   then re-do Dec Round 1 on settled picks.
3. **Nov raw second-best evidence**: Nov was not attempted in the
   stopped live re-walk (0 raw fills). The 43 still-unfillable Nov
   slots (33 in 2026-11) have no stored OHLC source; the Dec 1 M5 run
   covers Nov (43 slots) — its results will complete the Nov
   second-best test.
4. **P6-Nov**: reconcile the CELL93AJ fit pool (458 candidate rows) with
   stored settled fill picks (36 DISC) — same open item as Jan P6
   (LEARNED_WIN/EXP 185 picks vs 120 stored). Do not refit the gate
   until resolved.
5. **Wednesday wk1–3 fallback prune (6 drops)**: candidate for a
   re-deal in a future round — a pruned pick is a fallback pick, and
   re-dealing it to another fallback row needs live candidate rows;
   not attempted here (scope kept to the gate + EURNZD).

## Files

- Report: `~/workspace/stock-system/ROUND_NOV_DEC.md` (this file)
- Revised Nov (workspace only, proxy-only): `~/workspace/stock-system/cycle93aj_best_R2.py`
- Revised Dec (workspace only, carry only): `~/workspace/stock-system/cycle94t_best_R2.py`
- Sources read: `ROUND3_JAN.md`, `EQ_WHOLE_DISC_JAN.md`,
  `MEMORY_BY_TIME_ALL_CYCLES.md`, `PRECHECK_NET_ALL_CYCLES.md`,
  `FILLED_3_PER_DAY.md` (+ `filled_3_per_day.json`),
  `RAW_OHLC_FILL_3_PER_DAY.md` (+ `raw_ohlc_fill.json`),
  `core/cycle93aj_best.py`, `core/cycle94t_best.py`
  (local clone `~/workspace/repos/StockSystem/`)
- No repo edits, no GitHub push, no live ledger writes, no live API,
  no API keys used in this round.
