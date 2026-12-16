# Jul best20 81.77/85.51 — full bundle (Liam Dec 16, 2026 5:13 PM Yangon)

20 broker symbols, proxy/unvalidated, RR 1:3 TP99/SL33, slots jul15/jul17/jul18.
DISC 157/192 81.77%, UNSEEN 59/69 85.51%, month 2-loss 72.26%, 3-loss 16.17%.
Ship85 YES; target UNSEEN90+2-loss<30 NOT met. NOT a live install:
MONTH_SYSTEMS Jul unchanged, pick-for-pick exact gate still 0 slots,
live signal unchanged. Nothing pushed by this bundle task.
Slot-sum: jul15 FIT82 UN21 DISC45 + jul17 99/18/57 + jul18 97/20/55
= DISC157/192, UNSEEN59/69. ✓ (Registry source label "R9" = old
round9-nearest, not Restart R9 — Restart rounds left Jul flat.)

## Chain
- Base: Round 4 final Jul 20sym picks (76.04/75.36 carried reference).
- Round 9 (round9-nearest) jd79 family, all 3 slots fielded:
  jul15 pairs `jd79_dir_week_epx29_79:flip1` +
  `fixedalt:GBPUSD:opp:jd79_sym_dir_epx29_79_wday1` (overfit no);
  jul17 combo `fixedalt:USDCHF:same:jd79_dir_dom79_wday1` +
  `jd79_sym_dir_epx29_79_wday:flip1` + `jd79_sym_dir_epx29_79:flip1` +
  `jd79_sym_dir_epx29_79_wday:flip1` (no);
  jul18 `fixedalt:EURAUD:same:jd79_dir_week_epx29_791` (middle).
  Result 157/192, 59/69. Driver r9jul_main.py, formulas overlays_jd79.py,
  JUL_R9_FINAL.md, PICKS/BEST_BASE/CHECK_TABLE_R9_JUL.json, ROUNDS_R9_JUL.json.
- Round O roq_ leg: flat, 0/3 fielded (base reproduce exact 3/3).
  Driver rojul_main.py + overlays_roq.py, LEG_JUL_FINAL.md,
  PICKS/BEST_BASE/CHECK_TABLE/SIX_TESTS_RO_JUL.json, ROUNDS_RO_JUL.json.
  Restart Rounds also flat for Jul — R9 chain above is current best.
- Per-date picks: RECORD_R9JUL_NEWFIT.json + RECORD_R9JUL_UNSEEN.json
  (per slot sym/side01/T/entry_px/net), BASE_R9JUL.json.
- CHAINS_JUL.json + FREEZE_JUL.json: Dec 14 extract of this exact R9 chain
  (ship 81.77/85.51 R9) from engine/chains_jul_aug_nov_dec.json +
  FREEZE_B.json; AUDIT_B.md + FREEZE_B.md for blockers/totals.
- ship20_engine.py: jd70-jd79 scorer prototype (shared, incl. jd79 factors).

## Still missing before any live wire
1. Drivers import research-tree machinery not in bundle: rh_main,
   rh_newfit, r4_main (rounds-B-J/roundH + round1-4 work_juldec dirs)
   + stored M5 bars. Base Best-U chain below R4 not extracted.
2. FREEZE_B blocked/dropped cells (see FREEZE_JUL.json blockers) —
   not every rule cell frozen; exact-mode refusal applies there.
3. pc_score extension not ported; fresh app-form re-walk pick-for-pick
   vs PICKS_R9_JUL/CHECK_TABLE_R9_JUL not done — gate 0 stands.
Basis as filed: FIT2021-2025, DISC2021-2023, UNSEEN2026 machinery era,
48h-cap job input in research walks; TP/SL-only not re-graded here.
