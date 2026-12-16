# Engine extension audit A — Jan/Jun/Sep ship chains (Dec 14)
Spec: ship20_chains_janjunsep.json (this dir). No push, no app edit, no validation/sizing/MC. Fresh bar re-walk NOT run (RAM/Round10/precheck priority; bars ~540MB f64) — counts below are stored reproduce/refield/check-table re-sums.

## Verdict per slot
- jan11/jan13/jan17: EXACT in stored code+data (reproduce_check true, refield match true, dup3 0; check triggers 12/5/19, total 36). NOT app-expressible yet: replay sets + raw feature code + Best-U base module/tables must be ported/frozen.
- jun01/jun15/jun18: EXACT in stored code+data (reproduce true, refield match true, dup3 0; triggers 11/7/21, total 39). Same porting caveat. jun01 base = INSTALLED cycle89v2_01 orig engine (filter), not rebuilt.
- sep01: counts stable R2=R3=R4 (DISC 46/52, FIT 74/85, UNSEEN 19/22; check triggers 12/12 rewalk match). NOT frozen: jd cell lists re-mined from records, pre-R28 R27 overlay not flattened, RH alt CADJPY is removed-8 (no-op in 20sym).
- sep11: counts stable R2=R3=R4 (DISC 52/65, FIT 86/108, UNSEEN 17/22, TP90/SL30; triggers 17/17). NOT frozen, same jd-cell caveat; RE alt NZDJPY removed-8 no-op.
- sep18: NOT EXACT/stable. R2/R4 DISC 51/64 FIT 80/107 UNSEEN 20/22, but R3 carried re-walk DISC 50/64 FIT 77/107 UNSEEN 17/22 with no new pick; best_round label shifts R1->R2->R3 while new_pick=None. Triggers R4 12/12. Do not install sep18 until rebuild drift (float32/record re-mine/base chain) is pinned and re-walked fresh.
Pooled: Jan DISC 158/192 82.29 UNSEEN 54/63 85.71; Jun DISC 153/186 82.26 UNSEEN 57/66 86.36; Sep R4 DISC 149/181 82.32 UNSEEN 56/66 84.85 (R3 pooled was 81.77/80.30 due sep18 drift).

## Chain shape
Jan/Jun: base Best-U module (jan cycle60v_11/13/17, jun cycle89v2_01 orig/15/18; janjun/code_bestu|code_orig + _tables.json) -> cumulative flip cells through R37 (5/9/6/8/5/5 cells, in spec) -> R38,RB-RH,20R1-20R4,20R7JAN/20R8JUN layers (13/13/10/9/13/10 layers; each new_cell + flip or fixed_alt same/opp in spec) -> dup3 -> TP99/SL33. Removed-8 alts: jan11 RH NZDJPY, jan17 RE GBPCAD (guarded/no-op in 20sym apply_layer/walker).
Sep: cycle91v2_01/11 installed repo core, sep18 rebuild -> R27 best overlay (not flattened) -> jd pieces R28-R38,RB-RH,20R1 (+20R2 sep01/sep11) (9/12/9 pieces, variant strings in spec; flip/redeal/fixedalt) -> DupWalker dup3 -> TP99/SL33 (sep11 TP90/SL30).
Dup3 Jan/Jun: final sym+dir in last 3 calendar days (d>=T-3*86400, per-slot) -> highest-scored candidate not in window. Sep: DupWalker dup_days=3.
Settlement filed: TP/SL + 48h cap, cost 2.5, SL-first. Basis Jan/Jun FIT2021-2025 DISC2021-2023 UNSEEN2026; Sep FIT2021-2025 UNSEEN2026. Not TP/SL-only.

## Missing pieces (exact)
1. Jan/Jun replay sets (*_repwin/replose/verfail/threeday/winlose terms in spec terms_without_edges) not frozen: setsRF_for/_sets_from_table33 builds from REPLAY_TABLE_MEMORY + base-walk triggers. Freeze sets or ship memory+walks+builder.
2. Raw feature formulas in *_common.py/*_base.py per family + ctx_feats; spec freezes edges for used q-terms (bin=searchsorted) but not formulas. Port code verbatim (f64 bars Jan/Jun; f32 flipped trades noted in r7jan_main).
3. Sep jd53-jd72 cell tuples not in PICKS/BEST_BASE; re-mined from RECORD_*.json at build (mine_loss_cells*/cellsH, singleton flag = trailing 1). Extract+freeze per piece; also flatten R27 best overlay.
4. Sep absent from ship20 package (only BEST_BASE_R4 summary); use round4 PICKS_R4_JULDEC + CHECK_TABLE_R4_JULDEC.
5. Base modules/tables not in MONTH_SYSTEMS form; jun01 orig-engine filter + sep01/sep11 installed-engine-excluded Best-U specs differ from rebuilt.
