# Nov50B Round 17 elite (cycle93y) install proof — 2026-12-17

User order 2026-12-17 ~10:42 MMT: Nov+Aug meet the new
target (UNSEEN >= 85% + Monte Carlo pass), do the replace
process now — same process as the Dec cycle94y and Oct
cycle92y installs earlier today. November design: Nov50B
Round 17 elite carried to Round 50
(ship20-dec-rounds/nov50b-round-50/).

## What was installed

November's main cycle is now **cycle93y** (Nov50B Round 17
elite), ONE cycle for 13:00/15:00/17:00 UTC
(19:30/21:30/23:30 MMT), replacing cycle93v combined
routing in `MONTH_SYSTEMS[11]` (93v_13/15/17 sub-cycles
kept in repo, no deletes; December cycle94y and October
cycle92y untouched).

- `core/cycle93y_best.py` — cycle: feature builder from M5
  (M15/H1 derived locally, state M15 T-30m / M5 T-15m
  closing T-10m / H1 T-2h, signal ready 10 min before
  entry), score = 0.8200756320319444 * rank(memory rate)/39
  over 40 candidates (20 broker symbols x BUY/SELL,
  float32 exact, candidate order sym_i*2+side_i), best
  dup3-clean candidate chosen first (no duplicate
  symbol+direction within 3 calendar days, else next
  clean; NO same-symbol-same-day block — design flag
  False), then 137 overlay layers in order (30 flip,
  28 redeal, 37 redeal2, 42 redeal3) transform the chosen
  pick, TP99/SL33 RR 1:3, 48h cap, cost 2.5, SL-first.
  Stateless replay seeds dup3 history read-only from the
  real ledger.
- `core/cycle93y_memory.json` — memory: (atrq, tfag)
  win-rate table frozen from FIT Nov 2020-2024
  (rate = (wins + 80*base)/(n + 80), base 0.33372,
  rung99; recipe mem:14:80) + frozen quintile bin edges
  (rngq/atrq/ret8q/ret32q/bodyq; runner binned float32
  values, app casts to float32 before binning, exact).
- `core/cycle93y_trade_design.json` — trade design: form,
  all 137 layers, rung 99, check table (176 events,
  0 duplicate violations), grade/MC record, warnings.
- `core/signal_mode.py` — system constant,
  `MONTH_SYSTEMS[11]=cycle93y`, Best N 100/33.33 carried,
  active-system allowlist, ledger dispatch, check hours
  (13, 15, 17).
- `core/replay_section.py` — November migration notes +
  precheck 20-symbol gate note; resolution structural
  through MONTH_SYSTEMS, runner-up via module slot_scores.
- `core/ship20_live.py` — November bundle gated note
  (bundle remains gated, not in MONTH_SYSTEMS).
- `ui/field3_multisymbol_regime_summary_20260722.py` —
  November label + combined config best_id/hours module ->
  cycle93y.
- `install_nov50b_r17_20261217/verify_install.py` + this
  proof.

Candidate coverage is verbatim rounds semantics: a symbol
with no entry bar within 60 minutes (holiday gap) is not a
candidate; a missing symbol frame still fails the
20-symbol gate (no guessed signal). All 447 filed slots
had 40/40 valid candidates.

## Verification (hard gate, before push)

`verify_install.py` re-walks every November weekday slot
2020-2026 through the app module on stored Twelve Data M5,
settled independently from forward M5 bars:

- Walked picks **447**, filed 447
- **Pick-for-pick exact 447/447**, settlement exact 447/447
  (filed nets 2dp-rounded, tolerance 0.006)
- DISC **208/261 = 79.69%**, net +8,765.7 — exact
- UNSEEN Nov 2025 **52/60 = 86.67%**, net +1,687.7 — exact
- FIT 249/324, net +10,232.1 app exact-net sum
  (filed +10,232.0) — exact
- CUR Nov 2026 23/63, net -390.8 — exact
- Pooled 2-loss **22.89%** (19/83, 128 days) — exact;
  MC PASS p=0.0075 as filed
- Frozen-memory score reproduction vs the rounds runner
  `score_of`: exact (score and order identical on all
  447 slots).
- Smoke through `evaluate_combined_entries(11, ...)`:
  2025-11-03 13/15/17 UTC -> EURGBP BUY, USDCHF BUY,
  GBPUSD SELL TP99/SL33, matching filed picks; runner-up
  rows 40; active check hours (13, 15, 17).
- py_compile clean (all touched modules); auto-replay +
  monthly-integration + precheck tests 40 passed,
  1 skipped, 6 failures all environment/pre-existing
  (streamlit not installed x3, stale finder import named
  in the Oct proof, broken pyarrow, Dec 2 precheck
  DATA ERROR) — none from this install.

## Warnings, plainly

Overfit **HIGH** (137 FIT-mined layers + UNSEEN gate
selection). New target UNSEEN >= 85% + MC pass is met
(86.67%, p=0.0075), but the original UNSEEN >= 90% target
was **NOT met** (52/60, 2 wins short); UNSEEN-only 2-loss
25.00% is at chance (MC p=0.7914) — the pooled pass is
dilution-assisted. CUR Nov 2026 **23/63, net -390.8** —
weak out-of-sample. Installed on the user's explicit
order after these warnings. Signal-giving remains
stopped; this was code integration only, no signals
produced.
