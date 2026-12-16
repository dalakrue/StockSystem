# Dec best20 91.29/82.50 — full related bundle (Liam Dec 16, 2026 5:10 PM Yangon)

20 broker symbols, proxy/unvalidated, RR 1:3 TP99/SL33. DISC 241/264
91.29%, UNSEEN 66/80 82.50%, month 2-loss 88.22%, 3-loss 29.61%.
Target UNSEEN90+2-loss<30 NOT met. This upload is the runnable-source
bundle behind the registry card, NOT a live install: MONTH_SYSTEMS Dec
stays installed cycle94v, pick-for-pick exact gate still 0 slots,
Dec precheck cycle separate 90.91/81.25 until Liam orders change.

## Chain (how 91.29 was built)
- Base slots 94u/94w/94x (Best-U base, jd53–jd69 rh_base below-top
  chain NOT extracted — see AUDIT_B.md blocker 2/3).
- R6 jd76: 94u `jd76_sym_dir_dom76_phase:flip1`,
  94w `jd76_sym_dir_epx23_76:flip1`, 94x `jd76_dir_epx23_76_phase:flip1`
  — formulas overlays_jd76.py, driver r6_main.py.
- R7 jd77: 94w combo fixedalt GBPJPY opp
  `jd77_dir_week_doy11_77` + `jd77_sym_dir_pos77_wday:redeal1`;
  94u/94x unchanged. Result 90.91/81.25 = current Dec precheck cycle.
  Formulas overlays_jd77.py, driver r7_main.py,
  PICKS/BEST_BASE/CHECK_TABLE_R7_DEC.json in core/ship20/.
- Round F: 90.53/82.50 (PICKS/BEST_BASE/CHECK_TABLE/SIX_TESTS_RF_DEC,
  ROUNDF_FINAL.md).
- Round J jd33 on jd99 machinery: 94w winpattern
  `jd33_dir_pos99_moon99_wom99:flip1` (pos99=min(13,int(pos*14)),
  moon99=day%11, wom99=(day-1)//5 — overlays_jd99.py ext_cell_vals99),
  94u/94x carried. Result 91.29/82.50. Driver rj_main.py,
  PICKS/BEST_BASE/CHECK_TABLE/SIX_TESTS_RJ_DEC.json,
  ROUNDS_RJ_DEC.json, ROUNDJ_FINAL.md.
- Per-date pick records: RECORD_RJ_NEWFIT.json (FIT Dec2020–2024 rows
  per slot: sym/side01/T/entry_px/score/net) + RECORD_RJ_UNSEEN.json
  (Dec2025+2026wk1) + BASE_RJ_DEC.json.
- Overlay chain spec: CHAINS_DEC.json (jd70–jd77 rules, factors,
  freeze recipes; cells=null there) + FREEZE_DEC.json (frozen cells:
  94u 10/10 FULL, 94x 5/5 FULL, 94w 8/9 partial — jd75
  m5sign2326 lag582 sign rule blocked, needs M5 bars pass).
- Scorer/factor registry prototype: ship20_engine.py (jd70–jd79
  factor formulas, fixed_alt/cell apply, dup3, exact-mode refusal on
  unfrozen cells). NOT wired into pc_score/MONTH_SYSTEMS.

## Still missing before any live wire (do not fake-install)
1. jd53–jd69 rh_base chain + Best-U SPEC/tables per slot (94u trq/posq
   edge injection) not extracted.
2. 94w jd75 sign-factor cells unfrozen.
3. pc_score extension (broker20 filter, fixed_alt, jd factors, sign
   lags) not ported; rj/r6/r7 mains import machinery overlays
   (overlays_r1/jd79, core.pc_score) from the research tree.
4. Fresh re-walk pick-for-pick exact vs PICKS_RJ_DEC/CHECK_TABLE_RJ_DEC
   not done in app form — gate 0 exact slots stands.
