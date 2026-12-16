# Nov best20 91.51/86.67 — full related bundle (Liam Dec 16, 2026 5:13 PM Yangon)

20 broker symbols, proxy/unvalidated, RR 1:3 (nov13/nov15 TP99/SL33,
nov17 TP90/SL30). DISC 237/259 91.51%, UNSEEN 52/60 86.67%,
month 3-loss 11.34% registry (11.36% RP MC), 2-loss 61.25%.
Ship85 yes; target UNSEEN90+2-loss<30 NOT met. This bundle is the
runnable-source record behind the registry card, NOT a live install:
MONTH_SYSTEMS Nov stays installed cycle93v, pick-for-pick exact gate
still 0 slots, live signal unchanged. Registry card: ../STEP1_NOV.json
(../ PICKS/BEST_BASE/CHECK_TABLE_R8_AUGNOV.json are R8-era shared
Aug+Nov, superseded for Nov by NR1+RP below; copies included here).

## Chain (how 91.51/86.67 was built)
- Base slots nov13/nov15/nov17 (UTC 13/15/17): cycle93v_13 Best-U
  12d_r10_sym_dir_streak..., cycle93v_15 Best-U 12d_r21_12d_D5...,
  cycle93v_17 installed r8c03_child. Below-top jd53–jd69 rh_base +
  Best-U SPEC/tables NOT extracted; top chain RH jd70 + R1 jd71 +
  R2 jd72 (nov17) + R3 jd73 + R4 jd74 in CHAINS_NOV.json (slice of
  engine/chains_jul_aug_nov_dec.json, cells=null+freeze_recipe) +
  AUDIT_B.md. R4 final Nov DISC 229/259, UNSEEN 43/60.
- R8 jd78 (on R4): nov13 `fixedalt:CHFJPY:same:jd78_sym_dir_epx29_78_wday1`,
  nov15 combo 4 jd78 pieces, nov17 combo 2 pieces TP90/SL30
  -> 237/259, 50/60. overlays_jd78.py, r8_main.py,
  PICKS/BEST_BASE/CHECK_TABLE_R8_AUGNOV.json (shared Aug+Nov),
  ROUND8_AUGNOV_FINAL.md. FREEZE_NOV.json/FREEZE_B.md freeze this
  R8-era top chain: nov13/nov15 FULL, nov17 partial (jd78
  h1sign729 rule blocked, needs M5 bars pass).
- NR1 jd91 (on R8): nov15 `fixedalt:AUDCHF:opp:jd91_sym_dir_h1sign813_wday1`
  TP99/SL33; nov13/nov17 unchanged -> 237/259, 51/60 85.00%.
  overlays_jd91.py, nr1nov_main.py, PICKS/BEST_BASE/CHECK_TABLE/
  ROUNDS_NR1_NOV.json. (Round O roq nov15 candidate walked-pass but
  unrefielded under cap, NOT in final chain.)
- RP rpq (on NR1, FINAL): nov15
  `fixedalt:AUDUSD:opp:rpq_sym_dir_rpqm5sign1763_wday1` TP99/SL33
  (FIT 121->122/128, UNSEEN 14->15/20, DISC 81/87, overfit no);
  nov13/nov17 unchanged (nov17 UNSEEN 20/20) -> 237/259, 52/60.
  overlays_rpq.py (+ overlays_roq.py refield check, not stacked),
  rpnov_main.py, PICKS/BEST_BASE/CHECK_TABLE/SIX_TESTS_RP_NOV.json,
  ROUNDS_RP_NOV.json, ROUNDP_LEG_NOV_FINAL.md.
  Round R after RP flat (ROUNDR_NOV_FINAL.md), design stays RP.
- Per-date records: RECORD_RP_NOV_NEWFIT.json + RECORD_RP_NOV_UNSEEN.json
  (NR1-base rows) + BASE_RP_NOV.json. Check table
  CHECK_TABLE_RP_NOV.json (39 events, dup3=0, dup2=0, removed8=0).
- Scorer prototype: ship20_engine.py (jd70–jd79 only; jd91/rpq
  factors not in it). NOT wired into pc_score.

## Still missing before any live wire (do not fake-install)
1. jd53–jd69 rh_base + Best-U SPEC/tables below jd70 not extracted;
   nov15 NR1 jd91 + RP rpq layers NOT frozen (FREEZE_NOV is R8-era);
   nov17 jd78 h1sign729 cells blocked.
2. Base modules (nov13/nov15 Best-U, nov17 installed) not in
   MONTH_SYSTEMS spec+tables form; M15 partial variant + float32
   machinery bars must match any re-walk.
3. Drivers import machinery (rh_main/rh_newfit, r4/r8 mains,
   PICKS_RH/R8/NR1, bars_mmap_nov) from research tree, not bundled.
4. Fresh re-walk pick-for-pick exact in app form not done — gate 0.
Filed basis: FIT2020–2025, DISC<=2023, UNSEEN2026, 48h-cap settlement
in filed walks (not TP/SL-only), cost 2.5, SL-first, dup3.
