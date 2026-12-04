# REPLAY fix — 2026-12-04 (user order 19:56 MMT)

Base head: cd1868a3 (December COMBINED main, cycle94v).
Files changed: `core/replay_section.py`,
`tests/test_early_calc_mocked_20261201.py` (one assertion
updated to the new ordered behaviour — see §2).

## What was wrong

1. **The +11h read persisted in REPLAY.** The Dec-4
   alignment guard chose between the shifted (+11h wire)
   and unshifted (true) readings of a Twelve response by
   future-veto and window coverage. For a PAST window that
   test cannot separate the readings: Twelve caps a
   true-stamped response at the stamp-space end_date, so
   both readings "cover" the window — the shifted reading's
   bar stamped at the window end is really the bar from
   11 h later — and the tie kept the shifted reading.
   REPLAY 2026-12-03 17:30 therefore still gave the evening
   CADJPY BUY @ 112.75546 (the M15 close at 21:45 UTC)
   against the recorded EURCHF SELL @ 0.91943 (DIFFERENT).
2. **A second, independent window bug:** the M5 load was
   capped at 400 bars (~33 h), starving the cycles' longer
   feature windows (a 500-bar M15 trailing rank = 1500 M5
   bars; volume z-scores trail 672 M15 bars = 2016 M5
   bars). On 400 bars, REPLAY 2026-12-03 20:30 scored
   AUDCAD BUY top; on the full-history window the same
   design gives USDJPY BUY @ 160.43137.
3. **No holding net for the recorded trades** could show,
   because the calculated picks were the wrong symbols;
   and `signal_net` had no 48h cap — a trade touching
   neither TP nor SL floated forever instead of settling
   at the cap.
4. The CHECK / PRECHECK / BOTH selector and the separate
   CHECK calculations were still in the calculator.

## What changed (core/replay_section.py)

1. **Stamp-mode probe** (`_twelve_stamp_mode`): one tiny
   EURUSD M5 request per 10 min reads the API's LATEST bar.
   The latest bar must sit at true "now", so a latest stamp
   > 1 h in the future proves the API is wire-stamping
   (+11h → shifted reading); a latest stamp at true now
   proves true stamps (→ unshifted reading). The probe's
   mode decides every frame of the batch; the old
   per-response guard remains the fallback when the probe
   is inconclusive, and a future-bar veto still overrides
   an impossible reading. Shift arithmetic unchanged.
2. **M5 outputsize 400 → 5000** in `_TWELVE_TF` (still one
   request per symbol). The extra history also gives
   `signal_net` a ~17-day reach.
3. **48h cap in `signal_net`**: touches are only walked
   within entry + 48h; once the loaded bars reach the cap
   with no touch, the net settles at the cap close
   (`settled_cap`), after the 2.5-pip cost.
4. **CHECK deleted from the replay calculator** (user
   order): the side radio is gone; `replay_slot` runs the
   PRECHECK only; ALL-3 runs the three PRECHECKs; the
   compare is the precheck compare; the check-time-price
   TP/SL recalculation display (a CHECK-coupled display)
   is gone — a precheck pick keeps its own TP/SL. The
   section is titled "REPLAY — past precheck calculator".
   `replay_check`, `precheck_tpsl_display` and
   `attach_signal_nets` themselves are NOT deleted:
   Sections 1/2 use them and are untouched.
5. Routing unchanged and re-verified: December resolves
   through MONTH_SYSTEMS → cycle94v, whose panel evaluation
   routes 11:00 UTC → cycle94u, 13:00 → cycle94w,
   14:00 → cycle94x; compare-to-past reads the combined
   form's merged ledgers.

## Local verification (app not opened)

The app's own replay functions were executed locally with
the Twelve API replaced by the verified local Twelve M5
archive, served in BOTH stamp shapes (true-stamped and
+11h wire-stamped), for 2026-12-03, all three slots,
PRECHECK:

| Slot | Pick | TP / SL | Holding net | Compare |
|---|---|---|---|---|
| 17:30 (94u) | EURCHF SELL @ 0.91943 | 0.91043 / 0.92243 | **−32.5, settled SL** | **MATCH** |
| 19:30 (94w) | AUDCHF BUY @ 0.56094 | 0.56994 / 0.55794 | **−2.6, floating** @ 0.56093 | **MATCH** |
| 20:30 (94x) | USDJPY BUY @ 160.43137 | 161.33137 / 160.13137 | **+59.9, floating** @ 161.05577 | **MATCH** |

Identical results in both stamp modes. Second-bests carry
nets too (17:30 USDCHF SELL −32.5 settled; 19:30 EURCHF
SELL −32.5 settled; 20:30 AUDUSD BUY −32.5 settled).
Before the fix, the same harness reproduced the user's
screenshot exactly (CADJPY BUY @ 112.75546, DIFFERENT).

The render function was also executed (fake Streamlit,
ALL-3 mode): no radio is created, no CHECK side, no
"Entry at check time" line, no DATA ERROR; the three
picks, their holding nets and MATCH all render.

Mocked suites: test_early_calc_mocked_20261201 OK (one
assertion updated — it had encoded the deleted TP/SL rule
label in the replay render); test_stamp_diag OK;
test_refix and test_precheck_fix each keep exactly the
one failure they already have on the unmodified file
(verified identical on baseline — pre-existing, unrelated).
