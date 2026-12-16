# Sep best20 82.87/87.88 — full related bundle (Liam Dec 16, 2026 5:13 PM Yangon)

20 broker symbols, proxy/unvalidated, RR 1:3. DISC 150/181 82.87%,
UNSEEN 58/66 87.88%, month 3-loss 9.60%, 2-loss 58.06%.
Target UNSEEN90+2-loss<30 NOT met (Ship85 yes). This bundle is the
runnable-source record behind the registry card, NOT a live install:
MONTH_SYSTEMS Sep stays installed cycle91v2, pick-for-pick exact gate
still 0 slots, live signal unchanged. Registry card: ../STEP1_SEP.json
(+ RB-era PICKS/BEST_BASE/CHECK_TABLE/SIX_TESTS_RB_SEP.json in ../).

## Chain (how 82.87/87.88 was built)
- Base slots sep01/sep11/sep18 (UTC 1/11/18): cycle91v2_01 installed
  r14c10_child, cycle91v2_11 installed r1_ssp_only (known-losing base),
  cycle91v2_18 Best-U rebuilt 12e_r7c11_D12_K-B2.5. Below-top chain
  R27 best overlay (unflattened) + R28–RH jd53–jd70 pieces + 20R1 jd71
  + 20R2 jd72 (sep01/sep11) — inventory CHAINS_SEP.json (slice of
  engine/ship20_chains_janjunsep.json, R4-era) + FREEZE_C_SEP.md.
  R4 final Sep = DISC 149/181 82.32%, UNSEEN 56/66 84.85%
  (sep01 46/52,19/22; sep11 52/65,17/22 TP90/SL30 base;
  sep18 51/64,20/22).
- Round B jd76 (predecessor, NOT stacked under final): sep11
  `RB-20|jd76_dir_epx19_76_wday:flip1|SL33` TP99/SL33, UNSEEN +2 ->
  82.32/87.88. Formulas overlays_jd76.py, driver rbsep_main.py,
  PICKS/BEST_BASE/CHECK_TABLE/SIX_TESTS_RB_SEP.json, ROUNDB_FINAL.md.
- Restart R2/R3 z2q (FINAL, single-step on R4 base, replaces RB layer;
  z2sep_main.py candidate = R4 base + ONE z2q piece, graded vs R4):
  sep01 `fixedalt:AUDCHF:opp:z2q_dir_dom76_wday1` TP99/SL33
  (FIT 74->75/85, UNSEEN 19->20/22, DISC 46/52, overfit no);
  sep11 `fixedalt:EURGBP:same:z2q_cur76_dir_pos76_wday1` TP99/SL33
  (FIT 86->90/108, UNSEEN 17->18/22, DISC 52->53/65, overfit no);
  sep18 unchanged R4. Result DISC 150/181, UNSEEN 58/66.
  Formulas overlays_z2q.py, driver z2sep_main.py,
  PICKS/BEST_BASE/CHECK_TABLE_Z3_SEP.json, ROUNDS_Z2_SEP.json,
  RESTART_ROUND3_FINAL.md / RESTART_ROUND3_RESULT.json.
  (R2 walked sep01 pass unsaved/unfielded; refielded+fielded in R3.)
- Per-date records: RECORD_Z2SEP_NEWFIT.json (R4-base FIT rows per
  slot, used to mine z2q cells) + RECORD_Z2SEP_UNSEEN.json +
  BASE_Z2SEP.json. Delivered-pick triggers: CHECK_TABLE_Z3_SEP.json
  (40 events, dup3=0, dup2=0, removed8=0).
- Scorer prototype: ship20_engine.py (jd70–jd79 factors only; z2q/jd76
  Sep factors and sign/phase not in it). NOT wired into pc_score.

## Still missing before any live wire (do not fake-install)
1. jd53–jd72 cell tuples unfrozen (re-mined from RECORD passes at
   build); R27 best overlay not flattened; 24 Sep m5sign/h1sign lag
   definitions + phase factor not ported (FREEZE_C_SEP.md blockers).
2. sep18 drift blocker from FREEZE_C (R3 carried re-walk DISC 50/64
   UNSEEN 17/22 vs R2/R4 51/64, 20/22) — final walks use 51/64, 20/22;
   pin float32/f64 + RECORD re-mine before install.
3. Dead removed-8 fixed_alt layers (sep01 CADJPY, sep11 NZDJPY,
   sep18 NZDCHF) must be dropped explicitly in exact walk.
4. Base modules not in MONTH_SYSTEMS spec+tables form; drivers import
   machinery (rh_main/rh_newfit/r3_main, PICKS_RH/R3, BEST_BASE_R4)
   from the research tree, not bundled here.
5. Fresh re-walk pick-for-pick exact in app form not done — gate 0.
Filed basis: FIT2021–2025, DISC<=2023, UNSEEN2026, 48h-cap settlement
in filed walks (not TP/SL-only), cost 2.5, SL-first, dup3.
