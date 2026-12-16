# FREEZE C — Sep freeze inventory + pc_score port (Dec 14, ~4:08 PM Yangon start)
20-symbol broker20, RR 1:3, proxy/unvalidated. Light only: no bars, no live API,
no push/install/delete. Precheck priority respected.

## Verdict: Sep NOT frozen, NOT installable — 0/3 slots exact in app
sep01/sep11 counts stable; sep18 DRIFT BLOCKER (below). All 3 blocked on
unfrozen jd cells + unflattened R27 overlay + unported sign/phase factors.

## Inventory (ship20_chains_janjunsep.json, parsed by pc_score_patch.parse_sep_variant)
| Slot | UTC | Base | TP/SL | Layers | Sub-rules | flip/redeal/fixed_alt | Dead alt (removed-8) |
|---|---|---|---|---|---|---|---|
| sep01 | 1 | cycle91v2_01 installed r14c10_child | 99/33 | 9 | 17 | 10/3/4 | RH CADJPY opp |
| sep11 | 11 | cycle91v2_11 installed r1_ssp_only (known-losing) | 90/30 | 12 | 14 | 5/4/5 | RE NZDJPY opp |
| sep18 | 18 | cycle91v2_18 Best-U rebuilt 12e_r7c11_D12_K-B2.5 | 99/33 | 9 | 11 | 5/3/3 | RD NZDCHF same |
Chain: base -> R27 best_overlay_instance (NOT flattened) -> jd pieces
sep01 R28,R29,R30,R31,R38,RD,RH,20R1,20R2; sep11 R28-R32,R34,RB,RD,RE,RH,20R1,20R2;
sep18 R28,R29,R34,R36,R38,RD,RE,RH,20R1 -> DupWalker dup3.
Settlement filed: TP/SL + 48h cap, cost 2.5, SL-first, float32 bars in
20R1/R2 walks. Basis FIT2021-2025 / UNSEEN2026. NOT TP/SL-only.
Sep absent from ship20 package (only BEST_BASE_R4 summary); source =
rounds-20symbol/round4-best-base/PICKS_R4_JULDEC.json +
CHECK_TABLE_R4_JULDEC.json (present, not loaded this leg — RAM).

## Counts (stored reproduce/check re-sums, fresh re-walk NOT run)
- sep01 R2=R3=R4: DISC 46/52, FIT 74/85, UNSEEN 19/22; dup3 triggers 12/12.
- sep11 R2=R3=R4: DISC 52/65, FIT 86/108, UNSEEN 17/22; triggers 17/17.
- sep18 DRIFT: R2/R4 DISC 51/64 FIT 80/107 UNSEEN 20/22, but R3 carried
  re-walk DISC 50/64 FIT 77/107 UNSEEN 17/22, new_pick=None, best_round
  label R1->R2->R3. Pooled Sep R4 149/181 DISC, 56/66 UNSEEN (R3 pooled
  81.77/80.30). Do NOT install sep18 until drift pinned (float32 vs f64 /
  RECORD re-mine / base chain) and fresh re-walk exact.

## Freeze blockers (exact, in order)
1. jd53-jd72 cell tuples not in PICKS/BEST_BASE: re-mined at build from
   RECORD_*.json (mine_loss_cells*/cellsH; singleton = trailing 1, parser
   counts sep01 14/17, sep11 11/14, sep18 9/11 sub-rules). Freeze = run
   each piece mining once, dump cells per sub-rule. cells=None refused.
2. R27 best overlay (rh_newfit.best_overlay_instance) not flattened —
   extract its pieces into same rule format before R28.
3. Sign factors: 24 distinct Sep m5sign*/h1sign* (list in
   pc_score_patch.SEP_SIGN_FACTORS); lag definitions not in stored code.
   Port overlay factor code verbatim; never guess lag from name.
   Conventions (Audit B): M5 last bar ts<=T; H1 12xM5 partial, ip T-3600.
4. 'phase' factor used in Sep variants but absent from stored pc_score
   rows — port machinery definition; patch raises if missing (no 0-fill).
5. Dead fixed_alt layers (table above): drop explicitly via
   strip_dead_rules() + log; exact walk refuses them.
6. Base form: sep01/sep11 installed repo core (Best-U engine-excluded
   streak specs differ), sep18 rebuild dir — none in MONTH_SYSTEMS
   spec+tables form yet. M15 variant + float32/f64 must match re-walk.

## pc_score port — pc_score_patch.py (this dir, local only)
Two pc_score versions, do not conflate: stored repos/StockSystem/core/
pc_score.py md5 c9353a17... (Dec 6: singular spec['rule'], 6 families,
fixed SL30/TP90, no universe/dup_days/phase) vs GitHub main fetched
Dec 14 SHA 5d7cd972 per AUDIT_B (spec['rules'], sl_pips, dup_days,
12 families; fetched file not in this dir, so no line-diff vs it here).
Patch module provides insertable code + PATCH_ANCHORS for both:
universe broker20 filter before bmom/trq; rules[] chain after hard step
+ base rule, before dup3; fixed_alt (no prev check, no redeal fallback);
explicit factors[] via ship20_engine registry (jd70-79) + Sep sign/phase
refusals; sl_pips 30|33 -> TP 90|99 incl. _settle dist; dup3 ledger
continuous per slot; m5_frames conversion whenever sign factors present;
parse_sep_variant inventory parser; monkeypatch_pc_score() in-memory
wrapper (legacy rules untouched). py_compile OK; self-test PASS
(parse, dead strip, chain+dup3, 4 refusals, monkeypatch legacy-safe);
ship20_engine self-test PASS (102 rules). No app file edited.

## Next exact steps (only on Liam order)
1. Freeze cells per sub-rule + flatten R27 + port sign/phase definitions.
2. Drop 3 dead layers explicitly; pin sep18 drift, fresh re-walk all 3
   vs PICKS_R4/CHECK_TABLE_R4 (same M15 variant, float32) pick-for-pick.
3. Port patch into pc_score; replace MONTH_SYSTEMS Sep slot only if exact.

## MD5s
- pc_score_patch.py be080ad145ae16be1a75d37d7029125d
- ship20_engine.py c8da512eb2850335723df35b9d0c5c14
- AUDIT_A_JANJUNSEP.md 3384bc30a094d218836444419f91b8c7
- AUDIT_B.md 3604017e94d6e78798ff6f85a86f2010
- ship20_chains_janjunsep.json ab196cb13f5267fff6f1335261fa2bc3
- chains_jul_aug_nov_dec.json 9de9c31094883f7c324300cf6abbd0e7
- stored pc_score.py c9353a1725c1054d8c94315bfd7613fb
- cycle91v2_01_best.py a1f07118ccf8b483f990f49b91848916 (matches spec)
- cycle91v2_11_best.py 05069acc2f5412cab416f33887a326e2 (matches spec)
- sep18 cycle91v2_18_best.py 2da1bf94b0d69577e1f4aab79c9539c8 (matches spec)
