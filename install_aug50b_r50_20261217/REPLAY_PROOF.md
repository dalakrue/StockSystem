# Aug50B Round 50 elite (cycle67y) install proof — 2026-12-17

User order 2026-12-17 ~10:42 MMT: Nov+Aug meet the new
target (UNSEEN >= 85% + Monte Carlo pass), do the replace
process now — same process as the Dec cycle94y, Oct
cycle92y and Nov cycle93y installs earlier today. August
design: Aug50B Round 50 elite
(ship20-dec-rounds/aug50b-round-50/). Built locally on top
of the Nov cycle93y commit (54ad1ff); GitHub push pending
user approval (Nov push first, then this snapshot).

## What was installed

August's main cycle is now **cycle67y** (Aug50B Round 50
elite), ONE cycle for 01:00/16:00/17:00 UTC
(07:30/22:30/23:30 MMT), replacing cycle67v combined
routing in `MONTH_SYSTEMS[8]` (67v_01/16/17 sub-cycles
kept in repo, no deletes; December cycle94y, October
cycle92y and November cycle93y untouched).

- `core/cycle67y_best.py` — cycle: feature builder from M5
  (M15/H1 derived locally, state M15 T-30m / M5 T-15m
  closing T-10m / H1 T-2h, signal ready 10 min before
  entry), score = 0.65*rankpct(0.9*rankpct(deep26 memory
  k=0.3) + 0.1*rankpct(base8 memory k=3.0)) +
  0.35*rankpct(deep26 memory k=0.5) over 40 candidates
  (20 broker symbols x BUY/SELL, rankpct = pandas
  rank(pct=True) average ties, candidate order
  sym_i*2+side_i), best candidate clean under dup3 (no
  duplicate symbol+direction within 3 calendar days) AND
  the same-symbol-same-day block (design flag True)
  chosen first, then 156 overlay layers in order (91 flip,
  62 redeal, 3 redeal3) transform the chosen pick
  (layer cells matched as strings, verbatim runner
  layer_mask — some mined cell values are stored as
  strings), TP99/SL33 RR 1:3, 48h cap, cost 2.5,
  SL-first. Stateless replay seeds dup3 / same-day
  history read-only from the real ledger.
- `core/cycle67y_memory.json` — memory: deep26 (26 cell
  families, 15,080 cells) + base8 (8 families, 782 cells)
  wins/n tables frozen from FIT Aug 2020-2024
  (rate = (wins + k*prior)/(n + k), prior 0.33731,
  rung99; unseen cell -> prior) + frozen quintile bin
  edges for 20 binned features (runner load_aug qcut/qbin
  over the counterfactual distribution; edge = min of
  next bin, searchsorted side=right, +5e-15 ulp epsilon
  for CSV round-trip noise — app bins then match runner
  bins on every candidate of all 451 filed slots).
- `core/cycle67y_trade_design.json` — trade design: form
  (recipe blend verbatim), all 156 layers,
  block_same_sym_day True, rung 99, check table
  (319 events), grade/MC record, warnings.
- `core/signal_mode.py` — system constant,
  `MONTH_SYSTEMS[8]=cycle67y`, Best N 121/40.33 carried,
  active-system allowlist, ledger dispatch, check hours
  (1, 16, 17).
- `core/replay_section.py` — August migration notes +
  precheck 20-symbol gate note; resolution structural
  through MONTH_SYSTEMS, runner-up via module slot_scores.
- `core/auto_replay_section.py` — no change needed:
  generic through `_month_module(8)` -> cycle67y, symbols
  from module SYMBOLS (broker20 already; only December
  has a special-case symbol filter there).
- `core/ship20_live.py` — August bundle gated note
  (bundle remains gated, not in MONTH_SYSTEMS).
- `ui/field3_multisymbol_regime_summary_20260722.py` —
  August label + combined config best_id/hours module ->
  cycle67y.
- `install_aug50b_r50_20261217/verify_install.py` + this
  proof.

Candidate coverage is verbatim rounds semantics: a symbol
with no entry bar within 60 minutes (holiday gap) is not a
candidate; a missing symbol frame still fails the
20-symbol gate (no guessed signal). All 451 filed slots
had 40/40 valid candidates.

## Verification (hard gate, before push)

`verify_install.py` re-walks every August weekday slot
2020-2026 through the app module on stored Twelve Data M5,
settled independently from forward M5 bars:

- Walked picks **451**, filed 451
- **Pick-for-pick exact 451/451**, settlement exact 451/451
- Check events **319 = 319** filed
- DISC **203/259 = 78.38%**, net +8,453.3 — exact
- UNSEEN Aug 2025 **54/63 = 85.71%**, net +1,397.3 — exact
- FIT 252/325, net +10,998.0 — exact
- CUR26 Aug 2026 23/63, net -332.7 — exact
- Pooled 2-loss **6.10%** (5/82, 128 days) — exact;
  MC PASS p=0.0000 as filed
- Frozen-memory score reproduction vs the rounds runner:
  exact on sampled slots (score identical); app bins
  match runner bins on all candidates of all 451 slots.
- Routing smoke through `evaluate_combined_entries(8, ...)`
  with a fresh ledger: 2025-08-04 01/16/17 UTC returned
  cycle67y picks TP99/SL33 (fresh-ledger state, so not
  the filed walk picks); runner-up rows 40; active check
  hours (1, 16, 17); MONTH_SYSTEMS[8]=cycle67y with
  Oct/Nov/Dec unchanged.
- py_compile clean (all touched modules); auto-replay +
  monthly-integration + precheck tests 40 passed,
  1 skipped, 6 failures all environment/pre-existing
  (same 6 as the Nov proof: streamlit AppTest x3, stale
  finder import, broken pyarrow, Dec 2 precheck
  DATA ERROR) — none from this install.

## Warnings, plainly

Overfit **HIGH** (deep FIT memory + 156 FIT-mined layers +
UNSEEN gate selection). New target UNSEEN >= 85% + MC pass
is met (85.71%, pooled p=0.0000), but the original
UNSEEN >= 90% target was **NOT met** (54/63, 3 wins
short); UNSEEN-only 2-loss 55.56% is plainly bad
(MC p=0.9656) — the pooled pass is dilution-assisted
(FIT cluster 0.0%). CUR Aug 2026 **23/63, net -332.7** —
weak out-of-sample. Installed on the user's explicit
order after these warnings. Signal-giving remains
stopped; this was code integration only, no signals
produced.
