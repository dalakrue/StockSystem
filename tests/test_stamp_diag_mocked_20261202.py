"""Mocked tests for the Dec 2 8:35 PM stale-bars diagnostic (Part 2)
— zero live Twelve Data calls, zero network, zero Streamlit server.

What is proved here (Liam's Dec 2 8:35 PM screenshot, AFTER the
1b13054f refix was pushed at 20:08):
1. The refix DID deploy and its ladder DID run: the screenshot's
   "loaded H1 bars end at ... — the fetch returned old bars"
   text exists only in 1b13054f's _eval_side_frames stale_bars
   branch. The failure was a STALE FETCH (bars ending 02:00 UTC,
   11 h old), NOT missing keys — missing keys produce the
   no_api_keys message instead.
2. The +11h premise is TRUE (three direct live fetches Dec 2:
   17:30 wire ends 21:55, 19:30 wire ends 23:45, 20:30 wire ends
   00:45 Dec 3 — each ~11 h ahead of true UTC) and the fetch code
   is correct, so the fix is DIAGNOSTIC, not a convention flip:
   a stale window now records its wire end / true end / shortfall
   / end_date convention in the load notes, and the stale_bars
   DATA ERROR surfaces the first load note on screen.
3. P1: the builder defaults are "tpsl" (48h exit removed
   2026-11-30, user order); an explicit "48h" is still honoured.

Run: python3 tests/test_stamp_diag_mocked_20261202.py
"""
import inspect
import sys
import types
import unittest
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

_ar = types.ModuleType("streamlit_autorefresh")
_ar.st_autorefresh = lambda *a, **k: None
sys.modules.setdefault("streamlit_autorefresh", _ar)
_st = types.ModuleType("streamlit")
_st.session_state = {}
sys.modules.setdefault("streamlit", _st)

import core.replay_section as rs  # noqa: E402
import core.twelve_memory_section as tm  # noqa: E402

SYMS = ["AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD", "CHFJPY",
        "EURAUD", "EURCAD", "EURCHF", "EURGBP", "EURJPY", "EURNZD",
        "EURUSD", "GBPJPY", "GBPUSD", "NZDCAD", "NZDUSD", "USDCAD",
        "USDCHF", "USDJPY", "CADCHF", "CADJPY", "GBPAUD", "GBPCAD",
        "GBPCHF", "GBPNZD", "NZDCHF", "NZDJPY"]
SLOT_2030 = pd.Timestamp("2026-12-02 14:30")  # Dec 2 8:30 PM check


class _Lease:
    def __init__(self, key="KEY10"):
        self.api_key = key
        self.alias = "twelvedata10"


class _FakePool:
    def __init__(self, n_keys=1):
        self._n = n_keys

    def reserve_key(self, symbol=None, timeframe=None):
        if self._n > 0:
            return _Lease()
        return None

    def keys(self):
        return [object()] * self._n

    def active_key_count(self):
        return self._n

    def mark_401(self, alias, reason=None):
        pass


class _FakeResp:
    def __init__(self, values, status_code=200, message="ok"):
        self._values = values
        self.status_code = status_code
        self._message = message

    def json(self):
        return {"values": self._values, "status": "ok",
                "message": self._message}


def _fake_m5(sym, start_true, n=400, base=1.0):
    """Twelve-style M5 values stamped in TWELVE space (true + 11h),
    gentle up-drift, ending at start_true + (n-1)*5min."""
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


class _Ctx:
    """Patches requests.get + rs._twelve_pool for one test."""

    def __init__(self, store, pool):
        self.store = store
        self.pool = pool

    def __enter__(self):
        def fake_get(url, params=None, timeout=None):
            sym = (params or {}).get("symbol", "").replace("/", "")
            vals = self.store.get(sym)
            if vals is None:
                return _FakeResp([], status_code=500,
                                 message="internal error")
            return _FakeResp(vals)

        self._fake_requests = types.ModuleType("requests")
        self._fake_requests.get = fake_get
        self._orig_requests = sys.modules.get("requests")
        self._orig_pool = rs._twelve_pool
        sys.modules["requests"] = self._fake_requests
        rs._twelve_pool = lambda state: self.pool
        rs._TWELVE_CACHE.clear()
        rs._TWELVE_SHARED.clear()  # GAP 1 (Dec 10): the shared-frame cache is part of the Twelve cache state
        return self

    def __exit__(self, *exc):
        if self._orig_requests is None:
            sys.modules.pop("requests", None)
        else:
            sys.modules["requests"] = self._orig_requests
        rs._twelve_pool = self._orig_pool
        rs._TWELVE_CACHE.clear()
        rs._TWELVE_SHARED.clear()  # GAP 1 (Dec 10): the shared-frame cache is part of the Twelve cache state
        return False


def _fresh_store():
    """28 symbols x 400 M5 bars ending 14:10 true Dec 2 — the
    8:30 PM precheck window end (m5_cut = slot - 20 min)."""
    return {sym: _fake_m5(sym, "2026-12-01 04:55", n=400,
                          base=1.0 + 0.01 * j)
            for j, sym in enumerate(SYMS)}


def _stale_store():
    """Tonight's shape: 28 symbols x 400 M5 bars ending 02:00
    true Dec 2 — 12.2 h short of the 14:10 window end."""
    return {sym: _fake_m5(sym, "2026-11-30 16:45", n=400,
                          base=1.0 + 0.01 * j)
            for j, sym in enumerate(SYMS)}


class StampDiagTests(unittest.TestCase):
    def test_fresh_window_no_stale_note(self):
        """A fresh +11h window ends at end_ts and records no
        stale note."""
        errors = []
        with _Ctx(_fresh_store(), _FakePool(n_keys=5)):
            f = rs._twelve_frame(_FakePool(n_keys=5), "AUDCAD",
                                 "M5", pd.Timestamp("2026-12-02 14:10"),
                                 errors)
        self.assertIsNotNone(f)
        self.assertEqual(str(f.index.max()), "2026-12-02 14:10:00")
        self.assertEqual(errors, [])

    def test_stale_window_records_wire_note(self):
        """Tonight's shape: frame ends 02:00 true and errors[0]
        carries the wire end, true end and shortfall."""
        errors = []
        with _Ctx(_stale_store(), _FakePool(n_keys=5)):
            f = rs._twelve_frame(_FakePool(n_keys=5), "AUDCAD",
                                 "M5", pd.Timestamp("2026-12-02 14:10"),
                                 errors)
        self.assertIsNotNone(f)
        self.assertEqual(str(f.index.max()), "2026-12-02 02:00:00")
        self.assertTrue(errors, "expected a stale-window note")
        note = errors[0]
        self.assertIn("2026-12-02 13:00 wire", note)
        self.assertIn("2026-12-02 02:00 true", note)
        self.assertIn("12.2h short", note)
        self.assertIn("+11h", note)

    def test_precheck_stale_bars_shows_first_load_note(self):
        """replay_precheck on all-28 stale bars is still a DATA
        ERROR (reason stale_bars), but the message now surfaces
        the first load note with the wire evidence."""
        with _Ctx(_stale_store(), _FakePool(n_keys=5)):
            out = rs.replay_precheck(12, SLOT_2030, state={})
        self.assertEqual(out.get("status"), "DATA ERROR")
        self.assertEqual(out.get("reason"), "stale_bars")
        missing = out.get("missing", "")
        self.assertIn("H1 sig bar 2026-12-02 13:00:00 UTC", missing)
        self.assertIn("loaded H1 bars end at 2026-12-02 02:00:00",
                      missing)
        self.assertIn("First load note:", missing)
        self.assertIn("13:00 wire", missing)

    def test_p1_builder_defaults_are_tpsl(self):
        """P1: builder defaults are "tpsl" (48h exit removed
        2026-11-30); an explicit "48h" is still honoured by the
        normalisation line."""
        sig_b = inspect.signature(tm.build_memory)
        sig_x = inspect.signature(tm._xlsx_bytes)
        self.assertEqual(
            sig_b.parameters["exit_type"].default, "tpsl")
        self.assertEqual(
            sig_x.parameters["exit_type"].default, "tpsl")
        src = Path(tm.__file__).read_text()
        self.assertIn('exit_type or "tpsl"', src)
        self.assertIn('"48" in exit_type', src)


if __name__ == "__main__":
    unittest.main(verbosity=2)
