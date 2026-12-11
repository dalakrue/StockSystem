"""Mocked tests for the Dec 2 precheck fix — zero live Twelve Data
calls, zero network, zero Streamlit server.

What is proved here (Liam's Dec 2 5:30 PM dashboard errors):
1. END_DATE IN TWELVE STAMP SPACE: Twelve wire stamps run 11 h
   ahead of true UTC (proven live Dec 2: true 10:57 UTC, latest M5
   bar stamped 21:55; end_date=11:00 true UTC returned bars stamped
   11:00 = true 00:00, 11 h stale). _twelve_fetch_values must send
   end_date = end_ts + 11 h + step, and _twelve_frame must shift
   the returned stamps back and truncate to the true-UTC end.
   Before this fix every windowed fetch returned 11-hour-old bars
   and the H1 sig bar was missing for all 28 symbols.
2. PRECHECK ON A DEC 2 SLOT: replay_precheck for the Dec 2 5:30 PM
   check (11:30 UTC) on fabricated current M5 bars is NOT a DATA
   ERROR, and any second-best it shows is admissible (in-band,
   cell-eligible, unrefused) — never a cell-vetoed row.
3. SECOND-BEST IS THE ADMISSIBLE TOP: on the saved Dec 1 bars the
   replay second-best is EURCAD SELL @ 1.55520 (the check-fix
   proof's admissible top), not the cell-vetoed GBPCHF BUY the old
   unfiltered ranking showed.
4. VOLUME NEVER WARNS: _record_load_status never records volume as
   cannot_load (FX has no volume), and _data_load_status_lines
   shows no Volume line even for a stale state record.
5. PER-SYMBOL WAIT CAP: a symbol waits at most
   _TWELVE_KEY_WAIT_CAP_S for a free key and is then skipped with
   a clear note (GBPCAD held the Dec 2 5:30 PM precheck at 24/28
   for 1m 38s); _twelve_fetch caps the per-symbol wait at 20 s.

Saved bars (28/28 x 500 M5, Dec 1 13:05 UTC true) come from
~/workspace/stock-system/latest_check/precheck_20261201_1930/ when
present; those tests skip cleanly without them. Everything else
runs anywhere.

Run: python3 tests/test_precheck_fix_mocked_20261202.py
"""
import json
import os
import sys
import time
import types
import unittest
from pathlib import Path
from unittest import mock

import pandas as pd

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

_ar = types.ModuleType("streamlit_autorefresh")
_ar.st_autorefresh = lambda *a, **k: None
sys.modules.setdefault("streamlit_autorefresh", _ar)
_st = types.ModuleType("streamlit")
_st.session_state = {}
sys.modules.setdefault("streamlit", _st)

import core.check_candle_runtime as ccr  # noqa: E402
import core.replay_section as rs  # noqa: E402
import core.signal_mode as sm  # noqa: E402

BARS_DIR = Path(os.path.expanduser(
    "~/workspace/stock-system/latest_check/precheck_20261201_1930"))
SYMS = ["AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD", "CHFJPY",
        "EURAUD", "EURCAD", "EURCHF", "EURGBP", "EURJPY", "EURNZD",
        "EURUSD", "GBPJPY", "GBPUSD", "NZDCAD", "NZDUSD", "USDCAD",
        "USDCHF", "USDJPY", "CADCHF", "CADJPY", "GBPAUD", "GBPCAD",
        "GBPCHF", "GBPNZD", "NZDCHF", "NZDJPY"]
SLOT_DEC1 = pd.Timestamp("2026-12-01 13:30")
SLOT_DEC2 = pd.Timestamp("2026-12-02 11:30")  # Dec 2 5:30 PM check


def _load_saved_m5():
    """Saved Twelve M5 bars, -11h stamp shift applied at ingest."""
    from datetime import datetime as _datetime
    raw = {}
    for sym in SYMS:
        with open(BARS_DIR / f"{sym}_M5.json") as _fh:
            d = json.load(_fh)
        rows = [(_datetime.strptime(v["datetime"], "%Y-%m-%d %H:%M:%S"),
                 float(v["open"]), float(v["high"]), float(v["low"]),
                 float(v["close"])) for v in d["values"]]
        rows.sort(key=lambda r: r[0])
        idx = pd.DatetimeIndex([r[0] for r in rows])
        raw[sym] = pd.DataFrame(
            {"Datetime": idx, "Open": [r[1] for r in rows],
             "High": [r[2] for r in rows], "Low": [r[3] for r in rows],
             "Close": [r[4] for r in rows]}, index=idx)
    fixed = {}
    for sym in SYMS:
        f = ccr.normalize_ohlc(raw[sym], twelve_stamps=True)
        fixed[sym] = f.assign(Datetime=f.index)
    return fixed


class _Lease:
    def __init__(self, key="KEY10"):
        self.api_key = key
        self.alias = "twelvedata10"


class _FakePool:
    """Key pool stand-in: leases keys until exhausted."""
    def __init__(self, n_keys=1):
        self._n = n_keys
        self._used = 0

    def reserve_key(self, symbol=None, timeframe=None):
        if self._used < self._n:
            self._used += 1
            return _Lease()
        return None

    def keys(self):
        return [object()] * self._n

    def mark_401(self, alias, reason=None):
        pass


class _FakeResp:
    def __init__(self, values, status_code=200):
        self._values = values
        self.status_code = status_code

    def json(self):
        return {"values": self._values, "status": "ok"}


def _fake_twelve_values(sym, start_true, n=12, base=1.0):
    """Twelve-style M5 values stamped in TWELVE space (true + 11h)."""
    out = []
    for i in range(n):
        t = pd.Timestamp(start_true) + pd.Timedelta(minutes=5 * i)
        tw = t + pd.Timedelta(hours=11)
        px = base + 0.0001 * i
        out.append({"datetime": tw.strftime("%Y-%m-%d %H:%M:%S"),
                    "open": f"{px:.5f}", "high": f"{px + 0.0002:.5f}",
                    "low": f"{px - 0.0002:.5f}",
                    "close": f"{px + 0.0001:.5f}"})
    return out


class PrecheckFixTests(unittest.TestCase):
    # ---- 1: end_date in Twelve stamp space ----
    def test_end_date_sent_in_twelve_stamp_space(self):
        """The request's end_date is end_ts + 11h + step, and the
        frame comes back shifted to true UTC and truncated."""
        seen = {}

        def fake_get(url, params=None, timeout=None):
            seen.update(params or {})
            vals = _fake_twelve_values(
                "EURUSD", "2026-12-02 10:35", n=16, base=1.0864)
            return _FakeResp(vals)

        fake_requests = types.ModuleType("requests")
        fake_requests.get = fake_get
        pool = _FakePool(n_keys=5)
        orig_requests = sys.modules.get("requests")
        sys.modules["requests"] = fake_requests
        try:
            vals, note = rs._twelve_fetch_values(
                pool, "EURUSD", "5min", 400,
                pd.Timestamp("2026-12-02 11:10"), step_minutes=5)
        finally:
            if orig_requests is None:
                sys.modules.pop("requests", None)
            else:
                sys.modules["requests"] = orig_requests
        self.assertEqual(vals is not None, True)
        # 11:10 true + 11h shift + 5min step = 22:15 in wire time.
        self.assertEqual(seen.get("end_date"), "2026-12-02 22:15:00")

    def test_twelve_frame_shift_and_truncate(self):
        """_twelve_frame shifts wire stamps -11h and truncates to
        the true-UTC end: bars stamped 21:35-22:10 wire become
        10:35-11:10 true, ending exactly at the 11:10 cutoff."""
        vals = _fake_twelve_values("EURUSD", "2026-12-02 10:35",
                                   n=16, base=1.0864)

        def fake_get(url, params=None, timeout=None):
            return _FakeResp(vals)

        fake_requests = types.ModuleType("requests")
        fake_requests.get = fake_get
        pool = _FakePool(n_keys=5)
        orig_requests = sys.modules.get("requests")
        sys.modules["requests"] = fake_requests
        rs._TWELVE_CACHE.clear()
        rs._TWELVE_SHARED.clear()  # GAP 1 (Dec 10): the shared-frame cache is part of the Twelve cache state
        try:
            frame = rs._twelve_frame(
                pool, "EURUSD", "M5",
                pd.Timestamp("2026-12-02 11:10"), [])
        finally:
            if orig_requests is None:
                sys.modules.pop("requests", None)
            else:
                sys.modules["requests"] = orig_requests
        self.assertIsNotNone(frame)
        self.assertEqual(str(frame.index.max()),
                         "2026-12-02 11:10:00")
        self.assertEqual(str(frame.index.min()),
                         "2026-12-02 10:35:00")

    # ---- 2: Dec 2 5:30 PM precheck on fabricated current bars ----
    def test_precheck_dec2_slot_no_data_error(self):
        """replay_precheck for the Dec 2 17:30 MMT slot on current
        fabricated M5 bars (wire-stamped +11h, as Twelve sends
        them) is NOT a DATA ERROR — the Dec 2 failure mode."""
        # Fabricated M5: a gentle up-drift for every symbol, bars
        # 03:00-11:10 true (wire 14:00-22:10), enough for the sig
        # bar (10:00), the 32-bar M15 window (back to 03:30) and
        # the entry bar.
        store = {}
        for j, sym in enumerate(SYMS):
            store[sym] = _fake_twelve_values(
                sym, "2026-12-02 03:00", n=99,
                base=1.0 + 0.01 * j)

        def fake_get(url, params=None, timeout=None):
            sym = (params or {}).get("symbol", "").replace("/", "")
            return _FakeResp(store.get(sym, []))

        fake_requests = types.ModuleType("requests")
        fake_requests.get = fake_get
        pool = _FakePool(n_keys=100)
        orig_requests = sys.modules.get("requests")
        orig_pool = rs._twelve_pool
        sys.modules["requests"] = fake_requests
        rs._twelve_pool = lambda state: pool
        rs._TWELVE_CACHE.clear()
        rs._TWELVE_SHARED.clear()  # GAP 1 (Dec 10): the shared-frame cache is part of the Twelve cache state
        try:
            out = rs.replay_precheck(12, SLOT_DEC2, state={})
        finally:
            if orig_requests is None:
                sys.modules.pop("requests", None)
            else:
                sys.modules["requests"] = orig_requests
            rs._twelve_pool = orig_pool
        self.assertNotEqual(out.get("status"), "DATA ERROR",
                            out.get("missing"))
        self.assertIn(out.get("status"), ("NO SIGNAL", "OK"))
        # Any second-best shown must be admissible: find its row
        # in the candidate read and check in-band + eligible +
        # unrefused.
        sb = out.get("second_best")
        if sb is not None:
            _sys, mod = rs._month_module(12)
            h1 = {}
            # Rebuild the cutoff frames the same way the call did.
            _pool2 = _FakePool(n_keys=100)
            sys.modules["requests"] = fake_requests
            rs._twelve_pool = lambda state: _pool2
            rs._TWELVE_CACHE.clear()
            rs._TWELVE_SHARED.clear()  # GAP 1 (Dec 10): the shared-frame cache is part of the Twelve cache state
            try:
                h1f, m15f, _m5f, _sig = rs._cutoff_frames(
                    _pool2, mod, SYMS, SLOT_DEC2, [])
            finally:
                if orig_requests is None:
                    sys.modules.pop("requests", None)
                else:
                    sys.modules["requests"] = orig_requests
                rs._twelve_pool = orig_pool
            bars = rs._m15_bars(mod, m15f)
            rows = dict(
                ((r["sym"], "BUY" if r["side"] > 0 else "SELL"), r)
                for _b, r in rs._candidate_rows(
                    mod, h1f, bars, SLOT_DEC2.floor("h")))
            row = rows.get((sb["symbol"], sb["direction"]))
            self.assertIsNotNone(row, "second-best has no row")
            self.assertNotEqual(row.get("in_band", True), False)
            self.assertNotEqual(row.get("eligible", True), False)
            refuse = getattr(mod, "_pass3_refuse94t", None)
            if refuse is not None:
                self.assertFalse(refuse(row))

    # ---- 3: second-best is the admissible top on Dec 1 bars ----
    def _mock_saved(self, fixed):
        calls = []
        orig_frames, orig_pool, orig_fetch = (
            rs._twelve_frames, rs._twelve_pool,
            rs._twelve_fetch_values)

        def fake_frames(pool, symbols, tf, end_ts, errors,
                        progress_cb=None):
            calls.append(pd.Timestamp(end_ts))
            end = pd.Timestamp(end_ts)
            out = {}
            for sym in symbols:
                f = fixed[sym].loc[:end]
                if len(f):
                    out[sym] = f
            return out

        def _no_live(*a, **k):
            raise AssertionError(
                "live Twelve fetch attempted in a mocked test")

        rs._twelve_frames = fake_frames
        rs._twelve_pool = lambda state: object()
        rs._twelve_fetch_values = _no_live
        return calls, (orig_frames, orig_pool, orig_fetch)

    @staticmethod
    def _restore(saved):
        rs._twelve_frames, rs._twelve_pool, rs._twelve_fetch_values = saved

    def test_second_best_is_eurcad_on_dec1_bars(self):
        """Check-fix proof value: on the saved Dec 1 7:30 PM bars
        the admissible top is EURCAD SELL @ 1.55520 — the old
        unfiltered ranking showed cell-vetoed GBPCHF BUY."""
        if not (BARS_DIR / "EURUSD_M5.json").exists():
            self.skipTest("saved Dec 1 bars not present")
        fixed = _load_saved_m5()
        calls, saved = self._mock_saved(fixed)
        try:
            pre = rs.replay_precheck(12, SLOT_DEC1, state={})
            chk = rs.replay_check(12, SLOT_DEC1, state={},
                                  now=pd.Timestamp("2026-12-01 14:00"))
        finally:
            self._restore(saved)
        for out in (pre, chk):
            self.assertEqual(out.get("status"), "NO SIGNAL")
            sb = out.get("second_best") or {}
            self.assertEqual(sb.get("symbol"), "EURCAD")
            self.assertEqual(sb.get("direction"), "SELL")
            self.assertAlmostEqual(float(sb.get("entry_px")),
                                   1.55520, places=4)

    # ---- 4: volume never warns ----
    def test_volume_never_recorded_cannot_load(self):
        frames = {}
        for sym in SYMS:
            idx = pd.date_range("2026-12-02 08:00", periods=50,
                                freq="h")
            frames[sym] = pd.DataFrame(
                {"Open": 1.0, "High": 1.0, "Low": 1.0, "Close": 1.0},
                index=idx)  # no Volume column at all
        state = {}
        ccr._record_load_status(state, "H1", frames,
                                requested=tuple(SYMS))
        book = state.get("check_data_load_status", {}).get("H1", {})
        self.assertTrue(book)
        for sym in SYMS:
            self.assertEqual(book[sym].get("volume"), "loaded")
            self.assertEqual(book[sym].get("candles"), "loaded")

    def test_data_load_status_lines_have_no_volume(self):
        # Import the Field 3 helpers (streamlit stubbed above).
        import ui.field3_multisymbol_regime_summary_20260722 as f3
        summary = {"volume_cannot_load": {"H1": SYMS, "M5": SYMS},
                   "candles_cannot_load": {},
                   "fetch_errors": []}
        lines = f3._data_load_status_lines(summary)
        self.assertEqual(lines, [])

    # ---- 5: per-symbol wait cap ----
    def test_key_wait_cap_skips_symbol_fast(self):
        """With no key free, the fetch gives up after the cap
        (not the 150 s limit) and says the symbol is skipped."""
        pool = _FakePool(n_keys=1)
        pool.reserve_key()  # exhaust the one key: configured but busy
        orig_cap = rs._TWELVE_KEY_WAIT_CAP_S
        rs._TWELVE_KEY_WAIT_CAP_S = 0.5
        try:
            with mock.patch("time.sleep", lambda *a, **k: None):
                t0 = time.monotonic()
                vals, note = rs._twelve_fetch_values(
                    pool, "EURUSD", "5min", 5,
                    pd.Timestamp("2026-12-02 11:10"),
                    step_minutes=5)
                dt = time.monotonic() - t0
        finally:
            rs._TWELVE_KEY_WAIT_CAP_S = orig_cap
        self.assertIsNone(vals)
        self.assertIn("symbol skipped", note)
        self.assertLess(dt, 5.0)

    def test_twelve_fetch_caps_per_symbol_wait(self):
        """check_candle_runtime._twelve_fetch never lets one
        symbol wait more than 20 s for a key."""
        seen = {}

        def fake_frame(pool, sym, tf, end_ts, errors):
            seen["wait_limit"] = rs._TWELVE_WAIT_LIMIT_S
            return None

        orig_frame = rs._twelve_frame
        rs._twelve_frame = fake_frame
        try:
            ccr._twelve_fetch(
                {}, ["EURUSD"], "M5",
                end_ts=pd.Timestamp("2026-12-02 11:10"),
                deadline=time.monotonic() + 90.0)
        finally:
            rs._twelve_frame = orig_frame
        self.assertIn("wait_limit", seen)
        self.assertLessEqual(seen["wait_limit"], 20.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
