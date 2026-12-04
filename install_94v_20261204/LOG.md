# INSTALL LOG — cycle94v COMBINED December main (user order 2026-12-04 19:11 MMT)

One December main cycle holding three sub-cycles, one per check
time, NOT mixed — each sub-cycle works only at its own check
time, with its own fitted tables (its memory), its own walk
ledger and its own open-trade lock. r1_c09 (one mixed 3-slot
cycle) is NOT used; its slices stay records.

## Sub-cycles

| slot (MMT) | slot (UTC) | sub-cycle | source system | design |
|---|---|---|---|---|
| 17:30 | 11:00 | cycle94u | s191_c10 (unchanged) | tab board_tr K5 EV blend 0.5 ssp10 K15 pwin |
| 19:30 | 13:00 | cycle94w | u39_c11 (rounds5_1930 best win) | tab ssp_phase K3 pwin |
| 20:30 | 14:00 | cycle94x | v39_c02 (rounds6_2030 best win) | tab shape_patx K15 pwin |

All three: score = fitted win-probability (no threshold),
fixed TP 90 / SL 30 (RR 1:3), state at check −15, 1 pick/day
at the own slot only, Twelve basis only.

## Translation + proof

- fit_and_verify.py: programme walks regenerated and matched
  to the ROUND_39 records exactly; the harness POK/NaN filter
  proven inert for both candidates (the app form needs no
  replica of it); tuple-keyed DISC tables reproduce the
  programme tab_array scores bit-exact (max abs diff 0.0).
- replay_proof.py (the push gate): cycle94w PASS 131/131,
  cycle94x PASS 131/131 (DISC 68 + UNSEEN 63 each, slot /
  symbol / side / entry / TP-SL / exit / net / score). See
  REPLAY_PROOF.md.
- verify_install.py: registry read (MONTH_SYSTEMS[12] =
  cycle94v, month_combined_info (cycle94v, None)),
  active_check_hours (11, 13, 14) with 94v active; Dec 3 2026
  evaluate routing per slot from the ledgers; ledgers
  byte-identical after reads; combined walk_ledger = 9 rows
  (3 per sub-cycle); replay slots + recorded-past per slot;
  slot_scores routing identical to the owning sub-cycle;
  stateless panel path identical to the standalone sub-cycles.
- Mocked suites unchanged vs baseline: stamp_diag 4/4 OK,
  early_calc 21 OK (3 skipped), precheck_fix 6 OK / 1 skipped /
  1 pre-existing jinja2 environment error.

## December 2026 main memories (walked in order, Twelve basis)

- cycle94u.json (carried over untouched): Dec 1 GBPJPY BUY
  −32.5 · Dec 2 GBPJPY BUY −32.5 · Dec 3 EURCHF SELL −32.5 —
  all settled.
- cycle94w.json (built by build_season_ledgers.py): Dec 1
  EURJPY BUY @ 174.40071, settled −32.5 (exit Dec 1 15:00) ·
  Dec 2 AUDNZD BUY @ 1.22235, OPEN · Dec 3 AUDCHF BUY @
  0.56094, OPEN.
- cycle94x.json: Dec 1 CADJPY BUY @ 112.13857, settled +87.5
  (exit Dec 2 09:30) · Dec 2 AUDNZD BUY @ 1.22307, OPEN ·
  Dec 3 USDJPY BUY @ 160.43137, OPEN.
  (The M5→M15 aggregation used for the walk was cross-checked
  against the programme store: bit-exact.)

## Files

Added: core/cycle94v_best.py (combined router),
core/cycle94w_best.py, core/cycle94w_tables.json,
core/cycle94x_best.py, core/cycle94x_tables.json,
data/walk_ledgers_new8/cycle94w.json,
data/walk_ledgers_new8/cycle94x.json, install_94v_20261204/.
Changed: core/signal_mode.py (SYSTEM_CYCLE94V constant,
MONTH_SYSTEMS[12], sizing carried 150 / 50.0, set_active_system
whitelist, ledger-aware routing, active_check_hours (11, 13,
14)), core/replay_section.py (December header notes only — the
section already resolves December structurally),
ui/field3_multisymbol_regime_summary_20260722.py (header name
map, _COMBINED_CFG[12], _MONTH_PANEL_ORDER December,
_SIGNAL_PANELS December label).

## Dashboard audit (per section)

- Sections 1/2 CHECK/PRECHECK: ride _COMBINED_CFG → 94v; the
  gate imports the module's CHECK_HOURS attr → (11, 13, 14):
  all 3 check times live again, each routed to its sub-cycle.
- Signal panels: December panel re-pointed to the combined
  cycle, label names all three sub-cycles and their slots.
- Header strip: "cycle94v" name added.
- REPLAY: resolves 94v via MONTH_SYSTEMS; slots_for_date
  offers 17:30/19:30/20:30 with correct UTC labels + the ALL
  3 mode; per-slot stateless evaluation and runner-up route
  to the owning sub-cycle (proven); compare-to-past reads the
  merged ledgers (proven per slot).
- TRADE-DESIGN COMPARE: generic over registry + picks; rides
  the combined evaluation, no December hardcoding to change.
- Twelve Memory: resolves the registry module and its
  *_CHECK_HOURS generically → (11, 13, 14) automatically.
- History: display-only canonical feed, produced outside the
  app; nothing to migrate.
- Replay gate (core/replay_gate.py): unchanged, still in
  front of finals for every slot (it gates on symbol+side
  regardless of which sub-cycle produced the candidate).

Live signal crons stay stopped. Programmes 7/8 (dec_twelve)
untouched.
