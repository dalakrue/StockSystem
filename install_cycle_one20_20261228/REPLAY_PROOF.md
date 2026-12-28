# cycle_one20 install proof — 2026-12-28

Staging package for the user-ordered replace: cycle_one20 app
default all 12 months, ONE check 17:30 Yangon (11:00 UTC),
20 symbols, 1 BUY + 1 SELL reject 0%, TP141/SL47 RR 1:3 cap48h.
**Forward FAIL plainly** (48.43% win < 65%, +2,069.7 net,
510 picks), **forward seen — not untouched proof**, tests
untouched. No push, no live app open, no Twelve credits spent
in this proof.

## Files staged (mirroring repo paths)

| File | Size | Note |
|---|---|---|
| `core/cycle_one20_best.py` | ~15 KB | panel adapter (`panel_entries`, ledger, gates) |
| `core/onecycle_20sym.py` | ~19 KB | exact scoring logic; only `load_package` + docstring adapted (feature/score/select bodies byte-identical to source, verified) |
| `core/cycle_one20_package.json` | ~144 KB | design + per-month FIT context; install labels added, forward FAIL/seen labels kept |
| `core/cycle_one20_context.b64.part01-08` | ~6.7 MB | base64 (76-char lines) of exact `ONECYCLE_20SYM_1CHECK_context.npz` (5,172,654 bytes) |
| `archive/CYCLE_ONE20_REPLACE_20261228.md` | ~2 KB | previous 12 defaults, kept not deleted, restore route |
| `install_cycle_one20_20261228/verify_cycle_one20.py` | ~9 KB | this proof, runnable |
| `core/signal_mode.py` | (parent) | router: MONTH_SYSTEMS all cycle_one20, check hours (11,), ledger dispatch — staged by parent, not edited here |

Context sha256 (decoded b64 == source npz):
`d6d71f8d04c4da80506c0e94583d5f0b901b4946ac16f359537764c95fd4d96f`

## Adapter contract

- `SYSTEM_NAME="cycle_one20"`, `CHECK_HOURS_UTC=(11,)`,
  TP141/SL47, `MAX_HOLD_HOURS=48`, 20 symbols.
- `panel_entries(frames, check_time_utc, m15_frames=None,
  open_symbols=(), m5_frames=None)` → 2 rows (1 BUY + 1 SELL)
  only at 11:00 UTC on a weekday; empty at other hours/weekends.
- Bars prefer `m5_frames` per symbol else `frames`; DataFrame
  (datetime/time/timestamp + OHLC) or `(ts,o,h,l,c)` tuple/dict.
  Weekend Sat/Sun UTC bars excluded (replay convention).
  ≥600 market M5 bars strictly before the check required for
  **all 20** symbols, else empty — no guessed pick.
- Entry = check-bar open (`entry_exact=True`) else last close
  before check (precheck, `entry_exact=False`).
- Month context = check month. Exact pat-bank required: context
  missing ⇒ empty panel, never approximate picks.
- Ledger `data/walk_ledgers_new8/cycle_one20.json`
  (delivered/processed), dup3/correlation history trailing
  ≤3 days, idempotent per check, best-effort save never raises.
  `walk_ledger()` / `load_state_form(path=None)` provided.
  `open_symbols` accepted, ignored (measured design: no lock).

## Verification (verify_cycle_one20.py, ALL PASS, ~13 s)

1. `py_compile` both staged modules PASS; package JSON loads
   (12 month contexts, TP141/SL47); b64 decode sha256 == source
   npz sha256 PASS; package `context_npz_sha256` matches.
2. Synthetic: 20 symbols × 801 weekday M5 bars (mixed DataFrame
   and tuple forms) → 2 rows 1 BUY + 1 SELL, TP/SL/system/
   entry_exact/pat-bank flags correct; same-check repeat
   idempotent; 12:00 UTC empty; Saturday empty; 100-bar history
   empty; ledger written (temp path in proof).
3. **December 2026 replay through the adapter: 28/28 picks and
   entry prices match** `LIVE_REPLAY_DEC2026_CYCLE_ONE20.md`
   (1–18 Dec, holding +31.0 there; exits not re-walked here —
   selection/entry identity is what the adapter owns). Stored
   Twelve M5 loaded exactly as the replay script (data_dec npz +
   data_dec26_m5 csv, csv wins, weekend UTC excluded); frames
   sliced to last 2000 bars + check bar (adapter consumes last
   600 + entry bar). First day 2026-12-01: **NZDUSD BUY /
   EURGBP SELL** as filed.

## Not done / for parent

- No push, no `signal_mode.py` edit by this package (router
  already staged by parent), nothing deleted.
- Exclude `core/__pycache__/` from any push (proof artifact).
- Live app not opened; first live check will create the ledger
  file. Sizing registry entries (N=150 carried) are parent's
  router staging, no sizing study for cycle_one20.
