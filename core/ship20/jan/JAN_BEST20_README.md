# Jan best20 83.85/95.24 — full related bundle (Liam Dec 16, 2026 5:13 PM Yangon)

DISC 161/192 83.85%, UNSEEN 60/63 95.24%, month 2-loss 12.60%,
3-loss 0.63%. Slots jan11/jan13/jan17.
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
- Base: Best-U cycle60v_11/13/17 -> cumulative flip cells to R37
  -> R38,RB-RH,20R1-20R4,20R7JAN layers. Spec:
  ship20_chains_janjunsep.json + FREEZE_A.json (jan slots, R7-era
  pooled 82.29/85.71) + AUDIT_A_JANJUNSEP.md.
- R7 Jan final 82.29/85.71 (BEST_BASE/PICKS/CHECK_TABLE_R7_JAN).
- Round L = Restart R1 Z1 layer: jan11 fixedalt1_sl33
  `z1q_vol3463=3&ppp_rng1183=4` alt GBPUSD/opp on
  R7FINAL[fixedalt3_sl33|r7q_wick149=4&bbb_trend576=1]+AUDNZD/opp;
  jan13/jan17 unchanged. Result 83.85/95.24.
  Drivers z1jan_main.py/z1jan_assemble.py (+ rljan_* originals),
  CHOSEN_Z1JAN, EDGES_Z1JAN_jan11, LEG_JAN_FINAL.md,
  ROUND1_FINAL/RESULT, BEST_BASE/PICKS/CHECK_TABLE_Z1_JAN
  (= RL files, same layer).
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
