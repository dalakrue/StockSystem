# Feb best20 82.78/93.33 — full related bundle (Liam Dec 16, 2026 5:13 PM Yangon)

DISC 149/180 82.78%, UNSEEN 56/60 93.33%, month 2-loss 21.93%,
3-loss 1.59% (registry/filed). Slots feb11/feb13/feb16.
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
- Base: cumulative flip cells to R37 -> R38,RB-RH,20R1-20R4,
  20R10FEB,20R12FEB. Spec FREEZE_FEB.json/.md (R12 era
  81.11/83.33, cells frozen, edges partial, replay blocked) +
  BEST_BASE/PICKS/CHECK_TABLE_R12_FEB.
- Round M: feb11 flip1 `rmq_rng2819=5&lll_vol708=2` on R12FINAL
  -> 81.67/90.00 (BEST_BASE/PICKS/CHECK_TABLE/SIX_TESTS_RM_FEB,
  ROUNDM_FINAL, rmfeb_main.py/rmfeb_assemble.py).
- Restart R10: feb13 fixedalt13_sl33 `z10q_atr491=4&nn_body48=3`
  alt EURJPY/same -> 82.22/91.67 (z10feb_main.py,
  CHOSEN/EDGES/VERIFY/REFIELD_Z10FEB*, ROUND10_FINAL/RESULT).
- Restart R11: feb11 flip1_sl33 `z11q_rng2819=5&lll_vol708=2`
  -> filed 82.78/93.33 (z11feb_main.py, CHOSEN/EDGES/QUAL/
  VERIFY/REFIELD_Z11FEB*, ROUND11_FINAL/RESULT).
  WARNING pooled re-sum owed: R11 feb11 cell is the Round M cell
  renamed (rmq->z11q, same lags) on R12FINAL base, and
  REFIELD_Z11FEB_feb11 per-year totals equal Round M feb11
  (DISC 54/60). Filed +1 DISC/+1 UNSEEN vs R10 may double-count
  the RM gain; verify pooled Feb from per-slot records before
  any live use. Registry numbers above are as filed.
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
