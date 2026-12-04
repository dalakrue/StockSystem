# December replacement install — cycle94u (s191_c10), 2026-12-04

User order 2026-12-04 16:08 MMT: replace December's main system in
the app with s191_c10 (December Twelve-Only programme, precheck
rounds series 3, round 191), including its memory and its trade
design; make sure the app uses all three, migrated and synced.

## What December was (inventory before the change)

- Registry: `MONTH_SYSTEMS[12] = "cycle94t"` — EXT10
  DSTACK-BMR0-NFC-DENS0-MNF35.00-3TF-pFILLSELF-ECE-NF-F30
  (R452 V3, installed 2026-11-19), module core/cycle94t_best.py:
  per-symbol equation books + fill state, check triple
  17:30/19:30/20:30 MMT = (11, 13, 14) UTC, FIXED_SL 30 internal,
  sizing N 150 carried.
- December had **no walk ledger at all**: data/walk_ledgers_new8/
  held 11 cycles and no cycle94t.json (the December check-years
  were paused) — December's main memory in the app was empty.
- Cycle interface (the app way): a `core/cycleXX_best.py` module
  with SYSTEM_NAME, a `_Form` whose step(frames, check, m15_frames,
  open_symbols, m5_frames) settles slots in order and persists
  {system, fill, delivered, processed} to
  data/walk_ledgers_new8/<system>.json; panel_entries /
  evaluate_<name>_signals / select_<name>_entries /
  walk_ledger / load_state_form / fetch_<name>_m15_frames.
  signal_mode routes ledger-aware systems (a name tuple in
  _evaluate_and_select_for) to the module's panel_entries;
  evaluate_combined_entries(month, ...) reads MONTH_SYSTEMS fresh.

## What s191_c10 is (the design being installed)

- Spec (rounds3/ROUND_191.json): score kind "tab", chain
  "board_tr", K=5, variant "ev", blend with "ssp10:15:pwin" at
  w=0.5 (rank blend within the slot), sl=30 uniform.
- Memory = the DISC-fitted (Dec 2020–2022) hierarchical shrinkage
  tables behind those two score arrays + the DISC quantile edges
  (POS deciles, board-trend quintiles). Fitted on Twelve Data
  only, outcomes at TP90/SL30 net of the 2.5-pip cost.
- Trade design: fixed TP 90 / SL 30 (RR 1:3); precheck slot —
  state as of check −15 min from M15 bars completed by the state
  bar (bar starting T−1800); entry = close of the M15 bar
  [T−900, T); SL-first on ties; 48h cap = 192 forward M15 bars;
  ONE check per December weekday, 17:30 MMT = 11:00 UTC; 1 pick
  per slot (argmax); a symbol carrying the cycle's own still-open
  trade is skipped (open-trade lock on the trade's true exit
  epoch — bar-index based, so across data gaps the lock can hold
  past entry + 48h of clock time).

## What was built and changed

- **core/cycle94u_best.py** (new): the design in the app's cycle
  format — same _Form/panel interface as cycle94t; features
  (pos32, ret16, board trend) computed from the M15 frames the
  app supplies; fitted tables loaded from the shipped memory
  file; outcome law identical to the December module's own
  _trade_outcome at the fixed geometry.
- **core/cycle94u_tables.json** (new): the cycle's fitted memory
  (pw0 = 0.32282…, POS-decile edges, board-trend-quintile edges,
  group counts: side 2, sym+side 56, +TRQ 280, +POSQ10 560).
- **core/signal_mode.py**: SYSTEM_CYCLE94U constant;
  MONTH_SYSTEMS[12] -> cycle94u (December entry only, no other
  month touched); cycle94u added to the ledger-aware routing
  tuple, the set_active_system whitelist and the sizing dicts
  (N 150 / 50.0 carried from 94t — this design has no sizing
  study; live sizing stays 0.01 lots flat under the standing
  live law); active_check_hours for cycle94u = (11,).
  NOTE: only this install's hunks were staged and committed; a
  pre-existing uncommitted save-back hunk in the same file was
  left uncommitted, exactly as found.
- **data/walk_ledgers_new8/cycle94u.json** (new): the main
  memory — the December 2026 season walked in order from the
  month start on the Twelve basis (M5 pull aggregated to M15;
  aggregation proven exact vs the programme store):
  processed = Dec 1, 2, 3 2026 (11:00 UTC); delivered =
  GBPJPY BUY 2026-12-01 @ 209.01085 (score 0.9636, SL exit
  13:15, net −32.5), GBPJPY BUY 2026-12-02 @ 210.0655
  (score 0.9545, SL exit 13:15, net −32.5 — Dec 1's trade had
  closed, so the symbol was free again), EURCHF SELL
  2026-12-03 @ 0.91943 (score 0.9636, SL exit 22:15, net −32.5).
  All three settled; nothing open. Dec 4's slot had not occurred
  at build time (and its state bar is not yet in the archive).

## Proof and sync

- Replay gate (skill: verify by replay): **131/131 picks,
  0 mismatches** — see REPLAY_PROOF.md in this directory.
- Routing verified locally through the app's own entry point:
  month_combined_info(12) = ('cycle94u', None);
  evaluate_combined_entries(12, ..., 2026-12-03 11:00 UTC)
  returns the recorded EURCHF SELL row tagged
  source_system='cycle94u', and the ledger file is byte-identical
  after the call (no double delivery).
- Replay gate (core/replay_gate.py) unchanged and still in front:
  gate_candidate(symbol, side, day, check_time) is cycle-agnostic
  and the local final path calls it after the cycle step, before
  any verdict is written — the replacement routes December
  through the same evaluate_combined_entries path, so no final
  can bypass it.
- The Streamlit app was NOT opened (usage law); verification is
  via the local clone + the pushed tree.
- Live signal crons stay stopped; nothing was re-enabled.

## December's live design now

One check per December weekday at **17:30 MMT (11:00 UTC)** —
the 19:30 and 20:30 MMT December checks no longer exist for the
main system (they were cycle94t's). State at check −15 min,
1 pick/day, TP 90 / SL 30 fixed, 0.01 lots flat.

## Live-basis caveat (stated plainly)

The design was fitted and proven on Twelve Data bars. At runtime
the app's M15 fetch route (fetch_cycle94u_m15_frames, the shared
cycle78 route over the app's candle store) supplies the bars;
where the app's store carries a different source's bars for a
slot, live scores can differ from a pure-Twelve read. The replay
proof covers the translation on the design's own Twelve basis.
