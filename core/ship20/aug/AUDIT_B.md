# ENGINE EXTENSION AUDIT B — Jul/Aug/Nov/Dec ship chains (Dec 14)
20-symbol, proxy/unvalidated. No push, no validation/sizing/MC.
Ship: Jul 81.77/85.51 R9, Aug 91.05/80.95 R8, Nov 91.51/83.33 R8,
Dec 90.91/81.25 R7. TP99/SL33 all slots except nov17 TP90/SL30.

## Verdict: NOT exact / NOT installable yet — 0/12 slots
Top chain (jd70–jd79) is fully extracted (102 rules, factors resolved),
but no slot can be expressed bit-for-bit in the app today. Missing,
exactly:
1. **Frozen cells for every rule** — BEST_BASE/PICKS carry only variant
   strings; cells are re-mined at walk time from RECORD_* files
   (loss cells: win%<=0, n>=2/losses>=2, singleton "1" n>=1/losses>=1;
   R*-20 revattack mines FIT-2025 + UNSEEN records). chains JSON
   carries cells=null + freeze_recipe per rule. Freeze = run each
   round's build_piece mining once and dump cell tuples; until then
   exact mode must refuse (skeleton does).
2. **Below-top chain jd53–jd69** — base_factory recurses:
   Best-U SPEC -> R28–RG pieces (jd53–jd69, rh_newfit
   best_overlay_instance) -> RH jd70 -> R1–R4 jd71–74 -> top layer.
   "5–10 layers" understates: top chain alone is 5–13 rules/slot,
   full chain is ~20 layers. jd53–69 not extracted in audit B.
3. **Base SPEC+tables are Best-U, not installed** (except jul18,
   nov17 = installed): jul15/jul17/aug01 bestu-rebuilt, aug16/aug17/
   nov13/nov15/94u/94w/94x bestu (replay-2026-bestu / install-48h-
   bestu rebuild). 94u tables lack trq/posq edges — machinery injects
   installed cycle94u edges in memory. Replacing MONTH_SYSTEMS means
   installing these base specs+tables too, not overlaying current
   cycle78v/67v/93v/94v sub-cycles.
4. **M15 bar variant per slot**: partial (jul15/17/18, aug01/16/17,
   nov13/15/17, 94u) vs complete (94w, 94x). App must feed the same
   variant or pos/ret16/entry_px differ. Machinery bars are float32
   mmap; app frames float64 — epx-mod cells can flip on rounding.
5. **48h cap is in the grading**: outcome = pc_score._trade_outcome
   (M15 192 bars, SL-first, cost 2.5, cap exit counted win/loss by
   net sign; cap counts dominate UNSEEN). Ship numbers are NOT
   TP/SL-only exits. App live law already caps 48h, so numbers are
   app-law-shaped, but do not label TP/SL-only.

## Per-slot top chain (jd70–jd79, extracted)
| Slot | UTC | Rules | Layers with pick | Base kind / M15 |
|---|---|---|---|---|
| jul15 | 15 | 6 | RH+R2+R3+R4+R9 | bestu-rebuilt / partial |
| jul17 | 17 | 13 | R1+R2+R3+R4+R9 | bestu-rebuilt / partial |
| jul18 | 18 | 8 | RH+R1+R3+R4+R9 | installed / partial |
| aug01 | 1 | 8 | RH+R1+R2+R4+R8 | bestu-rebuilt / partial |
| aug16 | 16 | 11 | RH+R1+R2+R3+R4+R8 | bestu / partial |
| aug17 | 17 | 7 | R1+R3+R4+R8 | bestu / partial |
| nov13 | 13 | 9 | RH+R1+R3+R4+R8 | bestu / partial |
| nov15 | 15 | 9 | R1+R3+R4+R8 | bestu / partial |
| nov17 | 17 | 7 | RH+R1+R2+R3+R4+R8 | installed / partial |
| 94u | 11 | 10 | RH+R1+R2+R3+R4+R5+R6 | bestu / partial |
| 94w | 13 | 9 | R1+R4+R5+R6+R7 | bestu / complete |
| 94x | 14 | 5 | R1+R3+R4+R5+R6 | bestu / complete |
Rules: 57 cell (38 flip, 19 redeal) + 45 fixed_alt (34 opp, 11 same).
Dead layer: jul18 RH fixed_alt NZDJPY (removed-8) never fires on
20 symbols — drop explicitly at freeze, do not walk.
Top variants: jul15 pairs jd79 flip+fixedalt GBPUSD/opp; jul17 combo
4x jd79; jul18 fixedalt EURAUD/same jd79; aug01 jd78 flip; aug16
combo 4x jd78; aug17 pairs jd78 flip x2; nov13 fixedalt CHFJPY/same
jd78; nov15 combo 4x jd78; nov17 combo jd78 flip+fixedalt AUDNZD/
same (TP90); 94u jd76 flip (R7 unchanged); 94w combo jd77 fixedalt
GBPJPY/opp + redeal; 94x jd76 flip (R7 unchanged). Full variants in
chains JSON layers[].

## App engine interface (GitHub main, fetched Dec 14)
signal_mode.py MONTH_SYSTEMS: Jul cycle78v, Aug cycle67v, Nov
cycle93v, Dec cycle94v (SHA eb791f90). pc_score.py (SHA 5d7cd972)
already supports: spec['rules'] sequential chain after hard step
before dup gate (= machinery order), spec['sl_pips'] (TP=3xSL),
spec['dup_days'] gate, _redeal_target verbatim, 48h-cap outcome,
symi = 28-symbol index (cell sym values portable).
Missing in pc_score: (a) universe broker20 filter before bmom/trq
(PcForm.step feeds all 28; trq/ranks would differ), (b) fixed_alt
rule mode, (c) jd factor families (only 12 hard-coded _CELL_FACTORS;
jd70–79 factors unknown -> _validate_spec refuses), (d) sign factors
beyond m5sign12/h1sign3 (need M5 bars + lag table in step),
(e) frozen-cell spec format for these rules.

## Design (skeleton in this dir)
ship20_engine.py prototypes the minimal extension standalone:
spec = {universe:'broker20', sl_pips:33|30, dup_days:3, rules:[
{mode:'cell', action:'flip|redeal', family, factors:[...],
 cells:[[..],..]} | {mode:'fixed_alt', alt, dir_mode:'same|opp',
 family, factors, cells}]} applied sequentially after hard step +
spec rule, before dup3 gate; prev_pick unchanged through chain;
fixed_alt has NO prev check and NO redeal fallback (machinery
verbatim); flip falls back to redeal if alt missing or ==prev.
FACTOR_REGISTRY: sym/dir/wday/week/trq/posq/phase from row;
epx mod (jd78 epx29%31, jd79 epx29%37 — name != mod), ret16s edges,
pos bins, dom/pent/doy (doy11_78%13, doy11_79%17), cur/qcur groups
per jd, parity73, sign lags (m5sign2226=678, m5sign2326=582,
h1sign301=149, h1sign403=163, h1sign729=311; M5 _ret last bar ts<=T,
H1 12xM5 partial buckets ip at T-3600). Unknown factor / cells=null
/ alt outside broker20 -> raise (fail loudly).
dup3 ledger: PcForm.delivered persists per sub-cycle; live ledger
must be continuous or first 3 picks differ from re-walk.
py_compile OK; self-test PASS (40 cands, flip/redeal/fixed_alt/dup3,
102 rules factor-checked, unfrozen refused).

## Next exact steps (in order)
1. Freeze cells: run build_piece mining per rule from RECORD files
   (recipes in chains JSON), dump cells; drop jul18 NZDJPY layer.
2. Extract jd53–jd69 rh_base chain + Best-U SPEC/tables per slot
   (incl. 94u edge injection) into same spec format.
3. Port extension into pc_score (universe, fixed_alt, factor
   registry, sign lags) — only on Liam order; no push in audit B.
4. Fresh re-walk vs PICKS/CHECK_TABLE per slot (same M15 variant +
   float32 bars); replace MONTH_SYSTEMS slot only if pick-for-pick
   exact. Any mismatch = slot stays uninstalled.
