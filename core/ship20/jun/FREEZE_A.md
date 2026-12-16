# FREEZE A — Jan/Jun/Apr ship20 (Dec 14, 2026, about 4:15 PM Yangon)
Light stored JSON/code only. No bar loads, no live API, no push/install/delete.
Round 10 + 5:20 PM precheck protected. Proxy/unvalidated, 20-symbol,
TP99/SL33 RR 1:3 final all 9 slots, dup3, filed settlement TP/SL + 48h cap
cost 2.5 SL-first (not TP/SL-only), FIT 2021–2025 / DISC 2021–2023 /
UNSEEN 2026.

File: `FREEZE_A.json` md5 `a0f69b97460ade32b6551ae0d0a4e6e2` (160K)

## Exact vs blocked per slot
| Slot | Cells frozen | Edges frozen | Replay sets | App-installable |
|---|---|---|---|---|
| jan11 (13 layers) | EXACT cumulative→R37 + R38,RB–RH,20R1–R4,R7JAN | EXACT q-terms | BLOCKED data, recipe only (`iii_repwin`) | NO |
| jan13 (13) | EXACT same chain shape | EXACT q-terms | BLOCKED (`pp_repwin,ppp_verfail`) | NO |
| jan17 (10) | EXACT | EXACT q-terms | BLOCKED (`pp_verfail`) | NO |
| jun01 (9) | EXACT, base = installed cycle89v2_01 orig | EXACT q-terms | BLOCKED (`qqq_verfail`) | NO |
| jun15 (13) | EXACT | EXACT q-terms | BLOCKED (`lll_repwin`) | NO |
| jun18 (10) | EXACT | EXACT q-terms | BLOCKED (`pp_repwin2,ttt_verfail`) | NO |
| apr16 (14) | EXACT cumulative→R37 + R38,RB–RH,20R1–R4,R9APR,R10APR | PARTIAL r1q–r4q/r9q terms; r10q as-walked bin0 (bug below); pre-RH family edges not extracted | BLOCKED (`nnn_repwin,pp_repwin2`) | NO |
| apr17 (14) | EXACT same, RH unchanged explicit | PARTIAL same | BLOCKED (`ooo_repwin`) | NO |
| apr18 (14) | EXACT same | PARTIAL same | BLOCKED (`lll_repwin2`) | NO |

Jan/Jun slots verbatim from `ship20_chains_janjunsep.json`
(md5 in FREEZE_A.json) incl. counts: reproduce+refield true, dup3=0.
Apr extracted fresh from PICKS_R38/RB–RH/R1–R4/R9_APR/R10_APR:
R10 reproduce 3/3, refield 3/3, dup3=0, Apr DISC 81.48% / UNSEEN 89.39%.
Removed-8 alts inside old layers (jan11 NZDJPY, jan17 GBPCAD,
apr17 CADCHF/NZDCHF/NZDJPY, apr18 CADJPY/NZDJPY) are guarded no-ops
in the 20-symbol walker — never candidates, kept verbatim for exactness.

## ⚠️ Apr r10q edge-key bug (freeze as-walked, do NOT fix)
`r10apr_main.do_features` computes r10q decile edges but saves them under
key `edges_r9q` in FEATURES_R10APR_<slot>.json; `edges_for()` loads only
`edges_r10q` → absent → every r10q QFEAT bins to 0 in mining + fresh walks.
- apr16 `r10q_trend2711=0`, apr18 `r10q_mom1877=0`: raw-sign VFEATs, unaffected.
- apr17 `r10q_atr263=0&symidx=14`: first term ALWAYS true as walked;
  cell effectively = `symidx=14` only.
Stored deciles are frozen in FREEZE_A.json labelled NOT used in walk.
Fixing the key would change picks/counts — any fix needs fresh re-walk
and re-grade, not a freeze edit. Jan r7q / Jun r8q keys checked correct.

## Why replay sets are recipe-only
`rh_common.setsRF_for(slot)` recurses through RG/RF/RE/RD/RC/RB + r37
families, each `_sets_from_table33` loading a 45–55 MB
REPLAY_TABLE_MEMORY_*_JANJUN.json plus *_BASE trig walks. Materialising
9 slots now would break the light/RAM/precheck constraint. FREEZE_A.json
`replay_builder` freezes the exact entry point, build_rhq_sets arguments,
memory file paths+sizes, and code md5s. Materialise later, outside a
precheck window, one slot at a time, save sets JSON immediately, then
fresh re-walk pick-for-pick before any MONTH_SYSTEMS replace.

## Still blocked for exact app replace (all 9)
1. Replay-set data (above).
2. Raw feature formulas: `*_common.py/*_base.py` families + `ctx_feats`
   (Apr: r1q–r10q_raw in r10apr_main.py + full_featsRF recursion) — port
   verbatim, never re-derive. Apr pre-RH edges via load_edgesRF recursion
   also still to extract.
3. Best-U base modules/tables not in MONTH_SYSTEMS form.
4. Filed 48h-cap settlement must be replicated by live engine or re-graded.
