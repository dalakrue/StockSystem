# Oct best20 92.19/78.79 — full related bundle (Liam Dec 16, 2026 5:13 PM Yangon)

20 broker symbols, proxy/unvalidated, RR 1:3 TP99/SL33 all slots.
DISC 177/192 92.19%, UNSEEN 52/66 78.79%, month 3-loss 39.12%,
2-loss 92.17%. Weakest month: below 80% UNSEEN floor (+1 floor,
+5 Ship85, +8 UNSEEN90), target NOT met. This bundle is the
runnable-source record behind the registry card, NOT a live install:
MONTH_SYSTEMS Oct stays installed cycle92v, pick-for-pick exact gate
still 0 slots, live signal unchanged. Registry card: ../STEP1_OCT.json
(was the ONLY Oct file in ../ — RO/R11/R10/R9 files below were only
in the research tree until this bundle).

## Chain (how 92.19/78.79 was built)
- Base slots oct15/oct17/oct18 (UTC 15/17/18) on cycle92v machinery:
  below-top Best-U SPEC/tables + jd53–jd69 rh_base chain (R28–RG) +
  RH jd70 + R1–R4 jd71–jd74 layers — NOT extracted for Oct (no Oct
  entry in engine chains_jul_aug_nov_dec.json / ship20_chains_*
  janjunsep.json, no Oct freeze file). R4 final Oct DISC 164/192,
  UNSEEN 46/66 (oct15 R4-21 fixedalt:AUDJPY:opp:jd74...wday1,
  oct17 unchanged, oct18 R4-21 fixedalt:EURCHF:same:jd74...wday1).
- R9 jd79 (on R4): oct15 R9-30 ladder/pairs variant TP96/SL32,
  oct17 R9-7 combo (3 jd79 pieces), oct18 R9-7 combo (4 pieces)
  -> 171/192, 51/66. overlays_jd79.py, r9_main.py,
  PICKS/BEST_BASE_R9_OCT.json, ROUND9_OCT_FINAL.md.
- R10 jd83 (on R9): oct15 `fixedalt:EURAUD:opp:jd83_sym_dir_epx41_831`,
  oct17 pairs (EURAUD same jd83_score83 + NZDUSD opp jd83_cur83...),
  oct18 `fixedalt:EURJPY:opp:jd83_sym_dir_epx41_831`, all TP99/SL33
  -> 175/192, 52/66. overlays_jd83.py, r10_main.py,
  PICKS/BEST_BASE_R10_OCT.json, ROUND10_OCT_FINAL.md.
- R11 jd84 (on R10, FINAL fielded layer): oct15
  `fixedalt:EURCAD:opp:jd84_sym_dir_epx41_841` TP99/SL33 middle
  robustness PASS (FIT 97->101/110, UNSEEN 19/22 flat, DISC 58->60/64);
  oct17/oct18 unchanged -> 177/192 92.19%, 52/66 78.79%.
  overlays_jd84.py, r11_main.py, PICKS/BEST_BASE/CHECK_TABLE_R11_OCT.json,
  ROUND11_OCT_FINAL.md.
- Flat after R11 (0 fielded, base carried): R13/R14/R15/R21 jd88,
  Round O roq, Round U ruq — all max UNSEEN gain 0. Round O files
  here (PICKS/BEST_BASE/CHECK_TABLE/SIX_TESTS/ROUNDS_RO_OCT.json,
  ROUNDO_LEG_OCT_FINAL.md, rooct_main.py, overlays_jd88.py +
  overlays_roq.py = attempted, NOT fielded) + ROUNDU_LEG_OCT_FINAL.md.
  Registry label "RO" = carried through Round O flat, design is R11.
- Per-slot final: oct15 FIT101/110 UN19/22 DISC60/64;
  oct17 FIT88/110 UN17/22 DISC56/64; oct18 FIT105/110 UN16/22 DISC61/64.
- Per-date records: RECORD_RO_OCT_NEWFIT.json + RECORD_RO_OCT_UNSEEN.json
  (R21/R11-base rows) + BASE_RO_OCT.json. Check table
  CHECK_TABLE_RO_OCT.json (60 events, dup3=0, dup2=0, removed8=0).
- Scorer prototype: ship20_engine.py (jd70–jd79 only; jd83/jd84/roq
  factors not in it). NOT wired into pc_score.

## Still missing before any live wire (do not fake-install)
1. No Oct chain extraction / freeze at all: jd53–jd84 cell tuples
   unfrozen (re-mined from RECORD passes), below-top jd53–jd69 +
   Best-U SPEC/tables not extracted, base slot modules not in
   MONTH_SYSTEMS spec+tables form.
2. Sign/phase factor definitions for jd79–jd84 families live only in
   overlays_*.py + machinery; pc_score port (broker20, fixed_alt,
   sign lags) not done.
3. Drivers import machinery (rh_main/rh_newfit, r4/r9/r10/r11 mains,
   PICKS_RH, bars_mmap) from the research tree, not bundled here.
4. Fresh re-walk pick-for-pick exact in app form not done — gate 0.
Filed basis: FIT2020–2025, DISC<=2023, UNSEEN2026, 48h-cap settlement
in filed walks (not TP/SL-only), cost 2.5, SL-first, dup3.
