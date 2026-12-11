"""Mocked tests for the Dec 2 RE-FIX (never-again) — zero live Twelve
Data calls, zero network, zero Streamlit server.

What is proved here (Liam's Dec 2 7:30 PM dashboard errors, AFTER
the c3b72855 precheck fix was pushed and verified):
1. ROOT CAUSE: c3b72855 was correct at the API level (proven live
   Dec 2: a stamp-space end_date returns current bars; and
   replay_precheck on the real saved 28-symbol M5 bars is OK), but
   the live app's Twelve fetch returned NOTHING for all 28 symbols
   — its key pool had no usable key after the redeploys wiped the
   pasted in-app keys — and every path blamed the H1 sig bar
   instead of the fetch. The 7:28 PM scenario (replay_precheck +
   forced-early replay_check at 12:58 UTC, forming 12:00 H1 bar)
   on current fabricated bars is NOT a DATA ERROR.
2. HONEST DIAGNOSIS: with 0 keys the error says the keys are not
   configured (reason no_api_keys) and never blames a bar; with a
   failed fetch it says the fetch failed (reason fetch_failed).
3. PARTIAL DEGRADATION: one symbol without the sig bar is skipped
   BY NAME and the rest still evaluate, with a second-best.
4. STALE-BAR FALLBACK: bars ending before the sig bar retry once
   at the previous completed slot (late_slot=True) instead of
   DATA ERRORing the whole check.
5. BUILD LABEL: core.app_build exposes the deployed-build label
   the dashboard renders, so the live build is visible on screen.

Run: python3 tests/test_refix_mocked_20261202.py
"""
import os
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

SYMS = ["AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD", "CHFJPY",
        "EURAUD", "EURCAD", "EURCHF", "EURGBP", "EURJPY", "EURNZD",
        "EURUSD", "GBPJPY", "GBPUSD", "NZDCAD", "NZDUSD", "USDCAD",
        "USDCHF", "USDJPY", "CADCHF", "CADJPY", "GBPAUD", "GBPCAD",
        "GBPCHF", "GBPNZD", "NZDCHF", "NZDJPY"]
SLOT_1930 = pd.Timestamp("2026-12-02 13:30")  # Dec 2 7:30 PM check


class _Lease:
    def __init__(self, key="KEY10"):
        self.api_key = key
        self.alias = "twelvedata10"


class _FakePool:
    def __init__(self, n_keys=1):
        self._n = n_keys

    def reserve_key(self, symbol=None, timeframe=None):
        # Keys are reusable within the minute window (like the
        # real pool) — n_keys is the CONFIGURED count, not a
        # total lease budget. Returning None here would make
        # every symbol after the first few sleep 20 s each.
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


def _current_store():
    """28 symbols x 400 M5 bars ending 13:00 true Dec 2 — the
    7:28 PM live moment (sig bar 12:00 complete in M5 terms)."""
    return {sym: _fake_m5(sym, "2026-12-01 03:45", n=400,
                          base=1.0 + 0.01 * j)
            for j, sym in enumerate(SYMS)}


class RefixTests(unittest.TestCase):
    # ---- 1: the exact 7:28 PM live scenario ----
    def test_precheck_728pm_live_scenario_no_data_error(self):
        """replay_precheck for the 19:30 MMT slot, run at 12:58 UTC
        on current bars, is NOT a DATA ERROR — the Dec 2 7:30 PM
        failure mode. The 12:00 H1 sig bar is still forming at
        12:58 but is complete in M5 terms (bars through 12:55)."""
        with _Ctx(_current_store(), _FakePool(n_keys=5)):
            out = rs.replay_precheck(12, SLOT_1930, state={})
        self.assertNotEqual(out.get("status"), "DATA ERROR",
                            out.get("missing"))
        # Synthetic drift bars put every band position at the
        # extreme, so no row is admissible — the near-miss line
        # is the honest runner-up display (on the real saved
        # Dec 2 bars the same call shows EURAUD SELL as
        # second-best). Either way the user sees a runner-up.
        self.assertTrue(out.get("second_best") is not None
                        or out.get("near_miss") is not None)

    def test_early_check_728pm_live_scenario_no_data_error(self):
        """Forced-early replay_check at 12:58 UTC for the 19:30
        slot is NOT a DATA ERROR either."""
        with _Ctx(_current_store(), _FakePool(n_keys=5)):
            out = rs.replay_check(
                12, SLOT_1930, state={}, early=True,
                now=pd.Timestamp("2026-12-02 12:58:00"))
        self.assertNotEqual(out.get("status"), "DATA ERROR",
                            out.get("missing"))
        self.assertTrue(out.get("early"))

    # ---- 2: honest diagnosis ----
    def test_no_keys_says_so(self):
        """0 keys: the error names the missing keys (never the
        sig bar) and carries reason no_api_keys."""
        with _Ctx(_current_store(), _FakePool(n_keys=0)):
            out = rs.replay_precheck(12, SLOT_1930, state={})
        self.assertEqual(out.get("status"), "DATA ERROR")
        self.assertEqual(out.get("reason"), "no_api_keys")
        self.assertIn("not configured", out.get("missing", ""))

    def test_fetch_failed_says_so(self):
        """Fetch failing for every symbol: reason fetch_failed,
        message blames the fetch, not the bar."""
        with _Ctx({}, _FakePool(n_keys=5)):
            out = rs.replay_precheck(12, SLOT_1930, state={})
        self.assertEqual(out.get("status"), "DATA ERROR")
        self.assertEqual(out.get("reason"), "fetch_failed")
        self.assertIn("fetch failed", out.get("missing", "").lower())

    # ---- 3: partial degradation ----
    def test_one_symbol_missing_still_evaluates(self):
        """GBPCAD returns no bars: it is skipped BY NAME, the
        other 27 still evaluate, and a second-best shows."""
        store = _current_store()
        del store["GBPCAD"]
        with _Ctx(store, _FakePool(n_keys=5)):
            out = rs.replay_precheck(12, SLOT_1930, state={})
        self.assertNotEqual(out.get("status"), "DATA ERROR",
                            out.get("missing"))
        self.assertTrue(out.get("partial"))
        self.assertEqual(out.get("missing_symbols"), ["GBPCAD"])
        self.assertTrue(out.get("second_best") is not None
                        or out.get("near_miss") is not None)

    # ---- 4: stale-bar fallback ----
    def test_stale_bars_retry_previous_slot(self):
        """Bars ending 11:55 true (sig bar 12:00 not yet in the
        data): the evaluation retries once at the previous
        completed slot instead of DATA ERRORing."""
        store = {sym: _fake_m5(sym, "2026-12-01 02:40", n=400,
                               base=1.0 + 0.01 * j)
                 for j, sym in enumerate(SYMS)}
        with _Ctx(store, _FakePool(n_keys=5)):
            out = rs.replay_precheck(12, SLOT_1930, state={})
        self.assertNotEqual(out.get("status"), "DATA ERROR",
                            out.get("missing"))
        self.assertTrue(out.get("late_slot"))
        self.assertIn("previous hour", out.get("late_slot_note", ""))

    # ---- 5: build label exists ----
    def test_build_label_present(self):
        from core.app_build import BUILD_LABEL
        self.assertTrue(isinstance(BUILD_LABEL, str)
                        and len(BUILD_LABEL) > 8)


if __name__ == "__main__":
    unittest.main(verbosity=2)
