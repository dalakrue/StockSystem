"""Tests for the shared Twelve frame cache (GAP 1 speed fix,
Dec 10, 2026) in core/replay_section.py: one fetched M5 frame
per symbol, reused by truncation for calls with an earlier
end_ts, so the auto-replay section stops making 9 slots x 28
symbols of fresh Twelve calls.

No network: _twelve_fetch_values is faked with a fixed
absolute 5-min grid per symbol, so the same (symbol,
timestamp) always has the same price — a shared truncation
and a fresh fetch of the same window must be identical.
"""
import zlib

import numpy as _np
import pandas as _pd
import pytest

import core.replay_section as _rs

pytestmark = pytest.mark.filterwarnings(
    "ignore::DeprecationWarning")

_GRID_START = _pd.Timestamp("2026-11-01 00:00")
_GRID_END = _pd.Timestamp("2026-12-11 00:00")


def _grid(sym):
    idx = _pd.date_range(_GRID_START, _GRID_END, freq="5min")
    seed = zlib.crc32(sym.encode())
    rng = _np.random.default_rng(seed)
    closes = _np.maximum(
        1.0 + (seed % 100) / 100.0
        + _np.cumsum(rng.normal(0, 0.0002, len(idx))), 0.05)
    return _pd.DataFrame(
        {"open": closes, "high": closes + 0.00006,
         "low": closes - 0.00006, "close": closes,
         "volume": 0.0},
        index=idx)


def _install_fake(monkeypatch, calls):
    def fake_fetch(pool, sym, interval, bars, end_ts,
                   step_minutes=60):
        calls["n"] += 1
        end_wire = _pd.Timestamp(end_ts) + _pd.Timedelta(
            hours=11, minutes=step_minutes)
        g = _grid(sym)
        wire_idx = g.index + _pd.Timedelta(hours=11)
        sel = g[wire_idx <= end_wire].tail(bars)
        dts = (sel.index + _pd.Timedelta(hours=11)).strftime(
            "%Y-%m-%d %H:%M:%S")
        arr = sel[["open", "high", "low", "close"]].to_numpy()
        vals = [{"datetime": d, "open": f"{o:.5f}",
                 "high": f"{h:.5f}", "low": f"{l:.5f}",
                 "close": f"{c:.5f}", "volume": "0"}
                for d, (o, h, l, c) in zip(dts, arr)]
        return vals, ""

    monkeypatch.setattr(_rs, "_twelve_fetch_values", fake_fetch)
    monkeypatch.setattr(_rs, "_twelve_stamp_mode",
                        lambda pool: "wire")
    _rs._TWELVE_CACHE.clear()
    _rs._TWELVE_SHARED.clear()


def test_shared_frame_reuses_earlier_end_no_new_fetch(monkeypatch):
    calls = {"n": 0}
    _install_fake(monkeypatch, calls)
    pool = object()
    end1 = _pd.Timestamp("2026-12-10 15:00")
    end2 = _pd.Timestamp("2026-12-10 11:10")
    f1 = _rs._twelve_frame(pool, "EURUSD", "M5", end1, [])
    assert calls["n"] == 1
    # 4999, not 5000: the fetch returns one bar past the end
    # (end_date = end_ts + 11h + step) and _twelve_frame
    # truncates exactly to end_ts.
    assert f1 is not None and len(f1) == 4999
    # Earlier end: no new fetch — a truncation of the
    # shared frame.
    f2 = _rs._twelve_frame(pool, "EURUSD", "M5", end2, [])
    assert calls["n"] == 1
    assert f2 is not None
    assert f2.index.max() == end2
    assert len(f2) < len(f1)
    # The truncation equals the first frame truncated.
    _pd.testing.assert_frame_equal(
        f2, f1.loc[:end2].assign(Datetime=f1.loc[:end2].index))
    # A third, even earlier end also reuses it.
    f3 = _rs._twelve_frame(pool, "EURUSD", "M5",
                           _pd.Timestamp("2026-12-08 11:10"), [])
    assert calls["n"] == 1
    assert f3.index.max() == _pd.Timestamp("2026-12-08 11:10")


def test_shared_frame_equals_fresh_fetch_of_same_window(monkeypatch):
    calls = {"n": 0}
    _install_fake(monkeypatch, calls)
    pool = object()
    end1 = _pd.Timestamp("2026-12-10 15:00")
    end2 = _pd.Timestamp("2026-12-10 11:10")
    _rs._twelve_frame(pool, "EURUSD", "M5", end1, [])
    shared = _rs._twelve_shared_for("EURUSD", "M5", end2)
    assert shared is not None
    # Fresh fetch of the same window (caches cleared so
    # nothing is reused): every bar the shared frame holds
    # must equal the fresh fetch's bar at the same stamp.
    # The fresh fetch is LONGER (it reaches ~17 days back;
    # the shared truncation reaches ~17 days back from the
    # LATER end) — the extra older bars are beyond every
    # eval lookback (longest is 2016 M5 bars = 7 days), so
    # the comparison is over the shared frame's own range,
    # which must still cover the 8-day lookback.
    assert shared.index.min() <= end2 - _pd.Timedelta(days=8)
    _rs._TWELVE_CACHE.clear()
    _rs._TWELVE_SHARED.clear()
    fresh = _rs._twelve_frame(pool, "EURUSD", "M5", end2, [])
    assert calls["n"] == 2
    _pd.testing.assert_frame_equal(
        shared, fresh.loc[shared.index.min():])


def test_shared_frame_refused_when_window_runs_past_it(monkeypatch):
    calls = {"n": 0}
    _install_fake(monkeypatch, calls)
    pool = object()
    _rs._twelve_frame(pool, "EURUSD", "M5",
                      _pd.Timestamp("2026-12-10 11:10"), [])
    assert calls["n"] == 1
    # A later end needs bars the stored frame has not got.
    _rs._twelve_frame(pool, "EURUSD", "M5",
                      _pd.Timestamp("2026-12-10 15:00"), [])
    assert calls["n"] == 2


def test_shared_frame_refused_when_lookback_too_short(monkeypatch):
    calls = {"n": 0}
    _install_fake(monkeypatch, calls)
    pool = object()
    # Store a frame that only reaches 2 days back: fetch
    # ending Dec 10 15:00 with the grid cut to 2 days is
    # simulated by seeding the shared cache directly.
    idx = _pd.date_range("2026-12-08 15:00", "2026-12-10 15:00",
                         freq="5min")
    short = _pd.DataFrame(
        {"Open": 1.1, "High": 1.1, "Low": 1.1, "Close": 1.1,
         "Volume": 0.0}, index=idx)
    short = short.assign(Datetime=short.index)
    _rs._TWELVE_SHARED[("EURUSD", "M5")] = short
    # A slot ending Dec 9 needs 8 days back — refused.
    assert _rs._twelve_shared_for(
        "EURUSD", "M5", _pd.Timestamp("2026-12-09 11:10")) is None
    # And a non-M5 timeframe is never shared.
    assert _rs._twelve_shared_for(
        "EURUSD", "M15", _pd.Timestamp("2026-12-10 11:10")) is None


def test_twelve_cache_clear_evicts_both_caches(monkeypatch):
    calls = {"n": 0}
    _install_fake(monkeypatch, calls)
    pool = object()
    _rs._twelve_frame(pool, "EURUSD", "M5",
                      _pd.Timestamp("2026-12-10 15:00"), [])
    assert _rs._TWELVE_CACHE
    assert _rs._TWELVE_SHARED
    _rs._twelve_cache_clear()
    assert not _rs._TWELVE_CACHE
    assert not _rs._TWELVE_SHARED
    # After the clear, the next call fetches again.
    _rs._twelve_frame(pool, "EURUSD", "M5",
                      _pd.Timestamp("2026-12-10 15:00"), [])
    assert calls["n"] == 2
