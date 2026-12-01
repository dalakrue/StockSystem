# StockSystem cycle60k — January across the WHOLE discovery era (2016–2023)

**Purpose:** Liam's correction — analyse all discovery years, not just Jan 2021.
**Proposals only — nothing was edited, no repo file was changed, no live API was called, no live ledger was written.**
**Sources (local partial clone, read-only):** `data/walk_ledgers_hist/cycle60k_2016.json` … `cycle60k_2025.json` (archive) and `data/twelve_memory/cycle60k_2021-01.json` … `cycle60k_2026-01.json` (Twelve), plus `core/cycle60k_best.py`, `ROUND_JAN2021.md`, `EQ_WEEK_DAY_JAN2021.md`.
**Method:** python in `/tmp` only (`/tmp/eqdisc/analyse.py`), joining `delivered` to `fill.picks` by symbol + entry_time (100% join in every file, 0 unmatched). Net = sum of `fill.picks[].net`, settled only, win = net > 0. ISO week = `isocalendar()[1]` of the check date, weekday = Mon–Fri of the check date, hour = check hour UTC (11/13/17). `fill.run_net` is **not** used (it does not equal the sum of pick nets — see ROUND_JAN2021 §1).

## 0. Discovery definition — verified in code

`core/cycle60k_best.py:2850-2851`: `era = "disc" if <slot year> <= 2023 else "audit"`. So:

- **DISC (discovery) January = 2016–2023.** Archive covers all 8 years; Twelve memory covers only 2021–2023 (no Twelve files exist for Jan 2016–2020 — see §7, gap G1).
- **AUDIT (out-of-sample) January = 2024–2026.** Archive covers 2024–2025; Twelve covers 2024–2026. Used here **only** to test whether a DISC pattern holds out-of-sample, never to fit a rule.
- The `LEARNED_WIN` / `LEARNED_EXP` tables in the code (line ~2124) are stated to be fitted "ONLY on this cycle's own unblocked Twelve Data walk: the settled CHECK picks of Jan 2021–2023 (185 picks, 75 wins, net +822.5)". **That claim does not reproduce from the stored files — see §5.** It matters for every proposal below.

## 1. Whole-DISC totals

| Set | Years | Delivered | Settled | Wins | Win % (settled) | Net (pips) |
|---|---|---|---|---|---|---|
| **Archive DISC** | 2016–2023 | 421 | 421 | 31 | **7.36%** | **−9,962.5** |
| Archive audit | 2024–2025 | 89 | 89 | 7 | 7.87% | −2,052.5 |
| Archive all | 2016–2025 | 510 | 510 | 38 | 7.45% | −12,015.0 |
| **Twelve DISC** | 2021–2023 | 120 | 112 | 48 | **42.86%** | **+696.0** |
| Twelve audit | 2024–2026 | 93 | 88 | 35 | 39.77% | −68.9 |
| Twelve all | 2021–2026 | 213 | 200 | 83 | 41.50% | +627.1 |

- The provisional "January overall lowest at 7.45% (38/510)" from the earlier study is now **verified**: archive Jan 2016–2025 is 38 wins / 510 settled, net −12,015.0.
- The two memories still disagree completely over the same era: archive DISC loses −9,962.5 while Twelve DISC wins +696.0. They are not two views of one walk — the archive walk never produced a fitted-cell pick at all (§2).
- Twelve flips sign between eras: DISC +696.0, audit −68.9. Any rule fitted on DISC and applied to audit must survive that flip.

### Per-year tables

**Archive (all ECE — §2)**

| Year | Picks | Wins | Win % | Net |
|---|---|---|---|---|
| 2016 | 60 | 16 | 26.67% | −30.0 |
| 2017 | 60 | 3 | 5.00% | −1,590.0 |
| 2018 | 51 | 3 | 5.88% | −1,297.5 |
| 2019 | 60 | 1 | 1.67% | −1,830.0 |
| 2020 | 45 | 1 | 2.22% | −1,342.5 |
| 2021 | 40 | 0 | 0.00% | −1,300.0 |
| 2022 | 47 | 0 | 0.00% | −1,527.5 |
| 2023 | 58 | 7 | 12.07% | −1,045.0 |
| 2024 (audit) | 39 | 1 | 2.56% | −1,147.5 |
| 2025 (audit) | 50 | 6 | 12.00% | −905.0 |

2016 is the outlier year in the archive: 16 of the 31 DISC wins, net −30.0 (nearly breakeven). Every other DISC year has ≤7 wins. Jan 2021 (0 wins) is the worst year, but 2022 is equally winless and 2019/2020 nearly so — Jan 2021 is not a freak, it is the pattern.

**Twelve**

| Year | Delivered | Settled | Wins | Win % | Net |
|---|---|---|---|---|---|
| 2021 | 43 | 39 | 15 | 38.46% | +47.0 |
| 2022 | 37 | 34 | 17 | 50.00% | +347.0 |
| 2023 | 40 | 39 | 16 | 41.03% | +302.0 |
| 2024 (audit) | 32 | 30 | 13 | 43.33% | +28.9 |
| 2025 (audit) | 41 | 39 | 13 | 33.33% | −137.5 |
| 2026 (audit) | 20 | 19 | 9 | 47.37% | +39.7 |

## 2. How much of the archive DISC is ECE / tercile −1 — all of it, every year

| Year | ECE picks | Tercile −1 picks | Non-ECE picks |
|---|---|---|---|
| 2016–2023 (each year) | 100% | 100% | **0 in all 8 years** |
| 2024–2025 (audit) | 100% | 100% | 0 |

**The archive DISC contains zero fitted-cell picks.** All 421 picks are layer `ece`, tercile −1, mult 2.0. Twelve DISC contains zero ECE picks (all 120 are layer `first`).

Net values in the archive are binary: **−32.5 × 390, +87.5 × 31**. Every archive win is a full TP hit (+90 − 2.5 cost); every loss is a full SL hit (−30 − 2.5). There are no partial exits. So the archive's 31 wins are 31 TP hits by the fallback, not evidence for any equation.

Consequence: **no week/day/cell pattern in the archive can be a pattern of the equations.** Archive week/day structure is the structure of the fallback's volume (which slots produced an ECE pick, and whether that pick happened to TP). It is still useful as a negative control — e.g. week 5 and Monday below — but it cannot validate a cell change.

## 3. Breakdowns — DISC vs audit

### 3a. Weekday (Mon–Fri)

**Twelve DISC (2021–2023)**

| Day | Picks | Settled | Wins | Win % | Net |
|---|---|---|---|---|---|
| Mon | 29 | 28 | 13 | 46.43% | **+402.0** |
| Tue | 22 | 21 | 13 | 61.90% | **+421.5** |
| Wed | 21 | 21 | 8 | 38.10% | +7.0 |
| Thu | 26 | 24 | 7 | 29.17% | **−100.5** |
| Fri | 22 | 18 | 7 | 38.89% | −34.0 |

**Twelve audit (2024–2026)**

| Day | Picks | Settled | Wins | Win % | Net |
|---|---|---|---|---|---|
| Mon | 14 | 14 | 7 | 50.00% | +103.2 |
| Tue | 25 | 24 | 9 | 37.50% | −100.3 |
| Wed | 19 | 18 | 3 | 16.67% | **−286.7** |
| Thu | 18 | 17 | 9 | 52.94% | **+97.7** |
| Fri | 17 | 15 | 7 | 46.67% | +117.1 |

**Archive DISC (all ECE)**

| Day | Picks | Wins | Win % | Net |
|---|---|---|---|---|
| Mon | 80 | 2 | 2.50% | **−2,360.0 (worst)** |
| Tue | 86 | 5 | 5.81% | −2,195.0 |
| Wed | 83 | 6 | 7.23% | −1,977.5 |
| Thu | 89 | 8 | 8.99% | −1,932.5 |
| Fri | 83 | 10 | 12.05% | −1,497.5 (best) |

Per-year weekday (Twelve): Thursday is 0/7 (−205.5) in 2021, then 5/8 (+121.5) in 2022 and 2/9 (−16.5) in 2023 — it flips year to year inside DISC itself. Wednesday is −10.5 (2021), −46.0 (2022), +63.5 (2023) in DISC, then −47.5 (2024), −211.5 (2025, 0/7), −27.7 (2026) in audit. Monday in the archive is 0–1 wins in **every** year 2017–2023 (2016 is the exception: 1 win, −270.0); Friday is the archive's best weekday in aggregate and its only positive year is 2016 Fri (+330.0, 6 wins).

### 3b. ISO week (1–5)

**Twelve DISC**

| Week | Picks | Settled | Wins | Win % | Net |
|---|---|---|---|---|---|
| 1 | 26 | 26 | 13 | 50.00% | **+285.5** |
| 2 | 29 | 29 | 9 | 31.03% | +46.5 |
| 3 | 30 | 30 | 13 | 43.33% | +276.0 |
| 4 | 31 | 25 | 13 | 52.00% | +153.0 |
| 5 | 4 | 2 | 0 | 0.00% | −65.0 |

**Twelve audit**

| Week | Picks | Settled | Wins | Win % | Net |
|---|---|---|---|---|---|
| 1 | 10 | 10 | 6 | 60.00% | **+152.7** |
| 2 | 17 | 17 | 5 | 29.41% | −223.9 |
| 3 | 21 | 21 | 10 | 47.62% | +154.5 |
| 4 | 24 | 24 | 10 | 41.67% | +54.4 |
| 5 | 21 | 16 | 4 | 25.00% | **−206.6** |

**Archive DISC**

| Week | Picks | Wins | Win % | Net |
|---|---|---|---|---|
| 1 | 80 | 10 | 12.50% | −1,400.0 |
| 2 | 103 | 4 | 3.88% | **−2,867.5 (worst net)** |
| 3 | 99 | 8 | 8.08% | −2,257.5 |
| 4 | 97 | 7 | 7.22% | −2,312.5 |
| 5 | 42 | 2 | 4.76% | −1,125.0 (worst win %) |

Week 1 is the best week in Twelve in **both** eras (+285.5 DISC, +152.7 audit) and the archive's best week by win % (12.5%). Week 5 exists in Twelve DISC only as 4 picks (2 settled) — Jan 2021 had none, 2022 and 2023 had 2 each — so no week-5 rule can be fitted from Twelve DISC alone; its support is the archive (42 picks, 4.76% wins) and the audit (21 picks, −206.6).

### 3c. Check hour

| Hour | Twelve DISC (wins/settled, net) | Twelve audit | Archive DISC |
|---|---|---|---|
| 11:00 | 16/33, **+370.0** | 6/15, +46.5 | 7/150, −4,035.0 |
| 13:00 | 22/51, +240.5 | 22/46, +144.6 | 20/149, −2,442.5 |
| 17:00 | 10/28, +85.5 | 7/27, **−260.0** | 4/122, −3,485.0 |

11:00 is the best hour in both Twelve eras (all GBPCHF 11 BUY). 17:00 flips: +85.5 in DISC, −260.0 in audit — and 17:00 is a single cell in Twelve (EURUSD 17 BUY, §3e), so hour and cell are the same question.

### 3d. Week + weekday (worst / best)

**Twelve DISC worst:** wk2 Thu 0/7, −175.0; wk3 Wed 1/6, −97.5; wk2 Fri 1/5, −90.0; wk4 Mon 2/8, −74.0.
**Twelve DISC best:** wk2 Mon 4/7, +219.5; wk1 Tue 3/4, +181.0; wk3 Mon 4/7, +164.5; wk4 Wed 4/6, +140.0; wk1 Mon 3/5, +124.5.
**Twelve audit worst:** wk4 Wed 0/6, −195.0; wk5 Mon 2/7, −109.5; wk2 Tue 1/5, −106.5.
**Archive DISC worst:** wk2 Mon / wk2 Thu / wk2 Tue all 0/21, −682.5 each; wk3 Wed 1/23, −627.5. **Archive DISC best:** wk5 Thu 1/6, −75.0; wk1 Fri 4/18, −105.0 — every archive week+day is negative; "best" only means least bad.

No week+day cell has more than 11 picks in Twelve DISC or 23 in the archive; most have 5–8. Week+day conclusions rest on single-digit n.

### 3e. Symbol and cell — Twelve (the only place cells exist)

Only **5 cells ever fire** in Twelve, in both eras (same 5 in DISC and audit):

| Cell | DISC (n/settled, wins, net) | Audit (n/settled, wins, net) | 2021–2026 total |
|---|---|---|---|
| GBPCHF 11 BUY t1 x3.0 (15100) | 35/33, 16, **+370.0** | 15/15, 6, +46.5 | 22/48, **+416.5 — best** |
| GBPUSD 13 BUY t1 x3.0 (17764) | 12/11, 6, +221.5 | 15/15, 5, +35.5 | 11/26, +257.0 |
| EURGBP 13 SELL t0 x3.0 (10005) | 34/33, 14, +6.5 | 32/29, 16, +54.1 | 30/62, +60.6 |
| EURUSD 17 BUY t1 x2.0 (12721) | 31/28, 10, +85.5 | 29/27, 7, **−260.0** | 17/55, **−174.5** |
| GBPUSD 13 BUY t2 x3.0 (17765) | 8/7, 2, +12.5 | 2/2, 1, +55.0 | 3/9, +67.5 |

**EURUSD 17 BUY is a DISC winner (+85.5) and an audit loser (−260.0).** It is the only cell whose sign flips between eras, and it is the only 17:00 cell that ever fires — dropping it empties the 17:00 hour in both eras. Its DISC wins are large (mean net +3.05/pick) despite a low win rate (35.7%): a few big TP/partial wins carry it. In audit its wins shrink (mean −9.6/pick).

**Archive DISC symbols (all ECE, n ≥ 20):** GBPAUD 72 picks, 5 wins, −1,740.0 (worst by volume); EURAUD 59, 4 wins, −1,437.5; EURNZD 43, 4 wins, −917.5; GBPNZD 27, 2 wins, −637.5; GBPCAD 32, 7 wins, −200.0 (best win % among large-n symbols, 21.88%); GBPJPY 8 picks, 3 wins, **+100.0 — the only positive archive symbol**. 13 of the 28 symbols never win once in the archive DISC (AUDJPY 0/26, AUDCHF 0/8, AUDUSD 0/11, EURJPY 0/10, EURGBP 0/5, EURUSD 0/5, GBPUSD 0/5, …). None of this is cell evidence — these are fallback picks on symbols with no CELLS entry.

**Side:** Twelve DISC is +689.5 on BUY vs +6.5 on SELL (all DISC profit is BUY); audit is −123.0 on BUY vs +54.1 on SELL — the side edge flips too. Archive DISC: BUY −5,480.0, SELL −4,482.5.

### 3f. Hour × weekday — Twelve

| | DISC worst | DISC best | Audit worst | Audit best |
|---|---|---|---|---|
| 11h | Thu 2/7, +12.5 | Mon 4/7, +219.5 | Wed 0/3, −75.5 | Tue 2/3, +68.5 |
| 13h | Thu 2/10, **−173.0** | Tue 8/11, **+341.0** | Wed 2/8, −43.7 | Mon 5/8, +126.2 |
| 17h | Fri 0/3, −97.5 | Thu 3/7, +60.0 | Tue 2/10, **−168.0** / Wed 1/7, **−167.5** | Fri 2/4, +110.0 |

13h Thursday is the worst DISC hour×day (−173.0) and flips to +58.7 in audit. 17h Tuesday/Wednesday flip the other way (+20.5/+44.0 DISC → −168.0/−167.5 audit) — both are EURUSD 17 BUY, §3e.

## 4. Pattern verdicts — what survives whole-DISC, what was a Jan-2021 artefact

| Pattern | Jan 2021 only | Whole DISC (Twelve) | Audit | Verdict |
|---|---|---|---|---|
| Thursday block | 0/7, −205.5 — looked like a rule | 7/24, −100.5 — still worst DISC weekday by net | 9/17, **+97.7 — best audit weekday** | **Artefact. Do not block Thursday.** It flips year to year (2021 0/7, 2022 5/8 +121.5). |
| Friday block | 2/7, −98.0 | 7/18, −34.0 — flat | 7/15, +117.1 | **Artefact. Do not block Friday.** |
| Week-1 block | −85.0 | 13/26, **+285.5 — best DISC week** | 6/10, **+152.7 — best audit week** | **Artefact, and the opposite is true. Do not block week 1.** |
| Mon+Tue only | +361.0 in Jan 2021 | Mon+Tue +823.5 vs Wed–Fri −127.5 in DISC | Mon+Tue +2.9 vs Wed–Fri −71.9 in audit (Tue −100.3) | **Artefact as a rule.** The DISC gap (+823.5 vs −127.5) collapses in audit; Tuesday is the worst audit weekday. |
| Wednesday worst | −10.5 (mild) | 8/21, **+7.0 — flat, not worst** | 3/18, **−286.7 — worst audit weekday by far** | **Audit-era pattern, NOT a DISC pattern.** A DISC-fitted Wednesday gate has nothing to fit on. See revised P3. |
| ISO week 5 worst | No picks in Jan 2021 | 0/2 settled, −65.0 (n=4) — too thin to fit | 4/16, **−206.6 — worst audit week** | **Survives cross-source, weakly.** Archive DISC wk5: 42 picks, 2 wins (4.76%), −1,125.0 — worst archive week by win %. But Twelve DISC support is 2 settled picks. See revised P4. |
| ISO week 2 worst | +15.0 in Jan 2021 | 9/29, +46.5 — middling | 5/17, −223.9 — worst audit week by net after wk5 | **Mixed.** Archive DISC wk2 is the worst archive week by net (−2,867.5, 4/103) and wk2 Mon/Tue/Thu are all 0/21. Not a Twelve DISC pattern; an archive + audit pattern. No proposal fitted on it. |
| EURUSD 17 BUY losing cell | 3/11, −75.5 | 10/28, **+85.5 — a DISC winner** | 7/27, **−260.0 — worst audit cell** | **Sign flip, not a DISC rule.** Demoting it is justified by audit + overall (17/55, −174.5), contradicted by DISC alone. See revised P2. |
| GBPCHF 11 BUY best cell | 5/10, +102.0 | 16/33, **+370.0** | 6/15, +46.5 | **Survives. Best cell in both eras.** |
| GBPUSD 13 BUY (t1) | 1/5, −42.5 (Jan 2021 was its bad month) | 6/11, +221.5 | 5/15, +35.5 | **Survives as second-best cell.** Jan 2021 was the exception. |
| Archive Monday worst | −195.0 in Jan 2021 | 2/80, **−2,360.0 — worst archive weekday, 0–1 wins every year 2017–2023** | (archive 2024–25: Mon 2/16, −280.0 — not worst there; Tue −585.0 is) | **Survives in the archive DISC only.** But the archive is all-ECE, so this is a fallback pattern, not a cell rule. No gate proposed on it. |

**Top 3 patterns that survive whole-DISC + audit:**
1. **ISO week 5 loses everywhere it can be measured** — archive DISC worst win % (4.76%), Twelve audit worst net (−206.6). (Twelve DISC n is too small to count as support.)
2. **GBPCHF 11 BUY t1 x3.0 is the best cell in both eras** (+370.0 DISC, +46.5 audit) and **EURUSD 17 BUY is the only cell that flips sign** (+85.5 DISC → −260.0 audit) — the two cells to build around / against.
3. **Week 1 wins in both eras** (+285.5 DISC, +152.7 audit) and **Thursday flips** (worst DISC weekday, best audit weekday) — the two facts that kill the Jan-2021 rules (week-1 block, Thursday block).

## 5. The LEARNED tables do not reproduce from the stored files — must be resolved before any new eq

The code comment (line ~2124) says `LEARNED_WIN` / `LEARNED_EXP` were fitted on "the settled CHECK picks of Jan 2021–2023 (185 picks, 75 wins, net +822.5)". Recomputed from the stored Twelve files:

| | Code comment | Stored Twelve files (2021–2023) |
|---|---|---|
| Picks | 185 | 120 delivered (112 settled) |
| Wins | 75 | 48 settled |
| Net | +822.5 | +696.0 |

Per-cell comparison (code `LEARNED_WIN` vs recomputed from stored DISC):

| Cell | Code WIN | Code EXP | Stored DISC win % | Stored DISC net |
|---|---|---|---|---|
| GBPUSD 13 BUY t1 x3.0 | 1.00 | +58.5 | 54.55% (6/11) | +221.5 |
| EURUSD 17 BUY t1 x2.0 | 0.60 | +19.03 | 35.71% (10/28) | +85.5 |
| GBPUSD 13 BUY t2 x3.0 | 0.60 | +32.4 | 28.57% (2/7) | +12.5 |
| EURGBP 13 SELL t0 x3.0 | 0.533 | −0.93 | 42.42% (14/33) | +6.5 |
| GBPCHF 11 BUY t1 x3.0 | 0.529 | +11.49 | 48.48% (16/33) | +370.0 |
| 13 other LEARNED cells (AUDUSD 17 BUY, GBPCAD 13/11 BUY, GBPJPY 11 BUY, EURJPY 17 BUY, EURNZD 13/11 SELL, USDCAD 13 SELL, GBPUSD 17 BUY ×2, CADCHF 17 SELL, GBPCHF 13 BUY, GBPJPY 13 BUY) | 0.00–0.47 | −32.5 to +13.4 | **never fired in stored Twelve DISC** | — |

13 of the 18 LEARNED cells never fired once in the stored Twelve DISC files, and the 5 that did fire all have different win rates from the code. The in-code gate therefore admits cells on the basis of a walk that is **not in the repo** — possibly an unblocked / pre-fix walk, a walk including second picks, or a different settlement run. (Note the code comment also says "every SELL cell lost in 2021–2023" — in the stored files the only SELL cell, EURGBP, is +6.5 net, 42.42% win. That claim also does not reproduce.)

Consequences:
- P1's mechanics still hold (tercile −1 keys are absent from `LEARNED_WIN`, so they read 0.0 and fail the ≥0.5 gate) — but the gate's cell values are unverifiable, so P1 must be verified live, not assumed.
- A refit of `LEARNED_WIN` from the stored DISC files would admit **only 1 of the 5 firing cells** at the ≥0.5 threshold (GBPUSD 13 BUY t1, 54.55%; GBPCHF 48.48%, EURGBP 42.42%, EURUSD 35.71%, GBPUSD t2 28.57% all fail). Applied in-sample to DISC that keeps 12 picks, 6 wins, +221.5 of the +696.0; applied to audit it keeps GBPUSD t1 only, +35.5 of −68.9. That is a much stricter gate than the code's current one — do not apply it without first resolving which walk the code's tables came from.
- Any new `WEEKDAY_WIN` / `ISOWEEK_WIN` table fitted on the stored files would sit next to a `LEARNED_WIN` fitted on a different walk. Refit both from the same source (new P6) or the tables will disagree with each other.

## 6. Revised proposals — P1–P5 revisited, plus new P6–P7

Nothing below has been edited into any repo file. Whole-DISC effects are computed on the stored files (in-sample for DISC, out-of-sample for audit) — they are what the rule *would have done*, not a re-walk: a real re-walk can change later picks because the fill state changes after each blocked pick.

### P1 (revised) — Hard-block tercile −1 / ECE picks — SURVIVES, strongest proposal
- **Whole-DISC effect:** blocks all 421 archive DISC picks (31 wins, **−9,962.5 → 0 picks, 0.0 net**); Twelve DISC unchanged (0 ECE picks). Audit: blocks all 89 archive picks (−2,052.5 → 0). Whole archive 2016–2025: 510 picks, −12,015.0 → 0.
- **Change from Jan-2021 version:** the effect is 8× larger than the Jan-2021 figure (−1,300.0) and it holds in **every** year — there is no year in which an ECE pick was needed. The 2016 near-breakeven (−30.0 on 16 TP wins) is the only year where blocking ECE "costs" anything, and it costs 16 wins against 44 losses.
- **Risk (unchanged):** a feed break now looks like "no signal" instead of a visible loss. Mitigate with a loud DATA ERROR alert when >50% of symbols are tercile −1 at a slot.
- **New caveat from §5:** the learned gate that partly implements this today is built on unverifiable tables — verify the gate is live in the walk path before treating P1 as done.

### P2 (revised) — Demote EURUSD 17 BUY t1 x2.0 (cell 12721) — SURVIVES ONLY AS AN AUDIT RULE, NOT A DISC RULE
- **Whole-DISC effect:** dropping it in DISC **removes +85.5** (Twelve DISC +696.0 → +610.5; win rate 42.86% → 45.24%). Dropping it in audit **adds +260.0** (Twelve audit −68.9 → **+191.1**; win rate 39.77% → 45.90%). Over 2021–2026 it removes the only net-losing cell (60 picks, 17/55, −174.5 → total +627.1 → +801.6).
- **Change from Jan-2021 version:** the Jan-2021 case for dropping it (3/11, −75.5) is reversed in DISC. Do not justify the demotion from DISC. Justify it from the audit flip + the overall total, and apply it in the softer form: **second-pick-only / agreement-only**, never first pick — so the 17:00 hour is not emptied outright and the cell can still fire when both nominators agree. (Agreement status is not recorded in the stored files, so the exact agree-only effect cannot be computed here — it needs a re-walk.)
- **Risk (unchanged, stronger now):** DISC says this cell is a winner with large wins; the audit may be the noisy sample. Also it is the only 17:00 cell that ever fires.

### P3 (revised) — Wednesday gate — DOES NOT SURVIVE AS A DISC RULE; DEMOTED TO AN AUDIT-ERA FLAG
- **Whole-DISC effect:** blocking Wednesday in DISC Twelve removes 21 picks, 8 wins, **+7.0** (net +696.0 → +689.0) — it removes a flat day and slightly *lowers* the total. Blocking Wednesday in audit removes 19 picks, 3 wins, **−286.7** (net −68.9 → **+217.8**).
- **Change from Jan-2021 version:** the earlier "Wednesday worst weekday (11/39, −279.7 over 2021–2026)" was an audit-driven number. In DISC, Wednesday is flat (+7.0) and Tuesday is the best day (+421.5); in audit, Tuesday is the worst day (−100.3). A DISC-fitted Wednesday gate has nothing to fit on.
- **Revised form:** do **not** add a Wednesday gate. Instead log Wednesday as an audit-era regime flag and test it on the Feb–Dec cycles first (do their Wednesdays lose in audit too?). If it is January-only and audit-only, it is a regime break, not an equation.

### P4 (revised) — ISO week 5 gate — SURVIVES, WEAKENED; FITTED ON ARCHIVE + AUDIT, NOT ON TWELVE DISC
- **Whole-DISC effect:** blocking week 5 in Twelve DISC removes 4 picks, 0 wins, −65.0 (net +696.0 → +761.0) — but that is 2 settled picks, not evidence. Blocking week 5 in audit removes 21 picks, 4 wins, −206.6 (net −68.9 → **+137.7**). Blocking week 5 in archive DISC removes 42 picks, 2 wins, −1,125.0.
- **Change from Jan-2021 version:** Jan 2021 had no week-5 picks, so the proposal was audit-only even then. Whole-DISC adds the archive as second support (worst archive week by win %, 4.76%) but Twelve DISC still cannot support it.
- **Revised form:** agree-only gate in ISO week 5 (both nominators + `LEARNED_WIN ≥ 0.5`), same as before, but state the evidence honestly: archive + audit, not Twelve DISC. Week 5 is at most 9 slots/year (29–31 Jan), so the cost of the gate is small either way.

### P5 (revised) — New learned week/day tables (`WEEKDAY_WIN` / `ISOWEEK_WIN`) — SURVIVES AS RESEARCH TABLES, NOT AS A GATE; ONLY ONE ENTRY IS ROBUST
Fitted on Twelve DISC (120 picks), n ≥ 3 floor, validated on audit (93 picks). Full tables:

**Cell × weekday, DISC n ≥ 3, win < 50%** (would-be blocks) — audit same key in brackets:

| Cell × day | DISC (settled, wins, net) | Audit (settled, wins, net) | Holds? |
|---|---|---|---|
| EURGBP 13 SELL × Thu | 7, 1, −122.5 | 8, 6, **+123.7** | **No — biggest flip** |
| EURGBP 13 SELL × Wed | 6, 2, −70.0 | 4, 1, −33.7 | **Yes (loses both)** |
| EURUSD 17 BUY × Fri | 3, 0, −97.5 | 4, 2, +110.0 | No — flips |
| EURUSD 17 BUY × Mon | 10, 4, +58.5 | 2, 0, −65.0 | No — flips (net was + in DISC) |
| EURUSD 17 BUY × Thu | 7, 3, +60.0 | 4, 2, +30.5 | No (wins both, net + both) |
| EURUSD 17 BUY × Tue | 4, 1, +20.5 | 10, 2, **−168.0** | Win % holds (<50% both); net flips |
| GBPCHF 11 BUY × Thu | 7, 2, +12.5 | 3, 1, +8.5 | Weakly (both <50%, both net +) |
| GBPCHF 11 BUY × Wed | 7, 3, +43.0 | 3, 0, −75.5 | Win % holds; net flips |
| GBPUSD 13 BUY t1 × Fri | 3, 1, +22.5 | 4, 0, −130.0 | Win % holds; net flips |
| GBPUSD 13 BUY t1 × Wed | 3, 1, +22.5 | 4, 1, −10.0 | **Yes (loses both, net flips to −)** |
| GBPUSD 13 BUY t2 × Mon | 3, 1, +22.5 | 1, 0, −32.5 | Weakly (audit n=1) |

**Cell × weekday, DISC n ≥ 3, win ≥ 50%** (would-be keeps): EURGBP Fri 3/6 (+6.0 → audit 3/4, +46.6, holds), EURGBP Mon 4/7 (+134.0 → 2/4, −26.8, flips on net), EURGBP Tue 4/7 (+59.0 → 4/9, −55.8, flips on net), EURUSD Wed 2/4 (+44.0 → 1/7, −167.5, flips), GBPCHF Fri 3/6 (+35.0 → 1/2, +3.0, holds), GBPCHF Mon 4/7 (+219.5 → 2/4, +42.0, holds), GBPCHF Tue 4/6 (+60.0 → 2/3, +68.5, holds), GBPUSD t1 Tue 3/3 (+194.5 → 1/2, +55.0, holds).

**Cell × ISO week, DISC n ≥ 3, win < 50%:** EURGBP wk1 4/9 (−6.5 → audit 4/4, +107.7, flips), EURGBP wk2 3/7 (+114.0 → 1/7, −139.4, flips), EURGBP wk3 3/8 (−51.0 → 4/8, −17.0, holds weakly), EURUSD wk2 2/9 (−40.5 → 2/4, −52.5, holds), EURUSD wk3 2/7 (+20.5 → 2/5, +17.5, holds weakly), EURUSD wk4 3/7 (+21.5 → 2/9, −52.5, flips on net), GBPCHF wk1 3/7 (+83.5 → 0/1, −32.5, audit n=1), GBPCHF wk2 4/9 (+103.0 → 0/1, −32.5, audit n=1), GBPCHF wk3 4/10 (+57.0 → 4/6, +219.0, flips), GBPUSD t1 wk4 1/4 (−10.0 → 1/4, −10.0, **identical — holds exactly**), GBPUSD t2 wk1 1/3 (+22.5 → no audit picks).
**Cell × ISO week, DISC n ≥ 3, win ≥ 50%:** EURGBP wk4 4/7 (+15.0 → 5/7, +80.9, holds), EURUSD wk1 3/5 (+84.0 → 1/4, −10.0, flips), GBPCHF wk4 5/7 (+126.5 → 1/3, −51.5, flips), GBPUSD t1 wk3 3/3 (+194.5 → 0/2, −65.0, flips).

**Reading:** of 11 would-be block entries, only **EURGBP 13 SELL × Wednesday** is losing (win < 50% **and** net < 0) in both eras. Several more hold on win rate alone but had **positive** DISC net (EURUSD Tue +20.5, GBPUSD Fri +22.5, GBPUSD Wed +22.5) — a win-rate-only gate would have removed positive DISC net, so the gate must use expectancy (mean net), not win rate alone. Of the would-be keeps, GBPCHF Mon/Tue and EURGBP Fri hold; the rest flip.
- **Revised form:** build the tables, fit them on DISC, but ship them **log-only** (record what they would have blocked, do not block) until more memory exists. A gate that fires needs n ≥ 5 **and** audit agreement **and** negative expectancy in both eras — on current data that admits exactly one entry (EURGBP Wed). That is too thin to call a system.
- **Change from Jan-2021 version:** the Jan-2021 P5 would have blocked Thursday picks on the basis of Jan 2021 alone. Whole-DISC + audit kills that: EURGBP Thu is the single biggest flip in the whole analysis (−122.5 → +123.7).

### P6 (NEW, highest priority after P1) — Refit `LEARNED_WIN` / `LEARNED_EXP` from the stored files and reconcile with the code
- **What:** recompute both tables from the stored Twelve DISC files (120 picks, values in §5) and find the walk the code's tables (185 picks) came from — check for an unfiled build, a pre-fix walk, or second picks. Until this is resolved, no new learned table can be trusted, because the existing gate's numbers cannot be reproduced.
- **Effect if the refit is applied as-is:** the ≥0.5 gate would admit only GBPUSD 13 BUY t1 (54.55%) of the 5 firing cells — DISC kept net +221.5 of +696.0, audit kept net +35.5 of −68.9 (in-sample for DISC; do not apply before the reconciliation).
- **Risk:** the code's 185-pick walk may be the *right* one (e.g. a fuller walk the stored files don't capture) and the stored files the incomplete set. Replacing the tables on stored-file evidence alone could make the gate worse. Resolve first, replace second.

### P7 (NEW) — Build Twelve memory for Jan 2016–2020 — the "create more memory" step
- **What:** run `build_memory(month=1, year=YYYY)` for 2016–2020 (the 5 DISC years with archive files but no Twelve files). That is the missing half of the discovery era: Twelve DISC would grow from 120 picks / 5 cells to roughly 200+ picks, and cell×weekday entries would reach n ≥ 5.
- **Why it matters for the eq work:** every table in P5 is starved — 5 cells × 5 weekdays × 5 weeks on 120 picks leaves most entries at n=2–4. No week/day eq can be fitted honestly until this memory exists. It also tests whether the 2016 archive outlier (16 TP wins) was a data artefact or a real year.
- **Needs:** Twelve Data API keys (9-key pool, Streamlit Secrets) — not available in this environment; a re-walk also needs the current code, not the stored files. This is a job for the app environment, not a stored-data analysis.

### Explicitly NOT proposed (whole-DISC verdicts)
- **Thursday block, Friday block, week-1 block, Mon+Tue-only** — all fail whole-DISC and/or audit (§4). Thursday and week-1 fail in the strongest possible way (best in audit).
- **Dropping GBPUSD 13 BUY** — Jan 2021 was its bad month (1/7, −107.5); DISC +221.5, audit +35.5, total +257.0. Keep.
- **Dropping GBPCHF 11 BUY or EURGBP 13 SELL** — best / neutral cells in both eras.
- **A Wednesday gate fitted on DISC** — there is nothing to fit on in DISC (see revised P3).

## 7. Data gaps and verification status

- **G1 — No Twelve memory for Jan 2016–2020.** The archive covers them, Twelve does not. Half the discovery era has no cell data at all. This is the gap P7 closes.
- **G2 — Jan 2026 Twelve file is partial:** 20 delivered picks on 63 processed slots (2021–2025 have 32–43 picks on 57–66 slots). It is used here as audit only, with that caveat.
- **G3 — Archive years have different processed-slot counts** (60 in 2016, 66 in 2017–2020/2023–2025, 51–58 picks in 2018/2020/2022) — the archive walk skipped slots in some years; the reason (data holes vs calendar) was not established here.
- **Verification:** only the two Jan 2021 files were verified against live GitHub in ROUND_JAN2021 (Twelve 62,476 bytes, blob SHA `e3caf700…` matches; archive 22,344 bytes, spot-check matches). **The 2016–2020, 2022–2025 archive files and the 2022–2026 Twelve files used here were NOT re-verified against live GitHub in this analysis.** They come from the partial local clone at `~/workspace/repos/StockSystem/` (see STUDY.md caveat). If any of those files differ from live GitHub, the per-year numbers change — the totals most at risk are the 2016 outlier (16 wins) and the 2022/2023 Twelve years.
- **No repo file was edited. No live API was called. No live ledger was written.** All analysis used stored files in `/tmp/eqdisc/`.

## 8. What "run the whole cycle" means now

Whole cycle = January, cycle60k, **all discovery years 2016–2023** (archive) + 2021–2023 (Twelve), validated on audit 2024–2026. That is what this report did on stored data. A live whole-cycle re-walk with revised equations would be: refit tables (P6) → apply approved gates (P1, P2-agree-only, P4) in a branch → `build_memory(month=1, year)` for 2016–2026 on throwaway state files (P7 first, so the new tables have data to fit on) → compare new memory files against the stored ones pick-for-pick → only then consider the other 11 monthly cycles. It needs Twelve keys and the app environment; it cannot be done from stored files alone.
