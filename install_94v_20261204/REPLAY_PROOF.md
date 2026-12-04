# REPLAY PROOF — cycle94v sub-cycles (verify-by-replay)

Skill: verify_translation_by_replay. Each new app sub-cycle was
replayed over Dec 2020–2025 on the Twelve basis (the programme's
own candle store, dec_twelve/data/*.npz) and compared
field-by-field (slot, symbol, side, entry vs the master entry
price, TP/SL, exit epoch, net, score) against its programme
walk. The 17:30 sub-cycle (cycle94u = s191_c10) was proven at
its own install: 131/131, install_94u_20261204/REPLAY_PROOF.md.

## Pre-checks (fit_and_verify.py, per programme)

- Programme walks regenerated with the programme's own
  walk_one and matched against the ROUND_39 records exactly
  (u39_c11: DISC 88.24% / +2,579.5, UNSEEN 46.03% / +231.0;
  v39_c02: DISC 75.0% / +1,959.0, UNSEEN 52.38% / +300.0).
- The harness walk's POK/NaN admissibility filter is INERT for
  both candidates: walk with the filter == walk without it ==
  programme walk (131 picks each). The app form therefore needs
  no admissibility replica.
- Tuple-keyed DISC tables reproduce the programme's tab_array
  score arrays bit-exact (max abs diff 0.0 for both chains:
  ssp_phase K=3, shape_patx K=15).

## App-form replay (replay_proof.py, per sub-cycle)

- cycle94w (19:30, 13:00 UTC): 134 December weekday slots
  stepped, 131 picks delivered — **PASS 131/131, 0 mismatches**
  (DISC 68 + UNSEEN 63).
- cycle94x (20:30, 14:00 UTC): 134 slots stepped, 131 picks
  delivered — **PASS 131/131, 0 mismatches** (DISC 68 +
  UNSEEN 63).

## Routing proofs (verify_install.py + stateless panel test)

- evaluate_combined_entries(12, Dec 3 2026) returns, per slot,
  the owning sub-cycle's ledger pick, tagged
  source_system='cycle94v': 11:00 EURCHF SELL @ 0.91943 (94u),
  13:00 AUDCHF BUY @ 0.56094 (94w), 14:00 USDJPY BUY @
  160.43137 (94x). All three ledger files byte-identical after
  the reads.
- The replay section's stateless panel path (temp state swap)
  at 13:00 and 14:00 on the season frames returns exactly the
  standalone sub-cycles' stateless picks (AUDCHF BUY @
  0.56094; USDJPY BUY @ 160.43137).
- slot_scores at 13:00 / 14:00 through the combined module is
  identical to the owning sub-cycle's own slot_scores (56
  candidates each on 2025-12-03).
