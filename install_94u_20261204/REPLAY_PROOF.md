# cycle94u replay proof — verify-by-replay (install gate)

Date: 2026-12-04. Method per the verify_translation_by_replay skill:
the app-format module was run over the exact history and inputs the
research used, and its event log compared field-by-field against the
research log. One mismatch = a translation bug; ship only on zero.

## Engine-level proofs (before the walk)

1. **Fitted tables bit-exact.** The DISC-fitted hierarchical tables
   were re-extracted from the programme's own machinery
   (rounds3/pc_lib + hunt_lib, net at TP90/SL30) into tuple-keyed
   group counts (side / sym+side / sym+side+TRQ / sym+side+POSQ10)
   plus the DISC quantile edges. Rebuilding both score arrays
   (board_tr K5 EV, ssp10 K15 pwin) from the extracted tables:
   **max abs diff 0.0** on all 7,284 rows for both arrays.
2. **Features from raw bars bit-exact.** pos32 and ret16 recomputed
   from the raw Twelve M15 store (dec_twelve/data/*.npz) for every
   master row: **max abs diff 0.0** (pos after the design's own
   4dp rounding; ret16 through the master's float32 store). Both
   score arrays rebuilt end-to-end from bar features + shipped
   tables: **max abs diff 0.0**.
3. **Admissibility filter inert for picks, decisive for scores.**
   The harness walk's POK / non-NaN filter never changes any pick
   (walk with and without it = the same 131 row indices), so the
   live-form step needs no outcome filter; the filter's real effect
   is on rank denominators, which the lock (below) reproduces.
4. **M5->M15 aggregation exact.** Aggregating the Twelve M5 pull
   (twelve_m5_pull/csv) to M15 reproduces the programme store's
   M15 bars exactly (EURUSD, Dec 2021, OHLC all equal) — the basis
   of the Dec 2026 season ledger.

## The bug the replay caught

First app-form walk: 131 delivered, **9 mismatches** (2 flipped
picks, 5 score diffs, all one root cause). The programme's
open-trade lock is epoch-based on the trade's TRUE exit, and the
forward path is bar-index based (192 M15 bars): over data gaps
(Christmas 2022, Dec 2025) TP/SL exit epochs land days past
entry + 48h of clock time (CADJPY 2022-12-23 pick, exit
2022-12-26 21:30; USDCHF 2025-12-26 pick, exit 2025-12-29 22:15).
The first app form released the lock at the entry + 48h
placeholder. Fix: the lock now holds until the pick's outcome is
actually determined from bars (true exit epoch once settled, a
far-future sentinel while unresolved) — `_Form._settle` in
core/cycle94u_best.py.

## Final result

App-form walk (fresh _Form, temp state) over all 134 December
weekday slots 2020–2025 at 11:00 UTC, Twelve basis:

- **Delivered 131 picks = programme's 131 (DISC 68, UNSEEN 63)**
- **Mismatches: 0** — every pick equal on slot epoch, symbol,
  side, entry price (vs master), TP 90, SL 30, exit epoch,
  net (within the design's 2dp rounding, worst < 0.011), and
  blended score (within 1e-9; in fact exact).
- Programme metrics reproduced: DISC 75.0% / +1,902.0 ·
  UNSEEN 52.38% / +845.0.

Scripts: fit_and_verify.py, verify_features.py, replay_proof.py
in this directory; research log: programme_picks.json.
