# Mar best20 82.13/92.42 — full related bundle (Liam Dec 16, 2026 5:13 PM Yangon)

DISC 170/207 82.13%, UNSEEN 61/66 92.42%, month 2-loss 29.52%,
3-loss 2.55%. Slots mar11/mar16/mar17.
20 broker symbols, proxy/unvalidated, RR 1:3 TP99/SL33. Target
UNSEEN90+2-loss<30 met on filed numbers. This bundle is the
runnable-source/record bundle behind the registry card, NOT a live
install: live MONTH_SYSTEMS unchanged, pick-for-pick exact gate
still 0 slots proven in app form. Filed settlement in research
machinery is TP/SL + 48h-cap cost2.5 SL-first (not TP/SL-only);
FIT2021-2025 DISC2021-2023 UNSEEN2026 machinery era.
Drivers import machinery modules (jj_common, r37_common,
rh_common, rh_base, rg_base, rf_base, r36_walk, r37_flip,
r38_features, r6_common) from the research tree via sys.path
inserts in each *_main.py header — those modules are NOT in this
bundle. ship20_engine.py here is the Dec jd70-jd79 prototype,
not wired for this month.
Per-date records: VERIFY_*_fielded_<slot>_<year>.json day_rows
(pick/score/swap/flip per date) + *_BASE_<slot>_<year>.json +
PICKS/CHECK_TABLE/BEST_BASE. EDGES_*.json = verbatim edge lists
extracted from research FEATURES_*.json (per-date feature rows
stay in research tree, not copied — 2.5-2.9MB each).

## Chain
- Base layers through Round G (BEST_BASE/PICKS_RG_MAR,
  ROUNDG_FINAL) -> Round H final 82.13/86.36
  (BEST_BASE/PICKS/CHECK_TABLE/SIX_TESTS_RH_MAR, ROUNDH_FINAL,
  rhmar_main.py/rhmar_assemble.py).
- Round O = Restart R1 Z1 layer: mar17 fixedalt1_sl33
  `z1q_vol1597=1&ccc_ret36=4` alt CHFJPY/same on
  RHFINAL[fixedalt2_sl33|rh2q_rng947=8&kk_symgrp=0]+USDCAD/opp;
  mar11/mar16 unchanged RH base. Result 82.13/92.42.
  Drivers z1mar_main.py/z1mar_assemble.py (+ romar_* originals),
  CHOSEN_Z1MAR, EDGES_Z1MAR_mar17, LEG_MAR_FINAL.md,
  ROUND1_FINAL/RESULT, BEST_BASE/PICKS/CHECK_TABLE_Z1_MAR
  (= RO files, same layer).
- No CHAINS/FREEZE JSON for Mar exists in step1-integrate/engine
  (checked Dec 16) — chain spec is BEST_BASE cell strings +
  driver code only.
## Still missing before any live wire (do not fake-install)
1. Machinery modules above + Best-U base module/tables under the
   cumulative flip cells not extracted into app form.
2. Replay sets (*_repwin/verfail/threeday terms) not frozen —
   recipe only in chains/freeze JSON where present.
3. Raw feature formulas for pre-RH families (jj..www, ctx_feats)
   live in research *_common.py, not ported; pc_score extension
   (broker20 filter, fixed_alt/flip layers, dup3) not done.
4. Fresh re-walk pick-for-pick exact in app form not done —
   gate 0 exact slots stands.
5. Mar chains/freeze extraction owed (no engine audit file).
