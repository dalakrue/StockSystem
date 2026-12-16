# May best20 81.97/92.06 (registry) — full bundle, WITH NUMBER WARNING

20 broker symbols, proxy/unvalidated, RR 1:3 TP99/SL33, slots may00/may16/may18.
Registry: DISC 150/183 81.97%, UNSEEN 58/63 92.06%, month 2-loss 30.60%,
3-loss 2.78%. Target UNSEEN90+2-loss<30 NOT met (2-loss 30.60).
NOT a live install: MONTH_SYSTEMS May unchanged, pick-for-pick exact gate
still 0 slots, live signal unchanged. Nothing pushed by this bundle task.

## ⚠️ Registry pooled number does not slot-sum (found Dec 16 bundle audit)
Two competing may16 layers, both built on the Round O may16 base
(FIT82/111 UN16/21 DISC53/66), neither stacked on the other:
- Z1 (Restart R1): may16 FIT83 UN17 DISC54 -> pooled DISC 150/183, UNSEEN 57/63.
- Z19 (Restart R19): may16 FIT84 UN17 DISC53 -> pooled DISC 149/183, UNSEEN 57/63.
Registry 150/58 = R18 pooled (150/57, Z1 chain) + R19 delta vs RO base
(dDISC0/dUN+1) — the UNSEEN +1 was already in Z1, so it is double-counted.
No single chain in this bundle reproduces 150/183 + 58/63. Liam ruling
needed: keep Z1 chain (150/57) or Z19 chain (149/57, FIT +1 vs Z1), and
correct registry/STEP1_MAY. Do not wire May live until ruled.

## Chain
- Base: R20 May final (80.33/82.54) -> Round C rcq_ family: may00
  fixedalt GBPUSD/opp `rcq_ret2027=5&xx_mom276=1`, may16 fixedalt2
  EURCHF/opp `rcq_pos1621=1&eee_mom408=0`, may18 carried.
  Result 149/183, 54/63. Driver rcmay_main.py, ROUNDC_FINAL.md,
  PICKS/BEST_BASE/CHECK_TABLE/SIX_TESTS_RC_MAY.json, CHOSEN_RCMAY.json.
- Round O roq_: may16 fixedalt2 AUDJPY/same `roq_h1mom353=0&jj_ret96=2`
  (may00/may18 carried). Result 149/183, 56/63. Driver romay_main.py,
  LEG_MAY_FINAL.md, PICKS/BEST_BASE/CHECK_TABLE/SIX_TESTS_RO_MAY.json.
- Restart R1 Z1: may16 fixedalt1 EURGBP/opp, cell
  `RCFINAL[fixedalt2_sl33|rcq_pos1621=1&eee_mom408=0]+RCDIFF[EURCHF/opp]
  +DIFF[EURGBP/opp]+Z1MAY[z1q_wick373=9&vvv_wick317=0]` on RO base
  (PREV_CHOSEN in z1may_main.py). Pooled 150/183, 57/63.
  PICKS/BEST_BASE/CHECK_TABLE_Z1_MAY.json, CHOSEN_Z1MAY.json.
- Restart R19 Z19: may16 fixedalt1 AUDCAD/opp, cell
  `...+DIFF[AUDCAD/opp]+Z19MAY[z19q_ret2621=4&bbb_rng228=1]` on RO base
  (PREV_CHOSEN in z19may_main.py; replaces Z1 layer, does not stack).
  Slot-sum pooled 149/183, 57/63. VERIFY_Z19MAY_may16.json,
  REFIELD_Z19MAY_may16.json (match=True, dup3=0, dup2=0),
  CHOSEN_Z19MAY.json, RESTART_ROUND19_FINAL.md, ROUND19_RESULT.json,
  assemble_r19.py (source of the pooled arithmetic above).
- Per-date picks: VERIFY_RCMAY_fielded_may00_2021..2026.json,
  VERIFY_Z1MAY_fielded_may16_*.json, VERIFY_Z19MAY_fielded_may16_*.json,
  Z19MAY_BASE_may18_*.json (per-year rows: stats + per-date entries).
- ship20_engine.py: jd70-jd79 scorer prototype (shared, from engine/);
  May qleg features are NOT in it — formulas live inline in the *_main.py
  drivers (rcq/roq/z1q/z19q feature builders + decile edges).

## Still missing before any live wire
1. Liam ruling on Z1 vs Z19 may16 + registry correction (above).
2. Drivers import research-tree machinery not in bundle: jj_common,
   r37_common, rh_common, rh_base, rg_base, rf_base, r36_walk, r37_flip,
   r38_features, r6_common (+ stored M5 bars / bars_mmap). FEATURES/OPP/
   QUAL mining files excluded (multi-MB, in rounds-20symbol work dirs).
3. No CHAINS/FREEZE spec exists for May qleg chain (never extracted);
   no frozen-cell form. pc_score extension not ported.
4. Fresh re-walk pick-for-pick exact in app form not done — gate 0 stands.
Basis as filed: FIT2021-2025, DISC2021-2023, UNSEEN2026 machinery era,
48h-cap job input in research walks; TP/SL-only not re-graded here.
