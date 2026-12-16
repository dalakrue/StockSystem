# Aug best20 93.16/85.71 — full bundle (Liam Dec 16, 2026 5:13 PM Yangon)

20 broker symbols, proxy/unvalidated, RR 1:3 TP99/SL33, slots aug01/aug16/aug17.
DISC 177/190 93.16%, UNSEEN 54/63 85.71%, month 2-loss 67.93%, 3-loss 14.29%.
Ship85 YES; target UNSEEN90+2-loss<30 NOT met. NOT a live install:
MONTH_SYSTEMS Aug unchanged, pick-for-pick exact gate still 0 slots,
live signal unchanged. Nothing pushed by this bundle task.
Slot-sum: aug01 FIT84 UN17 DISC52 + aug16 105/18/65 + aug17 95/19/60
= DISC177/190, UNSEEN54/63. ✓ (Registry files still point at shared
R8_AUGNOV summary — this bundle supersedes that as source record;
registry itself not edited by this task.)

## Chain
- Base: New Round 1 Aug final 92.11/82.54 (pre-RD; R8-era chain in
  CHAINS_AUG.json/FREEZE_AUG.json, ship 91.05/80.95 R8 — stale, Dec 14
  extract, pre-RD/RE/RI layers).
- Round D jd77 (on jd99 machinery): aug16 fixedalt EURGBP/same
  `jd77_qcur99_dir_wday_moon991` (middle), aug17 revattack
  `jd77_dir_qtr99_wday_moon99:flip1` (no), aug01 carried.
  Result 177/190, 53/63. Driver rd_main.py, formulas overlays_jd99.py,
  ROUNDD_FINAL.md, PICKS/BEST_BASE/CHECK_TABLE/SIX_TESTS_RD_AUG.json.
  (ROUNDS_RD_AUG.json 661KB excluded — mining log, in roundd-aug/.)
- Round E jd66: flat, 0/3 fielded. Driver re_main.py, ROUNDE_FINAL.md,
  PICKS/BEST_BASE/CHECK_TABLE/SIX_TESTS_RE_AUG.json.
  (ROUNDS_RE_AUG.json 790KB excluded, in rounde-aug/.)
- Round I jd44: aug01 fixedalt GBPUSD/same
  `jd44_sym_dir_score99_edge991` singleton (no, robustness PASS),
  aug16/aug17 carried. Result 177/190, 54/63 = current best.
  Driver ri_main.py, formulas overlays_jd44.py, ROUNDI_FINAL.md,
  PICKS/BEST_BASE/CHECK_TABLE/SIX_TESTS_RI_AUG.json, ROUNDS_RI_AUG.json.
- Round O leg: flat. LEG_AUG_FINAL.md + PICKS/BEST_BASE/CHECK_TABLE/
  SIX_TESTS_RO_AUG.json. Restart rounds also flat for Aug.
- Per-date picks: RECORD_RI_NEWFIT.json + RECORD_RI_UNSEEN.json,
  BASE_RI_AUG.json.
- ship20_engine.py: jd70-jd79 scorer prototype (shared); jd44/jd66/jd77
  formulas in overlays_jd44.py / overlays_jd99.py + drivers.

## Still missing before any live wire
1. CHAINS/FREEZE re-extract for RD+RI layers (bundle copies are R8-era).
2. Drivers import research-tree machinery not in bundle: rh_main,
   rh_newfit, r4_main, r7_main, r8_main (rounds-B-J/roundH + round1-8
   work dirs) + stored M5 bars. Base chain below New Round 1 not extracted.
3. pc_score extension not ported; fresh app-form re-walk pick-for-pick
   vs PICKS_RI_AUG/CHECK_TABLE_RI_AUG not done — gate 0 stands.
Basis as filed: FIT2021-2025, DISC2021-2023, UNSEEN2026 machinery era,
48h-cap job input in research walks; TP/SL-only not re-graded here.
