"""Tests for the AUTO LIVE REPLAY section
(core/auto_replay_section.py) — user orders 2026-12-09
(section) and 2026-12-10 5:55 PM (live replay chart per
open entry, true hourly refresh, manual re-run button).

Pure-helper tests run anywhere (pandas only). The AppTest
tests need streamlit (pytest.importorskip). No network, no
Twelve calls: replay_slot / the Twelve pool are faked.
"""
import datetime as _dt

import pandas as _pd
import pytest

import core.auto_replay_section as _ars

pytestmark = pytest.mark.filterwarnings(
    "ignore::DeprecationWarning")


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------
def test_fmt_left_days_hours_minutes():
    assert _ars._fmt_left(_dt.timedelta(days=2, hours=3, minutes=12)) \
        == "2d 3h 12m left"
    assert _ars._fmt_left(_dt.timedelta(hours=31, minutes=25)) \
        == "1d 7h 25m left"
    assert _ars._fmt_left(_dt.timedelta(minutes=12)) == "0h 12m left"
    assert _ars._fmt_left(_dt.timedelta(seconds=0)) == "EXIT DUE"
    assert _ars._fmt_left(_dt.timedelta(hours=-1)) == "EXIT DUE"


def _fake_slots_for_date(d):
    """Dec-style slots: 5:30 / 7:30 / 8:30 PM MMT
    = 11:00 / 13:00 / 14:00 UTC, every day."""
    out = []
    for hour, label in ((11, "5:30 PM"), (13, "7:30 PM"),
                        (14, "8:30 PM")):
        ts = _pd.Timestamp(_dt.datetime(d.year, d.month, d.day,
                                        hour, 0, tzinfo=_dt.timezone.utc)
                           ).tz_localize(None)
        out.append((ts, label))
    return out


def test_exit_slot_label_first_slot_at_or_after_deadline():
    # Entry Tue Dec 8, 2026 11:00 UTC -> deadline Thu Dec 10
    # 11:00 UTC -> first slot at/after it is Dec 10 5:30 PM.
    deadline = _pd.Timestamp("2026-12-10 11:00")
    assert _ars._exit_slot_label(_fake_slots_for_date, deadline) \
        == "Thu 2026-12-10 · 5:30 PM"
    # Deadline 12:30 UTC -> 7:30 PM slot the same day;
    # deadline 13:30 UTC -> 8:30 PM slot the same day.
    deadline = _pd.Timestamp("2026-12-10 12:30")
    assert _ars._exit_slot_label(_fake_slots_for_date, deadline) \
        == "Thu 2026-12-10 · 7:30 PM"
    deadline = _pd.Timestamp("2026-12-10 13:30")
    assert _ars._exit_slot_label(_fake_slots_for_date, deadline) \
        == "Thu 2026-12-10 · 8:30 PM"


def test_last_days_with_slots_skips_empty_days():
    def slots(d):
        # Only Dec 9 and Dec 7 have slots.
        return _fake_slots_for_date(d) if d.day in (9, 7) else []
    days = _ars._last_days_with_slots(slots, _dt.date(2026, 12, 10))
    assert [d.day for d, _ in days] == [9, 7]


def _m5_frame(symbol, start, end, close0=1.10000, step=0.00010):
    idx = _pd.date_range(start, end, freq="5min")
    closes = [close0 + i * step for i in range(len(idx))]
    return _pd.DataFrame(
        {"Open": closes, "High": closes, "Low": closes,
         "Close": closes, "Volume": [0.0] * len(idx)},
        index=idx)


def test_build_chart_close_vs_entry_tp_sl():
    frame = _m5_frame("GBPCHF", "2026-12-10 09:00",
                      "2026-12-10 14:00", close0=1.11800)
    chart = _ars._build_chart(frame, _pd.Timestamp("2026-12-10 11:00"),
                              1.11899, 1.10099, 1.12499)
    assert chart is not None
    assert list(chart.columns) == ["Close", "Entry", "TP", "SL"]
    assert len(chart) <= 120
    assert (chart["Entry"] == 1.11899).all()
    assert (chart["TP"] == 1.10099).all()
    assert (chart["SL"] == 1.12499).all()
    assert chart["Close"].iloc[0] == pytest.approx(1.11800)


def test_build_chart_needs_two_bars():
    frame = _m5_frame("GBPCHF", "2026-12-10 11:00",
                      "2026-12-10 11:00")
    assert _ars._build_chart(
        frame, _pd.Timestamp("2026-12-10 11:00"),
        1.11899, 1.10099, 1.12499) is None
    assert _ars._build_chart(
        None, _pd.Timestamp("2026-12-10 11:00"),
        1.11899, 1.10099, 1.12499) is None


# ------------------------------------------------------------------
# _collect_rows with a faked replay_slot + Twelve pool
# ------------------------------------------------------------------
def _fixture_replay_slot(d, ts, state=None):
    """9 slots over Dec 8-10, 2026 (fixed 'now' Dec 10 15:00
    UTC): one floating 90/30 pick, one floating 52/156 pick
    (installed-cycle TP/SL — the 94x shape), one settled TP,
    one settled cap, one settled SL, two NO SIGNAL, one
    DATA ERROR, one more floating."""
    key = (str(d), str(_pd.Timestamp(ts).strftime("%H:%M")))

    def pick(sym, direction, entry, tp, sl, status, net):
        return {"precheck": {
            "status": "OK",
            "picks": [{"symbol": sym, "direction": direction,
                       "entry_px": entry, "tp_px": tp, "sl_px": sl,
                       "net": {"status": status, "net_pips": net}}]}}

    table = {
        ("2026-12-10", "11:00"): pick(
            "CADJPY", "BUY", 112.50, 113.40, 112.20,
            "floating", 12.3),
        ("2026-12-10", "13:00"): pick(
            "AUDUSD", "BUY", 0.65000, 0.66560, 0.64480,
            "floating", -5.0),
        ("2026-12-10", "14:00"): pick(
            "EURUSD", "SELL", 1.08500, 1.07600, 1.08800,
            "settled_tp", 87.5),
        ("2026-12-09", "11:00"): {"precheck": {
            "status": "OK", "picks": []}},
        ("2026-12-09", "13:00"): pick(
            "GBPJPY", "SELL", 209.00, 207.20, 209.90,
            "settled_cap", -14.2),
        ("2026-12-09", "14:00"): pick(
            "USDCHF", "BUY", 0.84000, 0.84900, 0.83700,
            "settled_sl", -32.5),
        ("2026-12-08", "11:00"): {"precheck": {
            "status": "OK", "picks": []}},
        ("2026-12-08", "13:00"): {"precheck": {
            "status": "DATA ERROR", "missing": "USDJPY M5",
            "picks": []}},
        ("2026-12-08", "14:00"): pick(
            "NZDUSD", "BUY", 0.60000, 0.60900, 0.59700,
            "floating", 3.1),
    }
    return table[key]


def test_collect_rows_states_charts_and_errors(monkeypatch):
    fixed_now = _pd.Timestamp("2026-12-10 15:00")
    monkeypatch.setattr(_ars, "_now_utc_naive",
                        lambda: fixed_now)
    monkeypatch.setattr(
        "core.replay_section.replay_slot", _fixture_replay_slot)
    monkeypatch.setattr(
        "core.replay_section.slots_for_date", _fake_slots_for_date)
    fetch_calls: list = []

    def fake_pool(state):
        return object()

    def fake_frames(pool, symbols, tf, end_ts, errors):
        fetch_calls.append(tuple(symbols))
        frame = _m5_frame(symbols[0], "2026-12-08 00:00",
                          "2026-12-10 15:00", close0=1.10000)
        return {symbols[0]: frame}

    monkeypatch.setattr("core.replay_section._twelve_pool",
                        fake_pool)
    monkeypatch.setattr("core.replay_section._twelve_frames",
                        fake_frames)
    rows, errors = _ars._collect_rows({})
    assert len(rows) == 8
    assert len(errors) == 1 and "DATA ERROR" in errors[0]
    by_key = {(r["date"], r["check"]): r for r in rows}
    # Floating 90/30 pick: OPEN, countdown + exit label.
    r = by_key[("2026-12-10", "5:30 PM")]
    assert r["state"] == "OPEN — holding"
    assert r["entry"] == "CADJPY BUY @ 112.50000"
    assert r["left"] == "1d 20h 0m left"
    assert r["exit"] == "Sat 2026-12-12 · 5:30 PM"
    assert r["chart"] is not None
    # Floating 52/156 pick: the chart carries the INSTALLED
    # TP/SL (94x shape), not a fixed 90/30.
    r = by_key[("2026-12-10", "7:30 PM")]
    assert r["state"] == "OPEN — holding"
    assert r["chart"] is not None
    assert (r["chart"]["TP"] == 0.66560).all()
    assert (r["chart"]["SL"] == 0.64480).all()
    # Settled rows: no chart, no fetch.
    assert by_key[("2026-12-10", "8:30 PM")]["state"] \
        == "SETTLED — TP hit"
    assert by_key[("2026-12-10", "8:30 PM")]["chart"] is None
    assert by_key[("2026-12-09", "7:30 PM")]["state"] \
        == "SETTLED — 48h cap exit"
    # NO SIGNAL rows render as such.
    assert by_key[("2026-12-09", "5:30 PM")]["entry"] == "NO SIGNAL"
    # Chart fetches happened ONLY for the three open symbols.
    assert sorted(s for (s,) in fetch_calls) == [
        "AUDUSD", "CADJPY", "NZDUSD"]


def test_collect_rows_never_raises_when_replay_fails(monkeypatch):
    monkeypatch.setattr(_ars, "_now_utc_naive",
                        lambda: _pd.Timestamp("2026-12-10 15:00"))
    monkeypatch.setattr(
        "core.replay_section.slots_for_date", _fake_slots_for_date)

    def boom(d, ts, state=None):
        raise RuntimeError("boom")

    monkeypatch.setattr("core.replay_section.replay_slot", boom)
    rows, errors = _ars._collect_rows({})
    assert rows == []
    assert len(errors) == 9
    assert all("RuntimeError" in e for e in errors)


# ------------------------------------------------------------------
# AppTest: render the section alone
# ------------------------------------------------------------------
def _fixture_rows():
    chart = _pd.DataFrame({
        "Close": [1.11800, 1.11850, 1.11899],
        "Entry": [1.11899] * 3,
        "TP": [1.10099] * 3,
        "SL": [1.12499] * 3,
    }, index=_pd.date_range("2026-12-10 09:00", periods=3,
                            freq="5min"))
    return [{
        "date": "2026-12-10", "check": "5:30 PM",
        "entry": "GBPCHF SELL @ 1.11899", "tp": "1.10099",
        "sl": "1.12499", "state": "OPEN — holding",
        "net": 12.3, "left": "1d 20h 0m left",
        "exit": "Sat 2026-12-12 · 5:30 PM",
        "symbol": "GBPCHF", "direction": "SELL",
        "entry_px": 1.11899, "tp_px": 1.10099, "sl_px": 1.12499,
        "slot_ts": _pd.Timestamp("2026-12-10 11:00"),
        "chart": chart,
    }, {
        "date": "2026-12-10", "check": "7:30 PM",
        "entry": "EURUSD SELL @ 1.08500", "tp": "1.07600",
        "sl": "1.08800", "state": "SETTLED — TP hit",
        "net": 87.5, "left": "", "exit": "",
        "symbol": "EURUSD", "direction": "SELL",
        "entry_px": 1.08500, "tp_px": 1.07600, "sl_px": 1.08800,
        "slot_ts": _pd.Timestamp("2026-12-10 13:00"),
        "chart": None,
    }]


def _run_section_app(monkeypatch, rows, errors=None):
    st = pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest
    calls: list = []

    def fake_collect(state):
        calls.append(1)
        return list(rows), list(errors or [])

    monkeypatch.setattr(_ars, "_collect_rows", fake_collect)
    at = AppTest.from_string(
        "import streamlit as st\n"
        "from core.auto_replay_section import "
        "render_auto_replay_section\n"
        "render_auto_replay_section(st)").run(timeout=30)
    return at, calls


def test_apptest_renders_table_chart_and_button(monkeypatch):
    at, calls = _run_section_app(monkeypatch, _fixture_rows())
    assert not at.exception, at.exception
    assert len(calls) == 1  # auto-run on open, once
    assert any("AUTO LIVE REPLAY" in m.value
               for m in at.markdown)
    assert len(at.dataframe) == 1
    # st.line_chart renders as a vega_lite_chart element in
    # Streamlit 1.68 AppTest — one chart, open entry only.
    assert len(at.get("vega_lite_chart")) == 1
    assert len(at.button) == 1
    assert "Run auto replay now" in at.button[0].label
    # Countdown reminder line for the open entry.
    assert any("GBPCHF" in m.value and "left" in m.value
               for m in at.markdown)
    # Manual re-run: button click recomputes, still clean.
    at.button[0].click().run(timeout=30)
    assert not at.exception, at.exception
    assert len(calls) == 2


def test_apptest_empty_rows_shows_no_check_times(monkeypatch):
    at, _ = _run_section_app(monkeypatch, [])
    assert not at.exception, at.exception
    assert any("No check times in the last 3 days." in c.value
               for c in at.caption)


def test_apptest_compute_failure_fails_visibly(monkeypatch):
    st = pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest

    def boom(state):
        raise RuntimeError("boom")

    monkeypatch.setattr(_ars, "_collect_rows", boom)
    at = AppTest.from_string(
        "import streamlit as st\n"
        "from core.auto_replay_section import "
        "render_auto_replay_section\n"
        "render_auto_replay_section(st)").run(timeout=30)
    assert not at.exception, at.exception
    assert len(at.button) == 1  # button stays: one click retries
    assert any("failed to run" in e.value for e in at.error)
