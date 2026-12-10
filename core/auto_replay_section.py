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


def _collect_rows(state):
    """Run the replay precheck for the last 3 days'
    passed slots and build the tracker rows. Returns
    (rows, errors). Never raises."""
    from core.replay_section import replay_slot, slots_for_date
    rows, errors = [], []
    now = _now_utc_naive()
    today = now.date()
    for d, slots in _last_days_with_slots(slots_for_date, today):
        for ts, label in slots:
            slot_ts = pd.Timestamp(ts)
            if slot_ts > now:
                continue  # check time has not arrived yet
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
                continue
            if not picks:
                rows.append({
                    "date": str(d), "check": label,
                    "entry": "NO SIGNAL", "tp": "", "sl": "",
                    "state": "—", "net": None,
                    "left": "", "exit": "", "chart": None})
                continue
            p = picks[0]
            net = p.get("net") or {}
            nstatus = net.get("status", "")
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
            rows.append({
                "date": str(d), "check": label,
                "entry": (f"{p.get('symbol')} {p.get('direction')} @ "
                          f"{float(p.get('entry_px') or 0):.5f}"),
                "tp": f"{float(p.get('tp_px') or 0):.5f}",
                "sl": f"{float(p.get('sl_px') or 0):.5f}",
                "state": state_txt,
                "net": net.get("net_pips"),
                "left": left, "exit": exit_lbl,
                "symbol": p.get("symbol"),
                "direction": p.get("direction"),
                "entry_px": (float(p["entry_px"])
                             if p.get("entry_px") is not None else None),
                "tp_px": (float(p["tp_px"])
                          if p.get("tp_px") is not None else None),
                "sl_px": (float(p["sl_px"])
                          if p.get("sl_px") is not None else None),
                "slot_ts": slot_ts,
                "chart": None})
    _attach_charts(rows, state, now)
    return rows, errors


def _run_and_store(st):
    rows, errors = _collect_rows(st.session_state)
    st.session_state["auto_replay"] = {
        "ran_at": _now_utc_naive(),
        "rows": rows, "errors": errors}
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
        st.caption(f"Last run: {cache['ran_at']:%Y-%m-%d %H:%M} UTC"
                   " · auto-refresh after 1 hour, or use the button."
                   " · charts: open entries only.")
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
    open_rows = [r for r in rows
                 if str(r.get("state", "")).startswith("OPEN")
                 and r.get("left")]
    if open_rows:
        lines = []
        for r in open_rows:
            tail = (f" — exits <b>{r['exit']}</b>"
                    if r.get("exit") else "")
            lines.append(
                f"⏳ <b>{r.get('symbol')} {r.get('direction')}</b>"
                f" — <b>{r['left']}</b>{tail}")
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
        "Time left for 48h": r["left"],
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
