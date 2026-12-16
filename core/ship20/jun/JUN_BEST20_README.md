# Jun best20 82.80/90.91 — full bundle (Liam Dec 16, 2026 5:13 PM Yangon)

20 broker symbols, proxy/unvalidated, RR 1:3 TP99/SL33, slots jun01/jun15/jun18.
DISC 154/186 82.80%, UNSEEN 60/66 90.91%, month 2-loss 39.25%, 3-loss 4.29%.
Ship90 YES; target UNSEEN90+2-loss<30 NOT met. NOT a live install:
MONTH_SYSTEMS Jun unchanged, pick-for-pick exact gate still 0 slots,
live signal unchanged. Nothing pushed by this bundle task.
Slot-sum verified: jun01 69/20/44 + jun15 94/22/59 + jun18 75/18/51
(FIT/UNSEEN/DISC wins) = FIT238, UNSEEN60/66, DISC154/186. ✓

## Chain
- Round 8 Jun final 153/186, 57/66 (jun01 fixedalt4 `r8q_ret311=0&oo_rng36=4`
  + AUDJPY/opp diff, jun15 fixedalt1 `r8q_pos743=7&lll_h1ret312=3`
  + EURGBP/opp diff, jun18 carried). Driver r8jun_main.py, JUN_R8_FINAL.md,
  PICKS/BEST_BASE/CHECK_TABLE_R8_JUN.json.
  CHAINS_JUN.json + FREEZE_JUN.json + AUDIT_A_JANJUNSEP.md + FREEZE_A.md
  describe THIS R8-era chain only (Dec 14 extract, pooled 82.26/86.36 in
  audit basis) — stale vs RO/Z9 layers below, not re-extracted.
- Round O roq_: jun01 fixedalt1 EURCAD/opp `roq_wick359=0&zzz_h1ret463=1`,
  jun15 fixedalt1 AUDUSD/same `roq_atr503=0&jj_ret96=0`, jun18 carried.
  Result 154/186, 59/66. Driver rojun_main.py, LEG_JUN_FINAL.md,
  PICKS/BEST_BASE/CHECK_TABLE/SIX_TESTS_RO_JUN.json, CHOSEN_ROJUN.json.
- Restart R9 Z9: jun15 fixedalt1 NZDCAD/same, cell
  `R8FINAL[fixedalt1_sl33|r8q_pos743=7&lll_h1ret312=3]+R8DIFF[EURGBP/opp]
  +DIFF[NZDCAD/same]+Z9JUN[z9q_wdmod4=2&r3q_rng701=1]` — replaces the RO
  jun15 layer on the R8 base (jun01 RO layer kept; PREV_CHOSEN in
  z9jun_main.py). jun15 FIT93->94, UN21->22, DISC59. Pooled 154/186, 60/66.
  VERIFY_Z9JUN_jun15.json, REFIELD_Z9JUN_jun15.json (match=True, dup3=0,
  dup2=0), CHOSEN_Z9JUN.json, RESTART_ROUND9_FINAL.md.
- Per-date picks: VERIFY_Z9JUN_fielded_jun01_2021..2026.json,
  VERIFY_Z9JUN_fielded_jun15_*.json, Z9JUN_BASE_jun18_*.json.
- ship20_engine.py: jd70-jd79 scorer prototype (shared); Jun qleg
  (r8q/roq/z9q) formulas live inline in the *_main.py drivers.

## Still missing before any live wire
1. CHAINS/FREEZE re-extract for RO+Z9 layers (bundle copies are R8-era).
2. Drivers import research-tree machinery not in bundle: jj_common,
   r37_common, rh_common, rh_base, rg_base, rf_base, r36_walk, r37_flip,
   r38_features, r6_common (+ stored M5 bars). FEATURES/OPP/QUAL excluded.
3. jun01 base = installed cycle89v2_01 orig engine per AUDIT_A — base
   module/tables + replay sets not frozen in bundle.
4. pc_score extension not ported; fresh app-form re-walk not done — gate 0.
Basis as filed: FIT2021-2025, DISC2021-2023, UNSEEN2026 machinery era,
48h-cap job input in research walks; TP/SL-only not re-graded here.
