# December B500 install proof — cycle94b500 (2026-12-21)

Explicit user install order. Design: Dec500B Round B500
(`ship20-dec-rounds/archive-touched-test/dec500b-round-500/` +
`dec500b-shared/state.json`: elite_w 8 weights, rung110, 149 layers),
runner `dec500b-shared/run_dec500b.py`, candidates
`dec_candidates.csv.gz`, `signals.npy`, feature builder
`cap-shared/build_cap_counterfactuals.py`.

## Warnings (read first)

- **Overfit HIGH, selection-fitted**: ML quant from scratch + 500
  rounds of gate selection + 149 mined overlay layers.
- **Both-tests target NOT met**: month-only LL chance **94.58% FAIL**
  (target <30%), pooled MC **p=0.3757 FAIL** (pooled share 27.69%).
- Forward Dec2026 93.55% is **selection-shaped** (forward was in the
  round objective); walk-forward folds are weak:
  2022 18/66, 2023 14/62, 2024 14/62, 2025 26/66.
- **Dup warning**: layers override dup3 with no recheck —
  **122/427** final picks repeat the same symbol+direction within
  3 days; EURCHF SELL alone is **61/427** picks; 49 consecutive-slot
  repeats. Dup3 applies only to the pre-layer base pick
  (last-12 base-pick history, |days|<=3).
- Quintile bin edges were fitted by the runner over **all** 17,026
  candidate rows including UNSEEN/CUR (verbatim port; leakage in
  bin edges). Threshold-bin assignment differs from rank-qcut on
  tie-split rows (bodyb 44/17,026) but the walk still reproduces
  427/427.
- TP:SL full-hit ratio 1.750 (77 TP / 44 SL / 273 cap exits,
  FIT+UNSEEN); most wins are 48h-cap exits, not TP hits.
- Installed on explicit user order after these warnings. Replaces
  cycle94yfit10 December routing; cycle94yfit10/cycle94y kept, no
  deletes.

## Frozen ML

Deterministic retrain of `build_signals(fit_mask)` (all 8 rungs,
logistic 200 iters + GB 40 stumps for win models) reproduced
`signals.npy` **exactly: max abs diff 0.0** (17,026x42).
`core/cycle94b500_memory.json` freezes only what compress()
needs: pwin110/ptp110/psl110/pwin99 logistic weights (+GB stumps
for win models), mu/sd (61 features), 12 cell encodings + prior,
raw-signal medians/stds, quintile bin thresholds.
`core/cycle94b500_trade_design.json` holds elite_w, rung110 and
the 149 layers in order.

## Law ported (runner verbatim)

TP110 / SL36.6667 RR 1:3, 48h trading cap (576 M5 bars, Fri->Tue),
cost 2.5, SL-first ties; slots 11/13/14 UTC, 20 symbols; compress-8
[pwin110, ptp110, psl110, cell_mean, cell_max, raw_mean, pwin99,
cell_sym_slot_side] x elite_w (float32); best BUY vs best SELL;
dup3 sequential over [pick]+order vs last-12 base picks; then 149
layers (flip/sym/symf/redeal, redeal k = order[k] 0-indexed), no
dup recheck. Features: M15 T-30m / M5 T-15m / H1 T-2h (signal
ready T-10m), M5 only with M15/H1 derived locally.
One documented deviation: a layer targeting a missing candidate
(never happened in the 2020-2026 walk) keeps the current pick
instead of dealing an unpriceable symbol.

## Hard gate — app re-walk (stored M5, Dec 2020-2026)

`python3 install_dec500b_20261221/verify_install.py` (~39s):

```
app picks total 431  rounds slots 427  matched 427  extra app picks 4
  (2026-12-16 94u EURCHF SELL, 94w AUDCAD SELL, 94x EURJPY BUY;
   2026-12-17 94u AUDJPY BUY -- live continuation, rounds
   candidates end 2026-12-15, not graded)
pick-for-pick exact 427/427
base-pick exact 427/427
settlement exact 427/427
DISC 2020-2023 (app) (223, 266, 10404.68) 83.83%
FIT 2020-2024 (app) (274, 328, 12665.99)
UNSEEN Dec2025 (app) (53, 66, 1119.25) 80.30%
FORWARD Dec2026 to Dec15 (app) (29, 31, 1091.62) 93.55%
final dup3 violations 122/427; most repeated pick EURCHF SELL x61
feature check vs dec_candidates: 17026 rows, max abs diff 5.684e-14
compress8 check vs signals.npy: max abs diff 0.000e+00
VERIFY PASS
```

Nets are exact to the cent vs the rounds walk
(DISC +10404.68, UNSEEN +1119.25, forward +1091.62).

## Wiring

- `core/cycle94b500_best.py` (+ memory/design JSON) mirroring the
  cycle94yfit10 interface: panel_entries / slot_scores /
  load_state_form / walk_ledger / fetch+evaluate+select helpers,
  `CYCLE94B500_CHECK_HOURS=(11,13,14)`, own ledger
  `data/walk_ledgers_new8/cycle94b500.json` (base_ci stored per
  pick for dup3 history rebuild; no seeding from fit10 ledger —
  different design/history, so live dup3 history starts empty and
  builds from the first dealt slot).
- `core/signal_mode.py`: `SYSTEM_CYCLE94B500` constant,
  `MONTH_SYSTEMS[12]=cycle94b500`, BestN 150 / 50.0 (carried),
  set_active allowlist, ledger-aware list, check hours (11,13,14).
- `core/replay_section.py` + `core/ship20_live.py`: December labels
  synced to cycle94b500 (resolution was already structural through
  MONTH_SYSTEMS; no fit10 references existed there).
