# PIPELINE — Dec 1, Steps 1–4 (PRECHECK ONLY)

**Date:** 2026-12-01. **Scope: PRECHECK ONLY.** No check work in any step —
check for all cycles comes only after Step 5 finishes (Liam correction).
No live Twelve API, no API keys, no rounds in this pipeline.
2026 data is NEVER used in research (handover); 2026 rows are shown
separately and excluded from DISC/AUDIT totals.

## Overall progress

| Step | Status | % |
|---|---|---|
| 1. M5 download (2,334 files) | DONE | 100% |
| 2. M15/H1 built from M5 only (2,334 + 2,334 files) | DONE | 100% |
| 3. Precheck memory + trade design + train (precheck only) | **DONE** | **100%** |
| 4. Loss clusters (precheck only) | NOT STARTED — starts only after Step 3 reported | 0% |
| **Overall (4 steps, precheck-only scope)** | | **75%** |

---

## Step 3 — DONE (precheck only)

### Method: reuse-first (Liam correction 2026-12-01)

Precheck memory **already exists — it was NOT rebuilt from scratch**.
Source reused: **80 precheck files, 2020-04 to 2026-11**,
`data/twelve_memory/*_precheck.json` (repo `dalakrue/StockSystem`).
A from-scratch rebuild was started, then **stopped** on Liam's correction
(driver + 4 workers killed, 0 processes left). The 5 files it produced
before the stop are kept as a supplement only (see §3.4) — they are NOT
the Step 3 basis.

What Step 3 did (new work):
1. **Arranged existing precheck memory by time** — all 80 files, per
   cycle / year / month, DISC vs audit split.
2. **Trained** on it: pick-level dataset with week-of-month, weekday,
   check time, era, symbol, side, layer, source, mult, net.
3. **Built the precheck TRADE DESIGN** (new — §3.3), grounded in the
   arranged memory.

Files written (Step 3 deliverables, `~/workspace/stock-system/memory_dec1/`):
- `precheck_memory_by_time.json` — per-file + per-cycle rollups (DISC /
  audit / 2026), totals, empty-slot counts, design inputs.
- `precheck_picks.json` — 1,972 settled fill picks, one row each, with
  week-of-month / weekday / hour / era / layer / source / mult / net.
- `precheck/` — 5 supplementary new-build files (Dec 1 Twelve-M5 build,
  see §3.4).

### 3.1 Precheck memory by time — per-cycle nets

Nets are the files' own `fill.picks` nets (old build; some partial nets
are 48h-cap exits — see caveats). DISC = 2020–2023, AUDIT = 2024–2025.

| Cycle | Month | DISC settled | DISC win% | DISC net | AUDIT settled | AUDIT win% | AUDIT net | 2026 settled | 2026 net | Entries/day (all) |
|---|---|---|---|---|---|---|---|---|---|---|
| cycle60k | Jan | 120 | 40.00% | **+696.0** | 73 | 35.62% | −108.6 | 20 | +39.7 | 1.66 |
| cycle85s | Feb | 172 | 44.19% | **+1,947.5** | 105 | 36.19% | −18.8 | 60 | −298.8 | 2.83 |
| cycle86o | Mar | 22 | 59.09% | **+813.0** | 18 | 33.33% | +93.0 | 5 | +77.5 | 0.35 |
| cycle87p | Apr | 39 | 58.97% | **+653.5** | 21 | 23.81% | −76.0 | 11 | −55.5 | 0.52 |
| cycle88t | May | 0 | — | **0** | 0 | — | 0 | 0 | 0 | 2.34 |
| cycle89x | Jun | 0 | — | **0** | 0 | — | 0 | 0 | 0 | 1.23 |
| cycle78m | Jul | 231 | 28.14% | **−212.5** | 129 | 33.33% | +145.0 | 67 | −182.2 | 2.92 |
| cycle67w | Aug | 31 | 51.61% | **+124.0** | 38 | 42.11% | −65.5 | 20 | +44.5 | 0.61 |
| cycle91z | Sep | 190 | 36.84% | **+486.0** | 95 | 37.89% | +238.6 | 66 | −47.0 | 2.32 |
| cycle92l | Oct | 144 | 36.81% | **+345.0** | 68 | 33.82% | +70.0 | 32 | +141.5 | 1.66 |
| cycle93aj | Nov | 38 | 52.63% | **+885.5** | 23 | 43.48% | +165.8 | 13 | +134.4 | 0.52 |
| cycle94t | Dec | 83 | 0.00% | **−97.5** | 38 | 0.00% | 0 | 0 | 0 | 0.98 |
| **TOTAL** | | **1,070** | **35.89%** | **+5,640.5** | **608** | **33.39%** | **+443.5** | **294** | **−145.9** | **1.50** |

Totals (all years incl. 2026): 2,507 delivered, 1,972 settled, 682 wins,
34.58% win, net **+5,938.1**, 1,669 processed days, 1.50 entries/day,
555 data-error slots, 2,193 empty slots (processed slots with no
delivered pick — the re-deal pool).

Cross-check: DISC total +5,640.5 reproduces the 2026-11-30 precheck net
table (`PRECHECK_NET_ALL_CYCLES.md`) exactly, per cycle and in total.

**Entries/day vs the 2.5 target:** only Feb (2.83) and Jul (2.92) are
≥ 2.5. Under 2.5: Jan 1.66, Mar 0.35, Apr 0.52, May 2.34, Jun 1.23,
Aug 0.61, Sep 2.32, Oct 1.66, Nov 0.52, Dec 0.98. The design must lift
entries/day without reducing it anywhere (see §3.3.6).

### 3.2 Train summary (what the memory teaches)

Settled fill picks only (1,972). Win% / net by layer, source, mult
(full tables in `precheck_memory_by_time.json` → `design_inputs`):

- **Layers:** `repl` 21/21 wins, 100%, +577.5 (small-n, keep, watch).
  `win` 74 picks, 48.65%, +1,185.8 (Nov only). `first` 479 picks,
  35.91%, +1,534.6. `persym` 803 picks, 31.88%, +2,405.0 (largest
  layer). `vote3_prot` 71 picks, 43.66%, +522.0 (Apr only). `A` 197
  picks, 27.41%, −240.0. `W` 230 picks, 30.87%, −9.7. `ece` 6 picks,
  0 wins, −195.0. `add` 2 picks, 100%, +55.0.
- **Sources:** `PW` 41 picks, 51.22%, +689.9. `LVD` 33 picks, 45.45%,
  +495.9. `MAIN` 258 picks, 40.31%, +1,610.6. `CTRL` 405 picks,
  39.75%, +2,249.4. `BMR` 21/21, 100%, +577.5 (same rows as `repl`).
  `DB` 153 picks, 28.76%, −186.0. `ECE` 6 picks, 0 wins, −195.0.
  `GOVPROT` 50 picks, net 0.0; `PHC` 68 picks, net 0.0 — both are
  Dec's unresolved exits (see caveats).
- **Mult (round buckets, n≥12):** 0.5 → 50 picks, 52.0%, +1,121.0.
  0.75 → 19 picks, 52.63%, +162.5. 1.0 → 40 picks, 40.0%, +120.2.
  1.5 → 182 picks, 33.52%, +191.3. 1.75 → 12 picks, 25.0%, −171.9
  (only losing round-mult bucket). 2.0 → 120 picks, 40.83%, +1,128.2.
  3.0 → 153 picks, 43.14%, +801.6. (Long tail of float mults is n=1
  each — noise, not signal.)
- **Eras:** DISC win 35.89% / net +5,640.5; AUDIT win 33.39% / net
  +443.5. The edge is DISC-concentrated; audit holds positive net
  but at a lower win rate.

### 3.3 Precheck TRADE DESIGN (new, built Step 3)

**3.3.1 Universe & data.** 28 FX symbols only (no XAUUSD, GBPCAD in).
Twelve Data M5 only; M15 = 3×M5, H1 = 12×M5 (open first, high max,
low min, close last, volume sum). 28/28 gate at every evaluation;
<28 symbols with bars = DATA ERROR, never a guessed signal.

**3.3.2 Timing — PRECHECK LAW.** Calculation starts at check −11 min,
result ~check −8 min, **NO entry then**; entry is at **check −1 min**.
Bars end before entry: M5 to check −20, H1 sig bar completed by
check −30, M15 ends check −30 with the entry bar (check −15)
synthesised flat at the last completed M15 close. Check time and
entry time are NOT the same for precheck (unlike check).

**3.3.3 Entry.** The cycle's own eq panel pick (MAIN first layer).
If a slot has NO main pick, the **second-best candidate becomes the
main entry**: panel `second_best` first; else the cycle's `_slot_rows`
ranking — 2nd admitted row, else top admitted row undealt, else best
non-admitted row — ranked by entry-condition value, never by realised
net. Near-miss rows (band position only, condition not met) are NOT
promoted. Rationale: 2,193 empty precheck slots in existing memory
are the re-deal pool; leaving them empty is what holds entries/day
at 1.50.

**3.3.4 Exit.** TP **+90 pips** / SL **−30 pips**, cost **2.5 pips** →
WIN +87.5 / LOSS −32.5. SL-first per bar (if SL and TP fall in the
same bar, the trade books as a STOP). **No 48h cap** — trades run to
TP/SL only; unsettled at the end of available forward bars = OPEN.
(Liam order 2026-11-30; this overrides the handover's sizing note
that lists a 48h cap — recorded conflict, Liam's later order stands.)

**3.3.5 Filters (evidence, from §3.2 — design rules, not validated
gains).**
- KEEP: mult 0.5 / 0.75 / 2.0 / 3.0; layers `repl`, `win`, `first`,
  `persym`, `vote3_prot`; sources `PW`, `LVD`, `MAIN`, `CTRL`.
- FLAG (do not hard-block in design; Step 4 cluster work decides):
  mult 1.75 (12 picks, 25.0%, −171.9); layer `A` (27.41%, −240.0);
  source `DB` (28.76%, −186.0).
- BLOCK as second-best filler: **ECE fallback** — 6 picks, 0 wins,
  −195.0 in stored precheck memory. An ECE row may never be promoted
  to fill an empty slot.
- December carry-settle: Dec exits cross into January. The old
  build books 118 Dec picks at net 0.0 (sources GOVPROT/PHC). Design
  rule: Dec picks are settled across the January boundary with the
  same TP/SL outcome, never booked 0.
- May/Jun fill: the old build records 0 settled fill picks for May
  (351 delivered) and Jun (181 delivered) — the picks are persym /
  gapd / redeal layers, not MAIN first layer. Design rule: May/Jun
  precheck memory is built from the panel's delivered picks with
  forward-M5 settlement (as the Dec-1 new build does, §3.4), not
  from the fill layer alone.

**3.3.6 Entries/day guard (standing law).** No cycle process may ever
reduce entries per day. Target ≥ 2.5/day. The second-best re-deal
(§3.3.3) is the mechanism that fills empty slots; a design change
that drops a pick without a 1-for-1 replacement is rejected.

**3.3.7 Sizing.** 0.01 lots flat (handover live-rules sizing). 48h cap
removed (§3.3.4). Margin at exact 1:1000 per symbol; Doo Prime
stop-out 30%.

**3.3.8 Validation standard.** DISC-fit, audit-validate. 2026 data
excluded from research. A design change counts only if it improves
(or holds) win rate in BOTH eras without reducing entries/day.

### 3.4 Supplement — 5 new-build precheck files (Dec 1, Twelve M5)

Built by `build_memory_dec1.py` from local Twelve M5 before the
rebuild was stopped on Liam's reuse correction. Settlement: forward
M5, SL-first, TP 90 / SL 30, cost 2.5, no 48h cap; entry at check −1
(precheck law). Kept as a consistency check, NOT the Step 3 basis.

| File | Delivered | Settled | Wins | Net | 2nd-best | Data err |
|---|---|---|---|---|---|---|
| cycle60k_2020-01_precheck | 0 | 0 | 0 | 0 | 0 | 69 |
| cycle85s_2020-02_precheck | 0 | 0 | 0 | 0 | 0 | 60 |
| cycle85s_2021-02_precheck | 59 | 59 | 23 | +842.5 | 0 | 1 |
| cycle86o_2020-03_precheck | 24 | 24 | 8 | +180.0 | 15 | 42 |
| cycle87p_2020-04_precheck | 57 | 57 | 10 | −652.5 | 57 | 9 |

Consistency check: Feb 2021 new build 59 delivered / 23 wins /
+842.5 vs old build 60 delivered / 32 wins / +822.5 — same net
ballpark under different settlement (no-48h forward-M5 vs old
48h-cap fill). Jan/Feb 2020 deliver 0: no M5 data Jan–Feb 2020 for
9 symbols (known download gap), so the 28/28 gate fails every slot.

### 3.5 Known issues / caveats (carried into Step 4)

1. Old-build `fill.picks` nets include partial/48h-cap exits (e.g.
   nets like +13.99, +66.99, −42.5) — the design's no-48h settlement
   (§3.3.4) will re-price these when memory is rebuilt; until then
   the arranged nets above are the recorded basis, not a no-48h basis.
2. Old-build precheck `entry_time` = check time, not check −1 min.
   The design adopts check −1 (§3.3.2); the arranged memory does not
   yet reflect that 1-minute shift.
3. May/Jun: 0 settled fill picks (layers only) — design rule in
   §3.3.5 covers it; the numbers in §3.1 for May/Jun are delivered
   counts, not settled performance.
4. Dec: 121 settled nominal, but 118 carry net 0.0 (unresolved
   January exits); true Dec net is understated by the carry-settle
   rule (§3.3.5).
5. 555 data-error slots and 2,193 empty slots in existing memory —
   the empty slots are Step 4's re-deal / cluster-eq material.
6. Nov/Dec cycle files used for live signals are the R20 files, whose
   R2/R4/R6/R8/R11 re-deal layers are proxy-only / unvalidated
   (Rounds 1–30 result: validated +0.00pp both months). The trade
   design does not rely on them.

---

## Step 4 — NOT STARTED

Starts only after Step 3 is reported (this file). Scope, per Liam:
loss clusters on **precheck only**, in **only 3 patterns** — week of
month, day of week, check time — and write eq for every net-negative
cluster. Input: `memory_dec1/precheck_picks.json` (1,972 settled
picks) + `precheck_memory_by_time.json`.
