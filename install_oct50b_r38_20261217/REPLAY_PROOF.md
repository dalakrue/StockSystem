# Oct50B Round 38 (cycle92y) install proof — 2026-12-17

User order 2026-12-17 10:22 MMT: install the October cycle
that met target, replace the main app October cycle +
memory + trade design, migrate/integrate/sync in all code,
upload to GitHub. Same process as the Dec cycle94y install
earlier today (remote head 10e6721 before this install).

## What was installed

October's main cycle is now **cycle92y** (Oct50B Round 38),
ONE cycle for 15:00/17:00/18:00 UTC (21:30/23:30/00:30
MMT), replacing cycle92v combined routing in
`MONTH_SYSTEMS[10]` (92v sub-cycles and cycle92l kept in
repo, no deletes; December cycle94y and other months
untouched).

**Slot assumption plainly:** the filed STEP1_OCT card
states no slots; 15/17/18 UTC is assumed from the old
registry cycle92l, exactly as the rounds ran.

- `core/cycle92y_best.py` — cycle: feature builder from M5
  (M15/H1 derived locally, state M15 T−30m / M5 T−15m
  closing T−10m / H1 T−2h, signal ready 10 min before
  entry), score = rank(rank(−spos) + rank(−rng_ratio)) +
  0.5·deep·4 over 40 candidates (20 broker symbols ×
  BUY/SELL, float32 exact), 93 overlay layers in order
  (52 flip, 41 redeal) transforming ranked candidates,
  same-symbol-same-day block + dup3 check rule (no
  duplicate symbol+direction within 3 days, else next
  clean; stateless replay seeds history read-only from the
  real ledger), TP99/SL33 RR 1:3, 48h cap, cost 2.5.
- `core/cycle92y_memory.json` — memory: 12 deep spec
  tables frozen from FIT Oct 2020–2024 (value = rate −
  prior, rate = (wins + prior)/(n + 1), rung99) + frozen
  quintile bin edges (rngq/atrq/ret8q/ret32q; 1e-9 bin
  tolerance for CSV-rounded runner values — one
  2024-10-08 ret8q boundary pick depends on it).
- `core/cycle92y_trade_design.json` — trade design: form,
  all 93 layers, rung, check table (62 events),
  grade/MC record, slot assumption, warnings.
- `core/signal_mode.py` — system constant,
  `MONTH_SYSTEMS[10]=cycle92y`, Best N 83/27.67 carried,
  active-system allowlist, ledger dispatch, check hours
  (15, 17, 18).
- `core/replay_section.py` — October migration notes +
  precheck 20-symbol gate note; resolution structural
  through MONTH_SYSTEMS, runner-up via module slot_scores.
- `core/ship20_live.py` — October bundle gated note
  corrected (bundle remains gated, not in MONTH_SYSTEMS).
- `ui/field3_multisymbol_regime_summary_20260722.py` —
  October label + combined config best_id/hours module →
  cycle92y.
- `install_oct50b_r38_20261217/verify_install.py` + this
  proof.

Candidate coverage is verbatim rounds semantics: a symbol
with no entry bar within 60 minutes (holiday gap) is not a
candidate; a slot where every symbol is gapped
(2021-10-01) deals no pick, as in the rounds; a missing
symbol frame still fails the 20-symbol gate (no guessed
signal).

## Verification (hard gate, before push)

`verify_install.py` re-walks every October weekday slot
2020–2026 through the app module on stored Twelve Data M5,
settled independently from forward M5 bars:

- Walked picks **459**, filed 459
- **Pick-for-pick exact 459/459**, settlement exact 459/459
- DISC **215/255 = 84.31%**, net +9,912.4 — exact
- UNSEEN Oct 2025 **63/69 = 91.30%**, net +2,472.4 — exact
- FIT 276/324, net +12,686.2 — exact
- Pooled 2-loss **7.41%** (4/54, 131 days) — exact;
  MC PASS p=0.0110 as filed
- Frozen-memory score reproduction vs the rounds runner
  `make_score`: exact (max diff 0.0) on the full
  counterfactual frame.
- Smoke through `evaluate_combined_entries(10, …)`:
  2025-10-01 15/17/18 UTC → EURCHF SELL, USDCHF SELL,
  EURGBP BUY TP99/SL33, matching filed picks; runner-up
  rows 40; replay slots 21:30/23:30/00:30 MMT.
- py_compile clean (app.py + all touched modules);
  auto-replay + monthly-integration + precheck tests
  44 passed, 1 skipped, 2 pre-existing failures unrelated
  (same two as the Dec install: stale finder import,
  missing scipy).

## Warnings, plainly

Overfit **HIGH** (93 FIT-mined layers + deep FIT memory +
UNSEEN gate selection); UNSEEN-only 2-loss 0.00% on only
6 losses (clean shape, not significant alone, p=0.6114);
CUR Oct 2026 **26/66, net +206.1** — weak win rate
out-of-sample despite positive net. Slot times are an
assumption (filed card states none). Installed on the
user's explicit order after these warnings. Signal-giving
remains stopped; this was code integration only, no
signals produced.
