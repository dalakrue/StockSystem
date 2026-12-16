# FREEZE B — Jul/Aug/Nov/Dec top-chain cells (jd70–jd79)

Generated 2026-12-14 04:10 PM Yangon. 20 broker symbols, TP99/SL33 (nov17 TP90/SL30), RR 1:3, dup3, 48h-cap machinery grading (not TP/SL-only). Stored RECORD JSON only — no bars, no live API. No push/install/delete.

**Result: 96/102 rules frozen, 5 blocked (sign factors need M5 bars), 1 dropped dead alt. 7/12 slots top-chain fully frozen. 1266 frozen cells total (+12 dropped-rule cells).**

Still NOT installable overall: jd53–jd69 rh_base chain + Best-U SPEC/tables below jd70 not extracted (AUDIT_B), and blocked slots refuse exact mode until sign cells freeze with bars.

## Per slot

| Month | Slot | Rules | Frozen | Blocked | Dropped | Cells | Top chain | slot md5 |
|---|---|---|---|---|---|---|---|---|
| Jul | jul15 | 6 | 6 | 0 | 0 | 113 | FULL | `f007300576b218c5fca52707f91e031a` |
| Jul | jul17 | 13 | 12 | 1 | 0 | 157 | partial | `a0c0dff5808f20db76b5fbe9a1f75ea8` |
| Jul | jul18 | 8 | 6 | 1 | 1 | 123 | partial | `7c95be7807b9934133c5212d050d3267` |
| Aug | aug01 | 8 | 7 | 1 | 0 | 54 | partial | `c90c99f5519ace2f7fccf3ece8320d48` |
| Aug | aug16 | 11 | 11 | 0 | 0 | 120 | FULL | `b161b611b761abd8dcc86627ba52f419` |
| Aug | aug17 | 7 | 7 | 0 | 0 | 92 | FULL | `7d07b549691f86c03508e98c00df6408` |
| Nov | nov13 | 9 | 9 | 0 | 0 | 162 | FULL | `bc1641ceb91f45028ba66785548738b2` |
| Nov | nov15 | 9 | 9 | 0 | 0 | 121 | FULL | `8ccbd670d6a98171b1a5f28beb2bf0d3` |
| Nov | nov17 | 7 | 6 | 1 | 0 | 68 | partial | `77bdc9f36ba8460212b1888c973703aa` |
| Dec | 94u | 10 | 10 | 0 | 0 | 106 | FULL | `755c5846149a9d5e9e1b0d61a8a8514b` |
| Dec | 94w | 9 | 8 | 1 | 0 | 108 | partial | `d25bb820069700339e970e899ff00211` |
| Dec | 94x | 5 | 5 | 0 | 0 | 42 | FULL | `9438438d4089b09850489cafb18d7f64` |

## Blocked rules (exact inventory)

| Slot | # | Layer | Round | Family | Sign factor (kind,lag) | Record rows to mine |
|---|---|---|---|---|---|---|
| jul17 | 5 | R2_jd72 | R2-21 | jd72_sym_dir_h1sign403_wday | ['h1sign403'] [('h1', 163)] | 110 |
| jul18 | 1 | R1_jd71 | R1-21 | jd71_sym_dir_h1sign301_wday | ['h1sign301'] [('h1', 149)] | 110 |
| aug01 | 6 | R4_jd74 | R4-21 | jd74_sym_dir_m5sign2226_wday | ['m5sign2226'] [('m5', 678)] | 89 |
| nov17 | 6 | R8_jd78_augnov | R8-21 | jd78_sym_dir_h1sign729_wday | ['h1sign729'] [('h1', 311)] | 128 |
| 94w | 5 | R5_jd75_dec | R5-21 | jd75_sym_dir_m5sign2326_wday | ['m5sign2326'] [('m5', 582)] | 109 |

Unblock: one light bars pass computing only these sign values for the listed record rows (M5/H1-from-M5 _ret conventions in AUDIT_B), then same mining. No other rule needs bars.

## Method / verification

- Mining verified against machinery: `cells()`/`build_piece` in r1–r9 mains and `cellsH` in rh_newfit — slot rows only, net None skipped, win = net>0, loss cells n>=min_n, losses>=min_losses, win_pct<=0, sorted tuples. R*-20 revattack rows = fit_year==2025 NEWFIT + UNSEEN slot rows (14 rules); other 88 rules NEWFIT slot rows. Singleton min_n/min_losses=1 (100 rules), else 2 (2 rules: jul15 R2-21, nov17 R3-21).
- Factor values from record rows via ship20 registry, spot-checked vs overlays_rh/r1/jd72–jd79 definitions. **Registry bug found:** ret16s70 machinery edges are [-50,-20,-5,0,5,20,50] (bins 0–7); ship20_engine lists 6 edges. Freeze used machinery 7 edges (affects aug01 RH-21, aug16 RH-2). Fix ship20_engine before any re-walk.
- jul18 RH-21 fixed_alt NZDJPY (removed-8): cells mined for record, status dropped_dead_alt_not_walked — exclude from exact chain (AUDIT_B).
- Every frozen rule passed ship20 validate_rule(exact=True); all frozen cells have 0 wins in their record rows by construction (asserted). Per-rule cells_md5 + record counts in FREEZE_B.json.
- Input chains_jul_aug_nov_dec.json md5 `9de9c31094883f7c324300cf6abbd0e7`; FREEZE_B.json md5 `395682f6cd6f531541da38134fa3cb95`; 17 source RECORD files md5-listed in JSON.
