# HANDOVER — ALL 36 CYCLES (72 SPECS) + PROCESS — Dec 6, 2026

**What this file is:** the latest best cycles for all 36 slots of StockSystem (ADX Quant Pro),
2 specs per slot = 72 specs total — best-by-UNSEEN and best-by-DISC — each with its FULL
memory (spec: compA/compB/wA/third) and trade design (rule), plus its rates and source file.
It also records HOW the work is done (phases, batches, rounds, cycle process, speed rules)
so that pulling this one file lets another Muse do the same work automatically, all at once,
on the latest data. **This file replaces NOTHING.** It is a store, not an install.
Installing any cycle into the live app is always a separate order.

**Repo:** dalakrue/StockSystem (main). **App:** ADX Quant Pro, Streamlit Python 3.12.
**Study:** `~/workspace/stock-system/STUDY.md`. **Phase workdirs:** `~/workspace/dec_twelve/precheck70/`.
**All numbers are PROXY, validated 0.00pp**, until the 17-test validation battery runs.

## 0. HOW TO USE THIS FILE (other Muse: read this first)

1. **To install a cycle:** take its spec JSON from §7, follow the Dec 5 install pattern
   (combined cycles in `core/cycle*`, MONTH_SYSTEMS routing, tables in `core/*_tables.json`).
   Build the cycle file + memory tables + trade design, verify locally (walk must reproduce
   the filed UNSEEN/DISC numbers bit-for-bit), check open-trade migration, then push to main
   one month at a time. Never install a best-by-DISC spec with UNSEEN under 50% — those are
   overfit, diagnostic only. Never install without the user's separate order naming the slots.
2. **To continue phases:** follow §1 (phase shape), §2 (batch split), §3 (round process).
   Bases = the best-by-UNSEEN specs in §7 (or the newer bests if a later phase filed them).
3. **To run the cycle process fast:** follow §3's speed rules (parallel programmes, cached
   stored M5, zero live Twelve credits, 2-minute round cap, build memory+trade design FIRST).
4. **Never break the laws in §4**, no matter what a batch or round shows.

## 1. PHASE SHAPE (the unit of work)

- One phase = 8 BATCHES of memory + trade design FIRST, then PROGRAMMES × 30 ROUNDS.
  Full chain: 12 programmes (one per month) × 30 rounds. Dec-only push: 3 programmes
  (94u/94w/94x) × 30 rounds. Programmes run IN PARALLEL. One round ≤ 2 minutes.
- Phases run ONE AFTER ANOTHER. Each phase's BASE = the previous phase's bests.
- BASE RULE (70% DISC): if a slot's base has DISC win% below 70%, use the OLD cycle
  (the pre-previous best) as the base instead. Flag slots where BOTH are under 70% DISC.
- SPEED RULE: if any cycle reaches UNSEEN >70% AND DISC >80%, STOP all work on that cycle
  at once and use the freed capacity on the other cycles. Check after every batch grade
  and every round. (Dec push: same rule per sub-cycle.)
- FIELDING RULE: field a spec only if its UNSEEN win% is equal-or-better than the base
  (Dec: grade on DISC, also report last-5-year 2021–2025 win% for every Dec best).
- Single-step mutations + design specs ONLY. Multi-step / chained mutations need the user's order.
- Stored data ONLY. ZERO live Twelve Data credits. Never download M15/H1 (M5 only, §5).
- File everything under `dec-push/phase-N/` or `phase12<X>/` (batches, programme dirs,
  `PHASE12<X>_FINAL.md`). Report each phase final the moment it lands.

## 2. BATCH SPLIT (8 batches per phase — Liam, Dec 6, 7:53 AM)

- **Batches 1–4: as many DIFFERENT patterns as possible.** Maximum variety — different
  memory patterns (entry-price, settlement, TP/SL, bar bases, fill/re-deal rules, by
  year/week/symbol) and different trade designs (new eq, filters, re-deal, exit rules).
  Not variations of one idea. New bases, new eq families, new filters, new combinations.
- **Batches 5–8: LOSS-CLUSTER patterns only — 1-factor, 2-factor and 3-factor.** Mine loss
  clusters (time × weekday × week-of-month × ISO week × symbol × direction × check time)
  in the UNSEEN era (2023–2025) AND the DISC era (2020–2022), build refuse / re-deal /
  flip / filter rules for those cells as real candidates, graded on BOTH eras.
- **Phases 12h, 12i, 12j only:** batches 5–8 use CREATIVE 1-factor and 2-factor loss
  clusters only (no 3-factor for those three phases). Full workload, Dec only, priority.
- Dec push target (per sub-cycle): UNSEEN ≥70% AND DISC ≥80%. 11-month target: UNSEEN ≥70%.

## 3. ROUND PROCESS + CYCLE PROCESS, FAST

- **Round:** one family of candidates → grade each on DISC (2020–2022), AUDIT (2024–2025),
  UNSEEN (2023–2025, honest out-of-sample) → verify by re-walking the best → field if it
  beats the bar → file the round JSON + update the programme summary. Verification is part
  of the process, never skipped, never expanded. Rounds run back-to-back, no idle waiting.
- **Cycle process (per slot):** score engine walks the slot's history day by day, one pick
  per day at the slot's check time, with the hard 2-day replay step (if the same symbol +
  direction was given today or yesterday, the final signal switches to second-best).
  Open-trade lock: one open trade per sub-cycle, released at the trade's true exit epoch.
- **Fast:** programmes in parallel; data from stored M5 (cache / Git) only; tables cached;
  batch builds before rounds (sequence + speed rule); 2-minute round cap; no extra
  studies/reports/questions inside a round. Expected: a full 12-programme phase in ~1.5–2.5h.
- **Combined main cycles:** one per month from the 3 best per-slot cycles (one per check
  time), COMBINED not mixed — each sub-cycle keeps its own memory tables, trade design,
  walk ledger and open-trade lock. MONTH_SYSTEMS[1..12] routes hour → sub-cycle; the hour
  guard works at combined level. (WARNING: cycle94u's own step() has NO hour guard — never
  call it directly at 13:00/14:00 UTC.)
- **Validation (post-12j, separate order):** qualify cycles with BOTH UNSEEN and DISC >70%
  (per slot pick highest UNSEEN; Dec instead: combined DISC of 3 sub-cycles >80%, no UNSEEN
  test). Run the 17-TEST battery (16 lowered tests + live forward test: forward win% ≥50%
  AND net >0 on ≥20 live slots; forward test is PENDING until the cycle runs live — never
  fake it from stored data). Then phase 12k: build memory/trade design focused on the FAILED
  tests of validated cycles, 12 programmes, Dec first. If zero cycles qualify, report plainly
  and do NOT start 12k.

## 4. STANDING LAWS (never break, no matter what)

- SCORE ENGINE IS CORE: score all 56 (symbol, direction) candidates at every slot,
  best-scoring enters, every slot produces an entry. NO threshold, NO entry-condition
  function, NO minimum score / win-rate gate, NO fill in the core. (Under COMMAND v2
  per-slot work, NO SIGNAL is allowed for non-own / missing-data slots; 3 picks/day is
  satisfied ACROSS the three programmes.)
- TP/SL: fixed TP90 / SL30, RR 1:3, ALWAYS. TP must equal 3×SL. No per-symbol maps,
  rungs or ladders. Any other TP/SL result is diagnostic only, never fielded/installed.
- EXITS: TP hit, SL hit, or 48h after entry ONLY. NO trailing exits, NO lock exits, ever.
- PRECHECK: separate READ-ONLY step (calc at check−11 min, delivery ~check−5 min, entry at
  check time, TP/SL from check-time price). Precheck never writes memory. No batch, round
  or cycle may change precheck.
- M5 ONLY: NEVER download M15 and H1. Combine from M5 only (M15 = 3×M5, H1 = 12×M5).
- SAVE EVERY DOWNLOAD TO FILE IMMEDIATELY, in parallel with the download. Never RAM-only.
- REUSE GIT BEFORE LIVE API. No live Twelve API without the user's permission (daily
  precheck crons excepted: keys 10–15, M5 only). LOW-USAGE STOP (2026-11-14) still in
  force except daily prechecks.
- 28-SYMBOL UNIVERSE, NO XAUUSD. 28/28 symbol gate per check — anything less is DATA ERROR.
- NEVER REDUCE ENTRIES PER DAY. Improve win rate only without reducing entries/day.
- NEVER use 2026 data in research. DISC 2016–2023, AUDIT 2024–2025, UNSEEN 2023–2025.
- Times: Yangon, AM/PM only, in every reply. Every reply carries a future min–max finish
  range for ALL work, Yangon AM/PM.

## 5. CURRENT STATE (Dec 6, 2026, ~12:15 PM Yangon)

- Phases 12c, 12d, 12e, 12f DONE. Dec push phases 1–12 done, phase-13 running.
  11-month chain 12g PARKED (PARKED_12G.md). Main rounds STOPPED at R237 (0 adopted in
  R201–R237; micro-probe space spent) — awaiting Liam's ruling: Job 9 vs STOP.
- NO cycle over 70% UNSEEN anywhere. Best UNSEEN: Jul 6:30 PM 68.66%.
- Dec push bests (operative bases): 94u 65.08%/70.59%, 94w 57.14%/58.82%,
  94x 57.14%/83.82%. Combined Dec: UNSEEN 59.79% (113/189), DISC 71.08% (145/204)
  on operative bases; 98.04% combined DISC is IN-SAMPLE ONLY.
- 9 slots pass UNSEEN >60% AND DISC ≥70% (§6, marked ★) — NONE is in the app yet;
  installing them is a separate Dec 6 order (running separately from this file).
- Phase 12b programmes still incomplete (16 round files). Settlement wiring staged on
  branch settle-wire-dec3, NOT pushed — needs push approval + Streamlit reboot.

## 6. RATES — ALL 36 SLOTS

Best-U = highest UNSEEN candidate. Best-D = highest DISC candidate. 2nd = highest UNSEEN
among candidates with DISC ≥70%. ★ = passes UNSEEN >60% AND DISC ≥70% (9 slots).
Best-D with UNSEEN under 50% is OVERFIT — diagnostic only, never install.

| Slot | Installed | Best-U UNSEEN / DISC | Best-D DISC / UNSEEN | 2nd UNSEEN / DISC |
|---|---|---|---|---|
| Jan 5:30 PM ★ | r89c09 | 62.12% / 73.81% | 100.00% / 40.91% | 62.12% / 73.81% |
| Jan 7:30 PM | r23c00 | 54.55% / 76.19% | 100.00% / 40.91% | 54.55% / 76.19% |
| Jan 11:30 PM | r36c06 | 62.12% / 69.05% | 95.24% / 40.91% | 62.12% / 71.43% |
| Feb 5:30 PM | r4c08 | 59.02% / 57.50% | 92.50% / 40.98% | 55.74% / 70.00% |
| Feb 7:30 PM ★ | r11c00 | 62.30% / 70.00% | 100.00% / 29.51% | 62.30% / 70.00% |
| Feb 10:30 PM ★ | r22c00 | 60.66% / 82.50% | 100.00% / 36.07% | 60.66% / 82.50% |
| Mar 5:30 PM | r135c02 | 60.00% / 89.09% | 96.36% / 38.46% | 60.00% / 89.09% |
| Mar 10:30 PM | r4c02 | 55.38% / 58.18% | 100.00% / 35.38% | 47.69% / 70.91% |
| Mar 11:30 PM | r21c08 | 49.23% / 61.82% | 94.55% / 27.69% | 44.62% / 74.55% |
| Apr 10:30 PM | r65c09 | 57.81% / 63.08% | 96.92% / 32.81% | 56.25% / 83.08% |
| Apr 11:30 PM | r23c01 | 53.12% / 63.08% | 95.38% / 34.38% | 51.56% / 70.77% |
| Apr 12:30 AM | r19c01 | 62.50% / 58.46% | 96.92% / 40.62% | 57.81% / 70.77% |
| May 6:30 AM | r170c07_B06 | 52.73% / 56.00% | 94.00% / 32.73% | 32.73% / 92.00% |
| May 10:30 PM | r24c11 | 60.29% / 57.81% | 93.75% / 36.76% | 52.94% / 71.88% |
| May 12:30 AM | r7c08 | 55.88% / 51.56% | 98.44% / 29.41% | 44.12% / 82.81% |
| Jun 7:30 AM | r70c07 | 62.00% / 60.38% | 92.45% / 34.00% | 60.00% / 71.70% |
| Jun 9:30 PM | r2c08 | 55.56% / 62.12% | 93.94% / 41.27% | 52.38% / 72.73% |
| Jun 12:30 AM | r19c07 | 57.14% / 71.21% | 96.97% / 42.86% | 57.14% / 71.21% |
| Jul 9:30 PM | r1_Ks10 | 61.19% / 57.58% | 100.00% / 46.27% | 59.70% / 93.94% |
| Jul 11:30 PM | r10c02 | 59.70% / 59.09% | 93.94% / 40.30% | 55.22% / 71.21% |
| Jul 6:30 PM | r67c09 | 68.66% / 56.06% | 77.27% / 44.78% | 56.72% / 71.21% |
| Aug 7:30 AM | r19c04 | 59.26% / 94.12% | 100.00% / 38.89% | 59.26% / 94.12% |
| Aug 10:30 PM ★ | r6c06 | 65.15% / 77.27% | 98.48% / 42.42% | 65.15% / 77.27% |
| Aug 11:30 PM | r82c10 | 59.09% / 54.55% | 89.39% / 36.36% | 45.45% / 72.73% |
| Sep 7:30 AM | r14c10 | 54.00% / 56.60% | 100.00% / 36.00% | 54.00% / 71.70% |
| Sep 5:30 PM | r1_ssp_only (known-losing) | 54.69% / 36.36% | 98.48% / 32.81% | 50.00% / 75.76% |
| Sep 12:30 AM ★ | r46c05 | 60.94% / 80.00% | 100.00% / 42.19% | 60.94% / 80.00% |
| Oct 9:30 PM ★ | r77c06 | 61.76% / 79.69% | 98.44% / 36.76% | 61.76% / 79.69% |
| Oct 11:30 PM | r75c06 | 55.88% / 60.94% | 96.88% / 39.71% | 52.94% / 75.00% |
| Oct 12:30 AM | r48c10 | 63.24% / 43.75% | 71.88% / 27.94% | 32.35% / 70.31% |
| Nov 7:30 PM ★ | r169c05 | 63.49% / 71.88% | 89.06% / 34.92% | 63.49% / 71.88% |
| Nov 9:30 PM ★ | r16c09 | 63.49% / 86.15% | 100.00% / 34.92% | 63.49% / 86.15% |
| Nov 11:30 PM | r8c03 | 58.73% / 73.85% | 96.92% / 41.27% | 58.73% / 73.85% |
| Dec 5:30 PM (94u) ★ | s191_c10 | 65.08% / 70.59% | 100.00% / 39.68% | 58.73% / 72.06% |
| Dec 7:30 PM (94w) | u39_c11 | 55.56% / 61.76% | 95.59% / 38.10% | 52.38% / 76.47% |
| Dec 8:30 PM (94x) | v39_c02 | 58.73% / 82.35% | 100.00% / 44.44% | 58.73% / 82.35% |

## 7. THE 72 SPECS — FULL MEMORY + TRADE DESIGN

Each entry: name, spec (memory: compA / compB / wA / third), rule (trade design),
grade (disc + unseen win% / n / wins / net), source file. `spec` null means the entry is
a bar/best carried from a summary (spec lives in the source round file — see `source`).
Verify any spec by re-walking it on stored bars before installing.

### Jan 5:30 PM — jan11 (installed: r89c09)

#### BEST-BY-UNSEEN: 12d_r7_12d_D7_flip-wday_domband-3-1

```json
{
 "name": "12d_r7_12d_D7_flip-wday_domband-3-1",
 "spec": {
  "name": "12d_r4_12d_D4_wA0.45",
  "compA": {
   "kind": "board",
   "K": 2.5,
   "levels": [
    "side",
    "ss",
    "ss_posq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 5.0625,
   "levels": [
    "side",
    "ss",
    "ss_posq"
   ]
  },
  "wA": 0.45,
  "third": {
   "kind": "pos",
   "weight": 0.15000000000000002
  },
  "veto": {
   "level": "ss_wday",
   "mode": "boost",
   "thr": 5.0,
   "delta": 0.05
  },
  "mutation": "12d-D4:wA 0.55->0.45 from 12d_r3c08_D10_veto2-ss_wday",
  "blend": "min",
  "veto2": {
   "level": "ss_wday",
   "mode": "veto",
   "thr": 0.0
  }
 },
 "rule": {
  "family": "wday_domband",
  "cells": [
   [
    3,
    1
   ]
  ],
  "action": "flip",
  "name": "12d_D7_flip-wday_domband-3-1"
 },
 "unseen": {
  "win_pct": 62.1212,
  "n": 66,
  "wins": 41,
  "net": 902.5999
 },
 "disc": {
  "win_pct": 73.8095,
  "n": 42,
  "wins": 31,
  "net": 1277.4991
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/jan/jan11/PHASE12D_R7.json"
}
```

#### BEST-BY-DISC: 12c_r10c03_D13_ctx-A-posq_wday

```json
{
 "name": "12c_r10c03_D13_ctx-A-posq_wday",
 "spec": {
  "name": "12c_r10c03_D13_ctx-A-posq_wday",
  "compA": {
   "kind": "board",
   "K": 2.1599999999999997,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 5.0625,
   "levels": [
    "side",
    "ss",
    "ss_posq"
   ]
  },
  "wA": 0.7000000000000001,
  "third": {
   "kind": "pos",
   "weight": 0.15000000000000002
  },
  "veto": {
   "level": "ss_wday",
   "mode": "veto",
   "thr": 0.0
  },
  "mutation": "D13:ctx-A-posq_wday from r97c09_child"
 },
 "rule": null,
 "unseen": {
  "win_pct": 40.9091,
  "n": 66,
  "wins": 27,
  "net": -90.9491
 },
 "disc": {
  "win_pct": 100.0,
  "n": 42,
  "wins": 42,
  "net": 2138.9984
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12c/jan/jan11/PHASE12C_R10.json"
}
```

### Jan 7:30 PM — jan13 (installed: r23c00)

#### BEST-BY-UNSEEN: 12f_r3c08_D12_K-A2.5

```json
{
 "name": "12f_r3c08_D12_K-A2.5",
 "spec": {
  "name": "12f_r3c08_D12_K-A2.5",
  "compA": {
   "kind": "board",
   "K": 2.5,
   "levels": [
    "side",
    "ss",
    "ss_trq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 5.0,
   "levels": [
    "side",
    "ss",
    "ss_posq"
   ]
  },
  "wA": 0.4,
  "third": {
   "kind": "pos",
   "weight": 0.2
  },
  "mutation": "D12:K-A2.5 from 12f_F7_K-B5"
 },
 "rule": {
  "family": "dir_trq_wday",
  "cells": [
   [
    0,
    0,
    1
   ]
  ],
  "action": "flip",
  "name": "12c_C3_flip-dir_trq_wday-SELL-0-1"
 },
 "unseen": {
  "win_pct": 54.5455,
  "n": 66,
  "wins": 36,
  "net": 1144.8519
 },
 "disc": {
  "win_pct": 76.1905,
  "n": 42,
  "wins": 32,
  "net": 1347.5014
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12f/jan/jan13/PHASE12F_R3.json"
}
```

#### BEST-BY-DISC: 12c_r15c08_D11_third-mom0.05

```json
{
 "name": "12c_r15c08_D11_third-mom0.05",
 "spec": {
  "name": "12c_r15c08_D11_third-mom0.05",
  "compA": {
   "kind": "board",
   "K": 1.5,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "compB": null,
  "wA": 1.0,
  "third": {
   "kind": "mom",
   "weight": 0.05
  },
  "mutation": "D11:third-mom0.05 from 12c_r14c01_D14_solo-A"
 },
 "rule": null,
 "unseen": {
  "win_pct": 40.9091,
  "n": 66,
  "wins": 27,
  "net": 216.8504
 },
 "disc": {
  "win_pct": 100.0,
  "n": 42,
  "wins": 42,
  "net": 1624.0011
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12c/jan/jan13/PHASE12C_R15.json"
}
```

### Jan 11:30 PM — jan17 (installed: r36c06)

#### BEST-BY-UNSEEN: 12c_C3_flip-sym_dir_wday-EURCHF-SELL-1

```json
{
 "name": "12c_C3_flip-sym_dir_wday-EURCHF-SELL-1",
 "spec": {
  "name": "12c_r1c04_D12_K-A20",
  "compA": {
   "kind": "board",
   "K": 20.0,
   "levels": [
    "side",
    "ss",
    "ss_wday"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 7.890380859375,
   "levels": [
    "side",
    "ss",
    "ss_trq"
   ]
  },
  "wA": 0.7000000000000001,
  "third": {
   "kind": "none",
   "weight": 0.0
  },
  "mutation": "D12:K-A20 from r43c01_child"
 },
 "rule": {
  "family": "sym_dir_wday",
  "cells": [
   [
    10,
    0,
    1
   ]
  ],
  "action": "flip",
  "name": "12c_C3_flip-sym_dir_wday-EURCHF-SELL-1"
 },
 "unseen": {
  "win_pct": 62.1212,
  "n": 66,
  "wins": 41,
  "net": 1171.4998
 },
 "disc": {
  "win_pct": 69.0476,
  "n": 42,
  "wins": 29,
  "net": 833.5016
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12c/jan/jan17/PHASE12C_R3.json"
}
```

#### BEST-BY-DISC: 12d_r23c07_D13_ctx-B-posq_wday

```json
{
 "name": "12d_r23c07_D13_ctx-B-posq_wday",
 "spec": {
  "name": "12d_r23c07_D13_ctx-B-posq_wday",
  "compA": {
   "kind": "board",
   "K": 1.5,
   "levels": [
    "side",
    "ss",
    "ss_wday"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 2.5,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "wA": 0.7000000000000001,
  "third": {
   "kind": "none",
   "weight": 0.0
  },
  "mutation": "D13:ctx-B-posq_wday from 12d_r16c06_D12_K-A1.5"
 },
 "rule": {
  "family": "sym_dir_wday_isoband",
  "cells": [
   [
    10,
    0,
    1,
    0
   ]
  ],
  "action": "flip",
  "name": "12d_D3_flip-sym_dir_wday_isoband-EURCHF-SELL-1-0"
 },
 "unseen": {
  "win_pct": 40.9091,
  "n": 66,
  "wins": 27,
  "net": 52.0713
 },
 "disc": {
  "win_pct": 95.2381,
  "n": 42,
  "wins": 40,
  "net": 1503.0006
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/jan/jan17/PHASE12D_R23.json"
}
```

### Feb 5:30 PM — feb11 (installed: r4c08)

#### BEST-BY-UNSEEN: 12e_r1c03_D12_K-B12

```json
{
 "name": "12e_r1c03_D12_K-B12",
 "spec": {
  "name": "12e_r1c03_D12_K-B12",
  "compA": {
   "kind": "board",
   "K": 4.0,
   "levels": [
    "side",
    "ss",
    "ss_trq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 12.0,
   "levels": [
    "side",
    "ss",
    "ss_posq"
   ]
  },
  "wA": 0.5,
  "third": {
   "kind": "pos",
   "weight": 0.15
  },
  "mutation": "D12:K-B12 from 12d_D4_K-A4"
 },
 "rule": {
  "family": "dir_domband",
  "cells": [
   [
    1,
    2
   ],
   [
    0,
    1
   ]
  ],
  "action": "flip"
 },
 "unseen": {
  "win_pct": 59.0164,
  "n": 61,
  "wins": 36,
  "net": 651.0016
 },
 "disc": {
  "win_pct": 57.5,
  "n": 40,
  "wins": 23,
  "net": 319.8657
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12e/feb/feb11/PHASE12E_R1.json"
}
```

#### BEST-BY-DISC: 12c_r20c09_D13_ctx-A-posq_wday

```json
{
 "name": "12c_r20c09_D13_ctx-A-posq_wday",
 "spec": {
  "name": "12c_r20c09_D13_ctx-A-posq_wday",
  "compA": {
   "kind": "board",
   "K": 1.7955,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 30.0,
   "levels": [
    "side",
    "ss",
    "ss_wday"
   ]
  },
  "wA": 0.5,
  "third": {
   "kind": "pos",
   "weight": 0.2
  },
  "mutation": "D13:ctx-A-posq_wday from 12c_r17c05_D11_third-pos0.2"
 },
 "rule": null,
 "unseen": {
  "win_pct": 40.9836,
  "n": 61,
  "wins": 25,
  "net": -125.502
 },
 "disc": {
  "win_pct": 92.5,
  "n": 40,
  "wins": 37,
  "net": 1568.7667
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12c/feb/feb11/PHASE12C_R20.json"
}
```

### Feb 7:30 PM — feb13 (installed: r11c00)

#### BEST-BY-UNSEEN: 12e_r4_sym_dir_wday_isoband_sym_dir_wday_isoband-minus-1-cell

```json
{
 "name": "12e_r4_sym_dir_wday_isoband_sym_dir_wday_isoband-minus-1-cell",
 "spec": {
  "name": "12e_r3c06_D11_third-pos0.05",
  "compA": {
   "kind": "board",
   "K": 1.2,
   "levels": [
    "side",
    "ss",
    "ss_epxq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 12.0,
   "levels": [
    "side",
    "ss",
    "ss_trq"
   ]
  },
  "wA": 0.4,
  "third": {
   "kind": "pos",
   "weight": 0.05
  },
  "mutation": "D11:third-pos0.05 from 12e_r1c04_D15_swap"
 },
 "rule": {
  "family": "sym_dir_wday_isoband",
  "cells": [
   [
    22,
    1,
    4,
    0
   ]
  ],
  "action": "flip",
  "name": "12d_D3_flip-sym_dir_wday_isoband-NZDCHF-BUY-4-0"
 },
 "unseen": {
  "win_pct": 62.2951,
  "n": 61,
  "wins": 38,
  "net": 681.8003
 },
 "disc": {
  "win_pct": 70.0,
  "n": 40,
  "wins": 28,
  "net": 642.4016
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12e/feb/feb13/PHASE12E_R4.json"
}
```

#### BEST-BY-DISC: 12c_r14c08_D13_ctx-A-posq_wday

```json
{
 "name": "12c_r14c08_D13_ctx-A-posq_wday",
 "spec": {
  "name": "12c_r14c08_D13_ctx-A-posq_wday",
  "compA": {
   "kind": "board",
   "K": 1.0125,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 11.25,
   "levels": [
    "side",
    "ss",
    "ss_trq"
   ]
  },
  "wA": 0.6,
  "third": {
   "kind": "mom",
   "weight": 0.1
  },
  "mutation": "D13:ctx-A-posq_wday from 12c_r6c02_D15_swap"
 },
 "rule": null,
 "unseen": {
  "win_pct": 29.5082,
  "n": 61,
  "wins": 18,
  "net": -540.9496
 },
 "disc": {
  "win_pct": 100.0,
  "n": 40,
  "wins": 40,
  "net": 1890.4011
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12c/feb/feb13/PHASE12C_R14.json"
}
```

### Feb 10:30 PM — feb16 (installed: r22c00)

#### BEST-BY-UNSEEN: 12d_r5c07_D12_K-B1.5

```json
{
 "name": "12d_r5c07_D12_K-B1.5",
 "spec": {
  "name": "12d_r5c07_D12_K-B1.5",
  "compA": {
   "kind": "board",
   "K": 1.5,
   "levels": [
    "side",
    "ss",
    "ss_trq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 1.5,
   "levels": [
    "side",
    "ss",
    "ss_week"
   ]
  },
  "wA": 0.5,
  "third": {
   "kind": "mom",
   "weight": 0.15
  },
  "mutation": "D12:K-B1.5 from 12c_r9c01_D12_K-A1.5"
 },
 "rule": {
  "family": "sym_dir",
  "cells": [],
  "action": "flip",
  "mode": "streak_loss",
  "streak_n": 2,
  "scope": "global",
  "name": "12d_D5_global-flip-n2"
 },
 "unseen": {
  "win_pct": 60.6557,
  "n": 61,
  "wins": 37,
  "net": 989.7705
 },
 "disc": {
  "win_pct": 82.5,
  "n": 40,
  "wins": 33,
  "net": 1359.0986
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/feb/feb16/PHASE12D_R5.json"
}
```

#### BEST-BY-DISC: 12c_r10c05_D13_ctx-A-trq_posq

```json
{
 "name": "12c_r10c05_D13_ctx-A-trq_posq",
 "spec": {
  "name": "12c_r10c05_D13_ctx-A-trq_posq",
  "compA": {
   "kind": "board",
   "K": 1.5,
   "levels": [
    "side",
    "ss",
    "ss_trq_posq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 2.5,
   "levels": [
    "side",
    "ss",
    "ss_week"
   ]
  },
  "wA": 0.5,
  "third": {
   "kind": "mom",
   "weight": 0.15
  },
  "mutation": "D13:ctx-A-trq_posq from 12c_r9c01_D12_K-A1.5"
 },
 "rule": null,
 "unseen": {
  "win_pct": 36.0656,
  "n": 61,
  "wins": 22,
  "net": -168.3008
 },
 "disc": {
  "win_pct": 100.0,
  "n": 40,
  "wins": 40,
  "net": 2079.6983
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12c/feb/feb16/PHASE12C_R10.json"
}
```

### Mar 5:30 PM — mar11 (installed: r135c02)

#### BEST-BY-UNSEEN: 12d_r1_sym_dir_streak_loss-streak_n-2->3

```json
{
 "name": "12d_r1_sym_dir_streak_loss-streak_n-2->3",
 "spec": {
  "name": "12c_r4c03_D10_veto2-ss_week",
  "compA": {
   "kind": "board",
   "K": 1.6875,
   "levels": [
    "side",
    "ss",
    "ss_trq_posq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 24.0,
   "levels": [
    "side",
    "ss",
    "ss_wday"
   ]
  },
  "wA": 0.5,
  "third": {
   "kind": "pos",
   "weight": 0.1
  },
  "mutation": "D10:veto2-ss_week from 12c_C1_veto-wday-thr10",
  "veto": {
   "level": "ss_wday",
   "mode": "veto",
   "thr": 10.0
  },
  "veto2": {
   "level": "ss_week",
   "mode": "veto",
   "thr": 0.0
  }
 },
 "rule": {
  "family": "sym_dir",
  "cells": [],
  "action": "flip",
  "mode": "streak_loss",
  "streak_n": 3,
  "scope": "global",
  "name": "12d_D5_global-flip-n2"
 },
 "unseen": {
  "win_pct": 60.0,
  "n": 65,
  "wins": 39,
  "net": 970.3697
 },
 "disc": {
  "win_pct": 89.0909,
  "n": 55,
  "wins": 49,
  "net": 2669.9993
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/mar/mar11/PHASE12D_R1.json"
}
```

#### BEST-BY-DISC: 12c_r14c02_D8_veto-ss_posq_wday

```json
{
 "name": "12c_r14c02_D8_veto-ss_posq_wday",
 "spec": {
  "name": "12c_r14c02_D8_veto-ss_posq_wday",
  "compA": {
   "kind": "board",
   "K": 1.6875,
   "levels": [
    "side",
    "ss",
    "ss_trq_posq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 24.0,
   "levels": [
    "side",
    "ss",
    "ss_wday"
   ]
  },
  "wA": 0.5,
  "third": {
   "kind": "pos",
   "weight": 0.05
  },
  "mutation": "D8:veto-ss_posq_wday from 12c_r8c07_D11_third-pos0.05",
  "veto": {
   "level": "ss_posq_wday",
   "mode": "veto",
   "thr": 0.0
  }
 },
 "rule": null,
 "unseen": {
  "win_pct": 38.4615,
  "n": 65,
  "wins": 25,
  "net": -147.1806
 },
 "disc": {
  "win_pct": 96.3636,
  "n": 55,
  "wins": 53,
  "net": 3089.4995
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12c/mar/mar11/PHASE12C_R14.json"
}
```

### Mar 10:30 PM — mar16 (installed: r4c02)

#### BEST-BY-UNSEEN: 12e_r1c09_D12_K-A2.5

```json
{
 "name": "12e_r1c09_D12_K-A2.5",
 "spec": {
  "name": "12e_r1c09_D12_K-A2.5",
  "compA": {
   "kind": "board",
   "K": 2.5,
   "levels": [
    "side",
    "ss",
    "ss_trq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 11.25,
   "levels": [
    "side",
    "ss",
    "ss_week"
   ]
  },
  "wA": 0.5,
  "third": {
   "kind": "none",
   "weight": 0.0
  },
  "mutation": "D12:K-A2.5 from r4c02_child"
 },
 "rule": {
  "family": "dir_domband",
  "cells": [
   [
    1,
    0
   ]
  ],
  "action": "flip"
 },
 "unseen": {
  "win_pct": 55.3846,
  "n": 65,
  "wins": 36,
  "net": 1307.9889
 },
 "disc": {
  "win_pct": 58.1818,
  "n": 55,
  "wins": 32,
  "net": 1304.5002
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12e/mar/mar16/PHASE12E_R1.json"
}
```

#### BEST-BY-DISC: 12c_r19c11_D13_ctx-A-posq_wday

```json
{
 "name": "12c_r19c11_D13_ctx-A-posq_wday",
 "spec": {
  "name": "12c_r19c11_D13_ctx-A-posq_wday",
  "compA": {
   "kind": "board",
   "K": 12.0,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 1.5,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "wA": 0.5,
  "third": {
   "kind": "none",
   "weight": 0.0
  },
  "mutation": "D13:ctx-A-posq_wday from 12c_r13c02_D13_ctx-B-posq_wday"
 },
 "rule": null,
 "unseen": {
  "win_pct": 35.3846,
  "n": 65,
  "wins": 23,
  "net": 55.5392
 },
 "disc": {
  "win_pct": 100.0,
  "n": 55,
  "wins": 55,
  "net": 4001.0
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12c/mar/mar16/PHASE12C_R19.json"
}
```

### Mar 11:30 PM — mar17 (installed: r21c08)

#### BEST-BY-UNSEEN: 12d_r20c11_D12_K-B2.5

```json
{
 "name": "12d_r20c11_D12_K-B2.5",
 "spec": {
  "name": "12d_r20c11_D12_K-B2.5",
  "compA": null,
  "compB": {
   "kind": "ssp",
   "K": 2.5,
   "levels": [
    "side",
    "ss",
    "ss_posq"
   ]
  },
  "wA": 0.0,
  "third": {
   "kind": "mom",
   "weight": 0.1
  },
  "mutation": "D12:K-B2.5 from 12d_r13c08_D14_solo-B"
 },
 "rule": {
  "family": "week_isoband",
  "cells": [
   [
    1,
    0
   ]
  ],
  "action": "flip",
  "name": "12d_D7_flip-week_isoband-1-0"
 },
 "unseen": {
  "win_pct": 49.2308,
  "n": 65,
  "wins": 32,
  "net": 826.7489
 },
 "disc": {
  "win_pct": 61.8182,
  "n": 55,
  "wins": 34,
  "net": 1580.9994
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/mar/mar17/PHASE12D_R20.json"
}
```

#### BEST-BY-DISC: 12d_r23c09_D13_ctx-B-trq_posq

```json
{
 "name": "12d_r23c09_D13_ctx-B-trq_posq",
 "spec": {
  "name": "12d_r23c09_D13_ctx-B-trq_posq",
  "compA": null,
  "compB": {
   "kind": "ssp",
   "K": 2.5,
   "levels": [
    "side",
    "ss",
    "ss_trq_posq"
   ]
  },
  "wA": 0.0,
  "third": {
   "kind": "mom",
   "weight": 0.1
  },
  "mutation": "D13:ctx-B-trq_posq from 12d_r20c11_D12_K-B2.5"
 },
 "rule": {
  "family": "week_isoband",
  "cells": [
   [
    1,
    0
   ]
  ],
  "action": "redeal",
  "name": "12d_D7_flip-week_isoband-1-0"
 },
 "unseen": {
  "win_pct": 27.6923,
  "n": 65,
  "wins": 18,
  "net": -210.4789
 },
 "disc": {
  "win_pct": 94.5455,
  "n": 55,
  "wins": 52,
  "net": 3547.501
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/mar/mar17/PHASE12D_R23.json"
}
```

### Apr 10:30 PM — apr16 (installed: r65c09)

#### BEST-BY-UNSEEN: 12e_r24_12e_E8_flip-dir_posq-SELL-4

```json
{
 "name": "12e_r24_12e_E8_flip-dir_posq-SELL-4",
 "spec": {
  "name": "12e_r23c02_D13_ctx-A-wday",
  "compA": {
   "kind": "board",
   "K": 2.5,
   "levels": [
    "side",
    "ss",
    "ss_wday"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 12.0,
   "levels": [
    "side",
    "ss",
    "ss_wday"
   ]
  },
  "wA": 0.35,
  "third": {
   "kind": "pos",
   "weight": 0.05
  },
  "_gate": {
   "kind": "ss_wday",
   "thr": 0.6,
   "min_n": 8
  },
  "mutation": "D13:ctx-A-wday from 12e_r21c11_D12_K-B12",
  "veto": {
   "level": "ss_week",
   "mode": "veto",
   "thr": 0.0
  },
  "veto2": {
   "level": "ss_week",
   "mode": "veto",
   "thr": 0.0
  },
  "blend": "pwsum"
 },
 "rule": {
  "family": "dir_posq",
  "cells": [
   [
    0,
    4
   ]
  ],
  "action": "flip"
 },
 "unseen": {
  "win_pct": 57.8125,
  "n": 64,
  "wins": 37,
  "net": 638.9284
 },
 "disc": {
  "win_pct": 63.0769,
  "n": 65,
  "wins": 41,
  "net": 1094.5023
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12e/apr/apr16/PHASE12E_R24.json"
}
```

#### BEST-BY-DISC: 12f_r15_12f_F7_wA1

```json
{
 "name": "12f_r15_12f_F7_wA1",
 "spec": {
  "name": "12f_r15_12f_F7_wA1",
  "compA": {
   "kind": "board",
   "K": 3.375,
   "levels": [
    "side",
    "ss",
    "ss_trq_posq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 6.0598125000000005,
   "levels": [
    "side",
    "ss",
    "ss_week"
   ]
  },
  "wA": 1.0,
  "third": {
   "kind": "pos",
   "weight": 0.05
  },
  "_gate": {
   "kind": "ss_wday",
   "thr": 0.6,
   "min_n": 8
  },
  "mutation": "12f-F7:wA 0.35->1 from 12f_r14c00_D10_veto2-ss_wday",
  "veto2": {
   "level": "ss_wday",
   "mode": "veto",
   "thr": 0.0
  }
 },
 "rule": null,
 "unseen": {
  "win_pct": 32.8125,
  "n": 64,
  "wins": 21,
  "net": -305.4284
 },
 "disc": {
  "win_pct": 96.9231,
  "n": 65,
  "wins": 63,
  "net": 3076.4997
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12f/apr/apr16/PHASE12F_R15.json"
}
```

### Apr 11:30 PM — apr17 (installed: r23c01)

#### BEST-BY-UNSEEN: 12f_r3c04_F7_K-Ax2

```json
{
 "name": "12f_r3c04_F7_K-Ax2",
 "spec": {
  "name": "12f_r3c04_F7_K-Ax2",
  "compA": {
   "kind": "board",
   "K": 5.5296,
   "levels": [
    "side",
    "ss",
    "ss_wday"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 2.916,
   "levels": [
    "side",
    "ss",
    "ss_posq"
   ]
  },
  "wA": 0.5,
  "third": {
   "kind": "mom",
   "weight": 0.05000000000000002
  },
  "mutation": "F7:K-Ax2 from r23c01_child"
 },
 "rule": {
  "family": "jpy_dir",
  "cells": [
   [
    1,
    0
   ]
  ],
  "action": "flip",
  "mode": "cell_margin",
  "margin_thr": 0.05
 },
 "unseen": {
  "win_pct": 53.125,
  "n": 64,
  "wins": 34,
  "net": 950.2
 },
 "disc": {
  "win_pct": 63.0769,
  "n": 65,
  "wins": 41,
  "net": 1044.4989
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12f/apr/apr17/PHASE12F_R3.json"
}
```

#### BEST-BY-DISC: 12c_r2c05_D13_ctx-B-posq_wday

```json
{
 "name": "12c_r2c05_D13_ctx-B-posq_wday",
 "spec": {
  "name": "12c_r2c05_D13_ctx-B-posq_wday",
  "compA": {
   "kind": "board",
   "K": 3.6771840000000005,
   "levels": [
    "side",
    "ss",
    "ss_wday"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 2.7337500000000006,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "wA": 0.5,
  "third": {
   "kind": "mom",
   "weight": 0.05
  },
  "mutation": "D13:ctx-B-posq_wday from 12c_r1c00_D11_third-mom0.05"
 },
 "rule": null,
 "unseen": {
  "win_pct": 34.375,
  "n": 64,
  "wins": 22,
  "net": -320.6573
 },
 "disc": {
  "win_pct": 95.3846,
  "n": 65,
  "wins": 62,
  "net": 3278.0002
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12c/apr/apr17/PHASE12C_R2.json"
}
```

### Apr 12:30 AM — apr18 (installed: r19c01)

#### BEST-BY-UNSEEN: 12d_r4_12d_D4_K-A3.125

```json
{
 "name": "12d_r4_12d_D4_K-A3.125",
 "spec": {
  "name": "12d_D4_K-A3.125",
  "compA": {
   "kind": "board",
   "K": 3.125,
   "levels": [
    "side",
    "ss",
    "ss_trq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 20.0,
   "levels": [
    "side",
    "ss",
    "ss_week"
   ]
  },
  "wA": 0.5,
  "third": {
   "kind": "pos",
   "weight": 0.15000000000000002
  },
  "mutation": "12d-D4:compA.K 2.5->3.125 from 12d_r3c05_D12_K-B20"
 },
 "rule": {
  "family": "wday_isoband",
  "cells": [
   [
    0,
    1
   ]
  ],
  "action": "flip",
  "name": "12d_D7_flip-wday_isoband-0-1"
 },
 "unseen": {
  "win_pct": 62.5,
  "n": 64,
  "wins": 40,
  "net": 1597.4007
 },
 "disc": {
  "win_pct": 58.4615,
  "n": 65,
  "wins": 38,
  "net": 1126.4998
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/apr/apr18/PHASE12D_R4.json"
}
```

#### BEST-BY-DISC: 12e_r28c01_D13_ctx-B-trq_posq

```json
{
 "name": "12e_r28c01_D13_ctx-B-trq_posq",
 "spec": {
  "name": "12e_r28c01_D13_ctx-B-trq_posq",
  "compA": {
   "kind": "board",
   "K": 1.5,
   "levels": [
    "side",
    "ss",
    "ss_week"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 2.5,
   "levels": [
    "side",
    "ss",
    "ss_trq_posq"
   ]
  },
  "wA": 0.5,
  "third": {
   "kind": "pos",
   "weight": 0.05
  },
  "mutation": "D13:ctx-B-trq_posq from 12e_r23c06_D11_third-pos0.05"
 },
 "rule": {
  "family": "dir_wday",
  "cells": [
   [
    0,
    0
   ]
  ],
  "action": "redeal"
 },
 "unseen": {
  "win_pct": 40.625,
  "n": 64,
  "wins": 26,
  "net": 89.2509
 },
 "disc": {
  "win_pct": 96.9231,
  "n": 65,
  "wins": 63,
  "net": 3217.4997
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12e/apr/apr18/PHASE12E_R28.json"
}
```

### May 6:30 AM — may00 (installed: r170c07_B06)

#### BEST-BY-UNSEEN: 12f_r3_dir_posq_dir_posq-action-flip->redeal

```json
{
 "name": "12f_r3_dir_posq_dir_posq-action-flip->redeal",
 "spec": {
  "name": "12f_r2c01_D5_blend-evpw",
  "compA": {
   "kind": "board",
   "K": 10.64,
   "levels": [
    "side",
    "ss",
    "ss_trq"
   ]
  },
  "compB": null,
  "wA": 1.0,
  "third": {
   "kind": "pos",
   "weight": 0.05
  },
  "blend": "evpw",
  "mutation": "D5:blend-evpw from r170c07_B06_third_pos005_may00"
 },
 "rule": {
  "family": "dir_posq",
  "cells": [
   [
    1,
    2
   ]
  ],
  "action": "redeal"
 },
 "unseen": {
  "win_pct": 52.7273,
  "n": 55,
  "wins": 29,
  "net": 827.6281
 },
 "disc": {
  "win_pct": 56.0,
  "n": 50,
  "wins": 28,
  "net": 999.4992
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12f/may/may00/PHASE12F_R3.json"
}
```

#### BEST-BY-DISC: 12f_r25c10_D13_ctx-A-posq_wday

```json
{
 "name": "12f_r25c10_D13_ctx-A-posq_wday",
 "spec": {
  "name": "12f_r25c10_D13_ctx-A-posq_wday",
  "compA": {
   "kind": "board",
   "K": 10.64,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "compB": null,
  "wA": 1.0,
  "third": {
   "kind": "pos",
   "weight": 0.05
  },
  "blend": "pwprod",
  "mutation": "D13:ctx-A-posq_wday from 12f_F7_veto-to-veto",
  "veto": {
   "level": "ss",
   "mode": "veto",
   "thr": 0.0,
   "delta": 0.1
  }
 },
 "rule": {
  "family": "dir_posq",
  "cells": [
   [
    1,
    2
   ]
  ],
  "action": "redeal"
 },
 "unseen": {
  "win_pct": 32.7273,
  "n": 55,
  "wins": 18,
  "net": -77.6007
 },
 "disc": {
  "win_pct": 94.0,
  "n": 50,
  "wins": 47,
  "net": 2523.0011
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12f/may/may00/PHASE12F_R25.json"
}
```

### May 10:30 PM — may16 (installed: r24c11)

#### BEST-BY-UNSEEN: 12d_r29c10_D12_K-A30

```json
{
 "name": "12d_r29c10_D12_K-A30",
 "spec": {
  "name": "12d_r29c10_D12_K-A30",
  "compA": {
   "kind": "board",
   "K": 30.0,
   "levels": [
    "side",
    "ss",
    "ss_wday"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 20.0,
   "levels": [
    "side",
    "ss",
    "ss_week"
   ]
  },
  "wA": 0.39999999999999997,
  "third": {
   "kind": "mom",
   "weight": 0.1
  },
  "mutation": "D12:K-A30 from 12d_D4_K-A15"
 },
 "rule": {
  "family": "sym_dir",
  "cells": [],
  "action": "flip",
  "mode": "streak_loss",
  "streak_n": 2,
  "scope": "pair",
  "name": "12d_D5_pair-flip-n2"
 },
 "unseen": {
  "win_pct": 60.2941,
  "n": 68,
  "wins": 41,
  "net": 636.5494
 },
 "disc": {
  "win_pct": 57.8125,
  "n": 64,
  "wins": 37,
  "net": 1137.0013
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/may/may16/PHASE12D_R29.json"
}
```

#### BEST-BY-DISC: 12d_r25c04_D11_third-pos0.05

```json
{
 "name": "12d_r25c04_D11_third-pos0.05",
 "spec": {
  "name": "12d_r25c04_D11_third-pos0.05",
  "compA": {
   "kind": "board",
   "K": 2.5,
   "levels": [
    "side",
    "ss",
    "ss_trq_posq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 2.5,
   "levels": [
    "side",
    "ss",
    "ss_week"
   ]
  },
  "wA": 0.39999999999999997,
  "third": {
   "kind": "pos",
   "weight": 0.05
  },
  "mutation": "D11:third-pos0.05 from 12d_r17c01_D12_K-B2.5"
 },
 "rule": {
  "family": "sym_dir",
  "cells": [],
  "action": "flip",
  "mode": "streak_loss",
  "streak_n": 2,
  "scope": "pair",
  "name": "12d_D5_pair-flip-n2"
 },
 "unseen": {
  "win_pct": 36.7647,
  "n": 68,
  "wins": 25,
  "net": 197.3779
 },
 "disc": {
  "win_pct": 93.75,
  "n": 64,
  "wins": 60,
  "net": 2941.502
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/may/may16/PHASE12D_R25.json"
}
```

### May 12:30 AM — may18 (installed: r7c08)

#### BEST-BY-UNSEEN: 12d_r23c11_D11_third-pos0.25

```json
{
 "name": "12d_r23c11_D11_third-pos0.25",
 "spec": {
  "name": "12d_r23c11_D11_third-pos0.25",
  "compA": {
   "kind": "board",
   "K": 20.0,
   "levels": [
    "side",
    "ss",
    "ss_wday"
   ]
  },
  "compB": null,
  "wA": 1.0,
  "third": {
   "kind": "pos",
   "weight": 0.25
  },
  "mutation": "D11:third-pos0.25 from 12d_D4_third-w0.3"
 },
 "rule": {
  "family": "sym_dir",
  "cells": [],
  "action": "redeal",
  "mode": "streak_loss",
  "streak_n": 2,
  "scope": "pair",
  "name": "12d_D5_pair-redeal-n2"
 },
 "unseen": {
  "win_pct": 55.8824,
  "n": 68,
  "wins": 38,
  "net": 1380.1004
 },
 "disc": {
  "win_pct": 51.5625,
  "n": 64,
  "wins": 33,
  "net": 840.4982
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/may/may18/PHASE12D_R23.json"
}
```

#### BEST-BY-DISC: 12d_r12c08_D13_ctx-A-posq_wday

```json
{
 "name": "12d_r12c08_D13_ctx-A-posq_wday",
 "spec": {
  "name": "12d_r12c08_D13_ctx-A-posq_wday",
  "compA": {
   "kind": "board",
   "K": 1.5,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "compB": null,
  "wA": 1.0,
  "third": {
   "kind": "pos",
   "weight": 0.1
  },
  "mutation": "D13:ctx-A-posq_wday from 12d_r9c05_D12_K-A1.5"
 },
 "rule": {
  "family": "dir_week_isoband_posq",
  "cells": [
   [
    1,
    1,
    1,
    7
   ]
  ],
  "action": "redeal",
  "name": "12d_D3_flip-union-dir_week_isoband_posq"
 },
 "unseen": {
  "win_pct": 29.4118,
  "n": 68,
  "wins": 20,
  "net": -397.0503
 },
 "disc": {
  "win_pct": 98.4375,
  "n": 64,
  "wins": 63,
  "net": 3644.0002
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/may/may18/PHASE12D_R12.json"
}
```

### Jun 7:30 AM — jun01 (installed: r70c07)

#### BEST-BY-UNSEEN: 12c_C4_filter-union-quote_dir

```json
{
 "name": "12c_C4_filter-union-quote_dir",
 "spec": {
  "name": "12c_C1_veto-trq-thr0",
  "compA": {
   "kind": "board",
   "K": 1.5,
   "levels": [
    "side",
    "ss",
    "ss_trq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 12.0,
   "levels": [
    "side",
    "ss",
    "ss_week"
   ]
  },
  "wA": 0.75,
  "third": {
   "kind": "mom",
   "weight": 0.05
  },
  "veto": {
   "level": "ss_trq",
   "mode": "veto",
   "thr": 0.0
  },
  "mutation": "12c-C1:veto ss_trq thr 0 from 12c_C8_boost-week-thr0-d0.05",
  "veto2": {
   "level": "ss_week",
   "mode": "veto",
   "thr": 0.0
  }
 },
 "rule": {
  "family": "quote_dir",
  "cells": [
   [
    5,
    1
   ]
  ],
  "action": "filter",
  "name": "12c_C4_filter-union-quote_dir"
 },
 "unseen": {
  "win_pct": 62.0,
  "n": 50,
  "wins": 31,
  "net": 448.5608
 },
 "disc": {
  "win_pct": 60.3774,
  "n": 53,
  "wins": 32,
  "net": 1065.0005
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12c/jun/jun01/PHASE12C_R28.json"
}
```

#### BEST-BY-DISC: 12c_r13c11_D13_ctx-A-posq_wday

```json
{
 "name": "12c_r13c11_D13_ctx-A-posq_wday",
 "spec": {
  "name": "12c_r13c11_D13_ctx-A-posq_wday",
  "compA": {
   "kind": "board",
   "K": 1.5,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 15.0,
   "levels": [
    "side",
    "ss",
    "ss_week"
   ]
  },
  "wA": 0.75,
  "third": {
   "kind": "none",
   "weight": 0.0
  },
  "veto": {
   "level": "ss_posq_wday",
   "mode": "boost",
   "thr": 0.0,
   "delta": 0.2
  },
  "mutation": "D13:ctx-A-posq_wday from 12c_r8c07_D12_K-A1.5"
 },
 "rule": null,
 "unseen": {
  "win_pct": 34.0,
  "n": 50,
  "wins": 17,
  "net": -304.205
 },
 "disc": {
  "win_pct": 92.4528,
  "n": 53,
  "wins": 49,
  "net": 2370.9997
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12c/jun/jun01/PHASE12C_R13.json"
}
```

### Jun 9:30 PM — jun15 (installed: r2c08)

#### BEST-BY-UNSEEN: 12c_C3_flip-dir_wday_jpy-BUY-4-0

```json
{
 "name": "12c_C3_flip-dir_wday_jpy-BUY-4-0",
 "spec": {
  "name": "12c_r25c03_D12_K-A2.5",
  "compA": {
   "kind": "board",
   "K": 2.5,
   "levels": [
    "side",
    "ss",
    "ss_wday"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 20.0,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "wA": 0.5,
  "third": {
   "kind": "pos",
   "weight": 0.25
  },
  "mutation": "D12:K-A2.5 from 12c_r18c11_D15_swap"
 },
 "rule": {
  "family": "dir_wday_jpy",
  "cells": [
   [
    1,
    4,
    0
   ]
  ],
  "action": "flip",
  "name": "12c_C3_flip-dir_wday_jpy-BUY-4-0"
 },
 "unseen": {
  "win_pct": 55.5556,
  "n": 63,
  "wins": 35,
  "net": 915.9194
 },
 "disc": {
  "win_pct": 62.1212,
  "n": 66,
  "wins": 41,
  "net": 1381.9991
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12c/jun/jun15/PHASE12C_R27.json"
}
```

#### BEST-BY-DISC: 12c_r1c02_D14_solo-A

```json
{
 "name": "12c_r1c02_D14_solo-A",
 "spec": {
  "name": "12c_r1c02_D14_solo-A",
  "compA": {
   "kind": "board",
   "K": 1.6875,
   "levels": [
    "side",
    "ss",
    "ss_trq_posq"
   ]
  },
  "compB": null,
  "wA": 1.0,
  "third": {
   "kind": "pos",
   "weight": 0.1
  },
  "mutation": "D14:solo-A from 12c_C6_from-mar11"
 },
 "rule": null,
 "unseen": {
  "win_pct": 41.2698,
  "n": 63,
  "wins": 26,
  "net": 60.8318
 },
 "disc": {
  "win_pct": 93.9394,
  "n": 66,
  "wins": 62,
  "net": 3350.5004
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12c/jun/jun15/PHASE12C_R1.json"
}
```

### Jun 12:30 AM — jun18 (installed: r19c07)

#### BEST-BY-UNSEEN: 12e_r2c07_D12_K-A2.5

```json
{
 "name": "12e_r2c07_D12_K-A2.5",
 "spec": {
  "name": "12e_r2c07_D12_K-A2.5",
  "compA": {
   "kind": "board",
   "K": 2.5,
   "levels": [
    "side",
    "ss",
    "ss_wday"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 30.0,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "wA": 0.15,
  "third": {
   "kind": "none",
   "weight": 0.0
  },
  "mutation": "D12:K-A2.5 from 12d_r1c06_D12_K-B30"
 },
 "rule": {
  "family": "base_dir_wday",
  "cells": [
   [
    1,
    0,
    3
   ]
  ],
  "action": "flip"
 },
 "unseen": {
  "win_pct": 57.1429,
  "n": 63,
  "wins": 36,
  "net": 1023.4186
 },
 "disc": {
  "win_pct": 71.2121,
  "n": 66,
  "wins": 47,
  "net": 1681.4975
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12e/jun/jun18/PHASE12E_R2.json"
}
```

#### BEST-BY-DISC: 12d_r2c07_D12_K-B1.5

```json
{
 "name": "12d_r2c07_D12_K-B1.5",
 "spec": {
  "name": "12d_r2c07_D12_K-B1.5",
  "compA": {
   "kind": "board",
   "K": 8.3125,
   "levels": [
    "side",
    "ss",
    "ss_wday"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 1.5,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "wA": 0.15,
  "third": {
   "kind": "none",
   "weight": 0.0
  },
  "mutation": "D12:K-B1.5 from 12d_D4_K-A8.3125"
 },
 "rule": {
  "family": "sym_dir",
  "cells": [],
  "action": "redeal",
  "mode": "postloss_same",
  "name": "12c_C7_postloss-same"
 },
 "unseen": {
  "win_pct": 42.8571,
  "n": 63,
  "wins": 27,
  "net": 247.3563
 },
 "disc": {
  "win_pct": 96.9697,
  "n": 66,
  "wins": 64,
  "net": 3618.5004
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/jun/jun18/PHASE12D_R2.json"
}
```

### Jul 9:30 PM — jul15 (installed: r1_Ks10)

#### BEST-BY-UNSEEN: 12c_r26c10_D6_curr-B-quote

```json
{
 "name": "12c_r26c10_D6_curr-B-quote",
 "spec": {
  "name": "12c_r26c10_D6_curr-B-quote",
  "compA": {
   "kind": "board",
   "K": 1.3499999999999999,
   "levels": [
    "side",
    "ss",
    "quote"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 10.0,
   "levels": [
    "side",
    "ss",
    "quote"
   ]
  },
  "wA": 0.5,
  "third": {
   "kind": "none",
   "weight": 0.0
  },
  "mutation": "D6:curr-B-quote from 12c_r19c08_D5_blend-max",
  "veto": {
   "level": "ss_posq_wday",
   "mode": "veto",
   "thr": 0.0
  },
  "blend": "max"
 },
 "rule": null,
 "unseen": {
  "win_pct": 61.194,
  "n": 67,
  "wins": 41,
  "net": 686.1674
 },
 "disc": {
  "win_pct": 57.5758,
  "n": 66,
  "wins": 38,
  "net": 1009.9985
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12c/jul/jul15/PHASE12C_R26.json"
}
```

#### BEST-BY-DISC: 12d_r8_12d_D8_A-trq_posq

```json
{
 "name": "12d_r8_12d_D8_A-trq_posq",
 "spec": {
  "name": "12d_r8_12d_D8_A-trq_posq",
  "compA": {
   "kind": "board",
   "K": 2.88,
   "levels": [
    "side",
    "ss",
    "ss_trq_posq"
   ]
  },
  "compB": null,
  "wA": 1.0,
  "third": {
   "kind": "none",
   "weight": 0.0
  },
  "mutation": "12d-D8:compA replace quote level ss_trq_posq (levels now ['side', 'ss', 'ss_trq_posq']) from 12d_r7c09_D14_solo-A",
  "veto": {
   "level": "ss_posq_wday",
   "mode": "veto",
   "thr": 0.0
  },
  "veto2": {
   "level": "ss_wday",
   "mode": "veto",
   "thr": 0.0
  }
 },
 "rule": null,
 "unseen": {
  "win_pct": 46.2687,
  "n": 67,
  "wins": 31,
  "net": 598.9429
 },
 "disc": {
  "win_pct": 100.0,
  "n": 66,
  "wins": 66,
  "net": 3430.4973
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/jul/jul15/PHASE12D_R8.json"
}
```

### Jul 11:30 PM — jul17 (installed: r10c02)

#### BEST-BY-UNSEEN: 12e_r27_12e_E3_redeal-sym_wday-EURCHF-0

```json
{
 "name": "12e_r27_12e_E3_redeal-sym_wday-EURCHF-0",
 "spec": {
  "name": "12e_r26c09_D2_bigK40",
  "compA": {
   "kind": "board",
   "K": 40.0,
   "levels": [
    "side",
    "ss",
    "ss_trq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 40.0,
   "levels": [
    "side",
    "ss",
    "ss_posq"
   ]
  },
  "wA": 0.8,
  "third": {
   "kind": "none",
   "weight": 0.0
  },
  "mutation": "D2:bigK40 from 12e_E7_third-off",
  "veto2": {
   "level": "ss_week",
   "mode": "veto",
   "thr": 0.0
  }
 },
 "rule": {
  "family": "sym_wday",
  "cells": [
   [
    10,
    0
   ]
  ],
  "action": "redeal"
 },
 "unseen": {
  "win_pct": 59.7015,
  "n": 67,
  "wins": 40,
  "net": 773.7336
 },
 "disc": {
  "win_pct": 59.0909,
  "n": 66,
  "wins": 39,
  "net": 1069.4984
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12e/jul/jul17/PHASE12E_R27.json"
}
```

#### BEST-BY-DISC: 12d_r17c10_D13_ctx-A-trq_posq

```json
{
 "name": "12d_r17c10_D13_ctx-A-trq_posq",
 "spec": {
  "name": "12d_r17c10_D13_ctx-A-trq_posq",
  "compA": {
   "kind": "board",
   "K": 1.2,
   "levels": [
    "side",
    "ss",
    "ss_trq_posq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 15.0,
   "levels": [
    "side",
    "ss",
    "ss_posq"
   ]
  },
  "wA": 0.8,
  "third": {
   "kind": "mom",
   "weight": 0.25
  },
  "mutation": "D13:ctx-A-trq_posq from 12d_D4_K-A1.2",
  "veto": {
   "level": "ss_week",
   "mode": "veto",
   "thr": 0.0
  }
 },
 "rule": {
  "family": "sym_dir",
  "cells": [],
  "action": "flip",
  "mode": "streak_loss",
  "streak_n": 3,
  "scope": "pair",
  "name": "12d_D5_pair-flip-n3"
 },
 "unseen": {
  "win_pct": 40.2985,
  "n": 67,
  "wins": 27,
  "net": 534.6513
 },
 "disc": {
  "win_pct": 93.9394,
  "n": 66,
  "wins": 62,
  "net": 2571.5011
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/jul/jul17/PHASE12D_R17.json"
}
```

### Jul 6:30 PM — jul18 (installed: r67c09)

#### BEST-BY-UNSEEN: 12f_r1c05_D8_veto-ss_wday

```json
{
 "name": "12f_r1c05_D8_veto-ss_wday",
 "spec": {
  "name": "12f_r1c05_D8_veto-ss_wday",
  "compA": {
   "kind": "board",
   "K": 16.343040000000002,
   "levels": [
    "side",
    "ss",
    "ss_trq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 40.0,
   "levels": [
    "side",
    "ss",
    "ss_posq"
   ]
  },
  "wA": 0.25,
  "third": {
   "kind": "mom",
   "weight": 0.15000000000000002
  },
  "mutation": "D8:veto-ss_wday from r67c09_child",
  "veto": {
   "level": "ss_wday",
   "mode": "veto",
   "thr": 0.0
  }
 },
 "rule": {
  "family": "dir_posq_wday",
  "cells": [
   [
    0,
    9,
    1
   ]
  ],
  "action": "flip",
  "mode": "cell_margin",
  "margin_thr": 0.1
 },
 "unseen": {
  "win_pct": 68.6567,
  "n": 67,
  "wins": 46,
  "net": 1353.6032
 },
 "disc": {
  "win_pct": 56.0606,
  "n": 66,
  "wins": 37,
  "net": 1011.0012
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12f/jul/jul18/PHASE12F_R1.json"
}
```

#### BEST-BY-DISC: 12d_r30c10_D7_epx-B-epxd

```json
{
 "name": "12d_r30c10_D7_epx-B-epxd",
 "spec": {
  "name": "12d_r30c10_D7_epx-B-epxd",
  "compA": {
   "kind": "board",
   "K": 20.0,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 37.5,
   "levels": [
    "side",
    "ss",
    "ss_epxd"
   ]
  },
  "wA": 0.25,
  "third": {
   "kind": "mom",
   "weight": 0.15000000000000002
  },
  "mutation": "D7:epx-B-epxd from 12d_r23c11_D13_ctx-A-posq_wday",
  "veto": {
   "level": "ss",
   "mode": "boost",
   "thr": 10.0,
   "delta": 0.1
  },
  "veto2": {
   "level": "ss_wday",
   "mode": "veto",
   "thr": 0.0
  }
 },
 "rule": null,
 "unseen": {
  "win_pct": 44.7761,
  "n": 67,
  "wins": 30,
  "net": 766.5507
 },
 "disc": {
  "win_pct": 77.2727,
  "n": 66,
  "wins": 51,
  "net": 2063.4999
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/jul/jul18/PHASE12D_R30.json"
}
```

### Aug 7:30 AM — aug01 (installed: r19c04)

#### BEST-BY-UNSEEN: 12c_C3_flip-dir_posq_wday-BUY-5-1

```json
{
 "name": "12c_C3_flip-dir_posq_wday-BUY-5-1",
 "spec": {
  "name": "12c_C1_veto-wday-thr5",
  "compA": {
   "kind": "board",
   "K": 2.5,
   "levels": [
    "side",
    "ss",
    "ss_trq_posq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 2.5,
   "levels": [
    "side",
    "ss",
    "ss_posq"
   ]
  },
  "wA": 0.35,
  "third": {
   "kind": "none",
   "weight": 0.0
  },
  "mutation": "12c-C1:veto ss_wday thr 5 from 12c_C8_boost-week-thr0-d0.2",
  "veto2": {
   "level": "ss_epxq",
   "mode": "veto",
   "thr": 0.0
  },
  "veto": {
   "level": "ss_wday",
   "mode": "veto",
   "thr": 5.0
  }
 },
 "rule": {
  "family": "dir_posq_wday",
  "cells": [
   [
    1,
    5,
    1
   ]
  ],
  "action": "flip",
  "name": "12c_C3_flip-dir_posq_wday-BUY-5-1"
 },
 "unseen": {
  "win_pct": 59.2593,
  "n": 54,
  "wins": 32,
  "net": 634.437
 },
 "disc": {
  "win_pct": 94.1176,
  "n": 51,
  "wins": 48,
  "net": 2369.5012
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12c/aug/aug01/PHASE12C_R27.json"
}
```

#### BEST-BY-DISC: 12c_r1c07_D13_ctx-B-trq_posq

```json
{
 "name": "12c_r1c07_D13_ctx-B-trq_posq",
 "spec": {
  "name": "12c_r1c07_D13_ctx-B-trq_posq",
  "compA": {
   "kind": "board",
   "K": 1.7999999999999998,
   "levels": [
    "side",
    "ss",
    "ss_trq_posq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 2.1546,
   "levels": [
    "side",
    "ss",
    "ss_trq_posq"
   ]
  },
  "wA": 0.35,
  "third": {
   "kind": "none",
   "weight": 0.0
  },
  "mutation": "D13:ctx-B-trq_posq from 12c_C1_veto-posq_wday-thr-5",
  "veto": {
   "level": "ss_posq_wday",
   "mode": "veto",
   "thr": -5.0
  }
 },
 "rule": null,
 "unseen": {
  "win_pct": 38.8889,
  "n": 54,
  "wins": 21,
  "net": -103.9194
 },
 "disc": {
  "win_pct": 100.0,
  "n": 51,
  "wins": 51,
  "net": 2670.5013
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12c/aug/aug01/PHASE12C_R1.json"
}
```

### Aug 10:30 PM — aug16 (installed: r6c06)

#### BEST-BY-UNSEEN: 12d_r30_dir_posq_wday_dir_posq_wday-action-redeal->flip

```json
{
 "name": "12d_r30_dir_posq_wday_dir_posq_wday-action-redeal->flip",
 "spec": {
  "name": "12d_r29c08_D12_K-A12",
  "compA": {
   "kind": "board",
   "K": 12.0,
   "levels": [
    "side",
    "ss",
    "ss_trq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 16.0,
   "levels": [
    "side",
    "ss",
    "ss_posq"
   ]
  },
  "wA": 0.35,
  "third": {
   "kind": "pos",
   "weight": 0.05
  },
  "mutation": "D12:K-A12 from 12d_r27c11_D11_third-pos0.05",
  "veto": {
   "level": "ss_trq_posq",
   "mode": "veto",
   "thr": 10.0
  },
  "veto2": {
   "level": "ss_trq",
   "mode": "veto",
   "thr": -5.0
  },
  "blend": "pwprod"
 },
 "rule": {
  "family": "dir_posq_wday",
  "cells": [
   [
    1,
    9,
    1
   ]
  ],
  "action": "flip",
  "name": "12c_C3_flip-dir_posq_wday-BUY-9-1"
 },
 "unseen": {
  "win_pct": 65.1515,
  "n": 66,
  "wins": 43,
  "net": 934.0964
 },
 "disc": {
  "win_pct": 77.2727,
  "n": 66,
  "wins": 51,
  "net": 1966.0017
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/aug/aug16/PHASE12D_R30.json"
}
```

#### BEST-BY-DISC: 12f_r27c01_D13_ctx-A-posq_wday

```json
{
 "name": "12f_r27c01_D13_ctx-A-posq_wday",
 "spec": {
  "name": "12f_r27c01_D13_ctx-A-posq_wday",
  "compA": {
   "kind": "board",
   "K": 1.5,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 20.0,
   "levels": [
    "side",
    "ss",
    "ss_trq"
   ]
  },
  "wA": 1.0,
  "third": {
   "kind": "mom",
   "weight": 0.05
  },
  "mutation": "D13:ctx-A-posq_wday from 12f_r22c01_F7_veto2-mode-flip",
  "veto": {
   "level": "ss_trq_posq",
   "mode": "veto",
   "thr": 10.0
  },
  "veto2": {
   "level": "ss_trq",
   "mode": "veto",
   "thr": 0.0,
   "delta": 0.1
  },
  "blend": "prod"
 },
 "rule": {
  "family": "dir_posq_wday",
  "cells": [
   [
    1,
    9,
    1
   ]
  ],
  "action": "redeal",
  "name": "12c_C3_flip-dir_posq_wday-BUY-9-1"
 },
 "unseen": {
  "win_pct": 42.4242,
  "n": 66,
  "wins": 28,
  "net": 138.6951
 },
 "disc": {
  "win_pct": 98.4848,
  "n": 66,
  "wins": 65,
  "net": 3164.5011
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12f/aug/aug16/PHASE12F_R27.json"
}
```

### Aug 11:30 PM — aug17 (installed: r82c10)

#### BEST-BY-UNSEEN: 12d_r5c08_D12_K-A20

```json
{
 "name": "12d_r5c08_D12_K-A20",
 "spec": {
  "name": "12d_r5c08_D12_K-A20",
  "compA": {
   "kind": "board",
   "K": 20.0,
   "levels": [
    "side",
    "ss",
    "ss_trq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 22.5,
   "levels": [
    "side",
    "ss",
    "ss_posq"
   ]
  },
  "wA": 0.44999999999999996,
  "third": {
   "kind": "mom",
   "weight": 0.1
  },
  "mutation": "D12:K-A20 from 12d_D4_K-A2.304",
  "veto2": {
   "level": "ss_wday",
   "mode": "veto",
   "thr": 0.0
  },
  "blend": "min"
 },
 "rule": {
  "family": "wday_domband",
  "cells": [
   [
    1,
    1
   ]
  ],
  "action": "flip",
  "name": "12d_D7_flip-wday_domband-1-1"
 },
 "unseen": {
  "win_pct": 59.0909,
  "n": 66,
  "wins": 39,
  "net": 570.491
 },
 "disc": {
  "win_pct": 54.5455,
  "n": 66,
  "wins": 36,
  "net": 529.9992
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/aug/aug17/PHASE12D_R5.json"
}
```

#### BEST-BY-DISC: 12c_r23c06_D13_ctx-A-trq_posq

```json
{
 "name": "12c_r23c06_D13_ctx-A-trq_posq",
 "spec": {
  "name": "12c_r23c06_D13_ctx-A-trq_posq",
  "compA": {
   "kind": "board",
   "K": 1.5,
   "levels": [
    "side",
    "ss",
    "ss_trq_posq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 22.5,
   "levels": [
    "side",
    "ss",
    "ss_posq"
   ]
  },
  "wA": 0.44999999999999996,
  "third": {
   "kind": "mom",
   "weight": 0.1
  },
  "mutation": "D13:ctx-A-trq_posq from 12c_r22c09_D5_blend-min",
  "veto2": {
   "level": "ss_wday",
   "mode": "veto",
   "thr": 0.0
  },
  "veto": {
   "level": "ss_posq",
   "mode": "veto",
   "thr": -5.0
  },
  "blend": "min"
 },
 "rule": null,
 "unseen": {
  "win_pct": 36.3636,
  "n": 66,
  "wins": 24,
  "net": -200.7472
 },
 "disc": {
  "win_pct": 89.3939,
  "n": 66,
  "wins": 59,
  "net": 2496.4998
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12c/aug/aug17/PHASE12C_R23.json"
}
```

### Sep 7:30 AM — sep01 (installed: r14c10)

#### BEST-BY-UNSEEN: 12f_r2c07_D11_third-pos0.05

```json
{
 "name": "12f_r2c07_D11_third-pos0.05",
 "spec": {
  "name": "12f_r2c07_D11_third-pos0.05",
  "compA": {
   "kind": "board",
   "K": 6.65,
   "levels": [
    "side",
    "ss",
    "ss_posq"
   ]
  },
  "compB": null,
  "wA": 0.95,
  "third": {
   "kind": "pos",
   "weight": 0.05
  },
  "mutation": "D11:third-pos0.05 from r14c10_child"
 },
 "rule": {
  "family": "sym_dir",
  "cells": [],
  "action": "flip",
  "mode": "streak_loss_base",
  "streak_n": 2,
  "scope": "base",
  "name": "12f_F4_base-flip-n2"
 },
 "unseen": {
  "win_pct": 54.0,
  "n": 50,
  "wins": 27,
  "net": 485.9578
 },
 "disc": {
  "win_pct": 56.6038,
  "n": 53,
  "wins": 30,
  "net": 651.4983
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12f/sep/sep01/PHASE12F_R2.json"
}
```

#### BEST-BY-DISC: 12e_r30c06_D11_third-mom0.05

```json
{
 "name": "12e_r30c06_D11_third-mom0.05",
 "spec": {
  "name": "12e_r30c06_D11_third-mom0.05",
  "compA": {
   "kind": "board",
   "K": 1.5,
   "levels": [
    "side",
    "ss",
    "ss_trq_posq"
   ]
  },
  "compB": null,
  "wA": 1.0,
  "third": {
   "kind": "mom",
   "weight": 0.05
  },
  "mutation": "D11:third-mom0.05 from 12e_r28c09_D13_ctx-A-trq_posq"
 },
 "rule": {
  "family": "dir_wday_isoband",
  "cells": [
   [
    0,
    4,
    2
   ]
  ],
  "action": "redeal"
 },
 "unseen": {
  "win_pct": 36.0,
  "n": 50,
  "wins": 18,
  "net": -109.2527
 },
 "disc": {
  "win_pct": 100.0,
  "n": 53,
  "wins": 53,
  "net": 2850.9997
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12e/sep/sep01/PHASE12E_R30.json"
}
```

### Sep 5:30 PM — sep11 (installed: r1_ssp_only (known-losing))

#### BEST-BY-UNSEEN: 12e_r25c07_D11_third-pos0.1

```json
{
 "name": "12e_r25c07_D11_third-pos0.1",
 "spec": {
  "compA": null,
  "compB": {
   "K": 20.0,
   "kind": "ssp",
   "levels": [
    "side",
    "ss"
   ]
  },
  "mutation": "D11:third-pos0.1 from 12e_r20c11_D11_third-mom0.05",
  "name": "12e_r25c07_D11_third-pos0.1",
  "third": {
   "kind": "pos",
   "weight": 0.1
  },
  "wA": 0.0
 },
 "rule": {
  "family": "sym_dir",
  "cells": [],
  "action": "flip",
  "mode": "streak_loss_dir",
  "streak_n": 2,
  "scope": "dir",
  "name": "12e_E5_dir-flip-n2"
 },
 "unseen": {
  "win_pct": 54.6875,
  "n": 64,
  "wins": 35,
  "net": 373.4783
 },
 "disc": {
  "win_pct": 36.3636,
  "n": 66,
  "wins": 24,
  "net": -262.5014
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12e/sep/sep11/PHASE12E_R25.json"
}
```

#### BEST-BY-DISC: 12e_r17c08_D12_K-B1.5

```json
{
 "name": "12e_r17c08_D12_K-B1.5",
 "spec": {
  "compA": null,
  "compB": {
   "K": 1.5,
   "kind": "ssp",
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "mutation": "D12:K-B1.5 from 12e_r13c07_D12_K-B30",
  "name": "12e_r17c08_D12_K-B1.5",
  "third": {
   "kind": "pos",
   "weight": 0.05
  },
  "wA": 0.0
 },
 "rule": {
  "family": "sym_dir",
  "cells": [],
  "action": "flip",
  "mode": "streak_loss_sym",
  "streak_n": 2,
  "scope": "sym",
  "name": "12e_E6_sym-flip-n2"
 },
 "unseen": {
  "win_pct": 32.8125,
  "n": 64,
  "wins": 21,
  "net": -536.4524
 },
 "disc": {
  "win_pct": 98.4848,
  "n": 66,
  "wins": 65,
  "net": 3482.5003
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12e/sep/sep11/PHASE12E_R17.json"
}
```

### Sep 12:30 AM — sep18 (installed: r46c05)

#### BEST-BY-UNSEEN: 12e_r7c11_D12_K-B2.5

```json
{
 "name": "12e_r7c11_D12_K-B2.5",
 "spec": {
  "name": "12e_r7c11_D12_K-B2.5",
  "compA": {
   "kind": "board",
   "K": 2.5,
   "levels": [
    "side",
    "ss",
    "ss_trq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 2.5,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "wA": 0.5,
  "third": {
   "kind": "mom",
   "weight": 0.05
  },
  "mutation": "D12:K-B2.5 from 12d_r1c10_D12_K-A2.5"
 },
 "rule": {
  "family": "dir_trq",
  "cells": [
   [
    0,
    1
   ]
  ],
  "action": "flip"
 },
 "unseen": {
  "win_pct": 60.9375,
  "n": 64,
  "wins": 39,
  "net": 841.707
 },
 "disc": {
  "win_pct": 80.0,
  "n": 65,
  "wins": 52,
  "net": 2283.5
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12e/sep/sep18/PHASE12E_R7.json"
}
```

#### BEST-BY-DISC: 12d_r20c06_D13_ctx-A-trq_posq

```json
{
 "name": "12d_r20c06_D13_ctx-A-trq_posq",
 "spec": {
  "name": "12d_r20c06_D13_ctx-A-trq_posq",
  "compA": {
   "kind": "board",
   "K": 2.0,
   "levels": [
    "side",
    "ss",
    "ss_trq_posq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 2.5,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "wA": 0.5,
  "third": {
   "kind": "mom",
   "weight": 0.05
  },
  "mutation": "D13:ctx-A-trq_posq from 12d_D4_K-A2"
 },
 "rule": {
  "family": "sym_dir",
  "cells": [
   [
    23,
    0
   ]
  ],
  "action": "redeal",
  "name": "12c_C2_redeal-sym_dir-NZDJPY-SELL"
 },
 "unseen": {
  "win_pct": 42.1875,
  "n": 64,
  "wins": 27,
  "net": -42.7529
 },
 "disc": {
  "win_pct": 100.0,
  "n": 65,
  "wins": 65,
  "net": 3177.5001
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/sep/sep18/PHASE12D_R20.json"
}
```

### Oct 9:30 PM — oct15 (installed: r77c06)

#### BEST-BY-UNSEEN: 12d_r2c01_D12_K-A1.5

```json
{
 "name": "12d_r2c01_D12_K-A1.5",
 "spec": {
  "name": "12d_r2c01_D12_K-A1.5",
  "compA": {
   "kind": "board",
   "K": 1.5,
   "levels": [
    "side",
    "ss",
    "quote"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 6.25,
   "levels": [
    "side",
    "ss",
    "ss_epxq"
   ]
  },
  "wA": 0.35,
  "third": {
   "kind": "none",
   "weight": 0.0
  },
  "mutation": "D12:K-A1.5 from 12d_D4_K-B6.25",
  "veto": {
   "level": "ss_trq_posq",
   "mode": "veto",
   "thr": 10.0
  },
  "veto2": {
   "level": "ss_week",
   "mode": "veto",
   "thr": 0.0
  }
 },
 "rule": {
  "family": "dir_trq_week",
  "cells": [
   [
    1,
    1,
    3
   ]
  ],
  "action": "flip",
  "name": "12c_C3_flip-dir_trq_week-BUY-1-3"
 },
 "unseen": {
  "win_pct": 61.7647,
  "n": 68,
  "wins": 42,
  "net": 554.0912
 },
 "disc": {
  "win_pct": 79.6875,
  "n": 64,
  "wins": 51,
  "net": 2336.9987
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/oct/oct15/PHASE12D_R2.json"
}
```

#### BEST-BY-DISC: 12e_r28c09_D13_ctx-A-posq_wday

```json
{
 "name": "12e_r28c09_D13_ctx-A-posq_wday",
 "spec": {
  "name": "12e_r28c09_D13_ctx-A-posq_wday",
  "compA": {
   "kind": "board",
   "K": 2.5,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 2.5,
   "levels": [
    "side",
    "ss",
    "ss_epxq"
   ]
  },
  "wA": 0.35,
  "third": {
   "kind": "none",
   "weight": 0.0
  },
  "mutation": "D13:ctx-A-posq_wday from 12e_r22c05_D12_K-A2.5",
  "veto": {
   "level": "ss_trq_posq",
   "mode": "veto",
   "thr": 10.0
  },
  "veto2": {
   "level": "ss_week",
   "mode": "veto",
   "thr": 0.0
  },
  "blend": "evpw"
 },
 "rule": {
  "family": "dir_wday",
  "cells": [
   [
    0,
    2
   ]
  ],
  "action": "redeal"
 },
 "unseen": {
  "win_pct": 36.7647,
  "n": 68,
  "wins": 25,
  "net": -351.1795
 },
 "disc": {
  "win_pct": 98.4375,
  "n": 64,
  "wins": 63,
  "net": 3256.0014
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12e/oct/oct15/PHASE12E_R28.json"
}
```

### Oct 11:30 PM — oct17 (installed: r75c06)

#### BEST-BY-UNSEEN: 12e_r25_dir_week_dir_week-plus-1-cell

```json
{
 "name": "12e_r25_dir_week_dir_week-plus-1-cell",
 "spec": {
  "name": "12e_E7_B-drop3",
  "compA": {
   "kind": "board",
   "K": 8.0,
   "levels": [
    "side",
    "ss",
    "ss_epxr"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 20.0,
   "levels": [
    "side",
    "ss"
   ]
  },
  "wA": 0.15,
  "third": {
   "kind": "none",
   "weight": 0.0
  },
  "mutation": "12e-E7:compB drop 3rd level ss_wday (levels now ['side', 'ss']) from 12e_r22c08_D15_swap",
  "veto": {
   "level": "ss_week",
   "mode": "veto",
   "thr": 0.0
  },
  "blend": "prod",
  "veto2": {
   "level": "ss_wday",
   "mode": "veto",
   "thr": 0.0
  }
 },
 "rule": {
  "family": "dir_week",
  "cells": [
   [
    0,
    4
   ],
   [
    0,
    5
   ]
  ],
  "action": "flip"
 },
 "unseen": {
  "win_pct": 55.8824,
  "n": 68,
  "wins": 38,
  "net": 895.6523
 },
 "disc": {
  "win_pct": 60.9375,
  "n": 64,
  "wins": 39,
  "net": 1206.4982
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12e/oct/oct17/PHASE12E_R25.json"
}
```

#### BEST-BY-DISC: 12e_r1c04_D13_ctx-A-posq_wday

```json
{
 "name": "12e_r1c04_D13_ctx-A-posq_wday",
 "spec": {
  "name": "12e_r1c04_D13_ctx-A-posq_wday",
  "compA": {
   "kind": "board",
   "K": 5.0,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "compB": null,
  "wA": 0.9,
  "third": {
   "kind": "none",
   "weight": 0.0
  },
  "mutation": "D13:ctx-A-posq_wday from r94c02_child"
 },
 "rule": null,
 "unseen": {
  "win_pct": 39.7059,
  "n": 68,
  "wins": 27,
  "net": 141.6486
 },
 "disc": {
  "win_pct": 96.875,
  "n": 64,
  "wins": 62,
  "net": 2581.4997
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12e/oct/oct17/PHASE12E_R1.json"
}
```

### Oct 12:30 AM — oct18 (installed: r48c10)

#### BEST-BY-UNSEEN: 12e_r1c00_D12_K-A1.5

```json
{
 "name": "12e_r1c00_D12_K-A1.5",
 "spec": {
  "name": "12e_r1c00_D12_K-A1.5",
  "compA": {
   "kind": "board",
   "K": 1.5,
   "levels": [
    "side",
    "ss",
    "ss_wday"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 28.8,
   "levels": [
    "side",
    "ss",
    "ss_posq"
   ]
  },
  "wA": 0.15,
  "third": {
   "kind": "pos",
   "weight": 0.25
  },
  "mutation": "D12:K-A1.5 from r48c10_child"
 },
 "rule": {
  "family": "sym_dir",
  "cells": [
   [
    22,
    1
   ],
   [
    3,
    0
   ]
  ],
  "action": "flip"
 },
 "unseen": {
  "win_pct": 63.2353,
  "n": 68,
  "wins": 43,
  "net": 1277.1291
 },
 "disc": {
  "win_pct": 43.75,
  "n": 64,
  "wins": 28,
  "net": 308.4997
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12e/oct/oct18/PHASE12E_R1.json"
}
```

#### BEST-BY-DISC: 12e_r22_12e_E6_sym-redeal-n2

```json
{
 "name": "12e_r22_12e_E6_sym-redeal-n2",
 "spec": {
  "name": "12e_r21c08_D12_K-A12",
  "compA": {
   "kind": "board",
   "K": 12.0,
   "levels": [
    "side",
    "ss",
    "ss_wday"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 2.5,
   "levels": [
    "side",
    "ss",
    "ss_posq"
   ]
  },
  "wA": 0.15,
  "third": {
   "kind": "pos",
   "weight": 0.25
  },
  "mutation": "D12:K-A12 from 12e_r17c10_D12_K-B2.5",
  "veto2": {
   "level": "ss_wday",
   "mode": "veto",
   "thr": 0.0
  },
  "blend": "min",
  "veto": {
   "level": "ss",
   "mode": "boost",
   "thr": 10.0,
   "delta": 0.1
  }
 },
 "rule": {
  "family": "sym_dir",
  "cells": [],
  "action": "redeal",
  "mode": "streak_loss_sym",
  "streak_n": 2,
  "scope": "sym",
  "name": "12e_E6_sym-redeal-n2"
 },
 "unseen": {
  "win_pct": 27.9412,
  "n": 68,
  "wins": 19,
  "net": -753.9685
 },
 "disc": {
  "win_pct": 71.875,
  "n": 64,
  "wins": 46,
  "net": 1513.0002
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12e/oct/oct18/PHASE12E_R22.json"
}
```

### Nov 7:30 PM — nov13 (installed: r169c05)

#### BEST-BY-UNSEEN: 12d_r10_sym_dir_streak_loss-streak_n-3->2

```json
{
 "name": "12d_r10_sym_dir_streak_loss-streak_n-3->2",
 "spec": {
  "name": "12d_r8c08_D12_K-A12",
  "compA": {
   "kind": "board",
   "K": 12.0,
   "levels": [
    "side",
    "ss",
    "ss_trq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 3.430144746,
   "levels": [
    "side",
    "ss",
    "ss_posq"
   ]
  },
  "wA": 0.5,
  "third": {
   "kind": "pos10",
   "weight": 0.2
  },
  "mutation": "D12:K-A12 from r169c05_child"
 },
 "rule": {
  "family": "sym_dir",
  "cells": [],
  "action": "redeal",
  "mode": "streak_loss",
  "streak_n": 2,
  "scope": "pair",
  "name": "12d_D5_pair-redeal-n2"
 },
 "unseen": {
  "win_pct": 63.4921,
  "n": 63,
  "wins": 40,
  "net": 854.651
 },
 "disc": {
  "win_pct": 71.875,
  "n": 64,
  "wins": 46,
  "net": 2018.5015
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/nov/nov13/PHASE12D_R10.json"
}
```

#### BEST-BY-DISC: 12d_r4c04_D13_ctx-B-posq_wday

```json
{
 "name": "12d_r4c04_D13_ctx-B-posq_wday",
 "spec": {
  "name": "12d_r4c04_D13_ctx-B-posq_wday",
  "compA": {
   "kind": "board",
   "K": 11.031552000000001,
   "levels": [
    "side",
    "ss",
    "ss_trq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 3.430144746,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "wA": 0.5,
  "third": {
   "kind": "pos10",
   "weight": 0.2
  },
  "mutation": "D13:ctx-B-posq_wday from r169c05_child"
 },
 "rule": {
  "family": "sym_dir",
  "cells": [],
  "action": "redeal3",
  "mode": "streak_loss",
  "streak_n": 3,
  "scope": "pair",
  "name": "12d_D5_pair-redeal-n2"
 },
 "unseen": {
  "win_pct": 34.9206,
  "n": 63,
  "wins": 22,
  "net": -386.5424
 },
 "disc": {
  "win_pct": 89.0625,
  "n": 64,
  "wins": 57,
  "net": 2911.5005
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/nov/nov13/PHASE12D_R4.json"
}
```

### Nov 9:30 PM — nov15 (installed: r16c09)

#### BEST-BY-UNSEEN: 12d_r21_12d_D5_pair-flip-n3

```json
{
 "name": "12d_r21_12d_D5_pair-flip-n3",
 "spec": {
  "name": "12d_D4_K-A1.5",
  "compA": {
   "kind": "board",
   "K": 1.5,
   "levels": [
    "side",
    "ss",
    "ss_trq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 2.5,
   "levels": [
    "side",
    "ss",
    "ss_trq_posq"
   ]
  },
  "wA": 0.65,
  "third": {
   "kind": "mom",
   "weight": 0.1
  },
  "mutation": "12d-D4:compA.K 1.2->1.5 from 12d_r19c08_D8_veto-ss_posq_wday",
  "veto": {
   "level": "ss_posq_wday",
   "mode": "veto",
   "thr": 0.0
  }
 },
 "rule": {
  "family": "sym_dir",
  "cells": [],
  "action": "flip",
  "mode": "streak_loss",
  "streak_n": 3,
  "scope": "pair",
  "name": "12d_D5_pair-flip-n3"
 },
 "unseen": {
  "win_pct": 63.4921,
  "n": 63,
  "wins": 40,
  "net": 1301.5237
 },
 "disc": {
  "win_pct": 86.1538,
  "n": 65,
  "wins": 56,
  "net": 3112.5002
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/nov/nov15/PHASE12D_R21.json"
}
```

#### BEST-BY-DISC: 12c_r10c11_D13_ctx-A-posq_wday

```json
{
 "name": "12c_r10c11_D13_ctx-A-posq_wday",
 "spec": {
  "name": "12c_r10c11_D13_ctx-A-posq_wday",
  "compA": {
   "kind": "board",
   "K": 1.7999999999999998,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 4.05,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "wA": 0.65,
  "third": {
   "kind": "none",
   "weight": 0.0
  },
  "mutation": "D13:ctx-A-posq_wday from 12c_r6c02_D13_ctx-B-posq_wday",
  "veto": {
   "level": "ss_trq_posq",
   "mode": "veto",
   "thr": 5.0
  }
 },
 "rule": null,
 "unseen": {
  "win_pct": 34.9206,
  "n": 63,
  "wins": 22,
  "net": 364.0836
 },
 "disc": {
  "win_pct": 100.0,
  "n": 65,
  "wins": 65,
  "net": 4251.5042
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12c/nov/nov15/PHASE12C_R10.json"
}
```

### Nov 11:30 PM — nov17 (installed: r8c03)

#### BEST-BY-UNSEEN: 12c_C3_flip-dir_week_jpy-BUY-3-0

```json
{
 "name": "12c_C3_flip-dir_week_jpy-BUY-3-0",
 "spec": {
  "name": "12c_C1_veto-epxr-thr0",
  "compA": {
   "kind": "board",
   "K": 1.6875,
   "levels": [
    "side",
    "ss",
    "ss_posq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 12.0,
   "levels": [
    "side",
    "ss",
    "ss_posq"
   ]
  },
  "wA": 0.5,
  "third": {
   "kind": "none",
   "weight": 0.0
  },
  "mutation": "12c-C1:veto ss_epxr thr 0 from 12c_r8c11_D12_K-B12",
  "veto": {
   "level": "ss_epxr",
   "mode": "veto",
   "thr": 0.0
  }
 },
 "rule": {
  "family": "dir_week_jpy",
  "cells": [
   [
    1,
    3,
    0
   ]
  ],
  "action": "flip",
  "name": "12c_C3_flip-dir_week_jpy-BUY-3-0"
 },
 "unseen": {
  "win_pct": 58.7302,
  "n": 63,
  "wins": 37,
  "net": 832.8811
 },
 "disc": {
  "win_pct": 73.8462,
  "n": 65,
  "wins": 48,
  "net": 2241.0012
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12c/nov/nov17/PHASE12C_R11.json"
}
```

#### BEST-BY-DISC: 12c_r11c06_D13_ctx-A-posq_wday

```json
{
 "name": "12c_r11c06_D13_ctx-A-posq_wday",
 "spec": {
  "name": "12c_r11c06_D13_ctx-A-posq_wday",
  "compA": {
   "kind": "board",
   "K": 1.6875,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 10.0,
   "levels": [
    "side",
    "ss",
    "ss_posq"
   ]
  },
  "wA": 0.5,
  "third": {
   "kind": "none",
   "weight": 0.0
  },
  "mutation": "D13:ctx-A-posq_wday from 12c_r5c05_D5_blend-prod",
  "veto": {
   "level": "ss_week",
   "mode": "boost",
   "thr": 5.0,
   "delta": 0.05
  },
  "blend": "prod"
 },
 "rule": null,
 "unseen": {
  "win_pct": 41.2698,
  "n": 63,
  "wins": 26,
  "net": 101.9684
 },
 "disc": {
  "win_pct": 96.9231,
  "n": 65,
  "wins": 63,
  "net": 3509.5011
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12c/nov/nov17/PHASE12C_R11.json"
}
```

### Dec 5:30 PM (94u) — 94u (installed: s191_c10)

#### BEST-BY-UNSEEN: dp8_r9c08_D12_K-B1.5

```json
{
 "name": "dp8_r9c08_D12_K-B1.5",
 "spec": {
  "name": "dp8_r9c08_D12_K-B1.5",
  "compA": {
   "kind": "board",
   "K": 12.0,
   "levels": [
    "side",
    "ss",
    "ss_posq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 1.5,
   "levels": [
    "side",
    "ss",
    "ss_trq"
   ]
  },
  "wA": 0.5,
  "third": {
   "kind": "none",
   "weight": 0.0
  },
  "mutation": "D12:K-B1.5 from dp8_r7c05_D12_K-B20"
 },
 "rule": {
  "family": "dir_dommod7",
  "cells": [
   [
    1,
    3
   ]
  ],
  "action": "ninth_flip",
  "mode": "cell_w2"
 },
 "unseen": {
  "win_pct": 65.0794,
  "n": 63,
  "wins": 41,
  "net": 1442.3152
 },
 "disc": {
  "win_pct": 70.5882,
  "n": 68,
  "wins": 48,
  "net": 1337.0018
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/dec-push/phase-8/dec/94u/DEC_PUSH_P8_R9.json"
}
```

#### BEST-BY-DISC: 12d_r27c01_D13_ctx-B-posq_wday

```json
{
 "name": "12d_r27c01_D13_ctx-B-posq_wday",
 "spec": {
  "name": "12d_r27c01_D13_ctx-B-posq_wday",
  "compA": {
   "kind": "board",
   "K": 1.2,
   "levels": [
    "side",
    "ss",
    "ss_trq_posq"
   ]
  },
  "compB": {
   "kind": "ssp",
   "K": 1.5,
   "levels": [
    "side",
    "ss",
    "ss_posq_wday"
   ]
  },
  "wA": 0.5,
  "third": {
   "kind": "mom",
   "weight": 0.1
  },
  "mutation": "D13:ctx-B-posq_wday from 12d_r26c04_D12_K-B1.5"
 },
 "rule": {
  "family": "dir_week",
  "cells": [
   [
    0,
    5
   ]
  ],
  "action": "redeal"
 },
 "unseen": {
  "win_pct": 39.6825,
  "n": 63,
  "wins": 25,
  "net": -90.5935
 },
 "disc": {
  "win_pct": 100.0,
  "n": 68,
  "wins": 68,
  "net": 3402.0001
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/dec/94u/PHASE12D_R27.json"
}
```

### Dec 7:30 PM (94w) — 94w (installed: u39_c11)

#### BEST-BY-UNSEEN: 12c_r15c00_child

```json
{
 "name": "12c_r15c00_child",
 "spec": {
  "name": "12c_r15c00_child",
  "kind": "blend",
  "levels": [
   "side",
   "ss",
   "ss_posq"
  ],
  "K": 30,
  "chain": "C3",
  "sl": 30.0,
  "tp": 90.0,
  "levels_b": [
   "side",
   "ss",
   "posq_phase"
  ],
  "K_b": 10,
  "blend_w": 0.5,
  "chain_b": "C13"
 },
 "rule": null,
 "unseen": {
  "win_pct": 55.5556,
  "n": 63,
  "wins": 35,
  "net": 511.8906
 },
 "disc": {
  "win_pct": 61.7647,
  "n": 68,
  "wins": 42,
  "net": 1008.9982
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12c/dec/94w/PHASE12C_R15.json"
}
```

#### BEST-BY-DISC: 12d_r9c08_child

```json
{
 "name": "12d_r9c08_child",
 "spec": {
  "name": "12d_r9c08_child",
  "kind": "blend",
  "levels": [
   "side",
   "ss",
   "ss_posq_wd"
  ],
  "K": 9,
  "chain": "C11",
  "sl": 30.0,
  "tp": 90.0,
  "levels_b": [
   "ss",
   "ss_posq_phase"
  ],
  "K_b": 2,
  "blend_w": 0.5,
  "chain_b": "C7"
 },
 "rule": null,
 "unseen": {
  "win_pct": 38.0952,
  "n": 63,
  "wins": 24,
  "net": -173.5343
 },
 "disc": {
  "win_pct": 95.5882,
  "n": 68,
  "wins": 65,
  "net": 3010.0002
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/dec/94w/PHASE12D_R9.json"
}
```

### Dec 8:30 PM (94x) — 94x (installed: v39_c02)

#### BEST-BY-UNSEEN: dp13_r1_U1-94x_K7.1429

```json
{
 "name": "dp13_r1_U1-94x_K7.1429",
 "spec": {
  "kind": "tab",
  "K": 7.1429,
  "levels": [
   "side",
   "ss",
   "ss_patx"
  ],
  "name": "dp13_r1_U1-94x_K7.1429",
  "sl": 30.0,
  "tp": 90.0
 },
 "rule": null,
 "unseen": {
  "win_pct": 58.7302,
  "n": 63,
  "wins": 37,
  "net": 740.2624
 },
 "disc": {
  "win_pct": 82.3529,
  "n": 68,
  "wins": 56,
  "net": 2058.001
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/dec-push/phase-13/dec/94x/DEC_PUSH_P13_R1.json"
}
```

#### BEST-BY-DISC: 12d_r12c06_child

```json
{
 "name": "12d_r12c06_child",
 "spec": {
  "kind": "tab",
  "K": 1,
  "levels": [
   "side",
   "ss",
   "ss_patx_pos",
   "ss_patx"
  ],
  "name": "12d_r12c06_child",
  "sl": 30.0,
  "tp": 90.0
 },
 "rule": null,
 "unseen": {
  "win_pct": 44.4444,
  "n": 63,
  "wins": 28,
  "net": -163.1569
 },
 "disc": {
  "win_pct": 100.0,
  "n": 68,
  "wins": 68,
  "net": 3715.0002
 },
 "source": "/home/hatch/workspace/dec_twelve/precheck70/phase12d/dec/94x/PHASE12D_R12.json"
}
```

## 8. CHANGE LOG

- 2026-12-06: created from phases 12c–12f round files (4,365) + Dec-push round files
  (1,170) + summaries. 72/72 specs present with full spec JSON. Rates verified against
  the Dec 6, 12:06 PM scan. Replaces nothing.

- 2026-12-13 (about 2:27 AM Yangon): 20-SYMBOL UPDATE below (§9). No delete, no install.
- 2026-12-13 (1:39 PM Yangon order): §9 updated to Round 3 current best, each month. Upload only this file, no delete, no install/migrate.

## 9. CURRENT BEST — 20-SYMBOL BOARD (Dec 13, 2026)

**Order (Liam, Dec 13, 12:48 AM):** restart Round 1, 50 rounds, ONLY 20 symbols,
existing 20-symbol as base, base changes each round when improved, December first,
TP dynamic min 50 max under 100, RR 1:3 always, ship limit DISC + UNSEEN both 80%,
every round 10x effective / 10x huge improve toward ship limit, full RAM/full usage
12 hours from Dec 13, 12:59 AM. Update handover + upload now, NO delete old files,
NO cycle install/migrate yet. Supervise after upload/integrate.

**20 symbols:** AUDCAD, AUDCHF, AUDJPY, AUDNZD, AUDUSD, CHFJPY, EURAUD, EURCAD,
EURCHF, EURGBP, EURJPY, EURNZD, EURUSD, GBPJPY, GBPUSD, NZDCAD, NZDUSD, USDCAD,
USDCHF, USDJPY.
**Removed 8 (never candidate on this board):** CADCHF, CADJPY, GBPAUD, GBPCAD,
GBPCHF, GBPNZD, NZDCHF, NZDJPY.

**Method:** existing best design restricted to 20 symbols — score engine re-ranks
40 candidates (20 x 2 directions), best enters every slot, entries/day unchanged.
FIT 2020–2025; Dec FIT Dec 2020–2024, Dec UNSEEN Dec 2025 + Dec 2026 weeks
(Dec 2025 NOT fitted). M5 only, M15 = 3xM5, H1 = 12xM5, save downloads to file
immediately, stored M5 stamps +11h subtract, weekend roll. 3-day live replay
check-table before every final signal, no duplicate within 3 days, check table
saved as self-learning memory and reused. High-overfit test every final signal:
HIGH not fielded, MIDDLE allowed only if robustness passes. ALL-20 fill losing
slots, multi-combination pattern/eq/indicator, max creative, losing slots first,
win trades last 2 years in comparison step.

### Round 3 current best win rate per month — 20-symbol (measured, proxy/unvalidated)

Round 3 complete Dec 13, 2026, 1:26 PM Yangon. Scenario: 20 broker symbols only,
removed 8 never candidate, FIT 2020-2025, Dec UNSEEN Dec 2025 + Dec 2026 weeks
not fitted, TP dynamic 50 to under 100, RR 1:3, ship limit DISC + UNSEEN both
80%. Pooled: FIT 2884/3871 (74.50%), UNSEEN 592/788 (75.13%), combined
3476/4659 (74.61%), DISC 1822/2415 (75.45%). Gain vs Round 2 +150 combined
(FIT +127, UNSEEN +23, DISC +79). Fielded/changed 30/36, Sep skipped verified
ship-ready. TP99 x29, TP90 x2. Overfit NO 15 / MIDDLE 15 / HIGH 0, robustness
PASS, check-table dup3=0, removed-8 picks 0.

| Month | DISC % | Wins to DISC 80 | UNSEEN % | Wins to UNSEEN 80 | Ship 80/80 |
|---|---:|---:|---:|---:|---|
| Jan | 75.52 | 9 | 84.13 | 0 | no |
| Feb | 63.89 | 29 | 75.00 | 3 | no |
| Mar | 68.60 | 24 | 62.12 | 12 | no |
| Apr | 73.02 | 14 | 84.85 | 0 | no |
| May | 65.03 | 28 | 74.60 | 4 | no |
| Jun | 73.66 | 12 | 87.88 | 0 | no |
| Jul | 71.35 | 17 | 71.01 | 7 | no |
| Aug | 84.21 | 0 | 73.02 | 5 | no |
| Sep | 81.77 | 0 | 80.30 | 0 | YES ship-ready |
| Oct | 83.85 | 0 | 68.18 | 8 | no |
| Nov | 83.78 | 0 | 70.00 | 6 | no |
| Dec | 76.89 | 9 | 71.25 | 7 | no |
| **Pooled** | **75.45** |  | **75.13** |  | combined 74.61% |

Ship-ready: Sep only. December distance +9 DISC / +7 UNSEEN wins (was +13/+8
in Round 2). Nearest after Sep: Jan +9/+0, Aug +0/+5. Round 4 read: skip Sep
only (both >=80 verified), mine other 33, December first. Round 4 running in
parallel Dec 13 afternoon; this board is Round 3 final, not Round 4.

Earlier base board (Jan-Jun + Dec older design, Jul-Nov pending) is superseded
by this Round 3 measured 12-month board. Do not mix bases.

### Memory + trade design (Round 3 current best, related files)

- Design source: §7 specs in this file (72 specs, compA/compB/wA/third + rule)
  remain the memory/trade-design source; the 20-symbol board re-ranks 40
  candidates inside that design, overlay cells on removed symbols can never
  be selected. Each sub-cycle keeps its own memory tables, trade design, walk
  ledger and open-trade lock, combined not mixed.
- Round 3 workdir: `job-2025-2026-48h-unseen/rounds-20symbol/round3-best-base/`
  with `ROUND3_20SYM_FINAL.md`, `ROUND3_20SYM_SCOPE.md`,
  `ROUND3_FINAL_JANJUN.md`, `ROUND3_FINAL_JULDEC.md`, `MINING_R3_JANJUN.md`,
  `MINING_R3_JULDEC.md`.
- Best base / picks: `BEST_BASE_R3.json` md5
  `5e6fd1a807cba1497438b3ae63950c7b`, `BEST_BASE_R3_JANJUN.json`,
  `BEST_BASE_R3_JULDEC.json`, `PICKS_R3_JANJUN.json` md5
  `b4f461fa8a2eb4936c6b350bd3108aaa`, `PICKS_R3_JULDEC.json` md5
  `b1fdd2256b2ec042454eda4cfee1a45e`.
- Check-table / replay memory (self-learning, reused, no duplicate within
  3 days): `CHECK_TABLE_R3_JANJUN.json`, `CHECK_TABLE_R3_JULDEC.json`,
  `REPLAY_TABLE_MEMORY_R3_JANJUN.json`, `REPLAY_TABLE_MEMORY_R3_JULDEC.json`.
- Prior rounds: `rounds-20symbol/round1-best-base/ROUND1_20SYM_FINAL.md`,
  `rounds-20symbol/round2-best-base/ROUND2_20SYM_FINAL.md`; 28-symbol history
  `rounds-B-J/roundH-best-base/ROUND_H_FINAL.md` labelled history, not this board.
- Upload scope Dec 13, 1:39 PM order: upload ONLY this handover file
  (`HANDOVER_ALL36_CYCLES_20261206.md`) to dalakrue/StockSystem main. The
  related Round 3 memory/trade-design files above are listed here, not uploaded
  in this step. No old files deleted. No cycle install/migrate.
- App live replay section already live. Supervise step only after app fix /
  cycle integrate / migrate order, then supervise overall result; upload
  read-back verification is done for this file.

**Status Dec 13, 2026, 1:39 PM Yangon order:** Round 3 final board above,
Round 4 running parallel (priority), handover upload in parallel. No delete,
no install.
