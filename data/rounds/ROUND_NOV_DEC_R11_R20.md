# Rounds 11–20 for November + December — cycle93aj / cycle94t

**Date:** 2026-11-30. **Method:** Rounds 1–10 method (ROUND_NOV_DEC.md,
ROUND_NOV_DEC_R3_R6.md, ROUND_NOV_DEC_R7_R10.md) — normal rounds,
entries untouched, 1-for-1 swaps only, stored evidence only, DISC vs
audit — plus the NEW loss-cluster targeted-eq method (one combination
per round, sequential, Section 4). **Stored files only. NO live Twelve
API, NO API keys used, no GitHub push, no repo edits, no live ledger
writes.** **Starting point:** R10 files (`cycle93aj_best_R10.py`,
`cycle94t_best_R10.py`). New scripts: `/tmp/novdec11/analyse.py`,
`analyse2.py`, `analyse3.py`, `analyse4.py`, `build_r11.py`,
`build_r12_r20.py`, `test_r11.py`, `test_r15.py`. Prior replay/rows
files reused from `/tmp/novdec/` (`cycle93aj_replay.json`,
`cycle94t_replay.json`, `cycle93aj_rows.json`, `cycle94t_rows.json`).

## THE LAW (standing, Liam)

> **NO cycle process, ever, may reduce entries per day, no matter what.
> Improve win rate ONLY without reducing entries/day.**
> **If there is no signal at a check, the second-best candidate MUST be
> considered as the main entry signal.**
> Focus priority on improving win rate — Liam wants a BIG improve.

Consequences applied here, as in Rounds 1–10: any proposal that
drops/blocks a pick without a 1-for-1 replacement at the same slot is
REJECTED. Any claimed gain must improve win% in BOTH eras (DISC and
audit) on stored evidence, or be labelled **PROXY / UNVALIDATED** and
never presented as a verified gain.

## NEW LAW — REMOVE 48h exit (applies from Round 11, both months)

The 48h exit / 48h close cap is **removed** from the cycle process in
the revised files. Trades now run until TP or SL only, no 48h close.
`MAX_HOLD` / `MAXHOLD_BARS` are deleted; `_trade_outcome` scans ALL
forward bars and returns `(None, None)` while neither TP nor SL has
hit (exactly as the old partial path did); delivered picks carry
`exit_time None` (exit unknown at delivery); Dec's
`carry_settle_dec_pick` still resolves Dec picks across the year
boundary with the same (now no-cap) `_trade_outcome` over Dec+January
bars. No live `MAX_HOLD` use remains in any R11–R20 file (verified
by grep). This replaces the old 48h settlement and **sidesteps the
Round 7 root cause**: replay 48H exits were truncated at the weekend
(Nov 20 rows, Dec 31 rows — Friday entries closed 2.25–4.25h after
entry in Nov, 6.25–10.25h in Dec) while fill spans the weekend on 192
M15 bars. With no cap there is no weekend-truncated exit to disagree
about.

### No-48h re-measurement (stored `live_replay` rows; TP/SL vs 48H split — never mixed)

A no-48h win% **cannot be re-measured as a single number from stored
files**: no stored source holds a trade past the cap (no bars past the
cap exist stored). What is determined is the TP/SL subset (outcome
identical without the cap — those trades hit TP/SL before it) and the
48H subset (open at the cap, floating net known, final TP/SL
**unknown**). The honest no-48h baseline is therefore the TP/SL
subset plus a break-even for the 48H rows.

| Month / basis | TP/SL rows (UNCHANGED without cap) | 48H rows (open at cap) | Break-even: 48H rows that must eventually win to MATCH the old capped baseline |
|---|---|---|---|
| **Nov replay** (74) | 43 rows, 18 wins, **41.86%**, net **+762.5** (DISC 12/24, 50.0%, +660.0; audit 6/19, 31.6%, +102.5) | 31 rows, floating net **+430.5** (22 positive, 9 negative, range −24.5..+68.0) | **22.0 of 31 (71.0%)** — old baseline 40/74, 54.05%, +1,193.0 |
| **Nov fill** (official, 67 settled) | Joined to replay reason: TP-equiv 18/18 wins, +1,575.0; SL-equiv 0/24, −780.0 | 48H-equiv 18/25 wins, **+390.8** (6 of 31 fill-unsettled); fill vs replay agree on win/loss 19/25 matched, **6 sign flips**; fill net +390.8 vs replay +447.9 on matched rows | Unmeasurable as a single win% (fill's 48H close already spans the weekend; its no-48h outcome is still unknown) |
| **Dec replay** (121) | 66 rows, 27 wins, **40.91%**, net **+1,095.0** (DISC 19/46, 41.3%, +785.0; audit 8/20, 40.0%, +310.0) | 55 rows, floating net **+1,126.2** (43 positive, 11 negative, 1 zero, range −14.0..+63.1) | **43.0 of 55 (78.2%)** — old baseline 70/121, 57.85%, +2,221.2 |
| **Dec fill** (121) | 3 settled, 0 wins, −97.5 | 118 unsettled | **Unmeasurable** (fill basis) |

Weekend-truncation detail (replay 48H rows): Nov truncated (<40h)
20 rows, 12 wins, +178.9 (Friday entries 15, Thursday 5) vs true-cap
(≥40h) 11 rows, 10 wins, +251.6. Dec truncated 31 rows, 22 wins,
+554.7 (Friday 20, Thursday 10, Tuesday 1) vs true-cap 24 rows, 21
wins, +571.5. Note the coincidence, stated as a coincidence and NOT
as evidence: the break-even counts (22/31 Nov, 43/55 Dec) happen to
equal the floating-positive counts at the cap — a floating-positive
48H trade can still hit SL afterwards (TP is 3× the distance, SL 1×),
so this does **not** imply the no-48h win% equals the old one.

**Baselines carried into Rounds 11–20 (capped measurements, for
comparison; the no-48h determined subsets are above):** Nov fill 74
delivered, 67 settled, 36 wins, **53.73%**, net **+1,185.8**, 0.52/day
processed, 0 days with 3 (DISC 38/36/20, 55.56%, +885.5; audit
36/31/16, 51.61%, +300.3). Dec replay 121 delivered, 121 settled, 70
wins, **57.85%**, net **+2,221.2** (DISC 51/83, 61.45%, +1,558.1;
audit 19/38, 50.00%, +663.1); Dec fill 121 delivered, 3 settled, 0
wins, −97.5 (unmeasurable).

---

## Loss-cluster analysis (the basis for Rounds 11–17)

Deep analysis by (a) week of month, (b) day of week, (c) check time,
on every stored source: Nov fill (67 settled) + Nov replay (74) +
Dec replay (121) + Dec raw second-best (207) + Nov archive (639
settled) + Dec archive (36 settled, DISC-only). DISC = 2020–2023,
audit = 2024–2026 (Nov) / 2024–2025 (Dec). A cluster "loses in both
eras" only if win% < 50 **and** net < 0 in **both** eras, at n ≥ 2 per
era unless stated. The full scan result first, then the tables.

**Both-era loser scan — the headline result:** on the **primary
basis** (cycle picks: Nov fill/replay, Dec replay) there is almost
nothing. Nov: **0 both-era losers** at week, day, hour, week×day,
week×hour, and day×hour, on fill **and** replay. Dec replay: **exactly
1** — (ISO week 52, 14:00), 7 picks, 2 wins, 28.6%, −91.0 (DISC 1/3,
−44.5; audit 1/4, −46.5). Week×day×hour: **0** at n ≥ 2/era in either
month (Nov and Dec each have 2 hits only at n ≥ 1/era — see R17).
Everything else that looks like a loss cluster fails at least one era
or lives only in a non-cycle population (raw second-best, archive) and
is contradicted by the cycle picks — details in the rejected list
(Section 6).

### (a) Week of month

| Month / basis | wk44 | wk45 | wk46 | wk47 | wk48 | wk49 | wk50 | wk51 | wk52 | wk53 / wk1 |
|---|---|---|---|---|---|---|---|---|---|---|
| **Nov fill** (win% / net) | 2/8, 25.0%, −107.0 (D 1/7 −107.5, A 1/1 +0.5) | 3/9, 33.3%, +90.9 | 15/21, 71.4%, +764.4 | 13/19, 68.4%, +467.5 | **3/10, 30.0%, −30.0** (D 2/7 −52.5, A 1/3 **+22.5**) | — | — | — | — | — |
| **Nov replay** | 3/8, 37.5%, −56.0 | 4/9, 44.4%, +101.5 | 13/21, 61.9%, +602.9 | 15/19, 78.9%, +629.5 | **5/17, 29.4%, −84.9** (D 2/9 −93.5, A 3/8 **+8.6**) | — | — | — | — | — |
| **Dec replay** | — | — | — | — | 3/8, 37.5%, +3.1 (DISC only) | 20/29, 69.0%, +913.9 | 10/18, 55.6%, +412.6 | 22/36, 61.1%, +547.5 | 13/26, 50.0%, +234.1 | 1/3, 33.3%, +22.5 (D only) / 1/1, +87.5 (A only) |
| **Dec raw 2nd-best** | — | — | — | — | 2/10, 20.0%, −186.0 (D only) | 15/49, 30.6%, −249.6 | 16/48, 33.3%, +107.9 | 16/45, 35.6%, −188.4 | 15/41, 36.6%, −81.2 | 3/14, 21.4%, −286.0 (A only) |
| **Nov archive** | 24/62, 38.7%, +237.9 | 58/159, 36.5%, +764.5 | 57/152, 37.5%, +925.7 | **54/160, 33.8%, −293.4** (D 45/132 −158.1, A 9/28 −135.3) | 38/105, 36.2%, +404.8 | 0/1, −32.5 | — | — | — | — |

Nov week 48 is the worst week on both cycle bases, but its **audit
net is positive on both** (+22.5 fill, +8.6 replay) — it fails the
both-era test as a week and is NOT blocked (R11 uses only the
*inside-week-48* EXP split instead). Nov archive week 47 loses in
both eras, but the cycle picks say the opposite (fill 68.4%, +467.5;
replay 78.9%, +629.5) — archive is Dukascopy stack picks, a different
data/layer mix; the contradiction kills the archive week-47 rule
(R11, Section 6). No Dec week loses in both eras on replay (wk48 and
wk53 are DISC-only with positive net).

### (b) Day of week

| Month / basis | Mon | Tue | Wed | Thu | Fri |
|---|---|---|---|---|---|
| **Nov fill** | 14/21, 66.7%, +710.8 | 6/14, 42.9%, +186.0 | 3/8, 37.5%, +24.0 (D +22.5, A +1.5) | 5/10, 50.0%, +102.5 | 8/14, 57.1%, +162.5 |
| **Nov replay** | 14/21, 66.7%, +722.2 | 6/14, 42.9%, +191.0 | 3/8, 37.5%, +17.0 (D +22.5, A −5.5) | 6/13, 46.2%, +80.3 (D +63.0, A +17.3) | 11/18, 61.1%, +182.5 |
| **Dec replay** | 13/22, 59.1%, +519.7 | 11/17, 64.7%, +346.2 | 21/31, 67.7%, +1,112.2 | **11/26, 42.3%, +80.2** (D 8/18 +14.1, A 3/8 +66.1) | 14/25, 56.0%, +162.9 |
| **Dec raw** | 10/40, 25.0%, −185.8 | 17/51, 33.3%, −262.9 | 13/35, 37.1%, −118.6 | 13/36, 36.1%, −59.3 | **14/45, 31.1%, −256.7** (D 9/30 −253.1, A 5/15 −3.6) |
| **Nov archive** | 52/130, 40.0%, +754.1 (D +1,029.6, A −275.5) | 46/126, 36.5%, +614.8 | 47/134, 35.1%, +152.9 | 38/127, 29.9%, −316.9 (D −317.5, A +0.6) | 48/122, 39.3%, +802.1 |

No weekday loses in both eras on win% **and** net in either month on
cycle picks. Nov Wednesday has the worst win% but is net-positive in
both eras on fill. Dec Thursday is weakest on win% in both eras but
net-positive in both (+14.1/+66.1) — the R5 rejection stands, and no
same-slot re-deal can fix a weekday anyway. Raw Friday loses in both
eras but is contradicted by replay Friday (both eras positive).

### (c) Check time

| Month / basis | 11:00 | 13:00 | 14:00 | 15:00 | 17:00 |
|---|---|---|---|---|---|
| **Nov fill** | — | 3/6, 50.0%, +132.8 (D +142.5, A −9.7) | — | 3/3, 100%, +122.3 | 30/58, 51.7%, +930.7 |
| **Nov replay** | — | 3/6, 50.0%, +138.1 | — | 3/3, 100%, +133.3 | 34/65, 52.3%, +921.6 |
| **Dec replay** | **34/50, 68.0%, +1,245.0** (D 70.6%, A 62.5%) | 19/34, 55.9%, +666.8 | 17/37, 45.9%, +309.4 (**D 14/25 +378.0, A 3/12 −68.6 — flips**) | — | — |
| **Dec raw** | **18/63, 28.6%, −736.0** (D 10/38 −411.7, A 8/25 −324.3) | 21/72, 29.2%, −415.6 | 28/72, 38.9%, +268.3 | — | — |

No check time loses in both eras on cycle picks. Dec 14:00 flips
eras; Dec 11:00 is the best hour in both eras on replay — and the
worst in both eras on raw second-best, a direct contradiction between
populations (raw is not cycle picks). Nov 13:00 has no EXP ≤ 0 pick
at all; 15:00 is 3/3 wins.

### Combination tables (week × day, week × hour, day × hour)

The full tables are in the analysis output
(`/tmp/novdec11/analyse_out.txt`, `analyse2_out.txt`). The cells that
matter for Rounds 14–17:

- **Nov replay week × hour:** (48,17) 5/16, 31.2%, −52.4 (DISC 2/8,
  −61.0; audit 3/8, **+8.6** — fails); (44,17) 3/8, 37.5%, −56.0
  (DISC 2/7, −64.5; audit 1/1, +8.5 — fails); (47,17) 14/18, 77.8%,
  +605.2 (best). All other cells positive in at least one era.
- **Dec replay week × hour:** (52,14) **2/7, 28.6%, −91.0 (DISC 1/3,
  −44.5; audit 1/4, −46.5) — the only both-era loser**; (52,11) 8/11,
  72.7%, +290.3; (52,13) 3/8, 37.5%, +34.8 (DISC +48.5, audit 0/2,
  −13.7 — DISC net positive, fails); (48,14) 0/2, −65.0 (DISC only);
  (51,14) 8/12, 66.7%, +147.9.
- **Nov replay day × hour:** (Tue,17) 5/13, 38.5%, +103.5 (DISC 1/5,
  −42.5; audit 4/8, +146.0 — flips); (Thu,17) 5/11, 45.5%, +91.3
  (both eras net-positive); (Wed,17) 3/7, 42.9%, +49.5 (both
  net-positive). No loser.
- **Dec replay day × hour:** (Thu,14) 4/13, 30.8%, −63.0 (DISC 3/9,
  −82.5; audit 1/4, **+19.5** — fails); (Mon,14) 2/6, 33.3%, −22.0
  (DISC 2/2, +108.0; audit 0/4, −130.0 — flips). No loser.
- **Week × day:** Nov replay — no both-era loser; Dec replay — no
  both-era loser. Closest Dec: (51,Mon) DISC 0/1, −7.5, audit 1/4,
  −83.5 (DISC n=1).
- **Week × day × hour:** Nov replay — 0 hits at n ≥ 2/era; at n ≥ 1
  only (48,Fri,17) DISC 0/1, −3.5, audit 1/3, −8.7 and (48,Mon,17)
  DISC 1/4, −10.0, audit 0/1, −32.5. Dec replay — 0 hits at n ≥ 2/era;
  at n ≥ 1 only (50,Thu,14) DISC 0/2, −65.0, audit 0/1, −32.5 and
  (52,Thu,14) DISC 0/1, −32.5, audit 0/1, −3.0.

### Inside the clusters: cell detail (why the eqs are what they are)

- **Nov week 48 (17 picks replay, 10 settled fill):** 15 distinct
  cells, all n=1 except AUDCAD 17 SELL (n=2) — **no cell rule exists
  inside week 48**. The only separator is the learned CELL_EXP (see
  R11). All 9 EXP ≤ 0 replay picks were N<3 hour-back-off admissions.
  Week-48 EXP>0 picks are all mult 2.0. Precheck delivered 15
  second-best picks at empty check slots in week 48 — candidate rows
  exist in the week, but their nets are unknown (only 2 of the 59
  precheck-only picks have a known net anywhere), so they do **not**
  prove an EXP>0 row exists at the 5 refused slots.
- **Dec (52,14) (7 picks):** 7 distinct cells, all n=1, all SELL —
  USDCHF +20.5 (win, DISC), EURAUD −32.5, EURCAD −32.5, CADJPY −32.5,
  AUDCHF −3.0, GBPCAD −32.5, GBPAUD +21.5 (win, audit). No single
  losing cell; the eq is the cluster itself. Raw second-best at
  (52,14) empty slots: 14 picks, 3 wins — a different population,
  not used for the eq.
- **Dec 14:00 cells (both-era winners for the R15 destination):**
  only **GBPCAD 14 SELL** wins in both eras (3 picks, 2 wins, 66.7%,
  +27.3; DISC 1/1, +21.0; audit 1/2, +6.3). Every other 14:00 cell
  fails at least one era (AUDCHF 14 SELL DISC 3/3, +112.5, audit 0/1,
  −3.0; EURAUD 14 SELL DISC 3/6, +165.0, audit 0/2, −65.0; GBPAUD 14
  SELL DISC 1/4, −10.0, audit 1/2, −11.0).
- **Nov 17:00 cells (both-era winners):** AUDCAD 17 SELL (DISC 1/2,
  +35.5; audit 2/2, +26.6), GBPAUD 17 BUY (1/1, +34.0; 1/1, +87.5),
  NZDJPY 17 BUY (1/1, +6.5; 1/2, +15.8), USDCAD 17 SELL (2/3, +72.5;
  1/1, +4.5) — all already ranked first by the R2 EXP re-deal.

---

## Rounds 11–20 — one round at a time, in order

### Round 11 — strongest loss-cluster: week of month

**Combination tried:** week eq — in the worst ISO week only, calculate
ONLY that week's eq (CELL_EXP > 0 for Nov; nothing for Dec).

**November — week-48 EXP eq (PROXY-ONLY, applied in
`cycle93aj_best_R11.py`).** Week 48 as a whole fails the both-era test
(audit net positive), but **inside** week 48 CELL_EXP separates
winners from losers in both eras on both bases:

| Week-48 split | Fill basis | Replay basis |
|---|---|---|
| EXP ≤ 0 (refused; all N<3 back-off) | 0/5, 0.0%, −162.5 (DISC 0/4, −130.0; audit 0/1, −32.5) | 1/9, 11.1%, −203.0 (DISC 0/6, −166.0; audit 1/3, −37.0) |
| EXP > 0 (kept / destination) | 3/5, 60.0%, +132.5 (DISC 2/3, +77.5; audit 1/2, +55.0) | 4/8, 50.0%, +118.1 (DISC 2/3, +72.5; audit 2/5, +45.6) |

The rule (`_r11_refuse93aj` / `_r11_redeal93aj`): in ISO week 48
only, refuse EXP ≤ 0 picks and re-deal to the best EXP > 0 row at the
same slot (EXP desc, sMC, score); the original is KEPT if no EXP > 0
row exists. Outside week 48 the gate is unchanged. Variant (b),
fine-cell-pass (N ≥ 3 and EXP > 0 and WIN ≥ 0.38), was tested and
**rejected**: its kept set has no audit pick on fill and 0/1, −5.7 on
replay — it fails the destination test. **Proxy (incremental over
R10 — only the 3 picks not already refused by R6/R8:** EURUSD
2020-11-24, AUDJPY 2021-11-29, NZDCHF 2025-11-26; the other 2
EXP ≤ 0 fill picks are already R6/R8-refused, and counting them again
would double-count the R2/R6/R8 proxies — the R9 warning): DISC 2
picks → +1.33 wins, +116.7 net; audit 1 pick → +0.50 wins, +60.0 net.
**Total +1.83 wins, +176.7 net → Nov fill 36 → 37.83/67 = 56.47%
(+2.74pp), net +1,185.8 → +1,362.5.** On replay basis the same 7 new
picks give +2.87 wins, +262.0 net → 40 → 42.87/74 = 57.93% (+3.87pp),
net +1,193.0 → +1,455.0. **PROXY / UNVALIDATED:** destination audit
support n=2 (fill) / n=5 (replay); candidate availability at the
refused slots unknown; replay-basis destination audit win% is 40.0%
(net-positive both eras, win% only on fill). Unit-tested (20 checks in
`/tmp/novdec11/test_r11.py`: no-cap outcome incl. TP/SL after the old
192-bar cap, refuse/re-deal behaviour, keep-original fallback).

**December — no week eq.** No Dec week loses in both eras on replay
(wk48 DISC-only, net +3.1; all other weeks net-positive in both
eras). Dec file = R10 + 48h removal only.

| Month | Round 11 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R10 + no-48h + wk48 EXP>0 eq (PROXY) | 0.00 validated; **+2.74pp proxy-only** (fill, incremental) | 0.0 validated; **+176.7 proxy-only** | ≥ 0.52/day (3 swaps 1-for-1) |
| Dec | R10 + no-48h only | 0.00 (no change) | 0.0 | = 0.98/day (121) |

### Round 12 — next loss-cluster: day of week

**Combination tried:** day eq — in the worst weekday only, calculate
ONLY that day's eq (EXP split inside the worst day).

**November:** no weekday loses in both eras (Section (b)); the EXP
split inside the worst days fails too — Wed EXP ≤ 0 is n=1 (audit
only, no DISC evidence); Thu EXP ≤ 0 refused audit net is **positive**
on both bases (fill +55.0, replay +48.0); Tue EXP ≤ 0 audit is 1/1,
+8.5. **No day eq. December:** Thursday weakest on win% in both eras
but net-positive in both (+14.1/+66.1); the CELL_EXP split inside
Thursday is degenerate (all 26 picks maxEXP > 0, refused n=0). Raw
Friday loses in both eras but is contradicted by replay Friday.
**No day eq.**

| Month | Round 12 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R11 unchanged + note | 0.00 (no change) | 0.0 | ≥ 0.52/day |
| Dec | R11 unchanged + note | 0.00 (no change) | 0.0 | = 0.98/day |

### Round 13 — next loss-cluster: check time

**Combination tried:** check-time eq — at the worst check time only,
calculate ONLY that time's eq (EXP split inside the hour).

**November:** 13:00 has no EXP ≤ 0 pick (refused n=0); 15:00 is 3/3
wins; 17:00 EXP ≤ 0 refused group **wins in audit on both bases**
(fill 8/13, 61.5%, +76.8; replay 8/15, 53.3%, +96.0) — it fails the
both-era test outright. **No hour eq. December:** 14:00 flips eras
(DISC +378.0, audit −68.6); 11:00 is best in both eras; 13:00 positive
in both eras; the 14:00 maxEXP split is degenerate (all 37 picks
maxEXP > 0). Dist: R7 stands (dist=30 only both-era bucket, but
symbol-confounded; aggressive refuse-all-dist<30 stays rejected).
**No hour eq.**

| Month | Round 13 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R12 unchanged + note | 0.00 (no change) | 0.0 | ≥ 0.52/day |
| Dec | R12 unchanged + note | 0.00 (no change) | 0.0 | = 0.98/day |

### Round 14 — combine week + day

**Combination tried:** week×day eq.

**November:** no week×day combination loses in both eras at n ≥ 2
per era on fill or replay. Near-misses only at n=1 in one era:
(48,Mon,17) replay DISC 1/4, −10.0, audit 0/1, −32.5; (48,Fri,17)
DISC 0/1, −3.5, audit 1/3, −8.7; (46,Wed) 0/1 per era. **Rejected**
(no rule on n=1-era evidence — the Rounds 1–10 standard).
**December:** no week×day combination loses in both eras at any
threshold; closest is (51,Mon) with DISC n=1. Raw (49,Fri) and
(51,Mon) lose in both eras on raw but are contradicted by replay.
**No week+day eq.**

| Month | Round 14 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R13 unchanged + note | 0.00 (no change) | 0.0 | ≥ 0.52/day |
| Dec | R13 unchanged + note | 0.00 (no change) | 0.0 | = 0.98/day |

### Round 15 — combine week + check time

**Combination tried:** week×hour eq.

**November:** (48,17) DISC 2/8, −61.0, audit 3/8, **+8.6** — audit net
positive, fails; (44,17) audit 1/1, +8.5, fails. The R11 week-48
EXP>0 eq already covers (48,17) (16 of the 17 week-48 replay picks
are 17:00). **No week+hour eq.**

**December — (52,14) GBPCAD-only eq (PROXY-ONLY, applied in
`cycle94t_best_R15.py`).** (52,14) is the only both-era loser in the
whole primary-basis scan (7 picks, 2 wins, 28.6%, −91.0; DISC 1/3,
−44.5; audit 1/4, −46.5). All 7 are 14:00 SELL in 7 different cells
(n=1 each), so the eq is the cluster itself: in ISO week 52 at 14:00
only, calculate ONLY the GBPCAD 14 SELL eq (sole both-era-winning
14:00 cell, DISC 1/1, +21.0; audit 1/2, +6.3). Non-GBPCAD (52,14)
picks are refused and re-dealt to the GBPCAD 14 SELL row at the same
slot if one is a candidate there; otherwise the **original pick is
kept** (enforced inside `_pass3_redeal94t` by returning the refused
row's own index — the general EXP ranking would refuse every row at a
(52,14) slot, so falling through would abstain). `_rows_union`
enforces the same eq for the composed layer's pool. **Proxy (replay
basis, refuse ALL 6 non-GBPCAD (52,14) picks — the 2 winners among
them are refused too, since "loser" is not known at entry):** source
DISC 3 picks, 1 win, −44.5; audit 3 picks, 1 win, −14.0. Re-dealt at
GBPCAD 14 SELL realised means (DISC 1.0 win / +21.0 per pick; audit
0.5 / +3.15): DISC +2.0 wins, +107.5 net; audit +0.5 wins, +23.45 net.
**Total +2.5 wins, +131.0 net → Dec replay 70 → 72.5/121 = 59.92%
(+2.07pp), net +2,221.2 → +2,352.2.** **PROXY / UNVALIDATED:**
destination DISC n=1, audit n=2; candidate availability at the 6
refused slots unknown; re-deal fires only in the governor-free PHC
book (GOVPROT refusals abstain, unchanged). Unit-tested (13 checks in
`/tmp/novdec11/test_r15.py`: refuse/re-deal, keep-original fallback,
R8 flip intact, R14 does not refuse (52,14)).

| Month | Round 15 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R14 unchanged + note | 0.00 (no change) | 0.0 | ≥ 0.52/day |
| Dec | R14 + no-48h + (52,14) GBPCAD eq (PROXY) | 0.00 validated; **+2.07pp proxy-only** (replay) | 0.0 validated; **+131.0 proxy-only** | = 0.98/day (6 swaps 1-for-1 or kept) |

### Round 16 — combine day + check time

**Combination tried:** day×hour eq.

**November:** no day×hour combination loses in both eras. Closest:
(Tue,17) flips eras (DISC 1/5, −42.5; audit 4/8, +146.0); (Thu,17)
and (Wed,17) are net-positive in both eras. **No eq. December:** no
day×hour combination loses in both eras. Closest: (Thu,14) DISC 3/9,
−82.5, audit 1/4, **+19.5** (audit net positive, fails); (Mon,14)
flips eras. Raw (Mon,11) and (Thu,11) lose in both eras on raw but
are contradicted by replay ((Mon,11) 7/9, +413.3, both eras positive;
(Thu,11) 7/12, +175.7, both eras positive). The R15 (52,14) eq stands
(its Thursday subset is 2 of the 7 cluster picks). **No eq.**

| Month | Round 16 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R15 unchanged + note | 0.00 (no change) | 0.0 | ≥ 0.52/day |
| Dec | R15 unchanged + note | 0.00 (no change) | 0.0 | = 0.98/day |

### Round 17 — combine all three: week + day + check time

**Combination tried:** week×day×hour eq.

**November:** no combination loses in both eras at n ≥ 2 per era. At
n ≥ 1 per era only 2 hits, both in week 48: (48,Fri,17) DISC 0/1,
−3.5, audit 1/3, −8.7; (48,Mon,17) DISC 1/4, −10.0, audit 0/1, −32.5
(also the only fill-basis hit). Both have n=1 in one era — **rejected**.
Both are subsets of the R11 week-48 cluster, already covered by the
R11 EXP>0 eq. **December:** no combination loses in both eras at
n ≥ 2 per era. At n ≥ 1 only (50,Thu,14) DISC 0/2, −65.0, audit 0/1,
−32.5 and (52,Thu,14) DISC 0/1, −32.5, audit 0/1, −3.0 — **rejected**
(n=1). (52,Thu,14) is a subset of the R15 (52,14) cluster, already
covered. **No triple eq.**

| Month | Round 17 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R16 unchanged + note | 0.00 (no change) | 0.0 | ≥ 0.52/day |
| Dec | R16 unchanged + note | 0.00 (no change) | 0.0 | = 0.98/day |

### Round 18 — re-tune thresholds on the best combination so far

**November (best combination: R11 week-48 EXP>0).** Threshold sweep
on week-48 picks, fill + replay bases:

| Threshold (refuse the rest) | Source (refused) | Destination (kept) | Verdict |
|---|---|---|---|
| EXP > 0 (R11 rule) | Fill 0/5, −162.5 (D 0/4, A 0/1); replay 1/9, −203.0 (D 0/6, A 1/3) — loses both eras, both bases | Fill 3/5, +132.5 (D 2/3, A 1/2); replay 4/8, +118.1 (D 2/3, A 2/5, 40.0% win) — wins both eras on fill; net-only on replay audit | **RETAINED** |
| EXP > 2 | Refused audit net turns **+22.5** (fill) / **+19.8** (replay) | — | REJECTED (fails source-loss test) |
| EXP > 5 | Refused audit net **+22.5** / **+19.8** | — | REJECTED (same failure) |
| EXP > 10 | Kept n=0 (degenerate) | — | REJECTED |
| EXP > 0 AND WIN ≥ 0.38 | Fill 0/6, −195.0; replay 2/11, −233.7 (source still loses) | Fill 3/4, +165.0 (A 1/1); replay 3/6, +148.8 (A 1/3, **33.3%**) | REJECTED (destination replay audit win% worse than EXP>0 alone: 33% vs 40%) |
| EXP > 0 AND WIN ≥ 0.40 / 0.42 | Refused audit net +22.5 (fill) | Kept audit n=0 (fill) | REJECTED |
| EXP > 0 AND score ≥ 0.47 | Kept replay audit 1/3, 33.3% | — | REJECTED |
| EXP > 0 AND score ≥ 0.48 | Fill refused 0/6, −195.0, kept 3/4, +165.0 (A 1/1); replay refused 2/12, −239.4, kept 3/5, +154.5 (A 1/2, 50.0%) — nominally passes both bases | — | **REJECTED as non-robust overfit** (see below) |
| EXP > 0 AND score ≥ 0.49 | Kept replay audit 0/1, −5.5 | — | REJECTED |

The score ≥ 0.48 variant is a knife-edge: it passes at 0.48 but
fails at 0.47 (kept replay audit 1/3, 33.3%) and at 0.49 (kept replay
audit 0/1, −5.5), it refuses a replay winner (CADJPY +1.8), and its
destination audit support is n=1 (fill) / n=2 (replay) — thinner than
EXP>0 alone (n=2 / n=5). A threshold chosen post-hoc among three
candidates that passes only at the middle value on 1–2 picks is
overfitting, not a re-tune. **EXP>0 is retained; no code change.**

**December (best combination: R15 (52,14) identity rule — no
threshold to tune).** Destination EXP thresholds: GBPCAD 14 SELL
maxEXP is 6.15 (bucket 1), so requiring destination EXP > 5 admits
GBPCAD (no change) and > 10 admits nothing (falls back to
keep-original — no change). Widening the cluster fails: (51–52,14) —
(51,14) wins DISC 7/8, +139.0; wk52 all hours — h11 wins both eras
(8/11, +290.3), h13 DISC +48.5. Tightening to (52,14)+dist fails
(R19: dist does not separate). **No threshold change.**

| Month | Round 18 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R17 unchanged + note (EXP>0 retained) | 0.00 (no change) | 0.0 | ≥ 0.52/day |
| Dec | R17 unchanged + note (no threshold change) | 0.00 (no change) | 0.0 | = 0.98/day |

### Round 19 — re-tune indicators on the best combination so far

**November (week-48 eq).** Indicator comparison, week-48 picks,
fill + replay:

| Indicator (separator) | Result |
|---|---|
| **CELL_EXP (R11 rule)** | Source loses both eras both bases; destination wins both eras on fill (3/5, +132.5), net-positive both eras on replay (4/8, +118.1; audit win% 40.0%) — **RETAINED** |
| CELL_WIN ≥ 0.40 | Destination replay audit 0/2, −11.2 — fails |
| score alone (≥ 0.48) | Destination replay audit 2/5, 40.0% — fails win% (refused DISC 0/5, −133.5; audit 1/3, −36.4) |
| mult | mult-2.0 week-48 picks still lose (replay DISC 2/8, −61.0; audit 3/8, **+8.6** audit net positive) — fails |
| side | SELL week-48 is net-positive in both eras (DISC +7.5, audit +12.5) — fails as a loser; SELL & EXP>0 destination replay audit 1/3, 33.3% — fails |

**December ((52,14) eq).** CELL_EXP is **anti-predictive** inside
(52,14): losers EURAUD maxEXP 15.58 and AUDCHF 13.43 are the highest;
winners USDCHF 3.63 and GBPAUD 7.60 are lower. Dist does not separate
(CADJPY 15 loses, GBPAUD 15 wins; winners dist 20/15, losers
30/25/15/30/25). Side is all SELL (no split). Exit reason (48H 2/3
wins vs SL 0/4) is not known at entry and cannot be an eq input. The
cell-identity rule (GBPCAD 14 SELL only in week 52 at 14:00) is
retained. **No code change either month.**

| Month | Round 19 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R18 unchanged + note (CELL_EXP retained) | 0.00 (no change) | 0.0 | ≥ 0.52/day |
| Dec | R18 unchanged + note (identity rule kept) | 0.00 (no change) | 0.0 | = 0.98/day |

### Round 20 — final best combination as the revised files

**November — `cycle93aj_best_R20.py`:** R10 + 48h-exit removal (R11)
+ ISO-week-48 targeted eq (R11: in week 48 only, calculate ONLY the
CELL_EXP > 0 eq; refuse EXP ≤ 0, re-deal to the best EXP > 0 row;
original kept if none). Rounds 12–14, 16, 17 found no validating
cluster; R18 retained EXP > 0; R19 retained CELL_EXP. **Validated
gain R11–R20: +0.00pp. Proxy-only incremental over R10: +2.74pp
(+1.83 wins, +176.7 net; Nov fill 36 → 37.83/67 = 56.47%, net
+1,185.8 → +1,362.5).**

**December — `cycle94t_best_R20.py`:** R10 + 48h-exit removal (R11)
+ (ISO week 52, 14:00) targeted eq (R15: in week 52 at 14:00 only,
calculate ONLY the GBPCAD 14 SELL eq; refuse non-GBPCAD (52,14)
picks, re-deal to the GBPCAD row if present, else keep the original).
Rounds 11–14, 16, 17 found no validating cluster; R18 found no better
threshold; R19 found no better indicator. **Validated gain R11–R20:
+0.00pp. Proxy-only incremental over R10: +2.07pp (+2.5 wins, +131.0
net; Dec replay 70 → 72.5/121 = 59.92%, net +2,221.2 → +2,352.2).**

| Month | Round 20 result | Win% change (pp) | Net change | Entries/day |
|---|---|---|---|---|
| Nov | R19 unchanged + final note (best = R11 eq) | 0.00 validated; +2.74pp proxy-only (R11) | 0.0 validated; +176.7 proxy-only | ≥ 0.52/day |
| Dec | R19 unchanged + final note (best = R15 eq) | 0.00 validated; +2.07pp proxy-only (R15) | 0.0 validated; +131.0 proxy-only | = 0.98/day |

**Do NOT upload / replace main until a live re-walk validates the
R2/R4/R6/R8/R11 (Nov) and R8/R15 (Dec) re-deal layers.**

---

## Consolidated entries/day proof (Rounds 11–20, both months)

| Month | Baseline delivered | R11 | R12 | R13 | R14 | R15 | R16 | R17 | R18 | R19 | R20 | Final |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Nov cycle93aj | 74 (0.52/day, 0 days with 3) | ≥ 74 (3 swaps 1-for-1; keep-original fallback) | ≥ 74 | ≥ 74 | ≥ 74 | ≥ 74 | ≥ 74 | ≥ 74 | ≥ 74 | ≥ 74 | ≥ 74 | **≥ 0.52/day, never below baseline** |
| Dec cycle94t | 121 (0.98/day, 5 days with 3) | 121 | 121 | 121 | 121 | 121 (6 swaps 1-for-1 or kept) | 121 | 121 | 121 | 121 | 121 | **= 0.98/day** |

No round in Rounds 11–20 removes a pick in either month. Every change
is a 1-for-1 swap at the same slot (or the original kept when no
replacement row exists). Verified: note-only rounds R12–R14, R16–R20
(Nov) and R12–R14, R16–R20 (Dec) are code-identical to their
predecessor (0 diff lines after the header); Dec R14→R15 differs by
69 lines (the eq); Nov R10→R11 by 220 lines (no-48h + wk48 eq); no
live `MAX_HOLD` use remains in any R11–R20 file.

## Ideas tested and REJECTED in Rounds 11–20 (do not re-do)

**Both months / method**
- A single re-measured no-48h win% — **unmeasurable** from stored
  files (no bars past the cap exist stored). Reported instead as the
  determined TP/SL subset + the 48H break-even (Nov 22.0/31, 71.0%;
  Dec 43.0/55, 78.2%). Treating the floating-positive count at the cap
  as eventual wins is NOT evidence (TP is 3× away, SL 1×).
- Any drop/block without a 1-for-1 replacement — rejected by the law
  (every applied rule keeps the original when no replacement exists).

**November**
- Blocking ISO week 48 as a whole — audit net positive on both bases
  (fill +22.5, audit +8.6 replay). Rejected; only the inside-week-48
  EXP split is applied (R11).
- Blocking ISO week 44 — DISC 1/7, −107.5 but audit 1/1, +0.5
  (fill) / +8.5 (replay). Rejected.
- Archive week-47 block — archive loses both eras (−158.1/−135.3)
  but cycle picks win big there (fill 68.4%, +467.5; replay 78.9%,
  +629.5). Rejected as a cross-source contradiction.
- Any weekday block (Wed/Thu/Tue) — every weekday is net-positive in
  at least one era on fill, and the EXP split inside the worst days
  fails (R12).
- Any hour block / 17:00 EXP split — 17:00 EXP ≤ 0 wins in audit on
  both bases (R13).
- Any week×day, week×hour, day×hour, or triple rule — no combination
  loses in both eras at n ≥ 2/era; the n=1 near-misses ((48,Mon,17),
  (48,Fri,17)) are rejected as below threshold (R14–R17).
- Fine-cell-pass variant of the week-48 eq (N ≥ 3 and EXP > 0 and WIN
  ≥ 0.38) — kept set has no audit pick on fill, 0/1 on replay (R11).
- EXP cutoffs > 2 / > 5 — refused audit net turns positive (R18).
- EXP > 10 — degenerate, kept n=0 (R18).
- EXP > 0 AND WIN ≥ 0.38/0.40/0.42 — destination replay audit win%
  falls to 33.3% / 0% (R18).
- EXP > 0 AND score ≥ 0.48 — nominally passes both bases but is a
  knife-edge (fails at 0.47 and 0.49), refuses a replay winner, audit
  support n=1–2 — rejected as non-robust overfit (R18).
- CELL_WIN / score / mult / side as the week-48 separator — all fail
  the destination test (R19).

**December**
- Any week block — no week loses in both eras on replay (R11).
- Thursday block — weakest win% in both eras but net-positive in both
  (+14.1/+66.1); CELL_EXP split degenerate (R12).
- 14:00-as-a-class block/flip — flips eras (DISC +378.0, audit −68.6)
  (R13). 11:00 block — best hour in both eras on replay (R13).
- Any week×day rule — none loses in both eras (R14).
- Widening (52,14) to (51–52,14) or wk52-all-hours — (51,14) wins
  DISC 7/8; wk52 h11 wins both eras (R18).
- (52,14) destination EXP thresholds > 5 / > 10 — no change vs the
  identity rule (R18).
- CELL_EXP / dist / side as the (52,14) separator — EXP is
  anti-predictive (losers have the highest EXP), dist does not
  separate (15 loses and wins), side is all SELL; exit reason is not
  entry-known (R19).
- Raw-population clusters as cycle rules — raw Friday, raw hour 11,
  raw (49,Fri)/(51,Mon)/(Mon,11)/(Thu,11) all lose in both eras on
  raw but are contradicted by replay at the same clusters (e.g. raw
  h11 −411.7/−324.3 vs replay h11 +806.0/+439.0). Raw is second-best
  filler picks at empty slots, not cycle picks — rejected wherever it
  contradicts replay (R12–R16).
- Dec archive clusters — 36 settled picks, DISC-only, no audit leg;
  nothing testable (R11–R17).

## What still needs doing (not done here, no live API used)

1. **Live re-walk to validate the Nov R2/R4/R6/R8/R11 files**
   (build_memory Nov 2020–2026 on throwaway state): confirm (a) an
   EXP > 0 row is a candidate at the 3 new R11 week-48 slots (and at
   the 6 EURNZD, 2 USDCAD-BUY, 6 mult-1.75 and 6 Wed-pruned slots) and
   its realised net there; (b) how many of the 326 gate-dropped slots
   gain a pick via re-deal; (c) entries/day does not fall. Only then
   consider upload. Needs live Twelve API and Liam's permission.
2. **Live re-walk to validate the Dec R8/R15 files**: confirm a GBPCAD
   14 SELL row is a candidate at the 6 (52,14) slots (and the
   opposite-side rows at the 4 R8 side-flip slots) and its realised net
   there; confirm the PHC/GOVPROT split at those slots (re-deal fires
   only in PHC).
3. **No-48h settlement run**: the no-48h baselines need bars past the
   old cap — a re-walk over stored-or-live M15 with the new
   `_trade_outcome` (TP/SL only). Until then, the TP/SL subsets above
   are the determined no-48h measurement and the 48H rows stay open
   with their break-evens. (Git reuse first for bars; live Twelve only
   with permission.)
4. **Dec settlement carry (unchanged)**: still needs January M15 bars
   for the 118 unsettled fill-basis persym picks — Git reuse first,
   live Twelve only with permission. The carry helper now uses the
   no-cap outcome.
5. **Nov raw second-best evidence**: still 0 filled (Nov was not
   attempted in the stopped live re-walk). The 43 still-unfillable Nov
   slots have no stored OHLC source (pre-existing item from Rounds 1–2).

## Files

- Report: `~/workspace/stock-system/ROUND_NOV_DEC_R11_R20.md` (this file)
- Revised Nov, R11–R20 (workspace only, proxy-only):
  `~/workspace/stock-system/cycle93aj_best_R11.py` (no-48h + wk48 eq),
  `cycle93aj_best_R12.py`, `cycle93aj_best_R13.py`,
  `cycle93aj_best_R14.py`, `cycle93aj_best_R15.py`,
  `cycle93aj_best_R16.py`, `cycle93aj_best_R17.py`,
  `cycle93aj_best_R18.py`, `cycle93aj_best_R19.py`,
  `cycle93aj_best_R20.py` (note-only copies after R11, final = R11 eq)
- Revised Dec, R11–R20 (workspace only, proxy-only):
  `~/workspace/stock-system/cycle94t_best_R11.py` (no-48h only),
  `cycle94t_best_R12.py`, `cycle94t_best_R13.py`,
  `cycle94t_best_R14.py`, `cycle94t_best_R15.py` ((52,14) eq),
  `cycle94t_best_R16.py`, `cycle94t_best_R17.py`,
  `cycle94t_best_R18.py`, `cycle94t_best_R19.py`,
  `cycle94t_best_R20.py` (note-only copies after R15, final = R15 eq)
- Analysis + build + test scripts (not deliverables, kept for audit):
  `/tmp/novdec11/analyse.py`, `analyse2.py`, `analyse3.py`,
  `analyse4.py`, `build_r11.py`, `build_r12_r20.py`, `test_r11.py`
  (20 checks pass), `test_r15.py` (13 checks pass),
  `analyse_out.txt`, `analyse2_out.txt`, `analyse3_out.txt`,
  `analyse4_out.txt`
- Sources read: `ROUND_NOV_DEC.md`, `ROUND_NOV_DEC_R3_R6.md`,
  `ROUND_NOV_DEC_R7_R10.md`, `cycle93aj_best_R10.py`,
  `cycle94t_best_R10.py`, `data/twelve_memory/` (Nov + Dec check and
  precheck files), `/tmp/novdec/cycle93aj_replay.json`,
  `/tmp/novdec/cycle94t_replay.json`, `/tmp/novdec/cycle93aj_rows.json`,
  `/tmp/novdec/cycle94t_rows.json`, `filled_3_per_day.json`,
  `raw_ohlc_fill.json`, `data/walk_ledgers_hist/` (Nov + Dec archive).
- No repo edits, no GitHub push, no live ledger writes, no live API,
  no API keys used in these rounds. All 20 revised files compile clean
  (`py_compile` OK).
