"""AUTO LIVE REPLAY — last 3 days + 48h exit tracker
(user order 2026-12-09; chart + true hourly refresh,
Dec 10, 5:55 PM).

A dashboard section directly UNDER the REPLAY section.
When the app opens, it automatically runs the REPLAY
precheck calculation for the last 3 days' check times
(only slots whose check time has already passed), shows
every pick with its holding net, and — the point of the
section — for every still-open entry shows HOW MUCH TIME
IS LEFT before the 48h exit, and WHICH DAY + WHICH CHECK
TIME it exits at under the 48h exit strategy. Each open
entry also gets a live replay chart (Close vs its own
Entry/TP/SL — the installed cycle's TP/SL, so 94x shows
SL52/TP156, not a fixed 90/30).

- Auto-runs on open; the result is cached in session
  state and auto-refreshes when it is more than 1 hour
  old (on the next app rerun / interaction), plus a true
  hourly auto-refresh while the app stays open
  (streamlit_autorefresh, guarded — a missing helper is
  a no-op; the 1-hour session cache is what gates
  refetching, so a rerun is cheap).
- A button re-runs it manually if the auto-run failed
  or the user wants it now.
- Uses the month's installed cycle through the REPLAY
  machinery (core.replay_section.replay_slot) — the same
  raw calculation as the REPLAY section, so 2025 and
  2026 dates both work wherever a month system exists.
  Charts reuse the same Twelve M5 frames: one fetch per
  distinct open-entry symbol, at most one per slot;
  settled rows get no chart fetch.
- Display only: never writes any ledger, cycle, memory
  or trade-design file. Never raises: any failure is
  shown in place and the rest of the dashboard is
  untouched.
"""
from __future__ import annotations

import datetime as _dt

import pandas as pd

_REFRESH_SECONDS = 3600  # auto-refresh every hour
_DAYS_BACK = 3           # last 3 days of check times
_MAX_CHART_POINTS = 120  # down-sample chart closes to this


def _now_utc_naive():
    return pd.Timestamp(_dt.datetime.now(_dt.timezone.utc)).tz_localize(None)


def _last_days_with_slots(slots_for_date, today, n=_DAYS_BACK):
    """Up to n most recent dates (today first) that have
    check slots."""
    out = []
    d = today
    for _ in range(21):  # scan back at most 3 weeks
        if len(out) >= n:
            break
        try:
            slots = slots_for_date(d)
        except Exception:
            slots = []
        if slots:
            out.append((d, slots))
        d = d - _dt.timedelta(days=1)
    return out


def _exit_slot_label(slots_for_date, deadline):
    """The day + check-time label at which a 48h exit
    falls: the first check slot at or after the deadline,
    scanning forward up to 7 days. '' when none found."""
    d = deadline.date()
    for _ in range(8):
        try:
            slots = slots_for_date(d)
        except Exception:
            slots = []
        for ts, label in slots:
            if pd.Timestamp(ts) >= deadline:
                return f"{d:%a %Y-%m-%d} · {label}"
        d = d + _dt.timedelta(days=1)
    return ""


def _fmt_left(delta):
    secs = int(delta.total_seconds())
    if secs <= 0:
        return "EXIT DUE"
    h, rem = divmod(secs, 3600)
    m = rem // 60
    if h >= 24:
        return f"{h // 24}d {h % 24}h {m}m left"
    return f"{h}h {m}m left"


def _left_now(row, now=None):
    """Countdown recomputed at render (Dec 15 sync fix):
    the cached row 'left' can be up to 1 hour old, so
    table, countdown block and reminder must all derive
    time-left from slot_ts + 48h at render, never cache."""
    try:
        slot_ts = row.get("slot_ts")
        if slot_ts is None:
            return row.get("left", "")
        if not str(row.get("state", "")).startswith("OPEN"):
            return row.get("left", "")
        return _fmt_left(pd.Timestamp(slot_ts)
                         + pd.Timedelta(hours=48)
                         - (now or _now_utc_naive()))
    except Exception:
        return row.get("left", "")


def _opens_soonest_first(rows):
    """Open rows sorted by entry slot ascending, so the
    first row is EXIT FIRST (soonest 48h exit). Rows are
    collected newest-day-first, so unsorted opens[0] was
    the NEWEST entry, not the soonest exit (Dec 15 fix)."""
    opens = [r for r in (rows or [])
             if str(r.get("state", "")).startswith("OPEN")]
    opens.sort(key=lambda r: (r.get("slot_ts") is None,
                              r.get("slot_ts")))
    return opens


def _build_chart(frame, slot_ts, entry_px, tp_px, sl_px):
    """Close vs Entry/TP/SL chart frame for one entry, or
    None. Closes from 2h before entry through the latest
    bar (the 2h run-up keeps the chart drawn when the
    entry itself is only minutes old), down-sampled to at
    most _MAX_CHART_POINTS points. Never raises."""
    try:
        if frame is None or not len(frame):
            return None
        start = pd.Timestamp(slot_ts) - pd.Timedelta(hours=2)
        post = frame.sort_index().loc[start:]["Close"]
        if post is None or len(post) < 2:
            return None
        if len(post) > _MAX_CHART_POINTS:
            step = (len(post) + _MAX_CHART_POINTS - 1) \
                // _MAX_CHART_POINTS
            post = post.iloc[::step]
        return pd.DataFrame({
            "Close": post.astype(float),
            "Entry": float(entry_px),
            "TP": float(tp_px),
            "SL": float(sl_px),
        })
    except Exception:
        return None


def _attach_charts(rows, state, now):
    """Fetch one M5 frame per distinct OPEN-entry symbol
    and attach a Close-vs-Entry/TP/SL chart to each open
    row. Settled / NO SIGNAL rows get no fetch and no
    chart. Never raises; a failed fetch leaves the row's
    chart as None and the table still renders."""
    try:
        opens = [r for r in rows
                 if str(r.get("state", "")).startswith("OPEN")
                 and r.get("entry_px") is not None]
        if not opens:
            return
        from core.replay_section import (
            _twelve_frames as _tf, _twelve_pool as _tp)
        try:
            pool = _tp(state if state is not None else {})
        except Exception:
            pool = None
        if pool is None:
            return
        frames: dict = {}
        for r in opens:
            sym = r.get("symbol")
            if not sym or sym in frames:
                continue
            try:
                errors: list = []
                got = _tf(pool, [sym], "M5", now, errors)
                frames[sym] = (got.get(sym)
                               if isinstance(got, dict) else None)
            except Exception:
                frames[sym] = None
        for r in opens:
            r["chart"] = _build_chart(
                frames.get(r.get("symbol")), r.get("slot_ts"),
                r.get("entry_px"), r.get("tp_px"), r.get("sl_px"))
    except Exception:
        return


def _warm_shared_m5(state, symbols, now):
    """Pre-fetch one shared M5 frame per symbol ending at
    `now` into the replay module's shared-frame cache
    (GAP 1 speed fix, Dec 10), so the slot loop's per-slot
    fetches become truncations instead of 9 x 28 fresh
    Twelve calls. Parallel, 4 workers — the Twelve key
    pool is RLock-guarded and built for parallel workers,
    and 28 calls sit well under the 13-key x 8/min pool.
    Never raises; a failed warm just means the slot loop
    fetches as before. Returns the frames dict."""
    frames: dict = {}
    try:
        from core.replay_section import (
            _twelve_frame as _tf1, _twelve_pool as _tp)
        pool = _tp(state if state is not None else {})
        if pool is None or not symbols:
            return frames
        errors: list = []

        def _one(sym):
            try:
                return sym, _tf1(pool, sym, "M5", now, errors)
            except Exception:
                return sym, None

        try:
            import concurrent.futures as _cf
            with _cf.ThreadPoolExecutor(max_workers=4) as _ex:
                for sym, frame in _ex.map(_one, list(symbols)):
                    if frame is not None:
                        frames[sym] = frame
        except Exception:
            # Threading unavailable — sequential fallback
            # (same calls, slower).
            for sym in symbols:
                try:
                    frame = _tf1(pool, sym, "M5", now, errors)
                except Exception:
                    frame = None
                if frame is not None:
                    frames[sym] = frame
        try:
            from core.data.store_loaded_ohlc import (
                store_loaded_ohlc_async)
            store_loaded_ohlc_async(
                frames, "M5", source_status="LOADED_TWELVE",
                run_id="replay_twelve_load")
        except Exception:
            pass
    except Exception:
        pass
    return frames


def _row_from_pick(d, label, slot_ts, pick, net, now,
                   slots_for_date):
    """One tracker row from a pick dict + its net dict
    (signal_net output). Shared by the installed replay
    path, so it shows the
    same table shape."""
    nstatus = (net or {}).get("status", "")
    deadline = slot_ts + pd.Timedelta(hours=48)
    if nstatus in ("settled_tp", "settled_sl"):
        state_txt = ("SETTLED — TP hit" if nstatus == "settled_tp"
                     else "SETTLED — SL hit")
        left, exit_lbl = "", ""
    elif nstatus == "settled_cap":
        state_txt = "SETTLED — 48h cap exit"
        left = ""
        exit_lbl = _exit_slot_label(slots_for_date, deadline)
    elif nstatus == "floating":
        state_txt = "OPEN — holding"
        left = _fmt_left(deadline - now)
        exit_lbl = _exit_slot_label(slots_for_date, deadline)
    else:
        state_txt = "OPEN — no price yet"
        left = _fmt_left(deadline - now)
        exit_lbl = _exit_slot_label(slots_for_date, deadline)
    return {
        "date": str(d), "check": label,
        "entry": (f"{pick.get('symbol')} {pick.get('direction')} @ "
                  f"{float(pick.get('entry_px') or 0):.5f}"),
        "tp": f"{float(pick.get('tp_px') or 0):.5f}",
        "sl": f"{float(pick.get('sl_px') or 0):.5f}",
        "state": state_txt,
        "net": (net or {}).get("net_pips"),
        "left": left, "exit": exit_lbl,
        "symbol": pick.get("symbol"),
        "direction": pick.get("direction"),
        "entry_px": (float(pick["entry_px"])
                     if pick.get("entry_px") is not None else None),
        "tp_px": (float(pick["tp_px"])
                  if pick.get("tp_px") is not None else None),
        "sl_px": (float(pick["sl_px"])
                  if pick.get("sl_px") is not None else None),
        "slot_ts": slot_ts,
        "chart": None}


def _collect_rows(state):
    """Run the replay precheck for the last 3 days'
    passed slots and build the tracker rows. Returns
    (rows, errors, basis). Never raises."""
    from core.replay_section import replay_slot, slots_for_date
    rows, errors = [], []
    now = _now_utc_naive()
    today = now.date()
    days = _last_days_with_slots(slots_for_date, today)
    passed = []
    for d, slots in days:
        _ps = [(ts, lbl) for ts, lbl in slots
               if pd.Timestamp(ts) <= now]
        if _ps:
            passed.append((d, _ps))
    # GAP 1 (Dec 10): warm the shared M5 cache once with
    # one frame per symbol ending at `now` — the slot
    # loop's 9 x 28 fetches then become truncations.
    # Symbols come from the window's month modules (the
    # 28-symbol universe); a failure here is not fatal —
    # the loop below fetches as before. December scores
    # the broker20 only (replay_precheck, Liam Dec 14),
    # so warming the other 8 symbols would burn Twelve
    # calls the slot loop never reads (fix Dec 16).
    _DEC_BROKER20 = {
        "AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD",
        "CHFJPY", "EURAUD", "EURCAD", "EURCHF", "EURGBP",
        "EURJPY", "EURNZD", "EURUSD", "GBPJPY", "GBPUSD",
        "NZDCAD", "NZDUSD", "USDCAD", "USDCHF", "USDJPY"}
    try:
        from core.replay_section import _month_module as _mm
        _syms: set = set()
        for _d, _slots in days:
            try:
                _system, _mod = _mm(int(_d.month))
                _month_syms = set(
                    getattr(_mod, "SYMBOLS", []) or [])
                if int(_d.month) == 12:
                    _month_syms &= _DEC_BROKER20
                _syms.update(_month_syms)
            except Exception:
                continue
        if _syms:
            _warm_shared_m5(state, sorted(_syms), now)
    except Exception:
        pass
    # APP INDEPENDENT (Liam Dec 13, 11:45 PM): holdings
    # are calculated by the app itself from its own
    # installed cycles/memory via replay_slot below.
    # No publisher/canonical feed is read here.
    for d, slots in passed:
        for ts, label in slots:
            slot_ts = pd.Timestamp(ts)
            try:
                res = replay_slot(d, ts, state=state)
                side = res.get("precheck") or {}
            except Exception as exc:
                errors.append(f"{d} {label}: "
                              f"{type(exc).__name__}: {exc}")
                continue
            status = side.get("status")
            picks = side.get("picks") or []
            if status == "DATA ERROR":
                errors.append(f"{d} {label}: DATA ERROR — "
                              f"{side.get('missing', '')}")
                rows.append({
                    "date": str(d), "check": label,
                    "entry": "DATA ERROR", "tp": "", "sl": "",
                    "state": "DATA ERROR", "net": None,
                    "left": "", "exit": "", "chart": None,
                    "slot_ts": slot_ts})
                continue
            if not picks:
                rows.append({
                    "date": str(d), "check": label,
                    "entry": "NO SIGNAL", "tp": "", "sl": "",
                    "state": "—", "net": None,
                    "left": "", "exit": "", "chart": None})
                continue
            p = picks[0]
            rows.append(_row_from_pick(
                d, label, slot_ts, p, p.get("net") or {}, now,
                slots_for_date))
    rows.sort(key=lambda r: (r.get("slot_ts") is None,
                             r.get("slot_ts")))
    _attach_charts(rows, state, now)
    return rows, errors, "installed cycles (app own)"


def _run_and_store(st):
    rows, errors, basis = _collect_rows(st.session_state)
    st.session_state["auto_replay"] = {
        "ran_at": _now_utc_naive(),
        "rows": rows, "errors": errors, "basis": basis}
    return rows, errors


def render_auto_replay_section(st):
    """Auto Live Replay — directly under REPLAY
    (user order 2026-12-09; chart + hourly refresh
    Dec 10, 5:55 PM)."""
    st.markdown(
        "<div style='border-top:8px solid #0e9594;margin:22px 0 8px 0;'></div>"
        "<div style='background:#0e9594;color:#fff;border-radius:10px;"
        "padding:10px 14px;font-size:20px;font-weight:800;'>"
        "🟢 AUTO LIVE REPLAY — last 3 days · 48h exit tracker</div>"
        "<div style='font-size:14px;margin:6px 2px;'>"
        "Runs by itself when the app opens: the precheck "
        "signal of the last 3 days' check times, each "
        "entry's holding net, how much time is left "
        "before its 48h exit, and the day + check time "
        "it exits. Open entries also get a live replay "
        "chart (Close vs Entry/TP/SL). Refreshes every "
        "hour while the app is open.</div>",
        unsafe_allow_html=True)
    # True hourly auto-refresh while the app stays open
    # (guarded: a missing helper is a no-op; the 1-hour
    # session cache below is what gates refetching, so a
    # rerun is cheap).
    try:
        from streamlit_autorefresh import (
            st_autorefresh as _auto_refresh)
        _auto_refresh(interval=3600 * 1000,
                      key="auto_replay_hourly_refresh")
    except Exception:
        pass
    cache = st.session_state.get("auto_replay")
    stale = True
    if cache and cache.get("ran_at") is not None:
        age = (_now_utc_naive() - cache["ran_at"]).total_seconds()
        stale = age > _REFRESH_SECONDS
    if st.button("▶ Run auto replay now", key="auto_replay_run"):
        stale = True
        cache = None
    if stale or not cache:
        try:
            with st.spinner("Auto live replay — calculating the "
                            "last 3 days' check times…"):
                rows, errors = _run_and_store(st)
                # _run_and_store just wrote the cache — re-read
                # it, or the "Last run" caption below (and its
                # Holdings basis) would never show on first open
                # (FIX Dec 10: the local `cache` was still the
                # pre-run None).
                cache = st.session_state.get("auto_replay")
        except Exception as exc:
            # Fail visibly, never silently and never with a
            # crash: the button above stays on screen, so one
            # click retries the run.
            st.error(f"Auto replay failed to run: "
                     f"{type(exc).__name__}: {exc} — tap "
                     f"“▶ Run auto replay now” to retry.")
            return
    else:
        rows, errors = cache["rows"], cache["errors"]
    if cache and cache.get("ran_at") is not None:
        _ran_ygn = cache["ran_at"] + pd.Timedelta(hours=6, minutes=30)
        st.caption(f"Last run: {_ran_ygn:%a %Y-%m-%d %-I:%M %p} Yangon"
                   " · auto-refresh after 1 hour, or use the button."
                   " · charts: open entries only."
                   f" · Holdings: {cache.get('basis') or 'installed cycles'}.")
    for e in errors:
        st.error(f"Auto replay: {e}")
    if not rows:
        st.caption("No check times in the last 3 days.")
        return
    total = sum(r["net"] for r in rows if r.get("net") is not None)
    opens = sum(1 for r in rows if str(r["state"]).startswith("OPEN"))
    st.markdown(f"**Total holding net: {total:+.1f} pips**"
                f" · {opens} entr{'y' if opens == 1 else 'ies'} still open")
    # Countdown reminder first: the thing Liam looks at
    # when a check time arrives — one line per open entry.
    open_rows = _opens_soonest_first(rows)
    if open_rows:
        lines = []
        for r in open_rows:
            tail = (f" — exits <b>{r['exit']}</b>"
                    if r.get("exit") else "")
            lines.append(
                f"⏳ <b>{r.get('symbol')} {r.get('direction')}</b>"
                f" — <b>{_left_now(r)}</b>{tail}")
        st.markdown(
            "<div style='background:rgba(14,149,148,.08);"
            "border:1px solid rgba(14,149,148,.35);"
            "border-radius:10px;padding:10px 12px;"
            "margin:6px 0;font-size:15px;line-height:1.9;'>"
            + "<br>".join(lines) + "</div>",
            unsafe_allow_html=True)
    table = [{
        "Date": r["date"], "Check time": r["check"],
        "Entry": r["entry"], "TP": r["tp"], "SL": r["sl"],
        "State": r["state"],
        "Net (pips)": ("" if r["net"] is None else f"{r['net']:+.1f}"),
        "Time left for 48h": _left_now(r),
        "Exits at (day · check time)": r["exit"],
    } for r in rows]
    st.dataframe(table, use_container_width=True, hide_index=True)
    # Live replay chart per open entry (Close vs its own
    # Entry/TP/SL — the installed cycle's levels).
    for r in rows:
        chart = r.get("chart")
        if chart is None:
            continue
        try:
            st.markdown(
                f"**{r['entry']}** — {r['date']} {r['check']} · "
                f"TP {r['tp']} · SL {r['sl']} · {r['state']}")
            st.line_chart(chart, height=180)
        except Exception:
            continue
    # 48H EXIT REMINDER directly under the live replay
    # table/charts (Liam Dec 14, 11:22 PM; Dec 15 sync fix:
    # live countdown, EXIT FIRST soonest-first, Yangon
    # AM/PM last-run, DATA ERROR slot row kept), same rows.
    render_48h_exit_reminder(st, rows)


def render_48h_exit_reminder(st, rows):
    """48H EXIT REMINDER sub-section directly under AUTO
    LIVE REPLAY (Liam Dec 14, 11:22 PM): every still-open
    entry from the last 3 days' precheck check times,
    soonest 48h exit first, with entry, TP/SL, holding
    net, exact countdown left (recomputed at render),
    and the day + check time it exits. Reads the rows
    already calculated above -- no extra fetch, so it is
    fast and always in sync with the table/charts.
    Hourly refresh comes from the section's autorefresh +
    1-hour cache; the button is the manual fallback if
    the auto run failed. Never raises."""
    try:
        st.markdown(
            "<div style='background:#b45309;color:#fff;"
            "border-radius:10px;padding:10px 14px;"
            "font-size:18px;font-weight:800;margin-top:14px;'>"
            "⏰ 48H EXIT REMINDER — when to exit each entry</div>"
            "<div style='font-size:14px;margin:6px 2px;'>"
            "Auto-checked on open from the last 3 days' "
            "precheck check times. Look only at the "
            "remaining time: EXIT DUE = exit now. "
            "Refreshes every hour while the app is open.</div>",
            unsafe_allow_html=True)
        if st.button("▶ Refresh 48h exit reminder now",
                     key="exit_reminder_refresh"):
            st.session_state.pop("auto_replay", None)
            st.rerun()
        now = _now_utc_naive()
        opens = _opens_soonest_first(rows)
        if not opens:
            st.caption("No open entries — nothing to exit.")
            return
        for i, r in enumerate(opens):
            slot_ts = r.get("slot_ts")
            left = _left_now(r, now)
            tag = "EXIT FIRST" if i == 0 else "STILL OPEN"
            net = r.get("net")
            net_txt = (f" · net {net:+.1f} pips"
                       if net is not None else "")
            st.markdown(
                f"⏳ **{tag}: {r.get('symbol')} "
                f"{r.get('direction')}** @ "
                f"{float(r.get('entry_px') or 0):.5f} · "
                f"TP {r.get('tp')} · SL {r.get('sl')}{net_txt} · "
                f"entered {r.get('date')} {r.get('check')} · "
                f"**{left}** — exits **{r.get('exit')}**")
    except Exception:
        pass


def render_live_exit_countdown(st):
    """Compact dashboard-live block shown TOGETHER with the
    precheck signal (Liam Dec 14, 5:13 PM): EXIT FIRST +
    STILL OPEN -- each open entry's symbol, 48h exit day +
    check time, and countdown time left. Reads the AUTO LIVE
    cache only (no fetch, no recompute); if the cache is not
    loaded yet it says so plainly. Never raises."""
    try:
        cache = st.session_state.get("auto_replay") or {}
        rows = cache.get("rows") or []
        opens = _opens_soonest_first(rows)
        st.markdown("**🟢 Dashboard live — 48h exit countdown**")
        if not rows:
            st.caption("Live holdings not loaded yet — they load "
                       "with AUTO LIVE REPLAY below on open; "
                       "this countdown then shows here together "
                       "with the precheck signal.")
            return
        if not opens:
            st.caption("No open entries — nothing exits in 48h.")
            return
        # EXIT FIRST: soonest 48h exit first (sorted by
        # entry slot; countdown recomputed at render).
        first, rest = opens[0], opens[1:]
        st.markdown(
            f"⏳ **EXIT FIRST: {first.get('symbol')} "
            f"{first.get('direction')}** — {_left_now(first)} "
            f"— exits {first.get('exit')}")
        for r in rest:
            st.markdown(
                f"⏳ STILL OPEN: {r.get('symbol')} "
                f"{r.get('direction')} — {_left_now(r)} "
                f"— exits {r.get('exit')}")
    except Exception:
        pass
