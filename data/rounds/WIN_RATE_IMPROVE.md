# Win-rate improvement — proposed new style vs baseline (cycle60k, January)

**Method (stored files only, read-only, no repo edits, no live API):**
net = sum of `fill.picks[].net`, settled only (settled = pick net is not null), win = net > 0,
win% = wins / settled. `delivered` joined to `fill.picks` by symbol + entry_time (100% join in every file).
Files: `data/twelve_memory/cycle60k_2021-01.json` … `2026-01.json` (Twelve) and
`data/walk_ledgers_hist/cycle60k_2016.json` … `2025.json` (archive).
DISC = Twelve Jan 2021–2023 / archive Jan 2016–2023; audit = Twelve Jan 2024–2026 / archive Jan 2024–2025.
Baselines reproduce `EQ_WHOLE_DISC_JAN.md` exactly.

**Scenarios:** A = P1 hard-block tercile −1 / ECE; B = P2 drop EURUSD 17 BUY t1 x2.0 entirely;
C = P4 block ISO week 5 entirely; D = B + C (overlap handled: 9 picks are both, DISC 2, audit 7 — not double-counted);
E = P6 refit gate, admit only cells with stored DISC win rate ≥ 0.5 (verified: only GBPUSD 13 BUY t1 x3.0, 54.55%, 6/11);
F = best combined realistic: P1 on archive + B + C on Twelve.

## Headline — Twelve (the cell system)

| Set | Baseline win% | Baseline net | F (B+C) win% | F net | Δ win% | Δ net |
|---|---|---|---|---|---|---|
| Twelve DISC 2021–2023 | 42.86% (48/112) | +696.0 | 46.34% (38/82) | +675.5 | **+3.48pp** | −20.5 |
| Twelve audit 2024–2026 | 39.77% (35/88) | −68.9 | 48.00% (24/50) | +235.2 | **+8.23pp** | +304.1 |
| Twelve overall 2021–2026 | 41.50% (83/200) | +627.1 | 46.97% (62/132) | +910.7 | **+5.47pp** | +283.6 |
| Twelve Jan 2021 only | 38.46% (15/39) | +47.0 | 42.86% (12/28) | +122.5 | **+4.40pp** | +75.5 |

Note the DISC paradox: F raises DISC win% (+3.48pp) but **lowers** DISC net by 20.5 pips,
because B removes EURUSD 17 BUY, a DISC winner (+85.5), while C only adds back +65.0.
The audit (out-of-sample) is where F pays: +8.23pp and +304.1 pips, turning a losing era positive.

## All scenarios — Twelve

| Scenario | DISC win% (Δpp) | DISC net (Δ) | Audit win% (Δpp) | Audit net (Δ) | Overall win% (Δpp) | Overall net (Δ) |
|---|---|---|---|---|---|---|
| Baseline | 42.86% | +696.0 | 39.77% | −68.9 | 41.50% | +627.1 |
| A. P1 block ECE | 42.86% (+0.00) | +696.0 (+0.0) | 39.77% (+0.00) | −68.9 (+0.0) | 41.50% (+0.00) | +627.1 (+0.0) |
| B. P2 drop EURUSD 17 BUY | 45.24% (+2.38) | +610.5 (−85.5) | 45.90% (+6.13) | +191.1 (+260.0) | 45.52% (+4.02) | +801.6 (+174.5) |
| C. P4 block week 5 | 43.64% (+0.78) | +761.0 (+65.0) | 43.06% (+3.28) | +137.7 (+206.6) | 43.41% (+1.91) | +898.7 (+271.6) |
| D. B+C | 46.34% (+3.48) | +675.5 (−20.5) | 48.00% (+8.23) | +235.2 (+304.1) | 46.97% (+5.47) | +910.7 (+283.6) |
| E. P6 GBPUSD t1 only | 54.55% (+11.69) | +221.5 (−474.5) | 33.33% (−6.44) | +35.5 (+104.4) | 42.31% (+0.81) | +257.0 (−370.1) |

A does nothing on Twelve (0 ECE picks there). E is the warning case: the biggest DISC win% jump
(+11.69pp) comes with the biggest net loss (−474.5 DISC, −370.1 overall), because it drops
GBPCHF 11 BUY (48.48% win, but +370.0 net — the best cell). Win% up does **not** mean net up.
E also fails out-of-sample on win% (audit −6.44pp).

## Archive (the old walk — all ECE, no cells)

| Scenario | DISC win% | DISC net | Overall win% | Overall net |
|---|---|---|---|---|
| Baseline | 7.36% (31/421) | −9,962.5 | 7.45% (38/510) | −12,015.0 |
| A. P1 block ECE | — (0 picks, 0 settled) | 0.0 | — (0 picks) | 0.0 |
| C. P4 block week 5 | 7.65% (29/379, +0.29pp) | −8,837.5 (+1,125.0) | 7.69% (35/455, +0.24pp) | −10,587.5 (+1,427.5) |
| B / D | same as baseline / same as C | — | same | — |

P1 on archive leaves **0 picks / 0 net — win% is undefined, not 0% and not 100%**.
It removes −9,962.5 pips of DISC loss (and −12,015.0 overall) by not trading at all on the broken feed.
B does nothing on archive (no EURUSD 17 BUY cell picks — archive has no cell picks at all).
Jan 2021 archive: baseline 0/40, −1,300.0 → P1: 0 picks, 0.0 net; B/C/D: no change.

## Jan 2021 alone (Twelve, for context)

| Scenario | Win% | Net |
|---|---|---|
| Baseline | 38.46% (15/39) | +47.0 |
| B. drop EURUSD 17 BUY | 42.86% (12/28, +4.40pp) | +122.5 (+75.5) |
| C. block week 5 | 38.46% (+0.00pp) | +47.0 (+0.0) — no week-5 picks in Jan 2021 |
| D. B+C | 42.86% (+4.40pp) | +122.5 (+75.5) |
| E. GBPUSD t1 only | 20.00% (1/5, −18.46pp) | −42.5 (−89.5) |

## Caveats — read before quoting these numbers

1. **In-sample filter effects, NOT a re-walk.** Blocking a pick changes later fill state
   (1-open-per-symbol, second-pick gate, protection), so a real re-walk will differ.
   DISC numbers are fitted on the same data they are measured on; audit is the honest test.
2. **P2 full drop is an upper bound.** The actual proposal is agree-only / second-pick-only,
   which cannot be computed from stored files (agreement status is not recorded).
   Its real effect will be smaller than B/D above.
3. **P1 on archive = 0 picks.** Report as "0 picks / 0 net", never as a win%.
4. **Win% and net can move opposite ways** (DISC D: win% +3.48pp, net −20.5; E: win% +11.69pp, net −474.5).
   Judge the new style on net and on audit, not on DISC win% alone.
5. **Small n.** DISC week 5 is 4 picks (2 settled); audit week 5 is 21 picks. E's gate rests on 11 settled picks.
6. **Files not re-verified vs live GitHub** except the two Jan 2021 files (see `EQ_WHOLE_DISC_JAN.md` §7).
   Jan 2026 Twelve file is partial (20 picks / 63 slots).
