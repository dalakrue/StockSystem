# Rounds 7–10 for November + December — cycle93aj / cycle94t

**Date:** 2026-11-30. **Method:** Rounds 1–6 method (ROUND_NOV_DEC.md,
ROUND_NOV_DEC_R3_R6.md) — normal rounds, entries untouched, 1-for-1
swaps only, stored evidence only, DISC vs audit.
**Stored files only. NO live Twelve API, NO API keys used,
no GitHub push, no repo edits, no live ledger writes.**
**Starting point:** R6 files (`cycle93aj_best_R6.py`, `cycle94t_best_R6.py`).
New scripts: `/tmp/novdec7/r7.py`, `r7b.py`, `r7c.py`, `build_r8.py`,
`test_r8.py`. Prior scripts reused from `/tmp/novdec/`
(`cycle93aj_replay.json`, `cycle94t_replay.json`).

## THE LAW (standing, Liam)

> **NO cycle process, ever, may reduce entries per day, no matter what.
> Improve win rate ONLY without reducing entries/day.**
> **If there is no signal at a check, the second-best candidate MUST be
> considered as the main entry signal.**
> Focus priority on improving win rate.

Consequences applied here, as in Rounds 1–6: any proposal that drops/blocks
a pick without a 1-for-1 replacement at the same slot is REJECTED. Any
claimed gain must improve win% in BOTH eras (DISC and audit) on stored
evidence, or be labelled **PROXY / UNVALIDATED** and never presented as a
verified gain.

## Baselines (unchanged — fill basis is the official basis; replay is a second measurement, never mixed)

| Month | Delivered | Settled (fill) | Wins | Win% (fill) | Net (fill) | Entries/day (processed) |
|---|---|---|---|---|---|---|
| Nov cycle93aj | 74 | 67 | 36 | 53.73% | +1,185.8 | 0.52/day, 0 days with 3 |
| Dec cycle94t | 121 | 3 | 0 | UNMEASURABLE | −97.5 | 0.98/day, 5 days with 3 |

- Nov DISC: 38 delivered, 36 settled, 20 wins, 55.56%, +885.5. Audit:
  36 delivered, 31 settled, 16 wins, 51.61%, +300.3.
- Dec REPLAY basis (stored `live_replay`, 121/121 settled): 70 wins,
  **57.85%**, net **+2,221.2** (DISC 51/83, 61.45%, +1,558.1; audit
  19/38, 50.00%, +663.1) — with the 48H-method caveat, now
  root-caused in Round 7 below.

---

## Round 7 — fresh angles

### R7(a) Step/tercile re-ranking within admitted cells (Nov fill; Dec replay by dist)

The Nov fine-cell key is `symbol | hour | side | mult` — `mult` IS the
step (1.5 / 1.75 / 2.0). Fill picks carry `mult`, so the step split is
directly measurable. (Dec has no `mult` in delivered rows; its step is
the per-symbol fixed `dist` in EQUATIONS — see R7(a2).)

**Nov by mult (settled fill picks):**

| mult | n | wins | win% | net | DISC | Audit |
|---|---|---|---|---|---|---|
| 1.5 | 2 | 1 | 50.0% | +55.0 | — (0 picks) | 1/2, +55.0 |
| **1.75** | **12** | **3** | **25.0%** | **−171.9** | **2/8, 25.0%, −88.0** | **1/4, 25.0%, −83.9** |
| 2.0 | 53 | 32 | 60.4% | +1,302.7 | 18/28, 64.3%, +973.5 | 14/25, 56.0%, +329.2 |

**mult = 1.75 loses in BOTH eras, on win% and net.** All 12 picks are
17:00. Composition: EURNZD 17 SELL ×6 (already R2-refused) + NZDUSD
17 SELL ×2 + NZDJPY 17 SELL ×1 + NZDJPY 17 BUY ×3. Excluding EURNZD,
mult-1.75 is still a both-era loser: DISC 1/3, −45.5; audit 1/3, −51.4
(6 picks, 2 wins, −96.9) — so this is NOT just the EURNZD cell again.
Learned EXP agrees for 3 of the 4 fired 1.75 fine cells (EXP −6.90,
−4.10, −2.28); the exception is EURNZD (`13|17|-1|1.75`, EXP +4.415,
WIN 0.407, N=10) — the gate admits it while its realised picks are
1/6 wins. The other 1.75 cells were admitted via the hour back-off
(N=1–2 < 3), not by their fine cell.
→ Applied in R8 (Nov): refuse mult-1.75 picks, re-deal preferring
mult-2.0 rows. PROXY (see R8).

**Nov by admission path:** fine-cell admitted (N≥3): 33 picks, 19 wins,
57.6%, +917.4 (DISC 14/22, 63.6%, +826.5; audit 5/11, 45.5%, +90.9).
Hour back-off admitted (N<3): 34 picks, 17 wins, 50.0%, +268.3 (DISC
6/14, 42.9%, +59.0; audit 11/20, 55.0%, +209.3). The back-off path is
half the book and net-positive in both eras — see R7(c) for why no
threshold change is applied to it.

**R7(a2) Dec by dist (replay basis, joined to delivered rows):**

| dist | n | wins | win% | net | DISC | Audit |
|---|---|---|---|---|---|---|
| 10 | 2 | 2 | 100% | +175.0 | 2/2 | — |
| 15 | 30 | 14 | 46.7% | +402.0 | 8/19, 42.1% | 6/11, 54.5% |
| 20 | 27 | 15 | 55.6% | +563.8 | 11/18, 61.1% | 4/9, 44.4% |
| 25 | 23 | 13 | 56.5% | +241.2 | 10/14, 71.4% | 3/9, 33.3% |
| **30** | **39** | **26** | **66.7%** | **+839.2** | **20/30, 66.7%** | **6/9, 66.7%** |

dist = 30 is the only dist bucket ≥60% in both eras. **But dist is a
FIXED per-symbol parameter in EQUATIONS** (e.g. AUDCHF 30, EURAUD 30,
CADJPY 15, EURUSD 15), not a per-pick ATR choice — so the dist=30
group is really a symbol group, and it is heterogeneous inside:
AUDNZD 4/4, EURGBP 4/4, EURNZD 2/2, AUDCHF 2/2, but also CADCHF 3/7,
GBPCHF 7/12, and **GBPNZD 11 SELL 0/2 (a loser inside dist=30)**.
Audit support for dist=30 is n=9. Net comparisons across dist buckets
are not risk-normalised either (TP = 3×dist, so a dist-30 win is
+87.5 pips and a dist-10 win is +27.5).
→ The aggressive version — refuse all 82 dist<30 picks and re-deal to
dist-30 rows (proxy +8.8pp on replay, 70→80.6 wins) — is **REJECTED**:
symbol-confounded, audit n=9, 68% of Dec picks touched, and the
grouping contains a 0/2 loser. Applied in R8 only as a mild tie-break:
in `_best_alt`, among equal-net/equal-score candidates, prefer larger
dist. Unquantifiable; no proxy gain claimed for it.

### R7(b) Side-flip test (Nov fill; Dec replay)

A flipped pick's outcome is a counterfactual — no stored row shows
what the flipped pick would have done. The testable proxy is the
opposite-side cell at the same symbol+hour.

**Nov (fill):** the only both-era case is the one already applied:
USDCAD 17 BUY 0/2, −65.0 vs USDCAD 17 SELL 3/4, +89.0 (R6). Every
other opposite-side pair fails at least one era or is n=1: AUDUSD
SELL 1/2 vs BUY 1/1; EURCHF SELL 2/3 vs BUY 1/1; EURJPY SELL 1/1 vs
BUY 0/1; EURUSD SELL 1/2 vs BUY 0/1; NZDJPY SELL 0/1 vs BUY 1/3.
**No new Nov side-flip.**

**Dec (replay):** two candidates — but with a caveat that downgrades
both (see below):

| Source cell | Source (replay) | Opposite-side cell | Opposite (replay) |
|---|---|---|---|
| EURAUD 13 SELL | 0/2, −65.0, **DISC only** (no audit picks) | EURAUD 13 BUY | 4/5, +233.0; DISC 3/4, +145.5; audit 1/1, +87.5 |
| GBPNZD 11 SELL | 0/2, −65.0, **DISC only** (no audit picks) | GBPNZD 11 BUY | 2/2, +147.5; DISC 1/1, +87.5; audit 1/1, +60.0 |

The destinations win in both eras, but the SOURCES have no audit
picks at all — so neither flip meets the both-era source test. Both
are applied in R8 as PROXY with DISC-only source evidence (audit
support n=1 per destination). The generalisation — flip ALL h11 SELL
to BUY (h11 BUY 20/24, 83.3% in both eras vs h11 SELL 14/26, 53.8%)
— is **REJECTED**: it would touch 26 picks across different symbols
(symbol-confounded aggregate, not a cell rule).

### R7(c) Hour-specific learned EXP thresholds (Nov)

HOUR93AJ_EXP: 13:00 −4.34, 15:00 −5.55, 17:00 **+0.78** — only 17:00
ever admits via the hour back-off. The 13:00 picks (6, 3 wins, +132.8)
and 15:00 picks (3, 3 wins, +122.3) all came through passing fine
cells, so no hour threshold touches them. The only tunable threshold
is the 17:00 hour floor: raising it above +0.78 would refuse the whole
back-off path (34 picks, 17 wins, +268.3). Re-dealing those 34 picks
to fine-cell rows (proxy, fine-cell mean per era) gives DISC +2.9
wins / +467.4 net but audit **−1.9 wins / −43.3 net** — it FAILS the
audit era. **REJECTED in Round 9** (tested there, reported here for
completeness — the threshold idea was raised in R7, the numbers were
run in R9). No hour-threshold change is applied.

### R7(d) Dec 48H-method gap — ROOT CAUSE FOUND (stored rows only)

Rounds 3–6 left this open: Nov replay vs fill agree on all 42 TP/SL
rows and disagree on all 25 48H rows (0/25), with 6 sign flips.
Joining the 31 Nov replay 48H rows to their fill picks (74/74 matched
on symbol+entry_px) shows the cause is **timing, not pricing**:

- **Replay 48H exits are truncated at the weekend.** Exit-minus-entry
  (Nov): Friday entries (weekday 4) exit 2.25–4.25h after entry (14
  rows: Friday evening); Thursday entries exit 26.25–38.25h after
  entry (5 rows: Saturday); Mon–Wed entries reach the true cap,
  47.25h (7 rows). Dec is the same pattern: 31 of 55 replay 48H rows
  are truncated (Friday entries 6.25–10.25h, 20 rows; Thursday
  29.25–34.25h, 10 rows; one Tuesday 23.25h), 24 reach 47.25h.
- **Fill spans the weekend.** Fill's `_trade_outcome` uses 192 M15
  *trading* bars (`MAXHOLD_BARS = 192`); its 48H exits land 48–80
  calendar hours after entry (e.g. a Friday 17:30 entry exits Monday
  09:15, 63.75h later). Replay's 48H exit lands on the last bar
  before the weekend instead.
- The 10 Nov true-cap rows (47.25h) differ from fill only slightly
  (e.g. replay +2.0 vs fill +4.0; +68.0 vs +67.0): the replay cap
  close is the 192nd bar's close, 45 minutes before fill's
  `entry_s + 48h` stamp. The 6 sign flips all sit in truncated rows
  (e.g. GBPNZD 2020-11-13: replay +1.0 at 21:45 Friday vs fill +87.5
  TP on Monday; EURNZD 2022-11-04: replay +2.5 vs fill −32.5).
- The replay generator itself is **not in the repo** (`twelve_build`
  is produced by the build script, not by the cycle files), so this
  root cause is empirical — read off the stored rows, not off
  generator code. It is consistent across both months and both eras.

**Consequence:** Dec replay 48H rows (55/121) are early closes, not
48h closes — 31 of them close before the weekend. The Dec replay
baseline (57.85%) is therefore **biased toward early-close outcomes
on Friday/Thursday entries**; its truncated rows net +554.7 (22/31
wins) vs true-cap rows +571.5 (21/24 wins). Do NOT use the Dec replay
baseline as if it were a 48h-hold measurement, and do not mix it with
fill basis. A corrected Dec measurement needs the fill-basis carry
(January M15 bars) — still blocked on stored bars (see R3(c)).

### Round 7 verdicts

| Month | Round 7 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | mult-1.75 refuse-and-redeal → R8 (PROXY); side-flip: no new cell; hour thresholds: no change (see R9 rejection) | 0.00 validated | 0.0 validated | ≥ baseline |
| Dec | Side-flip EURAUD 13 SELL / GBPNZD 11 SELL → R8 (PROXY, DISC-only source); dist=30 aggressive version REJECTED, tie-break only; 48H gap root-caused (weekend truncation) | 0.00 validated | 0.0 validated | = baseline |

---

## Round 8 — apply the best Round 7 ideas

### November — `cycle93aj_best_R8.py` (workspace only, PROXY-ONLY)

Copy of the R6 file + `# R8:` edits. Compiles; unit-tested
(`/tmp/novdec7/test_r8.py` — refuse, mult-2.0 preference, fallback).

- **R8-1:** refuse any mult == 1.75 pick (extends `_r2_refuse93aj`;
  EURNZD and USDCAD-BUY refusals unchanged, census key
  `r8_refuse_mult175` for the 6 new picks).
- **R8-2:** `_r2_redeal93aj` now prefers mult == 2.0 replacement rows
  (two-pass: mult-2.0 pool first, any admissible row if none exists).
  This also applies to gate-drop and Wed-prune re-deals. Original
  pick KEPT if no admissible row exists — never drop an entry.
- **Expected gain (PROXY arithmetic, incremental over R6):** the 6
  non-EURNZD mult-1.75 picks (DISC 1/3, −45.5; audit 1/3, −51.4)
  re-dealt at the mult-2.0 realised mean per era (DISC 64.3%,
  +34.8/pick; audit 56.0%, +13.2/pick): **+1.61 wins, +240.7 net** —
  Nov fill win% 53.73% → 56.13% on this slice alone (**+2.40pp**),
  net +1,185.8 → +1,426.5. **PROXY / UNVALIDATED:** destination
  audit n=25, replacement availability at the 6 slots unknown.
  Baseline = Round 8 on stored evidence.

### December — `cycle94t_best_R8.py` (workspace only, PROXY-ONLY)

Copy of the R6 file + `# R8:` edits. Compiles; unit-tested
(refuse, opposite-side-first re-deal, EXP fallback, normal re-deal,
carry helper re-tested via R6 tests).

- **R8-1:** side-flip refusal set `_R8_FLIP94T = (EURAUD, 13, SELL),
  (GBPNZD, 11, SELL)` added to `_pass3_refuse94t`. (PASS-3 re-deal
  fires only in the governor-free PHC book, as before; a refused pick
  in GOVPROT abstains, unchanged.)
- **R8-2:** `_pass3_redeal94t` takes the refused row and first tries
  its opposite-side row (same symbol, same hour, eligible, not
  refused); if none exists it falls back to the EXP ranking.
- **R8-3:** `_best_alt` dist tie-break flipped to prefer larger dist
  among equal-net/equal-score candidates (the dist=30 tie-break).
  Unquantifiable — it only binds on exact ties.
- **Expected gain (PROXY arithmetic, replay basis):** the 4 flipped
  picks (all DISC, 0 wins, −130.0) re-dealt at their opposite-side
  cell realised DISC means (EURAUD 13 BUY 75%, +36.4/pick; GBPNZD 11
  BUY 100%, +87.5/pick): **+3.50 wins, +377.7 net** — Dec replay
  70 → 73.5 wins / 121 = 60.74% (**+2.89pp**), net +2,221.2 →
  +2,598.9. **PROXY / UNVALIDATED, and DISC-only source evidence:**
  neither source cell has any audit pick, and each destination's
  audit support is n=1. Baseline = Round 8 on stored evidence.

### Round 8 verdicts

| Month | Round 8 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R6 + mult-1.75 refuse-and-redeal (PROXY) | 0.00 validated; +2.40pp proxy-only (incremental) | 0.0 validated; +240.7 proxy-only | ≥ 0.52/day |
| Dec | R6 + side-flip re-deal + dist tie-break (PROXY) | 0.00 validated; +2.89pp proxy-only (replay basis) | 0.0 validated; +377.7 proxy-only | = 0.98/day |

---

## Round 9 — another fresh angle

### R9(a) Joint proxy of the three Nov re-deals (no double-counting)

The three Nov refuse-and-redeal layers touch **14 distinct source
picks on 14 distinct slots** (no overlap: EURNZD 6, USDCAD 17 BUY 2,
mult-1.75 non-EURNZD 6; the 6 Wed-prune slots are additions, not
swaps, and their replacement nets are unquantifiable — excluded).
Measured on ONE consistent destination basis (mult-2.0 realised mean
per era, DISC 64.3% / +34.8, audit 56.0% / +13.2) so nothing is
counted twice:

| Source | DISC proxy gain | Audit proxy gain |
|---|---|---|
| EURNZD 17 SELL (6) | +2.21 wins / +216.3 | +0.56 wins / +45.7 |
| USDCAD 17 BUY (2) | +0.64 wins / +67.3 | +0.56 wins / +45.7 |
| mult-1.75 non-EURNZD (6) | +0.93 wins / +149.8 | +0.68 wins / +90.9 |
| **Joint total (14 picks)** | **+3.78 wins / +433.4** | **+1.80 wins / +182.3** |

**Joint proxy: +5.59 wins, +615.7 net → Nov fill 36 → 41.59 wins /
67 = 62.07% (+8.34pp), net +1,185.8 → +1,801.5.** PROXY /
UNVALIDATED — same caveats as the individual layers (destination
availability at those 14 slots unknown, destination audit n=25).
**Do NOT add the per-layer proxy numbers (+4.7pp R2 + 2.49pp R6 +
2.40pp R8 = +9.59pp):** R2/R6 used destination-*cell* means while the
joint figure uses the mult-2.0 mean for all 14 picks; the joint
+8.34pp is the consistent-basis number and the only one to quote.

### R9(b) Dec replay-basis cell ranking by hour/side

| Hour × side | n | wins | win% | DISC | Audit |
|---|---|---|---|---|---|
| 11 BUY | 24 | 20 | **83.3%** | 15/18, 83.3%, +608.0 | 5/6, 83.3%, +145.1 |
| 11 SELL | 26 | 14 | 53.8% | 9/16, 56.2% | 5/10, 50.0% |
| 13 BUY | 17 | 12 | 70.6% | 9/14, 64.3% | 3/3, 100% |
| 13 SELL | 17 | 7 | 41.2% | 4/10, 40.0%, +22.0 | 3/7, 42.9%, +71.8 |
| 14 SELL | 37 | 17 | 45.9% | 14/25, 56.0%, +378.0 | 3/12, 25.0%, **−68.6** |
| 14 BUY | 0 | — | — | — | — |

11 BUY is the strongest Dec slice in both eras, but it is an aggregate
over symbols, not a cell rule — the only cell-level instances (the two
R8 side-flips) are already applied. Flipping all 26 h11 SELL picks to
BUY is REJECTED (symbol-confounded, 26 picks). 13 SELL loses on win%
in both eras but is net-positive in both (+22.0 / +71.8), so there is
no net case to flip it as a class. 14 SELL flips (DISC +378.0 →
audit −68.6) — no rule.

### R9(c) Remaining Dec losing cells, replay basis, n≥3

**None.** No Dec replay cell with n≥3 loses on BOTH win% and net in
both eras. The weakest, GBPAUD 14 SELL (2/6, 33.3%, −21.0; DISC 1/4,
−10.0; audit 1/2, −11.0), has no both-era improver (R5, stands).

### R9(d) Hour-threshold test (Nov, from R7(c))

Refusing the whole hour back-off path (34 picks) and re-dealing to
fine-cell rows: DISC +2.90 wins / +467.4 net, audit **−1.90 wins /
−43.3 net**. **REJECTED** — fails the audit era.

### Round 9 verdicts

| Month | Round 9 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | Joint proxy of 3 re-deals: +8.34pp (consistent basis); no new rule | 0.00 validated; +8.34pp proxy-only (joint) | 0.0 validated; +615.7 proxy-only | ≥ 0.52/day |
| Dec | No new cell, no hour/side rule, no general flip | 0.00 (no change) | 0.0 (no change) | = 0.98/day |

---

## Round 10 — apply the best Round 9 idea(s)

**No new rule is supported by Round 9.** The joint Nov proxy is an
accounting of the R2+R6+R8 layers already in the R8 files, not a new
mechanism; Dec has no new idea at all. So, following the R4/R6 Dec
precedent:

- **November — `cycle93aj_best_R10.py` (workspace only, PROXY-ONLY):**
  R8 file copied verbatim + a header note recording the joint proxy
  (+8.34pp, +615.7 net, consistent mult-2.0 basis). No code change.
- **December — `cycle94t_best_R10.py` (workspace only, PROXY-ONLY):**
  R8 file copied verbatim + a header note. No code change.

Both compile clean (`py_compile` OK). **Do NOT upload / replace main
until a live re-walk validates the R2/R4/R6/R8 re-deal layers.**

### Round 10 verdicts

| Month | Round 10 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R8 unchanged + joint-proxy note | 0.00 validated; +8.34pp proxy-only (joint, R9) | 0.0 validated; +615.7 proxy-only | ≥ 0.52/day |
| Dec | R8 unchanged + note | 0.00 validated; +2.89pp proxy-only (R8 side-flip) | 0.0 validated; +377.7 proxy-only | = 0.98/day |

---

## Consolidated entries/day proof (Rounds 7–10, both months)

| Month | Baseline delivered | R7 | R8 | R9 | R10 | Final entries/day |
|---|---|---|---|---|---|---|
| Nov cycle93aj | 74 (0.52/day processed, 0 days with 3) | 74 (no change) | ≥ 74 (6 more swaps 1-for-1; Wed/gate re-deal can only add) | ≥ 74 (no change) | ≥ 74 | ≥ 0.52/day, never below baseline |
| Dec cycle94t | 121 (0.98/day processed, 5 days with 3) | 121 (no change) | 121 (4 swaps 1-for-1; dist tie-break changes no count) | 121 (no change) | 121 | = 0.98/day |

No round in Rounds 7–10 removes a pick in either month. Every change
is a 1-for-1 swap at the same slot or an addition at an otherwise-empty
slot.

## Ideas tested and REJECTED in Rounds 7–10 (do not re-do)

**November**
- Refusing all mult-1.75 picks WITHOUT re-deal — drops 12 picks.
  REJECTED by the law (the R8 version re-deals).
- Hour back-off refusal (refuse all 34 N<3 picks, re-deal to fine-cell
  rows) — audit win% falls (−1.90 wins). REJECTED.
- Any new side-flip beyond USDCAD (R6) — all other opposite-side pairs
  fail at least one era or are n=1. REJECTED.
- Adding the per-layer proxies (+4.7 + 2.49 + 2.40 = +9.59pp) — wrong
  basis mix; the joint consistent-basis number is +8.34pp. REJECTED
  as arithmetic.

**December**
- Refuse all dist < 30 picks (82 picks) and re-deal to dist-30 rows —
  symbol-confounded, audit n=9, contains a 0/2 loser cell, 68% of Dec
  touched. REJECTED; only the `_best_alt` dist tie-break was applied.
- Flip ALL h11 SELL picks to BUY (26 picks) — symbol-confounded
  aggregate, not a cell rule. REJECTED; only the two named cells.
- Flip 13 SELL as a class — net-positive in both eras (+22.0 / +71.8)
  despite the low win%. REJECTED.
- Any 14:00 / Thursday / ISO-week rule on replay basis — 14 SELL flips
  eras; Thursday is net-positive both eras. REJECTED (stands from R5).
- Treating the Dec replay baseline as a 48h-hold measurement — 31/55
  48H rows are weekend-truncated early closes. REJECTED; the baseline
  stays labelled replay-basis with the caveat.

## What still needs doing (not done here, no live API used)

1. **Live re-walk to validate the Nov R2/R4/R6/R8 files** (build_memory
   Nov 2020–2026 on throwaway state): confirm (a) a destination row
   is a candidate at the 6 EURNZD slots, the 2 USDCAD-BUY slots, the
   6 mult-1.75 slots and the 6 Wed-pruned slots, and its realised net
   there; (b) how many of the 326 gate-dropped slots gain a pick via
   re-deal; (c) entries/day does not fall. Only then consider upload.
   Needs live Twelve API and Liam's permission.
2. **Live re-walk to validate the Dec R8 side-flips** (4 picks, DISC-only
   source evidence, destination audit n=1): confirm the opposite-side
   row is a candidate at those 4 slots and its realised net there.
3. **Dec settlement carry**: still needs January M15 bars — Git reuse
   first (fx-data / StockSystem), live Twelve only with permission.
   Until then, the Dec replay baseline (57.85%) is the measurement to
   use, with its weekend-truncation caveat — and the carry, once run,
   supersedes it.
4. **48H gap**: the replay generator is not in the repo, so the
   weekend-truncation finding cannot be fixed in code from here. If
   the build script that writes `twelve_build.live_replay` is ever
   found, the fix is to span the weekend (192 M15 trading bars, as
   `_trade_outcome` does) instead of closing at the last bar before
   it.
5. **Nov raw second-best evidence**: Nov was not attempted in the
   stopped live re-walk (0 raw fills). The 43 still-unfillable Nov
   slots (33 in 2026-11) have no stored OHLC source; the Dec 1 M5 run
   covers Nov (43 slots). (Pre-existing item from Rounds 1–2.)

## Files

- Report: `~/workspace/stock-system/ROUND_NOV_DEC_R7_R10.md` (this file)
- Round 8 Nov (workspace only, proxy-only):
  `~/workspace/stock-system/cycle93aj_best_R8.py`
- Round 8 Dec (workspace only, proxy-only):
  `~/workspace/stock-system/cycle94t_best_R8.py`
- Round 10 Nov (workspace only, R8 verbatim + note):
  `~/workspace/stock-system/cycle93aj_best_R10.py`
- Round 10 Dec (workspace only, R8 verbatim + note):
  `~/workspace/stock-system/cycle94t_best_R10.py`
- Analysis scripts (not deliverables, kept for audit):
  `/tmp/novdec7/r7.py`, `/tmp/novdec7/r7b.py`, `/tmp/novdec7/r7c.py`,
  `/tmp/novdec7/build_r8.py`, `/tmp/novdec7/test_r8.py`
- Sources read: `ROUND_NOV_DEC.md`, `ROUND_NOV_DEC_R3_R6.md`,
  `core/cycle93aj_best.py`, `core/cycle94t_best.py`,
  `data/twelve_memory/` (Nov + Dec check and precheck files),
  `/tmp/novdec/cycle93aj_replay.json`, `/tmp/novdec/cycle94t_replay.json`,
  `filled_3_per_day.json`, `raw_ohlc_fill.json`
  (local clone `~/workspace/repos/StockSystem/`).
- No repo edits, no GitHub push, no live ledger writes, no live API,
  no API keys used in these rounds.
