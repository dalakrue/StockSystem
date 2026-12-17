# Jun100B Round 16 design (cycle89y) install proof — 2026-12-17

User order 2026-12-17 ~13:01 MMT: also do June push and
replace process — same process as the Dec cycle94y, Oct
cycle92y, Nov cycle93y and Aug cycle67y installs earlier
today. June design: Jun100B Round 16 target-met design
(ship20-dec-rounds/jun100b-round-16/). Built on top of
the Aug cycle67y commit (619872c local; remote Nov
720be70 then Aug c5a4b0e landed before this push, order
Nov -> Aug -> Jun kept).

## What was installed

June's main cycle is now **cycle89y** (Jun100B Round 16),
ONE cycle for 01:00/15:00/18:00 UTC
(07:30/21:30/00:30 MMT), replacing cycle89v2 combined
routing in `MONTH_SYSTEMS[6]` (89v2_01/15/18 sub-cycles
kept in repo, no deletes; December cycle94y, October
cycle92y, November cycle93y and August cycle67y
untouched).

- `core/cycle89y_best.py` — cycle: feature builder from M5
  (M15/H1 derived locally, state M15 T-30m / M5 T-15m
  closing T-10m / H1 T-2h, signal ready 10 min before
  entry), score = rankpct(0.767125*rankpct(memory
  slot/sym/side/dom k=1) + 0.135375*rankpct(logistic
  l2=5) + 0.0475*rankpct(memory slot/sym/side/wday k=5)
  + 0.05*rankpct(f_rsi_follow)) over 40 candidates
  (20 broker symbols x BUY/SELL, rankpct = pandas
  rank(pct=True) average ties, candidate order
  sym_i*2+side_i; the filed recipe's outer blend parts
  are identical, so it reduces to this rank), best
  candidate clean under dup3 (no duplicate
  symbol+direction within 3 calendar days) AND the
  same-symbol-same-day block (design flag True) chosen
  first, then 877 overlay layers in order (404 flip,
  151 redeal, 153 redeal2, 169 redeal3) transform the
  chosen pick (layer cells matched as strings, verbatim
  runner layer_mask), TP99/SL33 RR 1:3, 48h cap,
  cost 2.5, SL-first. Stateless replay seeds dup3 /
  same-day history read-only from the real ledger.
- `core/cycle89y_memory.json` — memory: slot/sym/side/dom
  (3,600 cells, k=1) + slot/sym/side/wday (600 cells,
  k=5) wins/n tables frozen from FIT Jun 2020-2024
  (rate = (wins + k*prior)/(n + k), prior 0.33603,
  rung99; unseen cell -> prior), logistic coefficients /
  means / sds frozen from FIT settled rows, + frozen
  quintile bin edges for 20 binned features (runner
  load_jun qcut/qbin over the counterfactual
  distribution; edge = min of next bin, searchsorted
  side=right, +5e-15 ulp epsilon except volq — app bins
  then match runner bins on every candidate of all 453
  filed slots; frozen score vs runner U80Components max
  diff 1e-16 on all 18,120 counterfactual rows).
- `core/cycle89y_trade_design.json` — trade design: form
  (recipe blend verbatim), all 877 layers,
  block_same_sym_day True, rung 99, check table
  (195 events), grade/MC record, warnings.
- `core/signal_mode.py` — system constant,
  `MONTH_SYSTEMS[6]=cycle89y`, Best N 84/28 carried,
  active-system allowlist, ledger dispatch, check hours
  (1, 15, 18).
- `core/replay_section.py` — June migration notes +
  precheck 20-symbol gate note; resolution structural
  through MONTH_SYSTEMS, runner-up via module slot_scores.
- `core/auto_replay_section.py` — no change needed:
  generic through `_month_module(6)` -> cycle89y, symbols
  from module SYMBOLS (broker20 already; only December
  has a special-case symbol filter there).
- `core/ship20_live.py` — June bundle gated note
  (bundle remains gated, not in MONTH_SYSTEMS).
- `ui/field3_multisymbol_regime_summary_20260722.py` —
  June label + combined config best_id/hours module ->
  cycle89y.
- `install_jun100b_r16_20261217/verify_install.py` + this
  proof.

Candidate coverage is verbatim rounds semantics: a symbol
with no entry bar within 60 minutes (holiday gap) is not a
candidate; a missing symbol frame still fails the
20-symbol gate (no guessed signal). All 453 filed slots
had 40/40 valid candidates.

## Verification (hard gate, before push)

`verify_install.py` re-walks every June weekday slot
2020-2026 through the app module on stored Twelve Data M5,
settled independently from forward M5 bars:

- Walked picks **453**, filed 453
- **Pick-for-pick exact 453/453**, settlement exact 453/453
- Check events **195 = 195** filed
- DISC **227/264 = 85.98%**, net +12,444.0 — exact
- UNSEEN Jun 2025 **54/63 = 85.71%**, net +2,096.0 — exact
- FIT 271/324, net +14,014.5 — exact
- CUR26 Jun 2026 25/66, net -82.3 — exact
- Pooled 2-loss **3.23%** (2/62, 129 days) — exact;
  MC PASS p=0.0001 as filed
- Frozen score reproduction vs the rounds runner:
  max diff 1e-16 on all 18,120 counterfactual rows;
  app bins match runner bins on all candidates of all
  453 slots (after the +5e-15 ulp bin epsilon; without
  it 5 picks in Jun 2023 differed by one bin).
- Routing smoke: MONTH_SYSTEMS[6]=cycle89y with
  Aug/Oct/Nov/Dec unchanged, active check hours
  (1, 15, 18); stateless candidate/walk smoke
  2025-06-02 01/15/18 UTC returned 40 candidates and a
  cycle89y pick per slot.
- py_compile clean (app.py + all touched modules).
  pytest is not installed in this environment, so the
  test suites could not be run here (pre-existing env
  gap, same class as the failures noted in the Nov/Aug
  proofs) — stated plainly, not claimed as passed.

## Warnings, plainly

Overfit **HIGH** (FIT memory + logistic + 877 FIT-mined
layers + UNSEEN gate selection). New target UNSEEN >= 85%
+ MC pass is met (85.71%, pooled p=0.0001), but the
original UNSEEN >= 90% target was **NOT met** (54/63,
3 wins short); UNSEEN-only 2-loss 22.22% is at chance
(MC p=0.7018) — the pooled pass is dilution-assisted
(FIT cluster 0.0%). CUR Jun 2026 **25/66, net -82.3** —
weak out-of-sample. Installed on the user's explicit
order after these warnings. Signal-giving remains
stopped; this was code integration only, no signals
produced.
