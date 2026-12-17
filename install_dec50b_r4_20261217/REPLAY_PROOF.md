# Dec50B Round 4 install — replay proof (2026-12-17)

User order 2026-12-17 09:38 MMT, confirmed 09:39: install the
Dec50B Round 4 result as December's main cycle, cycle + memory +
trade design uploaded, synced/migrated/integrated across all
files/sections/code, pushed to GitHub main.

## What was installed

- `core/cycle94y_best.py` — December main cycle **cycle94y**, ONE
  cycle for 11:00/13:00/14:00 UTC (17:30/19:30/20:30 MMT),
  replacing the cycle94v combined main in `MONTH_SYSTEMS[12]`
  (94u/94w/94x modules and ledgers kept in repo, routing replaced).
- `core/cycle94y_trade_design.json` — recipe (nested
  blend/by_key/rankprod), 363 overlay layers (169 flip, 144
  redeal, 26 redeal3, 24 redeal2), rung TP99/SL33 RR 1:3,
  dup3 check rule, check table (201 events), grade/MC record.
- `core/cycle94y_memory.json` — frozen memory: 9 distinct learned
  leaves (memory / memory-net cell tables + logistic
  coefficients, fitted FIT Dec 2020-2024 only) and quintile bin
  breakpoints (replication verified exact on the counterfactual
  frame).
- Wiring: `core/signal_mode.py` (system constant, MONTH_SYSTEMS[12],
  Best N, active-system allowlist, ledger dispatch, check hours),
  `core/replay_section.py` (December notes; resolution structural
  through MONTH_SYSTEMS, 20-symbol precheck gate),
  `core/ship20_live.py` (stale Dec routing note), dashboard UI
  December label + combined config (best_id/hours module).
  Staged dashboard live-replay fix (Dec 16, verified) included.
- Feature state: M15 bar T-30m, M5 bar T-15m (closes T-10m —
  signal ready exactly 10 minutes before entry), H1 bar T-2h;
  M5 only, M15/H1 derived locally. Candidate coverage verbatim
  rounds builder (symbol with no entry bar within 60 min is not
  a candidate — Christmas partial slots dealt as in the rounds;
  a missing symbol frame still fails the 20-symbol gate).

## Measured design record (rounds walk, cap law)

DISC 93.61% (249/266), UNSEEN Dec 2025 90.91% (60/66), pooled
2-loss 4.88%, Monte Carlo PASS p=0.0486 (marginal), UNSEEN-only
2-loss 33.33% (pooled pass FIT-dilution-assisted), net FIT
+15,068.4 / UNSEEN +1,997.4. Overfit HIGH (363 FIT-mined layers
+ UNSEEN gate selection); Dec 2026 current-year read 13/29,
net -138.9 — weak out-of-sample. Installed on the user's
explicit order after those warnings were stated.

## Verification (hard gate, before push)

`verify_install.py` re-walks every December weekday slot
2020-2026 through the app module on stored Twelve Data M5,
settling independently from forward M5 bars:

```
walked picks 427  check events 201 (filed 201)
pick-for-pick exact 427/427
settlement exact 427/427
DISC (app-settled) (249, 266, 13197.5) filed (249, 266, 13197.5)
UNSEEN (app-settled) (60, 66, 1997.4) filed (60, 66, 1997.4)
FIT (app-settled) (293, 328, 15068.4) filed (293, 328, 15068.4)
pooled 2-loss share 4.88% (2/41, 127 days) filed 4.88%
VERIFY PASS
```

427 = FIT 328 + UNSEEN 66 + CUR26 33 slots.
