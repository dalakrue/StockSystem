# Rounds 21–30 for November + December — cycle93aj / cycle94t

**Date:** 2026-11-30. **Method:** Rounds 1–20 method (ROUND_NOV_DEC.md,
ROUND_NOV_DEC_R3_R6.md, ROUND_NOV_DEC_R7_R10.md,
ROUND_NOV_DEC_R11_R20.md) — sequential rounds, one at a time, entries
untouched, 1-for-1 swaps only, stored evidence only, DISC vs audit.
**Stored files only. NO live Twelve API, NO API keys used, no GitHub
push, no repo edits, no live ledger writes.** **Starting point:** R20
files (`cycle93aj_best_R20.py`, `cycle94t_best_R20.py`). New scripts:
`/tmp/novdec21/r21.py`, `r22a.py`, `r22b.py`, `r22c.py`, `r23.py`,
`r24a.py`, `r24b.py`, `r25.py`, `r26.py`, `r27.py`, `r28.py`,
`r29_r30.py`, `build_r21_r30.py`. Prior replay/rows files reused from
`/tmp/novdec/` (`cycle93aj_replay.json`, `cycle94t_replay.json`,
`cycle93aj_rows.json`, `cycle94t_rows.json`).

## THE LAW (standing, Liam)

> **NO cycle process, ever, may reduce entries per day, no matter what.
> Improve win rate ONLY without reducing entries/day.**
> **If there is no signal at a check, the second-best candidate MUST be
> considered as the main entry signal.**
> Focus priority on improving win rate — Liam wants a BIG improvement.

Consequences applied here, as in Rounds 1–20: any proposal that
drops/blocks a pick without a 1-for-1 replacement at the same slot is
REJECTED. Any claimed gain must improve win% in BOTH eras (DISC and
audit) on stored evidence, or be labelled **PROXY / UNVALIDATED** and
never presented as a verified gain.

## 48h exit — still removed (R11 law, both months)

Trades run until TP or SL only, no 48h close. `MAX_HOLD` /
`MAXHOLD_BARS` remain deleted; the only occurrences of those strings
in the R21–R30 files are comment lines recording the deletion (verified
— no live use). A no-48h win% still cannot be re-measured as a single
number from stored files (no bars past the cap exist stored); the
determined no-48h measurement remains the TP/SL subset plus the 48H
break-even from R11–R20, restated below as the baseline for these
rounds.

## Baselines carried into Rounds 21–30 (no-48h)

| Month / basis | Delivered | Settled | Wins | Win% | Net | Entries/day |
|---|---|---|---|---|---|---|
| **Nov fill (official)** | 74 | 67 | 36 | **53.73%** | **+1,185.8** | 0.52/day, 0 days with 3 |
| Nov fill DISC | 38 | 36 | 20 | 55.56% | +885.5 | — |
| Nov fill audit | 36 | 31 | 16 | 51.61% | +300.3 | — |
| **Nov replay** | 74 | 74 | 40 | **54.05%** | **+1,193.0** | 0.52/day |
| Nov replay DISC / audit | 38 / 36 | 38 / 36 | 23 / 17 | 60.53% / 47.22% | +873.0 / +320.0 | — |
| **Nov no-48h TP/SL subset (determined)** | 43 | 43 | 18 | **41.86%** | **+762.5** | — |
| Nov 48H rows (open at cap) | 31 | — | break-even 22.0/31 (71.0%) to match old baseline | floating +430.5 | — | — |
| **Dec replay** | 121 | 121 | 70 | **57.85%** | **+2,221.2** | 0.98/day, 5 days with 3 |
| Dec replay DISC / audit | 83 / 38 | 83 / 38 | 51 / 19 | 61.45% / 50.00% | +1,558.1 / +663.1 | — |
| **Dec no-48h TP/SL subset (determined)** | 66 | 66 | 27 | **40.91%** | **+1,095.0** | — |
| Dec 48H rows (open at cap) | 55 | — | break-even 43.0/55 (78.2%) to match old baseline | floating +1,126.2 | — | — |
| Dec fill | 121 | 3 | 0 | UNMEASURABLE | −97.5 | 0.98/day |

**Proxy-only totals carried from R20 (NOT validated gains, for
reference only):** Nov fill 43.42/67 = **64.81%**, net **+1,978.2**
(R9 joint 41.59 wins / 62.07% / +1,801.5, plus R11 incremental +1.83
wins / +176.7 net → 43.42 wins, 62.07% → 64.81%). Dec replay 76.0/121
= **62.81%**, net **+2,729.9** (R8 flip 73.5 wins / 60.74% /
+2,598.9, plus R15 incremental +2.5 wins / +131.0 → 76.0 wins).
No round in Rounds 21–30 changes either proxy total — every new idea
below either fails or is already covered by an earlier round.

## Headline result

**Validated win% improvement in Rounds 21–30: +0.00pp in both months
— same as Rounds 1–10 and Rounds 11–20.** Ten further methods were
tried sequentially, each on stored evidence, DISC vs audit. None
produces a validated both-era gain. Two findings are new and material,
and both are negative results worth recording rather than re-trying:

1. **Round 23 kills the learned-EXP top-cell idea outright.**
   Restricting each hour to its top-EXP cells makes Dec *worse* than
   the refused set (kept 51.5% vs refused 60.2%, proxy −10.63 wins)
   and fails Nov audit (−2.50 wins). The learned EXP ranking does not
   reproduce on realised picks — consistent with R19 (EXP
   anti-predictive in Dec).
2. **Round 26 quantifies the winner's curse.** Re-dealing into the
   best *realised* cell per hour gives a biased proxy of +12.50 wins
   (Nov) and +33.00 wins (Dec) — and an unbiased hour-mean contrast of
   −5.49 wins (Nov) and −0.08 wins (Dec). The +33 wins are pure
   selection bias: 101 picks re-dealt into cells with n=1–2 picks per
   era. Any future "boost into winners" proposal must pass the
   hour-mean contrast, not the best-cell proxy.

The R22 score floor is the only idea in R21–30 that is even
borderline: its both-era proxy gain on fill basis is sub-one-win
(+0.41 wins at T=0.46, +0.65 at T=0.465), it refuses a +87.5 winner,
and on replay basis its audit win gain is exactly **+0.00** at every
threshold (R30 check). It is rejected as non-robust overfit under the
R18 standard, and the numbers are reported in full below so the
decision can be revisited if Liam wants the proxy applied anyway.

---

## Round 21 — TP/SL ratio re-tuning (TP 2xSL, 4xSL, 5xSL)

**Method tried:** change TP from 90 (3x SL 30) to 60 (2x), 120 (4x),
150 (5x), cost 2.5 unchanged. **Stored rows cannot re-simulate a new
TP** — no bars exist stored — so the test is deterministic bounds from
the stored replay rows (reason + net per row):

- **TP row** (price hit +90 before −30): under TP60 it hit +60 on the
  way → deterministic win +57.5. Under TP120/150 it hit +90 but may or
  may not reach 120/150 → UNKNOWN.
- **SL row** (price hit −30 before +90): under TP60 unknown whether
  +60 was hit first → UNKNOWN. Under TP120/150 it hit −30 before +90,
  hence before +120/+150 → deterministic loss −32.5.
- **48H row** (path stayed in (−30, +90) to the cap): under TP60,
  floating gross ≥ +60 means price was AT +60 at the cap → deterministic
  win +57.5 (Nov 3/31 rows, Dec 3/55); floating < +60 → UNKNOWN (may
  have crossed 60 earlier and retraced). Under TP120/150 still open at
  the cap → UNKNOWN (no cap now, runs to TP/SL).

| Month / ratio | Deterministic wins | Win% bounds | Net bounds | Baseline | Verdict |
|---|---|---|---|---|---|
| Nov TP60 | 21/74 | **[28.4%, 100%]** (DISC lower 36.8% vs 60.5%; audit lower 19.4% vs 47.2%) | [−515.0, +4,255.0] | 40/74, 54.05%, +1,193.0 | Lower bound BELOW baseline in BOTH eras — cannot validate |
| Nov TP120 | 0/74 | [0.0%, 66.2%] | [−2,405.0, +4,945.0] | 40/74, 54.05% | Zero deterministic wins — unmeasurable |
| Nov TP150 | 0/74 | [0.0%, 66.2%] | [−2,405.0, +6,415.0] | 40/74, 54.05% | Zero deterministic wins — unmeasurable |
| Dec TP60 | 30/121 | **[24.8%, 100%]** (DISC lower 25.3% vs 61.4%; audit lower 23.7% vs 50.0%) | [−1,232.5, +6,957.5] | 70/121, 57.85%, +2,221.2 | Lower bound BELOW baseline in BOTH eras — cannot validate |
| Dec TP120 | 0/121 | [0.0%, 67.8%] | [−3,932.5, +8,367.5] | 70/121, 57.85% | Zero deterministic wins — unmeasurable |
| Dec TP150 | 0/121 | [0.0%, 67.8%] | [−3,932.5, +10,827.5] | 70/121, 57.85% | Zero deterministic wins — unmeasurable |

Two deterministic facts cut against TP60 further: every TP row loses
30 net (87.5 → 57.5) — **−540.0 net on Nov's 18 TP rows, −810.0 on
Dec's 27 TP rows** — and the only way TP60 beats baseline is if most
*SL* rows (25 Nov, 39 Dec) had hit +60 before −30, which stored rows
cannot show and no stored distribution supports (no 48H row ever
floated above +68.0 Nov / +63.1 Dec). For TP120/150 there is no stored
evidence for P(reach 120 | reached 90) at all: the 48H rows are
conditioned on *not* reaching +90 and cannot estimate it.

| Month | Round 21 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R20 unchanged + note | 0.00 (no validated gain; TP60 lower bound below baseline both eras, TP120/150 unmeasurable) | 0.0 validated (−540.0 deterministic on TP rows under TP60) | ≥ 0.52/day |
| Dec | R20 unchanged + note | 0.00 (same) | 0.0 validated (−810.0 deterministic on TP rows under TP60) | = 0.98/day |

**Rejected:** TP 2x, 4x, 5x — all three, both months. A TP change can
only be tested with bars (Git reuse first, live Twelve only with
permission); stored nets cannot test it.

---

## Round 22 — entry price / band threshold re-tuning (BAND_LO/HI, sMC/score)

**Method tried:** re-tune `BAND_LO`/`BAND_HI` (0.40/0.60), sMC
thresholds, and score floors.

**Two of the three are untestable from stored files, stated plainly:**
- `BAND_LO`/`BAND_HI` apply to `adj`, the side-adjusted 32-bar band
  position in `_slot_rows` — `pos_adj` is **not stored** in rows JSON,
  and non-picked candidates' positions are not stored either. Widening
  or narrowing the band changes which candidates exist at a slot, which
  stored files cannot show.
- `sMC` is computed at runtime from H1/M15/M5 panels — **not stored**
  per pick. No sMC threshold can be tested from stored files.
- `score` (the cell's shrunk DISC P(win)) **is** stored (Nov range
  0.446–0.514, Dec 0.471–0.558; all 74 Nov and 121 Dec picks sit inside
  the 0.40–0.60 band, so no delivered pick violates the band today).

**Score-floor sweep (the testable part).** Refuse score < T, re-deal
1-for-1 at the kept-set / mult-2.0 realised mean per era (R9 consistent
basis: Nov DISC 64.3%/+34.8, audit 56.0%/+13.2):

| Month / floor | Refused (settled) | Refused set (both eras?) | Incremental NEW picks (not already R2/R6/R8/R11- or R8/R15-refused) | Incremental proxy |
|---|---|---|---|---|
| Nov T=0.45 | 3, 0/3, −97.5 (D 0/2, A 0/1) | Loses both eras — but 2 of 3 already refused | 1: 2021-11-02 USDCAD 17 SELL, DISC, −32.5 | DISC +0.64w/+67.3, **audit +0.00** — DISC-only |
| Nov T=0.455 | 4, 1/4, −89.0 (D 0/2, A 1/2) | Loses both eras | 2 (USDCAD SELL DISC −32.5; EURCHF BUY audit +8.5) | DISC +0.64w/+67.3, audit **−0.44w**/+4.7 — fails audit wins |
| Nov T=0.46 | 6, 2/6, −68.0 (D 1/3, A 1/3) | Loses both eras | 4 (adds AUDUSD SELL DISC +53.5, AUDUSD SELL audit −32.5) | DISC +0.29w/+48.6, audit +0.12w/+50.4, total +0.41w/+99.0 |
| Nov T=0.465/0.47 | 11–12, 4/11–12 | Loses both eras | 8 (adds CHFJPY audit +87.5 winner among others) | DISC +0.29w/+48.6, audit +0.36w/+71.5, total +0.65w/+120.1 |
| Dec T=0.48 | 3, 1/3, −19.0 | DISC-only (no audit picks) | 1: 2021-12-14 EURCHF BUY, DISC, +46.0 | DISC −0.39w/−27.2, audit +0.00 — negative |
| Dec T=0.50 | 18, 8/18, +211.5 | Refused set WINS net | 14 | DISC −0.85w/−201.3, audit +1.00w/+117.3 — fails DISC |
| Dec T=0.52 | 76, 42/76, +1,421.0 | Refused set WINS | 69 | DISC +0.88w/−170.3 (win up, net down), audit **−2.00w**/−158.1 — fails |

**Why the Nov floor is rejected despite the both-era-positive proxy
at T=0.46/0.465:** (1) the gain is sub-one-win in each era (+0.29 /
+0.12 wins) — less than one realised win; (2) the threshold was swept
across five values and the positive result appears only at the top of
the sweep (T=0.45 is DISC-only, T=0.455 fails audit wins) — the R18
knife-edge pattern; (3) the refused set at T=0.46 includes two realised
*winners* (+53.5 DISC, +8.5 audit) and at T=0.465 a +87.5 audit winner
— the rule refuses winners and only "wins" via the destination-mean
assumption; (4) destination availability at those slots is unknown;
(5) the R30 replay-basis check (below) gives audit win gain **+0.00**
at every threshold — the fill-basis audit gain does not reproduce on
the second measurement. The full 3-pick set at T=0.45 passes both eras
as a mechanism, but 2 of the 3 picks are already refused by R6/R11, so
there is no *new* both-era gain to install. **Not applied in code.**

| Month | Round 22 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R21 unchanged + note | 0.00 validated (best incremental proxy +0.41w, sub-one-win, rejected as overfit) | 0.0 validated (+99.0 proxy-only, not applied) | ≥ 0.52/day |
| Dec | R21 unchanged + note | 0.00 (no floor validates) | 0.0 | = 0.98/day |

---

## Round 23 — symbol universe re-ranking by learned EXP, keep only top cells per hour

**Method tried:** rank (symbol, side) cells within each hour by max
learned EXP across mult/bucket (Nov `CELL93AJ_EXP`, Dec
`CELL_EXP94T`), keep only the top-K cells per hour, re-deal all other
picks 1-for-1 to a top-K cell at the same slot. Proxy at the kept-set
realised mean per era, incremental over already-refused picks.

Top cells by max EXP: Nov 13:00 NZDUSD BUY 9.10 / CHFJPY BUY 4.21 /
CADJPY BUY 3.60; 15:00 EURNZD SELL 9.10 / AUDUSD SELL 4.86 / USDJPY
SELL 4.32; 17:00 GBPCAD BUY 18.33 / USDCAD SELL 9.45 / EURAUD BUY 6.42.
Dec 11:00 AUDCAD BUY 14.07 / GBPAUD SELL 13.31 / EURNZD BUY 12.00;
13:00 EURAUD BUY 14.43 / GBPAUD SELL 11.84 / EURAUD SELL 11.66; 14:00
EURAUD SELL 15.58 / AUDCHF SELL 13.43 / GBPCHF SELL 12.08.

| Month / K | Kept set | Refused set | Incremental proxy (kept-mean) |
|---|---|---|---|
| Nov K=3 | 14 picks, 10/14 = 71.4%, +487.2; **audit 2/4, −9.3** | 53 picks, 26/53 = 49.1%, +698.6 | DISC +2.00w/+170.3, **audit −2.50w/−507.6**, total −0.50w/−337.3 |
| Nov K=5 | 24 picks, 16/24 = 66.7%, +882.2; audit 4/8 = 50.0%, +100.7 | 43 picks, 20/43 = 46.5%, +303.6 | DISC +0.75w/+150.1, **audit −2.50w/−134.6**, total −1.75w/+15.5 |
| Dec K=3 | 33 picks, 17/33 = 51.5%, +463.6; **audit 2/9 = 22.2%**, +23.6 | **88 picks, 53/88 = 60.2%, +1,757.6** | DISC −0.62w/−186.8, **audit −10.00w/−579.7**, total −10.63w/−766.5 |
| Dec K=5 | 36 picks, 19/36 = 52.8%, +594.3; audit 3/11 = 27.3% | 85 picks, 51/85 = 60.0%, +1,626.9 | DISC +0.56w/−99.3, **audit −8.18w/−319.7**, total −7.62w/−419.0 |

**Dec kept set is worse than the refused set it would replace** —
the restriction destroys value in both eras. Four of Nov's nine top-3
cells never fired a settled pick (NZDUSD 13 BUY, CHFJPY 13 BUY, EURNZD
15 SELL, AUDUSD 15 SELL) and three of Dec's fifteen top-5 cells never
fired either — a top-K universe forces re-deals into cells with zero
realised evidence. Dec's top cells include the R19 failures: EURAUD 14
SELL (highest EXP in the whole Dec table, 3/8 wins, audit 0/2) and
GBPAUD 11 SELL (0/1). **The learned EXP ranking does not reproduce on
realised picks.**

| Month | Round 23 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R22 unchanged + note | 0.00 (top-K fails audit in both K) | 0.0 | ≥ 0.52/day |
| Dec | R22 unchanged + note | 0.00 (top-K worse than refused set) | 0.0 | = 0.98/day |

**Rejected:** top-3 and top-5 per hour, both months. This also closes
the "re-rank by EXP" family: R5 already showed PASS-3 *is* EXP ranking
(Dec) and R2/R6/R8 already use EXP ranking for re-deals (Nov) — the
ranking is already in the code wherever it helps, and restricting the
universe to its top end hurts.

---

## Round 24 — multi-indicator combinations not yet tried (ADX / ATR / momentum / tercile step)

**Method tried:** combine indicators not yet combined — ADX, ATR,
momentum (sMC), tercile step (bucket × mult) and their crosses with
side / source / score.

**What is testable, and what is not:**
- **ADX: not testable.** Zero occurrences of "ADX"/"adx" in either R20
  file — ADX is not part of either cycle, and no ADX value is stored
  anywhere. There is no ADX to combine.
- **ATR: not testable per pick.** `_atr14` is computed at runtime and
  attached to candidate rows, but `atr` is **not stored** in rows JSON
  (no `atr` key). No per-pick ATR split can be built from stored files.
- **Momentum / sMC: not testable.** sMC is computed at runtime from
  panels and not stored (see R22).
- **Testable stored combinations:** Nov tercile bucket (decoded from
  `code % 3`), mult (step), side, source (PW/LVD), score; Dec source
  (PHC/GOVPROT/ECE), tier, layer, score (Dec `code` is None on all 121
  rows, so the band bucket is untestable for Dec).

**November (fill basis), every combination scanned for a both-era
loser (win% < 50 and net < 0 in both eras, n ≥ 2/era):**

| Combination | Both-era loser? |
|---|---|
| bucket × mult | **(bucket 1, mult 1.75): 9 picks, 2 wins, 22.2%, −126.4 (DISC 1/6 −75.0; audit 1/3 −51.4)** — but all 9 are mult-1.75 picks, i.e. a SUBSET of the R8 refusal. Adds nothing. |
| bucket × side | None. Closest: (2, SELL) DISC net +43.5 (fails); (0, BUY) both eras net-positive. |
| mult × side | None beyond mult-1.75 itself (R8): (1.75, SELL) 2/9, −126.4 and (1.75, BUY) 1/3, −45.5 are the R8 set split by side. |
| source × side / source × mult / source × bucket | None. Closest: (LVD, 0) audit net −10.0 but DISC +81.5 (fails); (PW, 2) audit n=1. |
| score ≥ 0.48 × bucket / × mult | None beyond R8: ('lo', 1.75) is exactly the 12 mult-1.75 picks (all low-score); ('lo', 1) DISC 2/10 −85.0 but audit 6/11 +88.0 (flips). |

**December (replay basis):** no both-era loser at n ≥ 2/era in any
combination — source × hour, source × side, tier, layer, score ≥ 0.50
× hour, score ≥ 0.50 × side. Closest: (lo, 13) audit n=1; (lo, 14)
DISC net +252.5; tier 2 DISC net +13.5; ECE / tier 7 are the 3 ECE
picks, DISC-only, no audit leg. PHC 14:00 is weakest (audit 1/7,
−31.4) but DISC net +326.6 — fails.

| Month | Round 24 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R23 unchanged + note | 0.00 (only loser already R8-covered; ADX/ATR/momentum untestable) | 0.0 | ≥ 0.52/day |
| Dec | R23 unchanged + note | 0.00 (no loser in any combo; ADX/ATR/momentum/bucket untestable) | 0.0 | = 0.98/day |

**Rejected:** every multi-indicator combination tested; ADX/ATR/
momentum combinations cannot be tested from stored files at all
(they need a live re-walk with bars, which needs Liam's permission).

---

## Round 25 — loss-cluster eq at finer granularity (week × day × hour × symbol)

**Method tried:** scan loss clusters at week × day × hour × symbol
(and with side added), Nov fill + replay, Dec replay.

| Scan | Distinct combos | Settled picks | Max n per combo | Both-era losers (n ≥ 1/era) | Both-era losers (n ≥ 2/era) |
|---|---|---|---|---|---|
| Nov fill wk × day × hr × sym | 64 | 67 | 2 | **0** | 0 |
| Nov fill wk × day × hr × sym × side | 64 | 67 | 2 | **0** | 0 |
| Nov replay wk × day × hr × sym | 71 | 74 | 2 | **0** | 0 |
| Dec replay wk × day × hr × sym | 115 | 121 | 2 | **0** | 0 |
| Dec replay wk × day × hr × sym × side | 115 | 121 | 2 | **0** | 0 |
| Nov fill wk × hr × sym (coarser) | 51 | 67 | 4 | 0 | 0 |
| Dec replay wk × hr × sym (coarser) | 95 | 121 | 4 | 2 at n=1/era only | 0 |

The three Nov combos with n=2 are all net-positive (+55.0, +55.0,
+80.3). The worst Dec n=2 combo is (51, Mon, 14, EURAUD) 0/2, −65.0 —
but both picks are DISC (no audit leg), so it is not even a both-era
candidate. The two Dec week × hour × symbol hits are (50, 14, GBPCHF)
and (51, 11, USDJPY), both 0/2 with n=1 per era — **rejected** per the
R14–R17 standard (no rule on n=1-era evidence). At this granularity
the data dissolves into singletons: 64 combos for 67 Nov picks, 115
for 121 Dec picks. **No rule can exist at this granularity on stored
evidence.**

| Month | Round 25 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R24 unchanged + note | 0.00 | 0.0 | ≥ 0.52/day |
| Dec | R24 unchanged + note | 0.00 | 0.0 | = 0.98/day |

---

## Round 26 — win-cluster eq: boost / re-deal INTO the best winning cells

**Method tried:** instead of re-dealing *away* from losers, re-deal
*into* the best realised winning cell per hour — all other picks at
that hour (not already refused) re-dealt 1-for-1 to the best cell at
its realised per-era mean. Best cell per hour = highest minimum-era
win%, then total net, among cells with picks in both eras.

| Month / hour | Best realised cell (dest mean D / A) | Hour mean (D / A) | New picks re-dealt |
|---|---|---|---|
| Nov 13:00 | CADJPY BUY — D 0.50/+27.5, **A 0.00/−32.5** (audit 0/1) | D 0.67/+47.5, A 0.33/−3.2 | 3 |
| Nov 15:00 | USDJPY SELL — D 1.00/+50.7, A 1.00/+20.8 (3/3) | same (only cell) | 0 |
| Nov 17:00 | AUDCAD SELL — D 1.00/+67.0, A 1.00/+13.3 (**n=1/era**) | D 0.52/+20.7, A 0.52/+10.7 | 39 |
| Dec 11:00 | GBPNZD BUY — D 1.00/+87.5, A 1.00/+60.0 (**n=1/era**) | D 0.71/+23.7, A 0.62/+27.4 | 46 |
| Dec 13:00 | EURAUD BUY — D 0.75/+36.4, A 1.00/+87.5 (A n=1) | D 0.54/+15.6, A 0.60/+29.3 | 27 |
| Dec 14:00 | GBPCAD SELL — D 1.00/+21.0, A 0.50/+3.1 (D n=1) | D 0.56/+15.1, A 0.25/−5.7 | 28 |

| Month | Biased proxy (destination = best realised cell) | Unbiased contrast (destination = hour mean) | Verdict |
|---|---|---|---|
| Nov | **+12.50 wins, +206.4 net** (D +5.50w/+453.0, A +7.00w/**−246.6 net**) | **−5.49 wins, −646.7 net** (D −3.53w, A −1.96w) | The biased proxy itself fails audit *net*; the unbiased contrast is negative in both eras |
| Dec | **+33.00 wins, +3,515.9 net** (D +20.50w, A +12.50w) | **−0.08 wins, −33.9 net** (D −1.61w, A +1.52w) | The +33 wins are pure selection bias; honest estimate is zero |

**Why the biased proxy is wrong:** the "best cell" is the maximum over
~27 realised cells (Nov 17:00) / ~23 (Dec 11:00) on the *same* data
being evaluated. Its realised mean (100% on n=1 per era) overstates
its true mean — the winner's curse. The hour-mean contrast removes the
selection: re-dealing a pick to a *random* cell at its hour at the
hour's realised mean. That contrast is ≤ 0 in both eras in both
months, so concentrating into winners has no stored-evidence value.
Note also that the destination cells are the same thin-audit cells
already rejected as destinations in R5 (AUDCAD 17 SELL n=1/era,
GBPNZD 11 BUY n=1/era). And Nov 13:00's "best" cell has audit 0/1 —
worse than its own hour mean.

| Month | Round 26 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R25 unchanged + note | 0.00 validated (+12.50w biased proxy rejected as selection bias) | 0.0 | ≥ 0.52/day |
| Dec | R25 unchanged + note | 0.00 validated (+33.00w biased proxy rejected as selection bias) | 0.0 | = 0.98/day |

**Rejected:** win-cluster boost, both months. Rule for future rounds:
a "boost into winners" proposal must pass the hour-mean contrast, not
the best-cell proxy.

---

## Round 27 — side / direction re-assignment on losing cells (flip)

**Method tried:** full side-flip matrix — every cell losing in both
eras (win% < 50 and net < 0, both eras) with its opposite-side cell
(same symbol + hour) as the flip destination.

| Month / basis | Both-era losing cells | Opposite-side destination | Status |
|---|---|---|---|
| Nov fill | EURNZD 17 SELL, 1/6, −75.0 (D 1/5, A 0/1) | EURNZD 17 BUY: **NO realised picks** — no destination exists | Already R2-refused; flip impossible |
| Nov fill | USDCAD 17 BUY, 0/2, −65.0 (D 0/1, A 0/1) | USDCAD 17 SELL, 3/4, +89.0 (D 2/3, A 1/1) | Already R6-refused — the flip IS already implemented as a re-deal |
| Nov replay | USDCAD 17 BUY only (EURNZD drops out on replay basis) | USDCAD 17 SELL, 3/4, +77.0 | Already R6-refused |
| Dec replay | **None** — no cell loses in both eras with picks in both eras | — | — |
| Dec replay (DISC-only) | EURAUD 13 SELL, 0/2, −65.0, no audit picks | EURAUD 13 BUY, 4/5, +233.0 (D 3/4, A 1/1) | Already R8-flipped |
| Dec replay (DISC-only) | GBPNZD 11 SELL, 0/2, −65.0, no audit picks | GBPNZD 11 BUY, 2/2, +147.5 (D 1/1, A 1/1) | Already R8-flipped |
| Dec replay (DISC-only) | EURCAD 14 SELL, 1/3, −44.5, no audit picks | EURCAD 14 BUY: **NO realised picks** | Flip impossible |

Every flippable loser in either month is already flipped by an earlier
round, and every remaining loser has no opposite-side realised picks.
(R7(b)'s conclusion stands and is now exhaustive: all other
opposite-side pairs fail at least one era or are n=1.)

| Month | Round 27 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R26 unchanged + note | 0.00 (no new flip exists) | 0.0 | ≥ 0.52/day |
| Dec | R26 unchanged + note | 0.00 (no new flip exists) | 0.0 | = 0.98/day |

---

## Round 28 — check-time shift: use the best neighbouring check hour's eq

**Method tried:** at each check hour, rank candidates by the
*neighbouring* hour's eq (its top-3 EXP cells) instead of the hour's
own eq. Tested by the realised win%/net, at this hour, of the
neighbour's top-3 (symbol, side) cells, pooled, vs the hour's own picks.

| Month / hour | Neighbour eq | Neighbour cells realised AT this hour (pooled) | Own picks at this hour | Verdict |
|---|---|---|---|---|
| Nov 13:00 | ← 15:00 (EURNZD SELL, AUDUSD SELL, USDJPY SELL) | **No realised picks** | 3/6, 50.0%, +132.8 | Untestable |
| Nov 15:00 | ← 13:00 (NZDUSD BUY, CHFJPY BUY, CADJPY BUY) and ← 17:00 (GBPCAD BUY, USDCAD SELL, EURAUD BUY) | **No realised picks** (either neighbour) | 3/3, 100%, +122.3 | Untestable; nothing to fix (3/3) |
| Nov 17:00 | ← 15:00 | 2/8, 25.0%, −54.0 (D 2/6 +11.0, **A 0/2 −65.0**) | 30/58, 51.7%, +930.7 | Worse in both eras |
| Dec 11:00 | ← 13:00 | n=1, 0/1, −32.5, DISC-only | 34/50, 68.0%, +1,245.0 | n=1, no audit leg |
| Dec 13:00 | ← 11:00 | 2/3, 66.7%, +62.1 (D 2/2 +94.6, **A 0/1 −32.5**) | 19/34, 55.9%, +666.8 | Fails audit |
| Dec 13:00 | ← 14:00 | 1/4, 25.0%, −26.9 (**D 0/2 −65.0**, A 1/2 +38.1) | 19/34, 55.9%, +666.8 | Fails DISC |
| Dec 14:00 | ← 13:00 | 5/14, 35.7%, +79.0 (D 4/10 +155.0, A 1/4 −76.0) | 17/37, 45.9%, +309.4 | Worse win% both eras; audit net worse |

The Nov 17:00 result is instructive: the 15:00 eq's top cell is
EURNZD SELL — the R2-refused loser — so shifting to the neighbour's eq
imports the worst cell in the book. Dec 14:00 ← 13:00 is the closest
shift, but its pooled win% (35.7%) is below the hour's own (45.9%) in
both eras and its audit net (−76.0) is worse than the hour's own
(−68.6).

| Month | Round 28 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R27 unchanged + note | 0.00 (no shift validates; two shifts untestable) | 0.0 | ≥ 0.52/day |
| Dec | R27 unchanged + note | 0.00 (no shift validates) | 0.0 | = 0.98/day |

---

## Round 29 — combine the best two methods found in Rounds 21–28

**Method tried:** combine the two best methods of Rounds 21–28 and
test the combination DISC vs audit.

**There is no pair to combine.** Tally of Rounds 21–28:

| Round | Best Nov outcome | Best Dec outcome | Validates? |
|---|---|---|---|
| 21 TP/SL ratio | Bounds fail / unmeasurable | Bounds fail / unmeasurable | No |
| 22 Score floor | +0.41w sub-one-win, overfit | No floor (DISC fails) | No |
| 23 Top-K EXP | Audit −2.50w | −10.63w | No |
| 24 Multi-indicator | Only loser already R8 | No loser | No |
| 25 Fine cluster | No cluster | No cluster (n=1 only) | No |
| 26 Win-cluster boost | Unbiased −5.49w | Unbiased −0.08w | No |
| 27 Side flip | No new flip | No new flip | No |
| 28 Check-time shift | Worse both eras / untestable | Fails at least one era | No |

The least-bad pair is R22 (score floor) + R26 (win-cluster boost),
both Nov-only in any positive form:

- **Nov, unbiased basis:** floor T=0.46 (+0.41w/+99.0) + win-cluster
  hour-mean contrast (−5.49w/−646.7) = **−5.08 wins, −547.7 net**
  (DISC −3.24w, audit −1.84w) — fails both eras. With the *biased*
  best-cell proxy (+12.50w) the sum would read +12.91w, but that is
  selection bias (R26) and is not quoted as a result.
- **Dec:** no valid floor exists (best variant T=0.50: DISC −0.85w)
  and the win-cluster unbiased contrast is −0.08w — no combinable pair;
  any combination fails at least one era.

The combination collapses to the R22 floor alone, already rejected in
Round 22. No second method exists to add to it.

| Month | Round 29 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R28 unchanged + note | 0.00 (combination −5.08w unbiased) | 0.0 | ≥ 0.52/day |
| Dec | R28 unchanged + note | 0.00 (no combinable pair) | 0.0 | = 0.98/day |

---

## Round 30 — final best method, re-tuned thresholds, as the revised files

**November — `cycle93aj_best_R30.py`:** R20 + no new code. Final best
method = R10 + 48h-exit removal (R11) + ISO-week-48 targeted eq (R11:
in week 48 only, calculate ONLY the CELL_EXP > 0 eq; refuse EXP ≤ 0,
re-deal to the best EXP > 0 row; original kept if none). Rounds 21–29
found no validating method and no better threshold.

**December — `cycle94t_best_R30.py`:** R20 + no new code. Final best
method = R10 + 48h-exit removal (R11) + (ISO week 52, 14:00) targeted
eq (R15: in week 52 at 14:00 only, calculate ONLY the GBPCAD 14 SELL
eq; refuse non-GBPCAD (52,14) picks, re-deal to the GBPCAD row if
present, else keep the original). Rounds 21–29 found no validating
method and no better threshold.

**R30 re-checks (the "re-tuned thresholds" work):**
- **R22 floor on Nov replay basis** (mult-2.0 replay mean D 63.3%/
  +28.9, A 50.0%/+9.5): T=0.45 incremental 1 pick → D +0.63w, A +0.00w;
  T=0.46 incremental 4 picks → D +0.27w, **A +0.00w**; T=0.465
  incremental 8 picks → D +0.27w, **A +0.00w**. The audit win gain is
  exactly zero on replay at every threshold — the fill-basis audit gain
  (+0.12/+0.36) does not reproduce. This confirms the R22 rejection.
- **R11 picks vs the floor:** the 3 R11-new week-48 picks score 0.4606
  (EURUSD 2020-11-24), 0.4671 (AUDJPY 2021-11-29), 0.5007 (NZDCHF
  2025-11-26) — all ≥ 0.46, so no score floor at any tested threshold
  would have refused them; there is no interaction between R11 and R22.
- **R11 EXP>0 / R15 identity thresholds vs R21–29:** R23 shows EXP-top
  cells fail on realised picks, but R11 uses EXP > 0 only as a
  *within-week-48 separator*, not a top-K rule, and R18 already swept
  its threshold (EXP > 2 / > 5 fail, score ≥ 0.48 knife-edge). R21–29
  produce no evidence against either rule and no better threshold. Both
  retained unchanged.

| Month | Round 30 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R29 unchanged + final note (best = R11 eq) | 0.00 validated; proxy totals unchanged from R20 | 0.0 validated | ≥ 0.52/day |
| Dec | R29 unchanged + final note (best = R15 eq) | 0.00 validated; proxy totals unchanged from R20 | 0.0 validated | = 0.98/day |

**Do NOT upload / replace main until a live re-walk validates the
R2/R4/R6/R8/R11 (Nov) and R8/R15 (Dec) re-deal layers.**

---

## Consolidated entries/day proof (Rounds 21–30, both months)

| Month | Baseline delivered | R21 | R22 | R23 | R24 | R25 | R26 | R27 | R28 | R29 | R30 | Final |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Nov cycle93aj | 74 (0.52/day, 0 days with 3) | ≥ 74 | ≥ 74 | ≥ 74 | ≥ 74 | ≥ 74 | ≥ 74 | ≥ 74 | ≥ 74 | ≥ 74 | ≥ 74 | **≥ 0.52/day, never below baseline** |
| Dec cycle94t | 121 (0.98/day, 5 days with 3) | 121 | 121 | 121 | 121 | 121 | 121 | 121 | 121 | 121 | 121 | **= 0.98/day** |

No round in Rounds 21–30 removes a pick in either month — every round
is a note-only file (code-identical to R20 after stripping the R21–R30
header blocks, verified byte-exact). Nothing in these rounds drops,
blocks, or swaps any pick: all ten methods were tested and rejected (or
found untestable) before reaching code.

## Consolidated per-round results (validated win% change, pp)

| Round | Method | Nov validated | Dec validated | Nov proxy-only | Dec proxy-only |
|---|---|---|---|---|---|
| 21 | TP/SL ratio (2x/4x/5x) | +0.00 | +0.00 | none (bounds fail) | none (bounds fail) |
| 22 | Band / sMC / score thresholds | +0.00 | +0.00 | +0.41w at T=0.46, rejected as overfit | none |
| 23 | Top-K EXP cells per hour | +0.00 | +0.00 | none (audit −2.50w) | none (−10.63w) |
| 24 | Multi-indicator combos | +0.00 | +0.00 | none (loser already R8) | none |
| 25 | Fine loss-cluster (wk×day×hr×sym) | +0.00 | +0.00 | none (no cluster) | none (no cluster) |
| 26 | Win-cluster boost into best cells | +0.00 | +0.00 | +12.50w biased, rejected (unbiased −5.49w) | +33.00w biased, rejected (unbiased −0.08w) |
| 27 | Side flip on losing cells | +0.00 | +0.00 | none (no new flip) | none (no new flip) |
| 28 | Check-time shift (neighbour hour eq) | +0.00 | +0.00 | none (worse/untestable) | none (fails ≥1 era) |
| 29 | Combine best two of R21–28 | +0.00 | +0.00 | none (−5.08w unbiased) | none (no pair) |
| 30 | Final best method, re-tuned thresholds | +0.00 | +0.00 | totals unchanged from R20 | totals unchanged from R20 |
| **Total R21–30** | | **+0.00pp** | **+0.00pp** | — | — |

## Ideas tested and REJECTED in Rounds 21–30 (do not re-do)

**Both months / method**
- Any TP/SL ratio change tested on stored nets — TP60 lower bound below
  baseline in both eras both months; TP120/150 have zero deterministic
  wins and are unmeasurable without bars (R21). Needs bars to test.
- Any drop/block without a 1-for-1 replacement — rejected by the law
  (no round here proposes one; all files are note-only).
- Treating a best-cell / max-realised proxy as a gain — it is selection
  bias; the hour-mean contrast is the honest check (R26). The R26
  numbers (+12.50w Nov, +33.00w Dec) must never be quoted without the
  unbiased contrasts (−5.49w, −0.08w).
- Re-doing Rounds 1–20 ideas — none re-done; every R21–30 method is new
  except where it is explicitly shown to be a subset of an earlier
  refusal (R24 bucket×mult ⊂ R8; R27 flips ⊂ R2/R6/R8).

**November**
- TP60 / TP120 / TP150 (R21) — bounds fail / unmeasurable; TP rows lose
  30 net each deterministically under TP60 (−540.0).
- BAND_LO/HI re-tuning, sMC thresholds (R22) — untestable, values not
  stored.
- Score floors 0.45–0.47 (R22) — full-set passes at 0.45 but incremental
  is DISC-only; 0.46/0.465 sub-one-win, threshold-swept, refuse a +87.5
  winner, replay-basis audit win gain +0.00. Rejected as overfit.
- Top-3 / top-5 EXP cells per hour (R23) — kept audit 2/4 and 4/8, proxy
  audit −2.50w both K.
- (bucket 1, mult 1.75) as a new rule (R24) — subset of R8.
- ADX / ATR / momentum combinations (R24) — no stored values; ADX is not
  in the cycle at all.
- Any week × day × hour × symbol rule (R25) — 0 both-era losers at any n.
- Win-cluster boost into AUDCAD 17 SELL / CADJPY 13 BUY / USDJPY 15 SELL
  (R26) — biased +12.50w, unbiased −5.49w.
- Any new side flip (R27) — only losers are already R2/R6-refused, and
  EURNZD 17 BUY has no realised picks.
- Check-time shifts 13←15, 15←13/17, 17←15 (R28) — untestable (no
  realised picks) or worse in both eras (17←15 pooled 25%, −54.0).

**December**
- TP60 / TP120 / TP150 (R21) — bounds fail / unmeasurable; TP rows lose
  30 net each deterministically under TP60 (−810.0).
- BAND_LO/HI, sMC, score floors 0.48/0.50/0.52 (R22) — band/sMC/bucket
  untestable (code None on all rows); floors fail DISC or audit.
- Top-3 / top-5 EXP cells per hour (R23) — kept worse than refused set
  (51.5% vs 60.2%), audit kept 2/9, proxy −10.63w.
- Any multi-indicator combination (R24) — no both-era loser; ECE/tier-7
  DISC-only.
- Any week × day × hour × symbol rule (R25) — 0 both-era losers; the two
  week × hour × symbol hits are n=1/era.
- Win-cluster boost into GBPNZD 11 BUY / EURAUD 13 BUY / GBPCAD 14 SELL
  (R26) — biased +33.00w, unbiased −0.08w.
- Any new side flip (R27) — no both-era losing cell; DISC-only losers
  already R8-flipped or without an opposite-side destination.
- Check-time shifts 11←13, 13←11/14, 14←13 (R28) — n=1 DISC-only, or
  fails at least one era, or worse win% both eras.

## What still needs doing (not done here, no live API used)

1. **Live re-walk to validate the Nov R2/R4/R6/R8/R11 files** (build_memory
   Nov 2020–2026 on throwaway state): confirm (a) a destination row is a
   candidate at the 6 EURNZD slots, the 2 USDCAD-BUY slots, the 6
   mult-1.75 slots, the 6 Wed-pruned slots and the 3 R11 week-48 slots,
   and its realised net there; (b) how many of the 326 gate-dropped slots
   gain a pick via re-deal; (c) entries/day does not fall. Only then
   consider upload. Needs live Twelve API and Liam's permission.
2. **Live re-walk to validate the Dec R8/R15 files**: confirm a GBPCAD 14
   SELL row is a candidate at the 6 (52,14) slots (and the opposite-side
   rows at the 4 R8 side-flip slots) and its realised net there; confirm
   the PHC/GOVPROT split at those slots (re-deal fires only in PHC).
3. **No-48h settlement run**: the no-48h baselines need bars past the old
   cap — a re-walk over stored-or-live M15 with the new `_trade_outcome`
   (TP/SL only). Until then, the TP/SL subsets above are the determined
   no-48h measurement and the 48H rows stay open with their break-evens.
   (Git reuse first for bars; live Twelve only with permission.) This run
   is also the only way to test Round 21's TP ratios (2x/4x/5x) and
   Round 22's band/sMC thresholds and Round 24's ADX/ATR/momentum
   combinations — all four are untestable from stored files and should be
   re-tested on bars, not re-argued from nets.
4. **Dec settlement carry (unchanged)**: still needs January M15 bars for
   the 118 unsettled fill-basis persym picks — Git reuse first, live
   Twelve only with permission. The carry helper now uses the no-cap
   outcome.
5. **Nov raw second-best evidence**: still 0 filled (Nov was not attempted
   in the stopped live re-walk). The 43 still-unfillable Nov slots have no
   stored OHLC source (pre-existing item from Rounds 1–2).

## Files

- Report: `~/workspace/stock-system/ROUND_NOV_DEC_R21_R30.md` (this file)
- Revised Nov, R21–R30 (workspace only, note-only copies of R20):
  `~/workspace/stock-system/cycle93aj_best_R21.py`,
  `cycle93aj_best_R22.py`, `cycle93aj_best_R23.py`,
  `cycle93aj_best_R24.py`, `cycle93aj_best_R25.py`,
  `cycle93aj_best_R26.py`, `cycle93aj_best_R27.py`,
  `cycle93aj_best_R28.py`, `cycle93aj_best_R29.py`,
  `cycle93aj_best_R30.py` (final = R20: R11 week-48 EXP>0 eq + no-48h)
- Revised Dec, R21–R30 (workspace only, note-only copies of R20):
  `~/workspace/stock-system/cycle94t_best_R21.py`,
  `cycle94t_best_R22.py`, `cycle94t_best_R23.py`,
  `cycle94t_best_R24.py`, `cycle94t_best_R25.py`,
  `cycle94t_best_R26.py`, `cycle94t_best_R27.py`,
  `cycle94t_best_R28.py`, `cycle94t_best_R29.py`,
  `cycle94t_best_R30.py` (final = R20: R15 (52,14) GBPCAD eq + no-48h)
- Analysis + build scripts (not deliverables, kept for audit):
  `/tmp/novdec21/r21.py`, `r22a.py`, `r22b.py`, `r22c.py`, `r23.py`,
  `r24a.py`, `r24b.py`, `r25.py`, `r26.py`, `r27.py`, `r28.py`,
  `r29_r30.py`, `build_r21_r30.py`
- Sources read: `ROUND_NOV_DEC.md`, `ROUND_NOV_DEC_R3_R6.md`,
  `ROUND_NOV_DEC_R7_R10.md`, `ROUND_NOV_DEC_R11_R20.md`,
  `cycle93aj_best_R20.py`, `cycle94t_best_R20.py`,
  `/tmp/novdec/cycle93aj_replay.json`, `/tmp/novdec/cycle94t_replay.json`,
  `/tmp/novdec/cycle93aj_rows.json`, `/tmp/novdec/cycle94t_rows.json`
  (stored files only).
- No repo edits, no GitHub push, no live ledger writes, no live API,
  no API keys used in these rounds. All 20 revised files compile clean
  (`py_compile` OK); each R21–R30 file is byte-exact its predecessor
  plus its header block; R30 code is identical to R20 after stripping
  the R21–R30 headers; no live `MAX_HOLD` use in any file.
