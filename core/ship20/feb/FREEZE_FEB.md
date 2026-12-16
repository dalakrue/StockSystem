# FREEZE FEB — Feb R12 ship20 (Dec 14, 2026, about 9:55 PM Yangon)
Light stored JSON/code parse only, sequential. No bar loads/re-walk, no live
API, no push/install/delete. R16 parallel, RAM-low protected.
Proxy/unvalidated, 20-symbol, Feb DISC 146/180 81.11% / UNSEEN 50/60
83.33% ship 80/80, TP99/SL33 RR 1:3 final all 3 slots, dup3=0,
filed settlement TP/SL + 48h-cap cost 2.5 SL-first (not TP/SL-only),
FIT 2021–2025 / DISC 2021–2023 / UNSEEN 2026.

File: `FREEZE_FEB.json` md5 `ed861e7de3d9e8d6bd6466953bd580ab` (55K)
Sources md5 in JSON: PICKS_R12_FEB `1fef9b5bc7e5067bcd70c6889ce1bfdd`,
BEST_BASE_R12_FEB `0f25861f173dd627fbf49b1d2d1d00a2`,
CHECK_TABLE_R12_FEB `c4f116270f7b35b7589d7605e5c3e418` (all match
ROUND12_FINAL.md). Check-table: 363 events, 47 triggers, mismatches [],
dup3=0, removed8 picks 0. R10 reproduce 3/3, R12 refield match 3/3.

## Exact vs blocked per slot
| Slot | Layers | Cells frozen | Edges frozen | Replay sets | App-installable |
|---|---|---|---|---|---|
| feb11 | 14 (13 fielded, RC unchanged) + 7 cumulative→R37 | EXACT | PARTIAL 7 terms exact (below) | BLOCKED data, recipe only (`mmm_repwin2,nnn_repwin2`) | NO |
| feb13 | 14 (11 fielded, R38/RB/RC unchanged) + 4 cumulative | EXACT | PARTIAL 5 terms exact | BLOCKED (`pp_repwin2`) | NO |
| feb16 | 14 (11 fielded, RC/RG/RH unchanged) + 5 cumulative | EXACT | PARTIAL 5 terms exact | BLOCKED (`iii_repwin,ooo_verfail`) | NO |

Chain in order: cumulative flip cells through R37 (R38 PICKS `base_cells`,
base R30/R27/R31) → R38, RB, RC, RD, RE, RF, RG, RH → 20R1–20R4 →
20R10FEB → 20R12FEB. Semantics frozen in JSON: `rh_base.make_flipRF`
base, then `apply_layer` per round (prev pick = current, full_featsRF +
family feats, cell hit → fixed_alt same/opp or flip).
R12 top cells: feb11 `r12q_wick271=1&sss_trend1865=1` alt EURCHF/opp
(middle overfit), feb13 `r12q_h1mom281=0&r3q_rng701=3` alt AUDNZD/same
(no), feb16 `r12q_h1mom281=1&r10q_h1ret263=9` alt AUDCHF/opp (no).
Removed-8 alts in old layers (feb11 RH CADCHF, feb16 RF NZDCHF) are
guarded no-ops in the 20-symbol walker, kept verbatim for exactness.

## Edges
EXACT frozen in JSON (`bin=int(searchsorted(edges,raw))`):
feb11 `r2q_rng1787, r10q_ret3671, r12q_wick271, rhq_wick557,
rgq_pos1787, rgq_ret1093, rgq_ret1471`;
feb13 `r1q_vol3079, r2q_ret1031, r3q_rng701, r10q_wick239, rhq_ret877`;
feb16 `r1q_vol1499, r1q_wick613, r3q_ret857, r10q_atr383, r10q_h1ret263`.
Sign VFEATs need no edges: `r2q_trend2011, rhq_trend2713,
r12q_h1mom281, r3q_h1mom277, rgq_mom1471`.
✅ No Apr-style edge-key bug: FEATURES_R10FEB_* stores `edges_r10q`,
FEATURES_R12FEB_* stores `edges_r12q`, matching `edges_for()` loads.
r1q–r3q 4 edges (quintile), r4q 5, r10q/r12q 9 (decile).
BLOCKED-light: pre-RH family edges (jj…www etc) in
`rh_base.load_edgesRF` recursion FEATURES_RH/RG/… files, not extracted
this leg (same as Apr in FREEZE_A).

## Still blocked for exact app replace (all 3)
1. Replay-set data: `rh_common.setsRF_for(slot)` recursion over
   45–55MB REPLAY_TABLE_MEMORY_* files — recipe only (FREEZE_A
   replay_builder), materialise one slot at a time with RAM headroom.
2. Raw feature formulas: `r12feb_main.py` r1q–r12q_raw/feats +
   `rh_base.full_featsRF` recursion + `ctx_feats` — port verbatim.
3. Pre-RH edges (above) + Best-U base module under cumulative cells,
   not in MONTH_SYSTEMS form.
4. Filed 48h-cap settlement must be replicated by live engine or re-graded.
Gate held: MONTH_SYSTEMS NOT replaced, no push.
