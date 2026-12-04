"""Mocked tests for the Dec 1 early-calculate app change — zero live
Twelve Data calls, zero network, zero Streamlit server.

What is proved here (Liam's 6 items + the two earlier fixes):
1. EARLY CALCULATE: replay_check at check - 10 min returns a signal
   from the LAST CLOSED bars (early=True + the early label) instead
   of DATA ERROR, and its Twelve load never demands bars up to the
   check time (max load end = slot - 20 min). The early result
   agrees with the precheck result on the same cutoff frames.
2. PAST CHECK TIME: signal_net settles TP (+87.5) / SL (-32.5) /
   floating (+moved - 2.5), and attach_signal_nets attaches it only
   once the slot has passed.
3. PRECHECK ENTRY RULE (Dec 1 — reverses the earlier check - 1 min
   rule): precheck_tpsl_display labels the pre-check price before
   the check, and re-calculates TP/SL from the check-time price
   (shared-bus CHECK pick, else latest stored close) after it.
4. FLOATING NET in BOTH sections: floating_net_text + the Replay
   side renderer + the manual result renderer + the live check
   boxes / second-best / precheck renderers all show it.
5. CHECK-TIME SELECTOR: defaults to TODAY with all three Dec times
   (5:30 / 7:30 / 8:30 PM MMT), defaulting to the next upcoming slot.
6. AUTO-LOAD: a failed latest-28 refresh does NOT set the done flag,
   so a later rerun retries; a successful one loads 28/28.
Regressions: freeze fix (background job runs + claims), check fix
(real M5 panel threaded, -11h Twelve stamp shift at ingest, replay
slot floored to the hour — full check on the saved Dec 1 bars is
NO SIGNAL, not DATA ERROR), precheck unchanged by the refactor.

Saved bars (28/28 x 500 M5, Dec 1 13:05 UTC true) come from
~/workspace/stock-system/latest_check/precheck_20261201_1930/ when
present; those tests skip cleanly without them. Everything else
runs anywhere.

Run: python3 tests/test_early_calc_mocked_20261201.py
"""
import datetime as _dt
import json
import os
import sys
import threading
import time
import types
import unittest
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

# streamlit is not installed in this VM; stub it + autorefresh the
# way the freeze-fix test does (the engine imports them only inside
# functions that these tests never call).
_ar = types.ModuleType("streamlit_autorefresh")
_ar.st_autorefresh = lambda *a, **k: None
sys.modules.setdefault("streamlit_autorefresh", _ar)
_st = types.ModuleType("streamlit")
_st.session_state = {}
sys.modules.setdefault("streamlit", _st)

import core.check_async_20261201 as ca  # noqa: E402
import core.replay_section as rs  # noqa: E402
import core.signal_mode as sm  # noqa: E402
import core.check_candle_runtime as ccr  # noqa: E402

BARS_DIR = Path(os.path.expanduser(
    "~/workspace/stock-system/latest_check/precheck_20261201_1930"))
SYMS = ["AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD", "CHFJPY",
        "EURAUD", "EURCAD", "EURCHF", "EURGBP", "EURJPY", "EURNZD",
        "EURUSD", "GBPJPY", "GBPUSD", "NZDCAD", "NZDUSD", "USDCAD",
        "USDCHF", "USDJPY", "CADCHF", "CADJPY", "GBPAUD", "GBPCAD",
        "GBPCHF", "GBPNZD", "NZDCHF", "NZDJPY"]
SLOT = pd.Timestamp("2026-12-01 13:30")  # Dec 7:30 PM check (13:30 UTC)
NOW_EARLY = pd.Timestamp("2026-12-01 13:20")  # check - 10 min
NOW_AFTER = pd.Timestamp("2026-12-01 14:00")


def _load_saved_m5():
    """Saved Twelve M5 bars, -11h stamp shift applied at ingest
    (the Dec 1 check fix) — returns {sym: frame} ending 13:05 UTC."""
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


class _FakeSt:
    """Minimal Streamlit stand-in: records every rendered line."""

    def __init__(self):
        self.calls = []  # (method, text)
        self.session_state = {}

    def markdown(self, text, unsafe_allow_html=None):
        self.calls.append(("markdown", str(text)))

    def caption(self, text):
        self.calls.append(("caption", str(text)))

    def error(self, text):
        self.calls.append(("error", str(text)))

    def warning(self, text):
        self.calls.append(("warning", str(text)))

    def success(self, text):
        self.calls.append(("success", str(text)))

    def info(self, text):
        self.calls.append(("info", str(text)))

    def progress(self, frac):
        self.calls.append(("progress", str(frac)))

    def text(self):
        return "\n".join(t for _m, t in self.calls)


def _m5_frame(start, closes, highs=None, lows=None):
    """Fabricated M5 frame: closes[i] is the close of the bar
    starting at start + 5*i minutes."""
    idx = pd.date_range(start=start, periods=len(closes), freq="5min")
    highs = highs if highs is not None else closes
    lows = lows if lows is not None else closes
    return pd.DataFrame(
        {"Open": closes, "High": highs, "Low": lows,
         "Close": closes, "Datetime": idx}, index=idx)


class EarlyCalcTests(unittest.TestCase):
    # ---- item 5: selector defaults to today, all three times ----
    def test_default_replay_date_is_today(self):
        self.assertEqual(rs._default_replay_date(),
                         _dt.date.today())

    def test_dec_slots_all_three_times(self):
        slots = rs.slots_for_date(_dt.date(2026, 12, 1))
        self.assertEqual(len(slots), 3)
        labels = " | ".join(lbl for _ts, lbl in slots)
        for want in ("17:30", "19:30", "20:30"):
            self.assertIn(want, labels)
        self.assertEqual([ts.hour for ts, _l in slots],
                         [11, 13, 14])

    def test_next_slot_index(self):
        slots = rs.slots_for_date(_dt.date(2026, 12, 1))
        self.assertEqual(
            rs._next_slot_index(slots, pd.Timestamp("2026-12-01 10:00")),
            0)
        self.assertEqual(
            rs._next_slot_index(slots, pd.Timestamp("2026-12-01 12:00")),
            1)
        self.assertEqual(
            rs._next_slot_index(slots, pd.Timestamp("2026-12-01 14:00")),
            2)
        self.assertEqual(
            rs._next_slot_index(slots, pd.Timestamp("2026-12-01 15:00")),
            0)
        self.assertEqual(rs._next_slot_index([], None), 0)

    # ---- item 1: early window detection ----
    def test_early_window(self):
        self.assertTrue(rs._is_early_slot(
            SLOT, pd.Timestamp("2026-12-01 13:20")))
        self.assertTrue(rs._is_early_slot(
            SLOT, pd.Timestamp("2026-12-01 13:29")))
        self.assertFalse(rs._is_early_slot(
            SLOT, pd.Timestamp("2026-12-01 13:19")))
        self.assertFalse(rs._is_early_slot(SLOT, SLOT))
        self.assertFalse(rs._is_early_slot(
            SLOT, pd.Timestamp("2026-12-01 13:31")))
        self.assertTrue(rs.slot_reached_or_early(
            SLOT, pd.Timestamp("2026-12-01 13:20")))
        self.assertFalse(rs.slot_reached_or_early(
            SLOT, pd.Timestamp("2026-12-01 13:19")))
        self.assertIn("not yet reached",
                      rs._not_yet_message(SLOT))

    def test_future_slot_refused_without_fetch(self):
        """A slot further than 10 min ahead is refused with a
        clear not-yet message — and no Twelve load is attempted."""
        calls = []
        orig_frames, orig_pool = rs._twelve_frames, rs._twelve_pool
        rs._twelve_frames = lambda *a, **k: calls.append(a) or {}
        rs._twelve_pool = lambda state: object()
        try:
            out = rs.replay_check(
                12, pd.Timestamp("2026-12-02 13:30"),
                state={}, now=pd.Timestamp("2026-12-01 13:20"))
        finally:
            rs._twelve_frames, rs._twelve_pool = orig_frames, orig_pool
        self.assertEqual(out.get("status"), "DATA ERROR")
        self.assertTrue(out.get("not_yet"))
        self.assertIn("not yet reached", out.get("missing", ""))
        self.assertEqual(calls, [])

    # ---- items 1 + check-fix regression: saved Dec 1 bars ----
    def _mock_saved(self, fixed):
        """Mock the Twelve loader to the saved bars; record every
        load end so the test can prove nothing past the cutoff
        was demanded. Returns (calls, restore)."""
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

    def test_early_check_from_last_closed_bars(self):
        if not (BARS_DIR / "EURUSD_M5.json").exists():
            self.skipTest("saved Dec 1 bars not present")
        fixed = _load_saved_m5()
        # -11h shift regression (check fix): wire 00:05 -> 13:05.
        self.assertEqual(str(fixed["EURCAD"].index.max()),
                         "2026-12-01 13:05:00")
        calls, saved = self._mock_saved(fixed)
        try:
            early = rs.replay_check(12, SLOT, state={},
                                    now=NOW_EARLY)
            pre = rs.replay_precheck(12, SLOT, state={})
        finally:
            self._restore(saved)
        # (a) a result, not "not get data"
        self.assertNotEqual(early.get("status"), "DATA ERROR",
                            early.get("missing"))
        self.assertTrue(early.get("early"))
        self.assertEqual(early.get("early_label"), rs.EARLY_LABEL)
        # (b) no load demanded bars up to the check time: the
        # only M5 load ends at slot - 20 min (13:10).
        self.assertTrue(calls)
        self.assertTrue(all(c <= SLOT - pd.Timedelta(minutes=15)
                            for c in calls),
                        [str(c) for c in calls])
        self.assertIn(SLOT - pd.Timedelta(minutes=20), calls)
        # (c) the early read agrees with the precheck read on
        # the same cutoff frames (Dec 1 proof: NO SIGNAL;
        # Dec 2 fix: second-best is the ADMISSIBLE top, EURCAD
        # SELL @ 1.55520 — the old unfiltered ranking showed
        # cell-vetoed GBPCHF BUY here).
        self.assertEqual(early.get("status"), pre.get("status"))
        self.assertEqual(early.get("status"), "NO SIGNAL")
        self.assertEqual((early.get("second_best") or {}).get("symbol"),
                         (pre.get("second_best") or {}).get("symbol"))
        self.assertEqual((early.get("second_best") or {}).get("symbol"),
                         "EURCAD")
        self.assertEqual(
            (early.get("second_best") or {}).get("direction"), "SELL")

    def test_full_check_after_slot_still_works(self):
        """Check-fix regression: the full check on the saved bars
        (slot floor to the hour) is NO SIGNAL, not DATA ERROR."""
        if not (BARS_DIR / "EURUSD_M5.json").exists():
            self.skipTest("saved Dec 1 bars not present")
        fixed = _load_saved_m5()
        calls, saved = self._mock_saved(fixed)
        try:
            out = rs.replay_check(12, SLOT, state={},
                                  now=NOW_AFTER)
            pre = rs.replay_precheck(12, SLOT, state={})
        finally:
            self._restore(saved)
        self.assertEqual(out.get("status"), "NO SIGNAL")
        self.assertNotIn("early", out)
        self.assertEqual(pre.get("status"), "NO SIGNAL")
        # Dec 2 fix: admissible second-best EURCAD SELL (was the
        # cell-vetoed GBPCHF BUY under the old unfiltered rank).
        self.assertEqual((pre.get("second_best") or {}).get("symbol"),
                         "EURCAD")
        self.assertEqual((pre.get("second_best") or {}).get("direction"),
                         "SELL")

    # ---- item 2: net of a past signal ----
    def test_signal_net_settled_tp(self):
        frame = _m5_frame(
            "2026-12-01 13:30",
            [1.09000] * 5 + [1.09100] * 3,
            highs=[1.09000] * 5 + [1.09100] * 2 + [1.09950],
            lows=[1.09000] * 8)
        out = rs.signal_net("EURUSD", "BUY", 1.09000, 1.09900,
                            1.08700, SLOT, state={}, m5_frame=frame)
        self.assertEqual(out["status"], "settled_tp")
        self.assertEqual(out["net_pips"], 87.5)
        self.assertIn("TP hit", out["text"])

    def test_signal_net_settled_sl_and_both_touch(self):
        frame = _m5_frame(
            "2026-12-01 13:30",
            [1.09000] * 5 + [1.08900] * 3,
            highs=[1.09000] * 8,
            lows=[1.09000] * 5 + [1.08900] * 2 + [1.08650])
        out = rs.signal_net("EURUSD", "BUY", 1.09000, 1.09900,
                            1.08700, SLOT, state={}, m5_frame=frame)
        self.assertEqual(out["status"], "settled_sl")
        self.assertEqual(out["net_pips"], -32.5)
        both = _m5_frame(
            "2026-12-01 13:30", [1.09000] * 3,
            highs=[1.09950, 1.09000, 1.09000],
            lows=[1.08650, 1.09000, 1.09000])
        out2 = rs.signal_net("EURUSD", "BUY", 1.09000, 1.09900,
                             1.08700, SLOT, state={}, m5_frame=both)
        self.assertEqual(out2["status"], "settled_sl",
                         "same-bar both-touch settles at SL")

    def test_signal_net_floating_and_sell(self):
        frame = _m5_frame("2026-12-01 13:30",
                          [1.09000, 1.09050, 1.09100])
        out = rs.signal_net("EURUSD", "BUY", 1.09000, 1.09900,
                            1.08700, SLOT, state={}, m5_frame=frame)
        self.assertEqual(out["status"], "floating")
        self.assertEqual(out["net_pips"], 7.5)  # +10.0 moved - 2.5
        self.assertEqual(out["latest_px"], 1.09100)
        sell = _m5_frame(
            "2026-12-01 13:30", [1.09000] * 3,
            highs=[1.09000] * 3,
            lows=[1.09000, 1.08900, 1.08050])
        out_s = rs.signal_net("EURUSD", "SELL", 1.09000, 1.08100,
                              1.09300, SLOT, state={}, m5_frame=sell)
        self.assertEqual(out_s["status"], "settled_tp")
        self.assertEqual(out_s["net_pips"], 87.5)

    def test_attach_signal_nets_only_after_slot(self):
        pick = {"symbol": "EURUSD", "direction": "BUY",
                "entry_px": 1.09000, "tp_px": 1.09900,
                "sl_px": 1.08700, "tp_pips": 90.0, "sl_pips": 30.0}
        sb = {"symbol": "EURUSD", "direction": "SELL",
              "entry_px": 1.09000, "tp_px": 1.08100,
              "sl_px": 1.09300, "tp_pips": 90.0, "sl_pips": 30.0}
        frame_tp = _m5_frame(
            "2026-12-01 13:30", [1.09000] * 5 + [1.09100],
            highs=[1.09000] * 5 + [1.09950],
            lows=[1.09000] * 6)
        orig_frames, orig_pool = rs._twelve_frames, rs._twelve_pool
        rs._twelve_pool = lambda state: object()
        try:
            future = {"status": "OK", "picks": [dict(pick)],
                      "second_best": dict(sb)}
            rs.attach_signal_nets(future, SLOT, state={},
                                  now=NOW_EARLY)
            self.assertNotIn("net", future["picks"][0])
            rs._twelve_frames = lambda pool, syms, tf, end, errs, **k: {
                syms[0]: frame_tp}
            past = {"status": "OK", "picks": [dict(pick)],
                    "second_best": dict(sb)}
            rs.attach_signal_nets(past, SLOT, state={},
                                  now=NOW_AFTER)
            self.assertEqual(past["picks"][0]["net"]["status"],
                             "settled_tp")
            self.assertEqual(past["picks"][0]["net"]["net_pips"],
                             87.5)
        finally:
            rs._twelve_frames, rs._twelve_pool = orig_frames, orig_pool

    # ---- item 3: precheck TP/SL display rule ----
    def test_precheck_tpsl_before_check(self):
        pick = {"symbol": "EURUSD", "direction": "BUY",
                "entry_px": 1.09000, "tp_pips": 90.0,
                "sl_pips": 30.0}
        out = rs.precheck_tpsl_display(pick, SLOT, state={},
                                       now=NOW_EARLY)
        self.assertEqual(out["basis"], "precheck_price")
        self.assertEqual(out["label"], rs.PRECHECK_TPSL_LABEL)
        self.assertEqual(out["entry_rule"], "enter_at_check_time")
        self.assertAlmostEqual(out["tp_px"], 1.09900, places=5)
        self.assertAlmostEqual(out["sl_px"], 1.08700, places=5)

    def test_precheck_tpsl_after_check_from_check_pick(self):
        pick = {"symbol": "EURUSD", "direction": "BUY",
                "entry_px": 1.09000, "tp_pips": 90.0,
                "sl_pips": 30.0}
        state = {"shared_signal_20261201": {
            "kind": "check", "slot": "2026-12-01 13:30:00",
            "pick": {"symbol": "EURUSD", "direction": "BUY",
                     "entry_px": 1.09050}}}
        out = rs.precheck_tpsl_display(pick, SLOT, state=state,
                                       now=NOW_AFTER)
        self.assertEqual(out["basis"], "check_time_price")
        self.assertEqual(out["entry_px"], 1.09050)
        self.assertAlmostEqual(out["tp_px"], 1.09950, places=5)
        self.assertAlmostEqual(out["sl_px"], 1.08750, places=5)
        self.assertIn("check-time price", out["label"])

    def test_precheck_tpsl_after_check_latest_price(self):
        import core.data.moved_pips as mp
        orig = mp.latest_stored_close
        mp.latest_stored_close = lambda sym: 1.09100
        try:
            pick = {"symbol": "EURUSD", "direction": "BUY",
                    "entry_px": 1.09000, "tp_pips": 90.0,
                    "sl_pips": 30.0}
            out = rs.precheck_tpsl_display(pick, SLOT, state={},
                                           now=NOW_AFTER)
        finally:
            mp.latest_stored_close = orig
        self.assertEqual(out["basis"], "latest_price")
        self.assertAlmostEqual(out["tp_px"], 1.10000, places=5)
        self.assertAlmostEqual(out["sl_px"], 1.08800, places=5)

    def test_precheck_tpsl_jpy_pip(self):
        pick = {"symbol": "USDJPY", "direction": "BUY",
                "entry_px": 150.000, "tp_pips": 90.0,
                "sl_pips": 30.0}
        out = rs.precheck_tpsl_display(pick, SLOT, state={},
                                       now=NOW_EARLY)
        self.assertAlmostEqual(out["tp_px"], 150.900, places=5)
        self.assertAlmostEqual(out["sl_px"], 149.700, places=5)

    # ---- item 4: floating net in both sections ----
    def test_floating_net_text(self):
        import core.data.moved_pips as mp
        orig = mp.moved_pips
        mp.moved_pips = lambda *a, **k: 10.0
        try:
            self.assertEqual(
                rs.floating_net_text("EURUSD", "BUY", 1.09000),
                "floating net: +7.5 pips (after 2.5 cost)")
        finally:
            mp.moved_pips = orig
        mp.moved_pips = lambda *a, **k: None
        try:
            self.assertEqual(
                rs.floating_net_text("EURUSD", "BUY", 1.09000), "")
        finally:
            mp.moved_pips = orig

    def test_render_side_shows_net_and_labels(self):
        import core.data.moved_pips as mp
        orig_mp, orig_mt = mp.moved_pips, mp.moved_text
        mp.moved_pips = lambda *a, **k: 10.0
        mp.moved_text = lambda *a, **k: "moved: +10.0 pips"
        try:
            st = _FakeSt()
            side = {"status": "OK",
                    "picks": [{"symbol": "EURUSD",
                               "direction": "BUY",
                               "entry_px": 1.09000,
                               "tp_px": 1.09900, "sl_px": 1.08700,
                               "tp_pips": 90.0, "sl_pips": 30.0,
                               "entry_line": "ENTRY: EURUSD-B-"
                                             "T1.09900,S1.08700",
                               "net": {"status": "settled_tp",
                                       "net_pips": 87.5,
                                       "text": "Net: +87.5 pips — "
                                               "TP hit (settled, "
                                               "after 2.5 cost)"}}],
                    "second_best": {"symbol": "GBPUSD",
                                    "direction": "SELL",
                                    "entry_px": 1.26000,
                                    "book": "PW", "sMC": 0.9,
                                    "score": 0.5,
                                    "status": "met the entry "
                                              "condition",
                                    "tp_sl_line": "TP 1.25100 · "
                                                  "SL 1.26300"},
                    "early": True, "early_label": rs.EARLY_LABEL,
                    "basis": "assembled"}
            rs._render_side(st, "CHECK", side, big_entry=True,
                            slot=SLOT, kind="check")
            txt = st.text()
            self.assertIn("early — last closed bars", txt)
            self.assertIn("Net: +87.5 pips", txt)
            self.assertIn("floating net: +7.5 pips", txt)
            # Precheck side: since the 2026-12-04 CHECK
            # deletion the replay render no longer carries
            # the check-time TP/SL rule label (the pick keeps
            # its own TP/SL); precheck_tpsl_display itself
            # still serves Sections 1/2 (tests above).
            st2 = _FakeSt()
            pre = {"status": "OK",
                   "picks": [{"symbol": "EURUSD",
                              "direction": "BUY",
                              "entry_px": 1.09000,
                              "tp_px": 1.09900, "sl_px": 1.08700,
                              "tp_pips": 90.0, "sl_pips": 30.0,
                              "entry_line": "ENTRY: EURUSD-B-"
                                            "T1.09900,S1.08700"}],
                   "second_best": None, "near_miss": None,
                   "basis": "assembled",
                   "precheck_tpsl": {
                       "entry_px": 1.09000, "tp_px": 1.09900,
                       "sl_px": 1.08700,
                       "basis": "precheck_price",
                       "label": rs.PRECHECK_TPSL_LABEL}}
            future_slot = pd.Timestamp.now(tz="UTC").tz_localize(None) \
                + pd.Timedelta(hours=1)
            rs._render_side(st2, "PRECHECK (check − 15 min)", pre,
                            slot=future_slot, kind="precheck")
            txt2 = st2.text()
            self.assertNotIn(rs.PRECHECK_TPSL_LABEL, txt2)
            self.assertNotIn("Entry at check time", txt2)
            self.assertIn("floating net: +7.5 pips", txt2)
        finally:
            mp.moved_pips, mp.moved_text = orig_mp, orig_mt

    def test_field3_manual_block_and_live_renderers(self):
        import core.data.moved_pips as mp
        try:
            import ui.field3_multisymbol_regime_summary_20260722 as f3
        except Exception as exc:
            self.skipTest(f"field3 import unavailable: {exc}")
        orig_mp, orig_mt = mp.moved_pips, mp.moved_text
        mp.moved_pips = lambda *a, **k: 10.0
        mp.moved_text = lambda *a, **k: "moved: +10.0 pips"
        try:
            self.assertEqual(
                f3._floating_net_text_safe("EURUSD", "BUY", 1.09000),
                "floating net: +7.5 pips (after 2.5 cost)")
            # Manual CHECK result: early label + net line.
            st = _FakeSt()
            res = {"slot": SLOT,
                   "check": {"status": "OK",
                             "picks": [{"symbol": "EURUSD",
                                        "direction": "BUY",
                                        "entry_px": 1.09000,
                                        "tp_px": 1.09900,
                                        "sl_px": 1.08700,
                                        "tp_pips": 90.0,
                                        "sl_pips": 30.0,
                                        "entry_line": "ENTRY: "
                                                      "EURUSD-B-"
                                                      "T1.09900,"
                                                      "S1.08700",
                                        "net": {"status": "settled_tp",
                                                "net_pips": 87.5,
                                                "text": "Net: +87.5 "
                                                        "pips — TP hit "
                                                        "(settled, after "
                                                        "2.5 cost)"}}],
                             "second_best": None,
                             "near_miss": None, "basis": "assembled",
                             "early": True,
                             "early_label": rs.EARLY_LABEL},
                   "past": {"kind": "none"},
                   "compare": "No recorded result for this slot.",
                   "method": "early"}
            f3._render_manual_result_block(st, res, "check")
            txt = st.text()
            self.assertIn("early — last closed bars", txt)
            self.assertIn("Net: +87.5 pips", txt)
            self.assertIn("Early read:", txt)
            # Manual PRECHECK result: the TP/SL rule label.
            st2 = _FakeSt()
            res2 = {"slot": SLOT,
                    "precheck": {"status": "OK",
                                 "picks": [{"symbol": "EURUSD",
                                            "direction": "BUY",
                                            "entry_px": 1.09000,
                                            "tp_px": 1.09900,
                                            "sl_px": 1.08700,
                                            "tp_pips": 90.0,
                                            "sl_pips": 30.0,
                                            "entry_line": "ENTRY: "
                                                          "EURUSD-B-"
                                                          "T1.09900,"
                                                          "S1.08700"}],
                                 "second_best": None,
                                 "near_miss": None,
                                 "basis": "assembled"},
                    "past": {"kind": "none"},
                    "precheck_tpsl": {
                        "entry_px": 1.09000, "tp_px": 1.09900,
                        "sl_px": 1.08700,
                        "basis": "precheck_price",
                        "label": rs.PRECHECK_TPSL_LABEL},
                    "compare": "No recorded result for this slot."}
            f3._render_manual_result_block(st2, res2, "precheck")
            txt2 = st2.text()
            self.assertIn(rs.PRECHECK_TPSL_LABEL, txt2)
            self.assertIn("floating net: +7.5 pips", txt2)
            # Live check boxes + second-best carry floating net.
            st3 = _FakeSt()
            disp = pd.DataFrame([{
                "Quick look": "EURUSD-B-T1.09900,S1.08700",
                "Symbol": "EURUSD", "Direction": "BUY",
                "Strategy": "—", "Entry": 1.09000,
                "TP": 1.09900, "SL": 1.08700, "Score": 0.5}])
            f3._render_check_signal_boxes(st3, disp, "19:30",
                                          "cycle94t")
            self.assertIn("floating net: +7.5 pips", st3.text())
            st4 = _FakeSt()
            f3._render_second_best(st4, {
                "symbol": "EURUSD", "direction": "BUY",
                "entry": 1.09000, "sl": 1.08700, "tp": 1.09900,
                "dec": 5})
            self.assertIn("floating net: +7.5 pips", st4.text())
            # Live precheck pick: floating net + entry rule.
            st5 = _FakeSt()
            f3._render_precheck_result(st5, {
                "status": "pick", "check_label": SLOT,
                "symbol": "EURUSD", "direction": "BUY",
                "entry": 1.09000, "tp": 1.09900, "sl": 1.08700,
                "dec": 5, "pct": 60, "grade": "B"})
            txt5 = st5.text()
            self.assertIn("floating net: +7.5 pips", txt5)
            self.assertIn("Entry at check time", txt5)
            self.assertIn("re-calculated at check-time price",
                          txt5)
        finally:
            mp.moved_pips, mp.moved_text = orig_mp, orig_mt

    # ---- check-fix regression: real M5 panel threaded ----
    def test_check_threads_real_m5_panel(self):
        import inspect
        params = inspect.signature(
            sm.evaluate_combined_entries).parameters
        self.assertIn("m5_frames", params)
        params2 = inspect.signature(
            sm._evaluate_and_select_for).parameters
        self.assertIn("m5_frames", params2)

    # ---- freeze-fix regression: background job runs + claims ----
    def test_background_job_still_runs_and_claims(self):
        state = {}
        done = []

        def target(detached):
            done.append(True)
            return {"ok": True}

        key = ca.job_key("manual-check", 12, "test-early-calc")
        ca.ensure_job(state, key=key, target=target)
        deadline = time.time() + 10
        claimed = None
        while time.time() < deadline:
            claimed = ca.claim_result(state, key)
            if claimed is not None:
                break
            time.sleep(0.1)
        self.assertIsNotNone(claimed, "job result was never claimed")
        self.assertEqual((claimed.get("result") or {}).get("ok"), True)
        self.assertTrue(done)
        self.assertFalse(ca.any_job_running())
        ca.mark_claimed(state, key, claimed.get("run_id"))


class AutoLoadTests(unittest.TestCase):
    def test_failed_refresh_does_not_set_done_flag(self):
        import core.auto_load_startup_20261019 as al
        import core.data.multi_symbol_scheduler as mss
        orig_sched = mss.MultiSymbolScheduler

        class _Failing:
            def __init__(self, *a, **k):
                pass

            def run(self, *a, **k):
                raise RuntimeError("boom")

        class _Good:
            def __init__(self, *a, **k):
                pass

            def run(self, *, symbols, timeframe, state=None, **k):
                frame = pd.DataFrame(
                    {"Open": [1.0], "High": [1.0], "Low": [1.0],
                     "Close": [1.0]},
                    index=pd.DatetimeIndex(["2026-12-01 13:00"]))
                return {"results": {s: {"frame": frame}
                                    for s in symbols}}

        def _wait_idle(timeout=15):
            deadline = time.time() + timeout
            while time.time() < deadline:
                if not al._LATEST28_RUNNING:
                    return True
                time.sleep(0.1)
            return False

        try:
            mss.MultiSymbolScheduler = _Failing
            state = {}
            out = al.maybe_refresh_latest_28_async(state)
            self.assertTrue(out.get("attempted"))
            self.assertTrue(_wait_idle(),
                            "latest-28 thread never finished")
            # The done flag must NOT be set after a failure —
            # otherwise first open would never retry.
            self.assertNotIn(al._LATEST28_FLAG, state)
            status = state.get("latest28_status_20261201") or {}
            self.assertIn("error", status)
            # And the next rerun retries instead of staying dead.
            mss.MultiSymbolScheduler = _Good
            out2 = al.maybe_refresh_latest_28_async(state)
            self.assertTrue(out2.get("attempted"),
                            "failed refresh was not retried")
            self.assertTrue(_wait_idle(),
                            "retry thread never finished")
            self.assertIn(al._LATEST28_FLAG, state)
            status2 = state.get("latest28_status_20261201") or {}
            self.assertEqual(status2.get("loaded"), 28)
            self.assertEqual(status2.get("total"), 28)
        finally:
            mss.MultiSymbolScheduler = orig_sched


if __name__ == "__main__":
    unittest.main(verbosity=2)
