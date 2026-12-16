# Apr best20 85.71/93.94 — full related bundle (Liam Dec 16, 2026 5:13 PM Yangon)

DISC 162/189 85.71%, UNSEEN 62/66 93.94%, month 2-loss 20.26%,
3-loss 1.33% (registry/filed). Slots apr16/apr17/apr18.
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
- Base: cumulative layers to R9 Apr final 81.48/89.39;
  FREEZE_A.json holds apr16/17/18 freeze spec (pre-R10 era).
- Round 10: apr16 fixedalt24 `z1q_wom3=3&nn_vol12=2` EURUSD/opp,
  apr17 fixedalt6 `z1q_wdmod4=3&ccc_ret36=4` NZDCAD/same,
  apr18 fixedalt1 `z1q_dommod4=3&jjj_ret420=4` EURCHF/opp
  -> 84.13/90.91 (BEST_BASE/PICKS/CHECK_TABLE_Z1_APR = R10
  files, LEG_APR_FINAL, r10apr_main.py/r10apr_assemble.py,
  z1apr_*).
- Restart R8: apr16 fixedalt18_sl33 `z8q_dommod4=2&r1q_ret1249=0`
  alt AUDJPY/same on R9FINAL -> 85.19/92.42 (z8apr_main.py,
  CHOSEN/EDGES/VERIFY/REFIELD_Z8APR*, ROUND8_FINAL/RESULT).
- Restart R11: apr17 fixedalt14_sl33 `z11q_wom3=2&r2q_wick389=0`
  alt EURGBP/same on R9FINAL -> filed 85.71/93.94
  (z11apr_main.py, CHOSEN/EDGES/QUAL/VERIFY/REFIELD_Z11APR*,
  ROUND11_FINAL/RESULT; ROUND10_FINAL = flat apr18 leg).
  WARNING pooled re-sum owed: R11 apr17 is built on R9FINAL, not
  on the R10 apr17 layer, and its per-year totals (DISC 56/63,
  UNSEEN 21/22) equal R10 apr17 totals. Filed +1/+1 vs R8 base
  may double-count vs R10; also apr16 R8 layer + apr17 R11 layer
  + apr18 R10 layer were never walked together as one pooled
  chain. Verify before any live use. Registry as filed.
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
