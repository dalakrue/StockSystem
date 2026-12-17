"""Tests for the AUTO LIVE REPLAY section
(core/auto_replay_section.py) — user orders 2026-12-09
(section), 2026-12-10 5:55 PM (live replay chart per
open entry, true hourly refresh, manual re-run button),
2026-12-13 (app independent: holdings from the app's own
installed cycles only, no publisher feed), 2026-12-14/15
(48H EXIT REMINDER, live countdown, EXIT FIRST
soonest-first, DATA ERROR slot row) and 2026-12-16
(Dec warm = broker20 only, matching replay_precheck).

Pure-helper tests run anywhere (pandas only). The AppTest
tests need streamlit (pytest.importorskip). No network, no
Twelve calls: replay_slot / the Twelve pool are faked.
"""
import datetime as _dt

import pandas as _pd
import pytest

import core.auto_replay_section as _ars
import core.canonical_feed as _cf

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
    # GAP 2: no feed in this test — the installed path runs.
    monkeypatch.setattr(
        "core.canonical_feed.load_best_prechecks", lambda: [])
    fetch_calls: list = []
    warm_calls: list = []

    def fake_pool(state):
        return object()

    def fake_frames(pool, symbols, tf, end_ts, errors):
        fetch_calls.append(tuple(symbols))
        frame = _m5_frame(symbols[0], "2026-12-08 00:00",
                          "2026-12-10 15:00", close0=1.10000)
        return {symbols[0]: frame}

    def fake_frame(pool, sym, tf, end_ts, errors):
        # GAP 1 warm: one shared M5 fetch per symbol.
        warm_calls.append((sym, tf, str(end_ts)))
        return _m5_frame(sym, "2026-12-08 00:00",
                         "2026-12-10 15:00", close0=1.10000)

    monkeypatch.setattr("core.replay_section._twelve_pool",
                        fake_pool)
    monkeypatch.setattr("core.replay_section._twelve_frames",
                        fake_frames)
    monkeypatch.setattr("core.replay_section._twelve_frame",
                        fake_frame)
    rows, errors, basis = _ars._collect_rows({})
    # App independent (Dec 13): installed cycles only.
    assert basis == "installed cycles (app own)"
    # 9 passed slots, DATA ERROR slot kept as its own row
    # (Dec 15 sync fix) — never silently dropped.
    assert len(rows) == 9
    assert len(errors) == 1 and "DATA ERROR" in errors[0]
    by_key = {(r["date"], r["check"]): r for r in rows}
    assert by_key[("2026-12-08", "7:30 PM")]["state"] \
        == "DATA ERROR"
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
    assert sorted(s for tup in fetch_calls for s in tup
                  if len(tup) == 1) == [
        "AUDUSD", "CADJPY", "NZDUSD"]
    # GAP 1 warm: one shared M5 fetch per symbol the Dec
    # replay actually scores — broker20 only (Dec 16 fix;
    # replay_precheck restricts Dec to broker20, warming
    # the other 8 symbols burned Twelve calls) — all
    # ending at the fixed now.
    _broker20 = [
        "AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD",
        "CHFJPY", "EURAUD", "EURCAD", "EURCHF", "EURGBP",
        "EURJPY", "EURNZD", "EURUSD", "GBPJPY", "GBPUSD",
        "NZDCAD", "NZDUSD", "USDCAD", "USDCHF", "USDJPY"]
    assert sorted(s for s, _tf, _ts in warm_calls) == sorted(
        _broker20)
    assert {ts for _s, _tf, ts in warm_calls} == {
        str(fixed_now)}
    assert {_tf for _s, _tf, _ts in warm_calls} == {"M5"}


def test_collect_rows_never_raises_when_replay_fails(monkeypatch):
    monkeypatch.setattr(_ars, "_now_utc_naive",
                        lambda: _pd.Timestamp("2026-12-10 15:00"))
    monkeypatch.setattr(
        "core.replay_section.slots_for_date", _fake_slots_for_date)
    monkeypatch.setattr(
        "core.canonical_feed.load_best_prechecks", lambda: [])
    # The warm is irrelevant here — stub it out so this
    # test never touches the real Twelve pool.
    monkeypatch.setattr(_ars, "_warm_shared_m5",
                        lambda state, symbols, now: {})

    def boom(d, ts, state=None):
        raise RuntimeError("boom")

    monkeypatch.setattr("core.replay_section.replay_slot", boom)
    rows, errors, basis = _ars._collect_rows({})
    assert rows == []
    assert basis == "installed cycles (app own)"
    assert len(errors) == 9
    assert all("RuntimeError" in e for e in errors)


# ------------------------------------------------------------------
# AppTest: render the section alone
# ------------------------------------------------------------------
def _fixture_rows():
    # Slot stamps relative to now: the countdown is
    # recomputed at render from slot_ts + 48h (Dec 15
    # sync fix), so fixed historical stamps would read
    # EXIT DUE whenever the test runs.
    now = _ars._now_utc_naive()
    slot_open = now - _pd.Timedelta(hours=4)
    slot_settled = now - _pd.Timedelta(hours=2)
    chart = _pd.DataFrame({
        "Close": [1.11800, 1.11850, 1.11899],
        "Entry": [1.11899] * 3,
        "TP": [1.10099] * 3,
        "SL": [1.12499] * 3,
    }, index=_pd.date_range(slot_open, periods=3,
                            freq="5min"))
    return [{
        "date": str(slot_open.date()), "check": "5:30 PM",
        "entry": "GBPCHF SELL @ 1.11899", "tp": "1.10099",
        "sl": "1.12499", "state": "OPEN — holding",
        "net": 12.3, "left": "1d 20h 0m left",
        "exit": "Sat 2026-12-12 · 5:30 PM",
        "symbol": "GBPCHF", "direction": "SELL",
        "entry_px": 1.11899, "tp_px": 1.10099, "sl_px": 1.12499,
        "slot_ts": slot_open,
        "chart": chart,
    }, {
        "date": str(slot_settled.date()), "check": "7:30 PM",
        "entry": "EURUSD SELL @ 1.08500", "tp": "1.07600",
        "sl": "1.08800", "state": "SETTLED — TP hit",
        "net": 87.5, "left": "", "exit": "",
        "symbol": "EURUSD", "direction": "SELL",
        "entry_px": 1.08500, "tp_px": 1.07600, "sl_px": 1.08800,
        "slot_ts": slot_settled,
        "chart": None,
    }]


def _run_section_app(monkeypatch, rows, errors=None):
    st = pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest
    calls: list = []

    def fake_collect(state):
        calls.append(1)
        return (list(rows), list(errors or []),
                "installed cycles (app own)")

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
    assert any("Holdings: installed cycles (app own)" in c.value
               for c in at.caption)
    assert len(at.dataframe) == 1
    # st.line_chart renders as a vega_lite_chart element in
    # Streamlit 1.68 AppTest — one chart, open entry only.
    assert len(at.get("vega_lite_chart")) == 1
    # Two manual buttons: re-run the section, and refresh
    # the 48H EXIT REMINDER under it (Dec 14/15).
    assert len(at.button) == 2
    labels = [b.label for b in at.button]
    assert any("Run auto replay now" in lbl for lbl in labels)
    assert any("Refresh 48h exit reminder" in lbl
               for lbl in labels)
    # Countdown reminder line for the open entry, plus the
    # 48H EXIT REMINDER block with EXIT FIRST.
    assert any("GBPCHF" in m.value and "left" in m.value
               for m in at.markdown)
    assert any("48H EXIT REMINDER" in m.value
               for m in at.markdown)
    assert any("EXIT FIRST" in m.value and "GBPCHF" in m.value
               for m in at.markdown)
    # Manual re-run: button click recomputes, still clean.
    run_btn = next(b for b in at.button
                   if "Run auto replay now" in b.label)
    run_btn.click().run(timeout=30)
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


# ------------------------------------------------------------------
# canonical_feed helpers (module retained; the section
# itself is app independent since Dec 13 and no longer
# reads any publisher feed — the two feed-path
# _collect_rows tests were removed Dec 16)
# ------------------------------------------------------------------
def _feed_fixture(rows=None):
    """9 best-cycle rows for Dec 8-10, 2026 (the real Dec 10
    5:30/7:30/8:30 PM best-cycle picks + SL30/TP90 rows for
    Dec 8-9) — all RR 1:3. `rows` overrides the row list."""
    if rows is None:
        rows = [
            ("2026-12-10", "5:30 PM", "2026-12-10 11:00:00",
             "94u R23 jd48 flip1 SL60", "GBPCHF", "SELL",
             1.11899, 1.10099, 1.12499),
            ("2026-12-10", "7:30 PM", "2026-12-10 13:00:00",
             "94w R23 jd48 flip1 SL60", "AUDJPY", "SELL",
             106.16719, 104.36719, 106.76719),
            ("2026-12-10", "8:30 PM", "2026-12-10 14:00:00",
             "94x R7 pick SL52", "USDJPY", "BUY",
             161.19232, 162.75232, 160.67232),
            ("2026-12-09", "5:30 PM", "2026-12-09 11:00:00",
             "94u R23 jd48 flip1 SL60", "EURUSD", "BUY",
             1.08500, 1.09400, 1.08200),
            ("2026-12-09", "7:30 PM", "2026-12-09 13:00:00",
             "94w R23 jd48 flip1 SL60", "GBPUSD", "SELL",
             1.27000, 1.26100, 1.27300),
            ("2026-12-09", "8:30 PM", "2026-12-09 14:00:00",
             "94x R7 pick SL52", "USDCHF", "BUY",
             0.84000, 0.84900, 0.83700),
            ("2026-12-08", "5:30 PM", "2026-12-08 11:00:00",
             "94u R23 jd48 flip1 SL60", "NZDUSD", "BUY",
             0.60000, 0.60900, 0.59700),
            ("2026-12-08", "7:30 PM", "2026-12-08 13:00:00",
             "94w R23 jd48 flip1 SL60", "AUDCAD", "BUY",
             0.92000, 0.92900, 0.91700),
            ("2026-12-08", "8:30 PM", "2026-12-08 14:00:00",
             "94x R7 pick SL52", "CADJPY", "SELL",
             112.50000, 111.60000, 112.80000),
        ]
    return {
        "generated_at_mmt": "2026-12-10 21:00",
        "month": 12, "system": "cycle94v",
        "best_prechecks": [{
            "date": d, "check_mmt": lbl, "slot_utc": slot,
            "cycle": cyc, "symbol": sym, "direction": direction,
            "entry_px": entry, "tp_px": tp, "sl_px": sl,
        } for (d, lbl, slot, cyc, sym, direction,
               entry, tp, sl) in rows],
    }




def test_best_precheck_rows_drops_bad_rows():
    import core.canonical_feed as _cf
    feed = {"best_prechecks": [
        {"date": "2026-12-10", "check_mmt": "5:30 PM",
         "slot_utc": "2026-12-10 11:00:00",
         "cycle": "94u R23", "symbol": "GBPCHF",
         "direction": "SELL", "entry_px": 1.11899,
         "tp_px": 1.10099, "sl_px": 1.12499},
        # Non-1:3 ratio (TP 50 / SL 60) — dropped.
        {"date": "2026-12-10", "check_mmt": "7:30 PM",
         "slot_utc": "2026-12-10 13:00:00",
         "cycle": "94w R23", "symbol": "AUDJPY",
         "direction": "SELL", "entry_px": 106.16719,
         "tp_px": 105.66719, "sl_px": 106.76719},
        # Missing entry_px — dropped.
        {"date": "2026-12-10", "check_mmt": "8:30 PM",
         "slot_utc": "2026-12-10 14:00:00",
         "cycle": "94x R7", "symbol": "USDJPY",
         "direction": "BUY", "tp_px": 162.75232,
         "sl_px": 160.67232},
        # Bad direction — dropped.
        {"date": "2026-12-10", "check_mmt": "8:30 PM",
         "slot_utc": "2026-12-10 14:00:00",
         "cycle": "94x R7", "symbol": "USDJPY",
         "direction": "HOLD", "entry_px": 161.19232,
         "tp_px": 162.75232, "sl_px": 160.67232},
        # Unparseable slot — dropped.
        {"date": "2026-12-10", "check_mmt": "8:30 PM",
         "slot_utc": "soon", "cycle": "94x R7",
         "symbol": "USDJPY", "direction": "BUY",
         "entry_px": 161.19232, "tp_px": 162.75232,
         "sl_px": 160.67232},
    ]}
    rows = _cf.best_precheck_rows(feed)
    assert len(rows) == 1
    r = rows[0]
    assert r["symbol"] == "GBPCHF"
    assert r["direction"] == "SELL"
    assert r["date"] == "2026-12-10"
    assert r["check_mmt"] == "5:30 PM"
    assert str(r["slot_ts"]) == "2026-12-10 11:00:00"
    assert _cf.best_precheck_rows(None) == []
    assert _cf.best_precheck_rows({}) == []


def test_best_prechecks_cover_full_partial_duplicate():
    import core.canonical_feed as _cf
    rows = _cf.best_precheck_rows(_feed_fixture())
    assert len(rows) == 9
    passed = []
    for d in (_dt.date(2026, 12, 8), _dt.date(2026, 12, 9),
              _dt.date(2026, 12, 10)):
        passed.append((d, _fake_slots_for_date(d)))
    assert _cf.best_prechecks_cover(rows, passed) is True
    assert _cf.best_prechecks_cover(rows[:-1], passed) is False
    assert _cf.best_prechecks_cover(rows + [rows[0]],
                                    passed) is False
    assert _cf.best_prechecks_cover([], passed) is False


def test_best_prechecks_freshness_uses_publisher_stamp():
    """best_prechecks freshness is judged on the
    publisher's own stamp, NOT the chain generated_at:
    a feed with frozen Nov chain keys but a fresh
    publisher stamp yields rows; a stale/absent stamp
    yields [] (section falls back to installed)."""
    import datetime as _dt
    feed = _feed_fixture()
    feed["generated_at_mmt"] = "2026-11-22 23:40"  # frozen chain
    _mmt = _dt.timezone(_dt.timedelta(hours=6, minutes=30))
    now = _dt.datetime.now(_mmt)
    feed["best_prechecks_generated_at_mmt"] = (
        now.strftime("%Y-%m-%d %H:%M"))
    assert len(_cf._best_rows_from_feed(feed)) == 9
    stale = dict(feed)
    stale["best_prechecks_generated_at_mmt"] = (
        (now - _dt.timedelta(hours=30)).strftime("%Y-%m-%d %H:%M"))
    assert _cf._best_rows_from_feed(stale) == []
    absent = dict(feed)
    del absent["best_prechecks_generated_at_mmt"]
    assert _cf._best_rows_from_feed(absent) == []
    assert _cf._best_rows_from_feed(None) == []


def test_best_prechecks_cover_real_h30_slot_stamps():
    """Publisher rows carry the app's real slot stamps
    (check H:30 UTC: 11:30/13:30/14:30), matching
    slots_for_date — cover must accept them."""
    import datetime as _dt
    rows = []
    passed = []
    for day in (8, 9, 10):
        slots = []
        for hhmm, stamp in (("5:30 PM", "11:30"),
                            ("7:30 PM", "13:30"),
                            ("8:30 PM", "14:30")):
            rows.append({
                "date": f"2026-12-{day:02d}", "check_mmt": hhmm,
                "slot_utc": f"2026-12-{day:02d} {stamp}:00",
                "cycle": "94u R23 jd48 SL60", "symbol": "GBPCHF",
                "direction": "SELL", "entry_px": 1.11899,
                "tp_px": 1.10099, "sl_px": 1.12499})
            slots.append((_pd.Timestamp(
                f"2026-12-{day:02d} {stamp}"), hhmm))
        passed.append((_dt.date(2026, 12, day), slots))
    parsed = _cf.best_precheck_rows({"best_prechecks": rows})
    assert len(parsed) == 9
    assert _cf.best_prechecks_cover(parsed, passed) is True


# ------------------------------------------------------------------
# 2025 + 2026 windows (user order Dec 16: works for 2025
# and 2026 data; countdown / exit day+check hand-checked)
# ------------------------------------------------------------------
def _floating_pick(sym="EURUSD"):
    return {"precheck": {
        "status": "OK",
        "picks": [{"symbol": sym, "direction": "BUY",
                   "entry_px": 1.08500, "tp_px": 1.09400,
                   "sl_px": 1.08200,
                   "net": {"status": "floating",
                           "net_pips": 1.0}}]}}


def _stub_twelve(monkeypatch, start, end):
    monkeypatch.setattr(
        "core.replay_section._twelve_pool",
        lambda state: object())
    monkeypatch.setattr(
        "core.replay_section._twelve_frame",
        lambda pool, sym, tf, end_ts, errors: _m5_frame(
            sym, start, end, close0=1.10000))
    monkeypatch.setattr(
        "core.replay_section._twelve_frames",
        lambda pool, symbols, tf, end_ts, errors: {
            symbols[0]: _m5_frame(
                symbols[0], start, end, close0=1.10000)})


def test_collect_rows_dec_2025_window(monkeypatch):
    """Fixed now Wed 2025-12-10 15:00 UTC: last 3 days
    (Dec 8/9/10) x 3 checks = 9 rows. Hand check: entry
    Dec 10 11:00 + 48h = Fri Dec 12 11:00 -> exit label
    'Fri 2025-12-12 · 5:30 PM', left at 15:00 = 44h."""
    monkeypatch.setattr(_ars, "_now_utc_naive",
                        lambda: _pd.Timestamp("2025-12-10 15:00"))
    monkeypatch.setattr(
        "core.replay_section.slots_for_date", _fake_slots_for_date)
    monkeypatch.setattr(
        "core.replay_section.replay_slot",
        lambda d, ts, state=None: _floating_pick())
    _stub_twelve(monkeypatch, "2025-12-01 00:00",
                 "2025-12-10 15:00")
    rows, errors, basis = _ars._collect_rows({})
    assert basis == "installed cycles (app own)"
    assert errors == []
    assert len(rows) == 9
    assert {r["date"] for r in rows} == {
        "2025-12-08", "2025-12-09", "2025-12-10"}
    r = next(r for r in rows
             if r["date"] == "2025-12-10"
             and r["check"] == "5:30 PM")
    assert r["state"] == "OPEN — holding"
    assert r["left"] == "1d 20h 0m left"
    assert r["exit"] == "Fri 2025-12-12 · 5:30 PM"
    assert r["chart"] is not None


def test_collect_rows_dec_2026_real_slots(monkeypatch):
    """Fixed now Wed 2026-12-16 10:00 UTC with the REAL
    slots_for_date (H:30 stamps): Wed slots not passed
    yet, so Mon Dec 14 + Tue Dec 15 = 6 rows. Hand check:
    entry Mon Dec 14 11:30 + 48h = Wed Dec 16 11:30 ->
    exit 'Wed 2026-12-16 · 17:30 MMT check · 11:00 UTC',
    left at Wed 10:00 = 1h 30m. Soonest exit first."""
    monkeypatch.setattr(_ars, "_now_utc_naive",
                        lambda: _pd.Timestamp("2026-12-16 10:00"))
    monkeypatch.setattr(
        "core.replay_section.replay_slot",
        lambda d, ts, state=None: _floating_pick())
    _stub_twelve(monkeypatch, "2026-12-08 00:00",
                 "2026-12-16 10:00")
    rows, errors, basis = _ars._collect_rows({})
    assert basis == "installed cycles (app own)"
    assert errors == []
    assert len(rows) == 6
    assert {r["date"] for r in rows} == {
        "2026-12-14", "2026-12-15"}
    opens = _ars._opens_soonest_first(rows)
    assert len(opens) == 6
    first = opens[0]
    assert first["date"] == "2026-12-14"
    assert str(first["slot_ts"]) == "2026-12-14 11:30:00"
    assert first["left"] == "1h 30m left"
    assert first["exit"] == (
        "Wed 2026-12-16 · 17:30 MMT check · 11:00 UTC")
    # Countdown recomputed at render agrees with the row.
    assert _ars._left_now(
        first, _pd.Timestamp("2026-12-16 10:00")) == "1h 30m left"
    assert _ars._left_now(
        first, _pd.Timestamp("2026-12-16 11:30")) == "EXIT DUE"
