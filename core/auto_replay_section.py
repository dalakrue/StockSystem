"""AUTO LIVE REPLAY — last 3 days + 48h exit tracker
(user order 2026-12-09).

A dashboard section directly UNDER the REPLAY section.
When the app opens, it automatically runs the REPLAY
precheck calculation for the last 3 days' check times
(only slots whose check time has already passed), shows
every pick with its holding net, and — the point of the
section — for every still-open entry shows HOW MUCH TIME
IS LEFT before the 48h exit, and WHICH DAY + WHICH CHECK
TIME it exits at under the 48h exit strategy.

- Auto-runs on open; the result is cached in session
  state and auto-refreshes when it is more than 1 hour
  old (on the next app rerun / interaction).
- A button re-runs it manually if the auto-run failed
  or the user wants it now.
- Uses the month's installed cycle through the REPLAY
  machinery (core.replay_section.replay_slot) — the same
  raw calculation as the REPLAY section, so 2025 and
  2026 dates both work wherever a month system exists.
- Never raises: any failure is shown in place and the
  rest of the dashboard is untouched.
"""
from __future__ import annotations

import datetime as _dt

import pandas as pd

_REFRESH_SECONDS = 3600  # auto-refresh every hour
_DAYS_BACK = 3           # last 3 days of check times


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
                    "left": "", "exit": ""})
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
                "left": left, "exit": exit_lbl})
    return rows, errors


def _run_and_store(st):
    rows, errors = _collect_rows(st.session_state)
    st.session_state["auto_replay"] = {
        "ran_at": _now_utc_naive(),
        "rows": rows, "errors": errors}
    return rows, errors


def render_auto_replay_section(st):
    """Auto Live Replay — directly under REPLAY
    (user order 2026-12-09)."""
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
        "it exits. Refreshes every hour while the app "
        "is open.</div>",
        unsafe_allow_html=True)
    cache = st.session_state.get("auto_replay")
    stale = True
    if cache and cache.get("ran_at") is not None:
        age = (_now_utc_naive() - cache["ran_at"]).total_seconds()
        stale = age > _REFRESH_SECONDS
    if st.button("▶ Run auto replay now", key="auto_replay_run"):
        stale = True
        cache = None
    if stale or not cache:
        with st.spinner("Auto live replay — calculating the "
                        "last 3 days' check times…"):
            rows, errors = _run_and_store(st)
    else:
        rows, errors = cache["rows"], cache["errors"]
    if cache and cache.get("ran_at") is not None:
        st.caption(f"Last run: {cache['ran_at']:%Y-%m-%d %H:%M} UTC"
                   " · auto-refresh after 1 hour, or use the button.")
    for e in errors:
        st.error(f"Auto replay: {e}")
    if not rows:
        st.caption("No check times in the last 3 days.")
        return
    total = sum(r["net"] for r in rows if r.get("net") is not None)
    opens = sum(1 for r in rows if str(r["state"]).startswith("OPEN"))
    st.markdown(f"**Total holding net: {total:+.1f} pips**"
                f" · {opens} entr{'y' if opens == 1 else 'ies'} still open")
    table = [{
        "Date": r["date"], "Check time": r["check"],
        "Entry": r["entry"], "TP": r["tp"], "SL": r["sl"],
        "State": r["state"],
        "Net (pips)": ("" if r["net"] is None else f"{r['net']:+.1f}"),
        "Time left for 48h": r["left"],
        "Exits at (day · check time)": r["exit"],
    } for r in rows]
    st.dataframe(table, use_container_width=True, hide_index=True)
