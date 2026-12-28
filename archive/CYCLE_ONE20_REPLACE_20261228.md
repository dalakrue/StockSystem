# cycle_one20 replace — 2026-12-28 (user order)

**Order (explicit, 2026-12-28):** cycle_one20 becomes the app
default for **all 12 months** — ONE cycle, ONE check **17:30
Yangon (11:00 UTC)** same every month, 20 symbols, 1 BUY + 1 SELL,
reject 0%, TP141/SL47 RR 1:3, cap 48h.

**Labels kept plainly:** forward **FAIL** (48.43% win < 65%,
+2,069.7 net, 510 picks; PASS needs both), forward **seen** in
Loop1 reporting — **not untouched proof**; tests untouched
(selection DISC+SEL only). DISC 45.46% +6,883.0, UNSEEN 48.27%
+2,323.8 (router registry figures).

## What changed

- `core/signal_mode.py`: rewritten cycle_one20-only --
  `MONTH_SYSTEMS[1..12] = "cycle_one20"`,
  `active_check_hours() = (11,)`, dispatch to
  `core/cycle_one20_best.panel_entries`; all other cycle systems
  deleted from the router/app working path.
- New files: `core/cycle_one20_best.py` (panel adapter),
  `core/onecycle_20sym.py` (exact scoring logic),
  `core/cycle_one20_package.json` (design + per-month FIT context),
  `core/cycle_one20_context.b64.part01-08` (base64 of the exact pat-bank
  `.npz`, sha256
  `d6d71f8d04c4da80506c0e94583d5f0b901b4946ac16f359537764c95fd4d96f`).
- Ledger: `data/walk_ledgers_new8/cycle_one20.json` (created on
  first delivered check; dup3/correlation history, idempotent).

## Previous defaults — deleted from the app (second order, same day)

| Month | Previous default |
|---|---|
| 1 January | cycle60v |
| 2 February | cycle85v |
| 3 March | cycle86v |
| 4 April | cycle87v |
| 5 May | cycle88v |
| 6 June | cycle89y |
| 7 July | cycle78v |
| 8 August | cycle67y |
| 9 September | cycle91v2 |
| 10 October | cycle92y |
| 11 November | cycle93y |
| 12 December | cycle94b500 |

**Second user order 2026-12-28: delete all other cycles in the
app, only cycle_one20 remains working.** `core/signal_mode.py`
was therefore rewritten as a cycle_one20-only router: every other
cycle system was removed from the router -- no other system is
selectable (`set_active_system` accepts only `cycle_one20`) and
no other system is evaluated. Old cycle files remain in git
history; restoring an old default would require restoring the
old router from history and routing `MONTH_SYSTEMS` back to the
table above.

## Proof

`install_cycle_one20_20261228/REPLAY_PROOF.md` +
`verify_cycle_one20.py`: compile/JSON/b64-sha checks, synthetic
panel test, and the December 2026 replay (28 picks to 18 Dec,
holding +31.0) reproduced through the adapter itself.
