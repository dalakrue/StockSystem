"""Tests for the Dec 3 load fix (10-30 min 28-symbol load -> ~1 min).

Root causes proven by a mocked end-to-end repro (see
~/workspace/app_load_fix_dec3/, repro logs):
1. A 401-invalid key (Keys 1 and 7) failed its symbol outright. The
   run-scoped circuit breaker then disabled TWELVE_DATA_KEY_POOL for the
   rest of the run, and the persistent provider-wide AUTH_FAILED circuit
   poisoned every other symbol, so each selector paid 3 full scheduler
   passes (assigned key, recovery key, pool) instead of 1.
2. The warm H1/M15 path loaded the full 5000-row M5 store and re-derived
   the timeframe on EVERY symbol of EVERY pass, even when only 1-2 bars
   were missing from the tail.

Covers:
- _fetch_twelve retries in place with the next healthy key on 401
  (assigned-key first, pool fallback), retiring the dead key
- mark_401 clears the provider-wide AUTH_FAILED circuit
- _m5_derived_frame bounds the M5 load to the actual tail gap
- full 28-symbol Load All with 15 keys (2 x 401) finishes fast, 28/28
"""
import os
import time

import pandas as pd
import pytest

import core.twelve_data_key_pool as pool_module
from core.twelve_data_key_pool import TwelveDataKeyPool


@pytest.fixture(autouse=True)
def _isolated_pool_runtime(monkeypatch):
    pool_module._GLOBAL_POOL_RUNTIME.clear()
    pool_module._GLOBAL_POOL_RUNTIME["keys"] = {}
    # CandleRepository.__init__ runs a cache-boot restore that downloads the
    # candle-store snapshot from GitHub on a cold DB. Never touch the network
    # in tests.
    import core.data.cache_boot as cb
    monkeypatch.setattr(cb, "ensure_cache_db", lambda db_path: False)
    import core.data.candle_repository as cr
    if hasattr(cr, "ensure_cache_db"):
        monkeypatch.setattr(cr, "ensure_cache_db", lambda db_path: False)
    yield
    pool_module._GLOBAL_POOL_RUNTIME.clear()
    pool_module._GLOBAL_POOL_RUNTIME["keys"] = {}


def _fifteen_key_state():
    state = {"enable_twelve_multi_key_loading": True}
    for index in range(1, 16):
        state[f"twelve_api_key_{index}"] = f"LOADFIX-KEY-{index}"
    return state


def _ohlc_frame(rows=600, *, start=None, freq="1h"):
    # Fresh bars ending at the last completed bar: stale/future bars make
    # the load validation fail and the completion loop spin (the load then
    # never converges, exactly like the pre-fix repro with 2023 bars).
    step = {"1h": pd.Timedelta(hours=1), "5min": pd.Timedelta(minutes=5),
            "1min": pd.Timedelta(minutes=1)}[freq]
    end = pd.Timestamp.now(tz="UTC").floor(freq) - step
    times = pd.date_range(end=end, periods=rows, freq=freq, tz="UTC")
    return pd.DataFrame({
        "time": times,
        "open": 1.1000, "high": 1.1005, "low": 1.0995,
        "close": 1.1002, "volume": 100,
    })


def test_fetch_twelve_retries_next_key_on_401(monkeypatch, tmp_path):
    """One dead assigned key must not fail the symbol: retry in place."""
    import core.data.deployment_migrations_20260705 as dm
    monkeypatch.setattr(dm, "DEFAULT_DB_PATH", str(tmp_path / "app.db"))
    from core.data.market_data_orchestrator import MarketDataOrchestrator

    calls = []

    def fake_fetch_twelve(symbol, api_key, interval="1h", bars=5000, **kwargs):
        calls.append(api_key)
        if api_key == "LOADFIX-KEY-1":
            return None, False, "Twelve Data error [401]: Invalid API key"
        return _ohlc_frame(), True, "Twelve Data local OHLC cache"

    monkeypatch.setattr(
        "core.connectors.data_parts.fetchers.fetch_twelve", fake_fetch_twelve)
    monkeypatch.setattr(
        "core.connectors.data_parts.fetchers.peek_twelve_cache",
        lambda *args, **kwargs: None)

    state = _fifteen_key_state()
    state["selector_owned_twelve_assigned_key_20260708"] = "TWELVE_KEY_1"
    orch = MarketDataOrchestrator(db_path=str(tmp_path / "app.db"))
    frame, ok, message, metadata = orch._fetch_twelve(
        symbol="EURUSD", provider_symbol="EUR/USD", timeframe="H1",
        bars=600, state=state)
    assert ok, message
    assert len(frame) == 600
    assert metadata["provider_key_alias"] == "TWELVE_KEY_2"
    assert calls == ["LOADFIX-KEY-1", "LOADFIX-KEY-2"]
    snapshot = TwelveDataKeyPool.from_state(state).status_snapshot()
    assert snapshot["TWELVE_KEY_1"]["invalid_key"] is True
    assert snapshot["TWELVE_KEY_1"]["failure_reason"] == "INVALID_KEY_401"


def test_mark_401_clears_provider_wide_circuit(monkeypatch, tmp_path):
    """Retiring a 401 key must also clear the provider-wide AUTH circuit."""
    import core.data.deployment_migrations_20260705 as dm
    monkeypatch.setattr(dm, "DEFAULT_DB_PATH", str(tmp_path / "app.db"))
    from core.data.symbol_level_provider_registry_20260708 import (
        SymbolLevelProviderRegistry,
    )

    db_path = str(tmp_path / "app.db")
    registry = SymbolLevelProviderRegistry(db_path)
    registry.record_attempt(
        provider="TWELVE_DATA_KEY_POOL", symbol="EURUSD", timeframe="H1",
        ok=False, error_code="AUTH_FAILED", error_message="HTTP 401 Invalid API key")
    assert registry.circuit_open("TWELVE_DATA_KEY_POOL", "GBPUSD", "H1") is True

    pool = TwelveDataKeyPool.from_state(_fifteen_key_state())
    pool.mark_401("TWELVE_KEY_1")
    assert registry.circuit_open("TWELVE_DATA_KEY_POOL", "EURUSD", "H1") is False
    assert registry.circuit_open("TWELVE_DATA_KEY_POOL", "GBPUSD", "H1") is False


def test_m5_derived_frame_bounds_m5_load(monkeypatch, tmp_path):
    """Warm H1 tail-fill must not load the whole 5000-row M5 store."""
    import core.data.deployment_migrations_20260705 as dm
    monkeypatch.setattr(dm, "DEFAULT_DB_PATH", str(tmp_path / "app.db"))
    from core.data.candle_repository import CandleRepository, normalize_frame
    from core.data.market_data_orchestrator import MarketDataOrchestrator
    from core.runtime_selection_20260705 import latest_completed_candle

    db_path = str(tmp_path / "app.db")
    repo = CandleRepository(db_path)
    expected = latest_completed_candle(timeframe="H1")
    # H1 cache: 600 bars ending 2 bars before the expected completed candle.
    h1_times = pd.date_range(end=expected - pd.Timedelta(hours=2),
                             periods=600, freq="1h", tz="UTC")
    h1 = pd.DataFrame({"time": h1_times, "open": 1.1, "high": 1.1,
                       "low": 1.1, "close": 1.1, "volume": 100})
    repo.upsert(normalize_frame(h1, symbol="EURUSD", timeframe="H1",
                                provider="TWELVE_DATA"), run_id="seed")
    # M5 store: 5000 rows covering the same span plus the tail gap. The M5
    # bars must run through expected+55min: the derived H1 bar opening at
    # `expected` is built from the twelve M5 bars [expected, expected+55min].
    m5_times = pd.date_range(end=expected + pd.Timedelta(minutes=55),
                             periods=5000, freq="5min", tz="UTC")
    m5 = pd.DataFrame({"time": m5_times, "open": 1.1, "high": 1.1,
                       "low": 1.1, "close": 1.1, "volume": 100})
    repo.upsert(normalize_frame(m5, symbol="EURUSD", timeframe="M5",
                                provider="TWELVE_DATA"), run_id="seed")

    loads = []
    real_load = repo.load

    def spied_load(symbol, timeframe, *, limit=600, completed_only=True):
        loads.append((symbol, timeframe, limit))
        return real_load(symbol, timeframe, limit=limit,
                         completed_only=completed_only)

    monkeypatch.setattr(repo, "load", spied_load)
    orch = MarketDataOrchestrator(db_path=db_path)
    orch.repository = repo

    def _no_live_m5(**kwargs):
        raise AssertionError("warm tail-fill must not spend a live M5 call")

    monkeypatch.setattr(orch, "fetch", _no_live_m5)
    cached_h1 = repo.load("EURUSD", "H1", limit=600)
    merged = orch._m5_derived_frame(
        "EURUSD", "H1", cached_h1, bars=600, state={},
        run_id="test", force_live=False, include_forming=False,
        expected=expected, minimum_history=220)
    assert merged is not None
    assert pd.to_datetime(merged["open_time"], utc=True).max() >= expected
    m5_limits = [limit for _, tf, limit in loads if tf == "M5"]
    assert m5_limits, "derivation must read M5"
    assert max(m5_limits) <= 600, f"M5 load not bounded: {m5_limits}"


def test_full_28_symbol_load_fast_with_two_dead_keys(monkeypatch, tmp_path):
    """28-symbol Load All, 15 keys, Keys 1+7 401: 28/28 in well under 60s."""
    import core.data.deployment_migrations_20260705 as dm
    monkeypatch.setattr(dm, "DEFAULT_DB_PATH", str(tmp_path / "app.db"))
    import core.calculation.run_orchestrator as ro
    monkeypatch.setattr(ro, "DEFAULT_DB_PATH", str(tmp_path / "app.db"))
    import core.data.multi_symbol_scheduler as sched_mod
    monkeypatch.setattr(sched_mod, "DEFAULT_DB_PATH", str(tmp_path / "app.db"))
    import core.global_symbol_context as gsc
    monkeypatch.setattr(gsc, "DEFAULT_DB_PATH", str(tmp_path / "app.db"))
    import core.data.cache_boot as cb
    monkeypatch.setattr(cb, "ensure_cache_db", lambda db_path: False)

    def fake_fetch_twelve(symbol, api_key, interval="1h", bars=5000, **kwargs):
        if api_key in ("LOADFIX-KEY-1", "LOADFIX-KEY-7"):
            return None, False, "Twelve Data error [401]: Invalid API key"
        freq = {"1min": "1min", "5min": "5min", "15min": "15min",
                "1h": "1h"}.get(str(interval), "1h")
        return _ohlc_frame(rows=600, freq=freq), True, "Twelve Data"

    monkeypatch.setattr(
        "core.connectors.data_parts.fetchers.fetch_twelve", fake_fetch_twelve)
    monkeypatch.setattr(
        "core.connectors.data_parts.fetchers.peek_twelve_cache",
        lambda *args, **kwargs: None)

    symbols = ["AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD", "CHFJPY",
               "EURAUD", "EURCAD", "EURCHF", "EURGBP", "EURJPY", "EURNZD",
               "EURUSD", "GBPJPY", "GBPUSD", "NZDCAD", "NZDUSD", "USDCAD",
               "USDCHF", "USDJPY", "CADCHF", "CADJPY", "GBPAUD", "GBPCAD",
               "GBPCHF", "GBPNZD", "NZDCHF", "NZDJPY"]
    state = _fifteen_key_state()
    gsc.configure_universe(symbols, "H1", state=state,
                           db_path=str(tmp_path / "app.db"))
    groups = {"FIRST": symbols[:10], "SECOND": symbols[10:20],
              "THIRD": symbols[20:]}

    from core.multi_symbol_load_manager_20260707 import load_all_selectors_safely
    started = time.monotonic()
    merged = load_all_selectors_safely(state, groups, "H1")
    elapsed = time.monotonic() - started
    assert merged.get("failed_symbols") == [], merged.get("failed_symbols")
    assert sorted(merged.get("loaded_symbols") or []) == sorted(symbols)
    assert elapsed < 60, f"28-symbol load took {elapsed:.1f}s"
