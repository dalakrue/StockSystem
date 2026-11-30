"""MT5 live snapshot store + Section 6 data preparation.

The laptop bridge (the user's own MT5 terminal, connected over
Tailscale) publishes a small JSON snapshot of the account's open
positions and recent closed deals to the repo file
``data/mt5_live.json``. This module is the app's side of that
contract:

* ``load_snapshot()`` reads ONLY the local copy — rendering never
  fetches (the section's zero-fetch rule).
* ``ensure_snapshot_async()`` keeps the local copy present and
  reasonably fresh the same way the history save-back restore
  does (user order 2026-11-27): a daemon thread, started once
  per process and re-armed on a slow TTL, pulls the repo copy
  when the local file is missing or its snapshot is stale. The
  render path never waits on it.

The data-preparation functions below are pure (``now`` is a
parameter) so the section's math — time left before the 48 h
exit horizon, window progress, net pips, the weekly report —
is unit-testable offline against a fixture snapshot.

Net pips convention (the system's): net = gross - 2.5 per
position. Never raises into the UI.
"""
from __future__ import annotations

import datetime as _dt
import json as _json
import os as _os
import threading as _threading
from pathlib import Path as _Path

_REPO_REL = "data/mt5_live.json"
_HEARTBEAT_REL = "data/mt5_bridge_heartbeat.json"
_HEARTBEAT_REPO_REL = "data/mt5_bridge_heartbeat.json"
_HEARTBEAT_RAW_URL = ("https://raw.githubusercontent.com/dalakrue/"
                      "StockSystem/main/data/mt5_bridge_heartbeat.json")
# Doo Prime MT5 is a MetaTrader 5 terminal: the process is ALWAYS
# terminal64.exe, whatever the broker. What differs is the install
# path / server name, never the process name. Detection must
# therefore never look for a "Doo Prime" process — it looks for
# terminal64.exe + the broker server string in account_info().
_TERMINAL_PROCESS = "terminal64.exe"
# Common Doo Prime install locations (laptop, Windows). The
# bridge script tries them in order; the first that exists wins.
TERMINAL_PATH_CANDIDATES = [
    r"C:\Program Files\Doo Prime MT5\terminal64.exe",
    r"C:\Program Files (x86)\Doo Prime MT5\terminal64.exe",
    r"C:\Program Files\MetaTrader 5\terminal64.exe",
    r"C:\Program Files (x86)\MetaTrader 5\terminal64.exe",
]
_HEARTBEAT_FRESH_SECONDS = 300.0  # heartbeat older than 5 min = stale
_RAW_URL = ("https://raw.githubusercontent.com/dalakrue/"
            "StockSystem/main/data/mt5_live.json")
_EXIT_HORIZON_HOURS = 48.0
_COST_PIPS = 2.5
_REFETCH_MIN_SECONDS = 300.0        # at most one fetch / 5 min
_STALE_AFTER_SECONDS = 900.0        # refetch if snapshot > 15 min old

_LOCK = _threading.Lock()
_FETCH_STARTED = False
_LAST_FETCH_TS = 0.0


def snapshot_path() -> _Path:
    """Local snapshot location. FOREX_MT5_LIVE_JSON overrides
    it (used by tests)."""
    env = _os.environ.get("FOREX_MT5_LIVE_JSON")
    if env:
        return _Path(env)
    return (_Path(__file__).resolve().parents[2]
            / "data" / "mt5_live.json")


def heartbeat_path() -> _Path:
    """Local bridge-heartbeat location. Written by the laptop
    bridge (mt5_bridge.py) every ~30 s while MT5 is open."""
    env = _os.environ.get("FOREX_MT5_HEARTBEAT_JSON")
    if env:
        return _Path(env)
    return (_Path(__file__).resolve().parents[2]
            / "data" / "mt5_bridge_heartbeat.json")


def load_heartbeat():
    """The bridge heartbeat dict, or None. Local read only.
    Never raises. Shape (written by laptop_bridge/mt5_bridge.py):
    {terminal_open, process, broker, server, account, login,
     terminal_path, symbols_open[], updated_at_utc}."""
    try:
        path = heartbeat_path()
        if not path.is_file() or path.stat().st_size == 0:
            return None
        with open(path, "r", encoding="utf-8") as fh:
            data = _json.load(fh)
        return data if isinstance(data, dict) else None
    except Exception:
        return None


def probe_doo_bridge(bridge_url="", bridge_token="", timeout=8):
    """Live probe of the Doo Bridge HTTP endpoint (the app's
    existing doo_bridge_account_info route): GET ?account=1.
    Returns a status dict, never raises, never blocks the UI
    for more than `timeout` seconds. Call this ONLY from a
    button click (Plan B) or an explicit refresh — never on
    every render; normal auto-detect reads the local
    heartbeat/snapshot files only."""
    out = {"ok": False, "reachable": False, "terminal_open": False,
           "broker": None, "server": None, "account": None,
           "login": None, "positions": 0, "symbols_open": [],
           "error": None, "checked_at_utc": None}
    try:
        import time as _time
        out["checked_at_utc"] = _dt.datetime.now(
            _dt.timezone.utc).isoformat()
        url = str(bridge_url or "").strip()
        if not url:
            out["error"] = "No Doo Bridge URL configured"
            return out
        import urllib.request as _u
        import urllib.parse as _up
        full = url + ("&" if "?" in url else "?") + _up.urlencode(
            {"account": "1"})
        req = _u.Request(full, headers={
            "User-Agent": "StockSystem-MT5-detect",
            **({"Authorization": f"Bearer {bridge_token}"}
               if bridge_token else {})})
        with _u.urlopen(req, timeout=timeout) as resp:
            if int(getattr(resp, "status", 200)) != 200:
                out["error"] = f"Bridge HTTP {resp.status}"
                return out
            data = _json.loads(resp.read().decode("utf-8"))
        if not isinstance(data, dict) or not data.get("ok", False):
            out["error"] = str(data.get("message", data))[:200] \
                if isinstance(data, dict) else "Invalid bridge reply"
            return out
        out["reachable"] = True
        out["terminal_open"] = True  # a live account reply proves
        # MT5 is open AND logged in on the laptop
        acct = data.get("account") or {}
        if isinstance(acct, dict):
            out["account"] = acct.get("login") or acct.get("account")
            out["login"] = out["account"]
            out["broker"] = (acct.get("company") or acct.get("broker")
                             or acct.get("server"))
            out["server"] = acct.get("server")
        pos = data.get("positions") or []
        if isinstance(pos, list):
            out["positions"] = len(pos)
            out["symbols_open"] = sorted({str(r.get("symbol") or "")
                for r in pos if isinstance(r, dict)
                and r.get("symbol")})
        out["ok"] = True
        return out
    except Exception as exc:  # noqa: BLE001 - status, not a crash
        out["error"] = f"{type(exc).__name__}: {exc}"
        return out


def detect_terminal_status(snapshot=None, heartbeat=None, now=None):
    """Auto-detect, file-based only (fast, no network):
    terminal_open = heartbeat says open AND fresh (<5 min), OR
    snapshot is fresh (<15 min). Returns a status dict the
    section renders as one status line. Never raises.

    ROOT CAUSE this fixes: the old section only knew
    'snapshot file exists / does not exist'. Opening MT5 on
    the laptop changes NOTHING on disk until the bridge
    publishes a snapshot — so 'MT5 open' and 'bridge never
    ran' looked identical (both: 'Waiting for the laptop
    bridge'). The heartbeat file separates the two: bridge
    running + MT5 open = heartbeat fresh; bridge not running
    = no heartbeat at all, even if MT5 is open."""
    if now is None:
        now = _dt.datetime.now(_dt.timezone.utc)
    if snapshot is None:
        snapshot = load_snapshot()
    if heartbeat is None:
        heartbeat = load_heartbeat()
    hb_ts = parse_ts((heartbeat or {}).get("updated_at_utc"))
    hb_fresh = bool(hb_ts is not None and hb_ts is not None
                    and (now - hb_ts).total_seconds()
                    < _HEARTBEAT_FRESH_SECONDS)
    snap_ts = parse_ts((snapshot or {}).get("updated_at_utc"))
    snap_fresh = bool(snap_ts is not None
                      and (now - snap_ts).total_seconds()
                      < _STALE_AFTER_SECONDS)
    terminal_open = bool(
        (heartbeat or {}).get("terminal_open") and hb_fresh) \
        or snap_fresh
    broker = ((heartbeat or {}).get("broker")
              or (snapshot or {}).get("broker")
              or (snapshot or {}).get("server"))
    server = ((heartbeat or {}).get("server")
              or (snapshot or {}).get("server"))
    account = ((heartbeat or {}).get("account")
               or (snapshot or {}).get("account"))
    symbols_open = list((heartbeat or {}).get("symbols_open") or [])
    if snapshot:
        symbols_open = sorted(set(symbols_open) | {
            str(r.get("symbol") or "") for r in
            (snapshot.get("open") or [])
            if isinstance(r, dict) and r.get("symbol")})
    return {
        "terminal_open": terminal_open,
        "heartbeat_present": heartbeat is not None,
        "heartbeat_fresh": hb_fresh,
        "heartbeat_age": snapshot_age_text(
            {"updated_at_utc": (heartbeat or {}).get(
                "updated_at_utc")}, now) if heartbeat else "no heartbeat",
        "snapshot_present": snapshot is not None,
        "snapshot_fresh": snap_fresh,
        "snapshot_age": snapshot_age_text(snapshot, now)
        if snapshot else "no snapshot",
        "broker": broker, "server": server, "account": account,
        "symbols_open": symbols_open,
        "process": (heartbeat or {}).get("process")
        or _TERMINAL_PROCESS,
        "terminal_path": (heartbeat or {}).get("terminal_path"),
    }


def watched_ohlc(symbols, timeframe="H1", limit=1):
    """Latest OHLC per symbol from the LOCAL candle store
    (CandleRepository.latest/load) — the Plan B fallback when
    no entry / no open trade is entered. No network. Returns
    {symbol: {open, high, low, close, time} | None}. Never
    raises; a symbol with no local candles returns None
    (shown as '—', never invented)."""
    out = {}
    try:
        from core.data.candle_repository import CandleRepository
        repo = CandleRepository()
    except Exception:
        repo = None
    for sym in dict.fromkeys(str(s or "").upper()
                             for s in (symbols or []) if s):
        row = None
        if repo is not None:
            try:
                row = repo.latest(sym, timeframe)
            except Exception:
                row = None
        out[sym] = row
    return out


def parse_ts(value):
    """ISO timestamp -> aware UTC datetime, or None. Naive
    values are read as UTC. Never raises."""
    try:
        if value is None:
            return None
        if isinstance(value, _dt.datetime):
            ts = value
        else:
            text = str(value).strip()
            if not text:
                return None
            if text.endswith("Z"):
                text = text[:-1] + "+00:00"
            ts = _dt.datetime.fromisoformat(text)
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=_dt.timezone.utc)
        return ts.astimezone(_dt.timezone.utc)
    except Exception:
        return None


def load_snapshot():
    """The local snapshot dict, or None when there is no usable
    local copy. Local read only — no network. Never raises."""
    try:
        path = snapshot_path()
        if not path.is_file() or path.stat().st_size == 0:
            return None
        with open(path, "r", encoding="utf-8") as fh:
            data = _json.load(fh)
        return data if isinstance(data, dict) else None
    except Exception:
        return None


# ----------------------------------------------------------------
# Boot restore / background refresh (github_saveback pattern)
# ----------------------------------------------------------------

def _fetch_repo_bytes(repo_rel=_REPO_REL, raw_url=_RAW_URL):
    """The repo copy of one file, or None. Tries the
    save-back token route first (the Contents API), then the
    public raw URL (the repo is public). Never raises."""
    try:
        from core.data import github_saveback as _gsb
        token = _gsb._secret_token()
        if token:
            raw = _gsb._fetch_bytes(repo_rel, token)
            if raw:
                return raw
    except Exception:
        pass
    try:
        import urllib.request as _u
        req = _u.Request(raw_url, headers={
            "User-Agent": "StockSystem-MT5-restore"})
        with _u.urlopen(req, timeout=20) as resp:
            if int(getattr(resp, "status", 200)) == 200:
                return resp.read()
    except Exception:
        pass
    return None


def _restore_repo_file(raw, local_path, parse):
    """Replace a local file with the fetched repo bytes when
    the fetched copy is newer (or the local one is missing /
    unreadable). Atomic write. Returns True when replaced.
    Never raises."""
    try:
        fresh = _json.loads(raw.decode("utf-8"))
    except Exception:
        return False
    if not isinstance(fresh, dict):
        return False
    local = parse()
    fresh_ts = parse_ts(fresh.get("updated_at_utc"))
    local_ts = parse_ts(
        local.get("updated_at_utc")) if local else None
    if local is not None and fresh_ts is not None \
            and local_ts is not None and fresh_ts <= local_ts:
        return False  # local copy is already at least as new
    path = local_path
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = str(path) + ".restore-tmp"
    with open(tmp, "wb") as fh:
        fh.write(raw)
    _os.replace(tmp, path)
    return True


def _refresh_once():
    """Fetch the repo snapshot (and the EA/bridge heartbeat)
    and replace the local copies when the fetched ones are
    newer (or the local ones are missing / unreadable).
    Atomic writes. Never raises. The heartbeat restore is
    what lets the inside-MT5 EA (StockSystemBridge.mq5)
    make MT5 detectable: the EA uploads both files to the
    repo every 30 s, and the snapshot alone only proves
    freshness — the heartbeat carries broker / account /
    symbols_open for the status line."""
    global _LAST_FETCH_TS
    try:
        import time as _time
        with _LOCK:
            _LAST_FETCH_TS = _time.time()
        raw = _fetch_repo_bytes()
        if raw:
            _restore_repo_file(raw, snapshot_path(),
                               load_snapshot)
        hb_raw = _fetch_repo_bytes(_HEARTBEAT_REPO_REL,
                                   _HEARTBEAT_RAW_URL)
        if hb_raw:
            _restore_repo_file(hb_raw, heartbeat_path(),
                               load_heartbeat)
    except Exception:
        pass


def ensure_snapshot_async(now=None):
    """Start the snapshot restore/refresh on a daemon thread
    when it is due; a no-op otherwise. Due = never fetched this
    process, or the last fetch is older than the refetch floor
    AND (no local copy OR the local snapshot is stale). Render
    code calls this and moves on — it never blocks. Returns
    True iff a thread was started by this call. Never raises."""
    global _FETCH_STARTED
    try:
        import time as _time
        if now is None:
            now = _dt.datetime.now(_dt.timezone.utc)
        with _LOCK:
            if _FETCH_STARTED and (
                    _time.time() - _LAST_FETCH_TS
                    < _REFETCH_MIN_SECONDS):
                return False
            local = load_snapshot()
            due = local is None
            if not due:
                ts = parse_ts(local.get("updated_at_utc"))
                if ts is None or (now - ts).total_seconds() \
                        > _STALE_AFTER_SECONDS:
                    due = True
            if not due and _FETCH_STARTED:
                return False
            _FETCH_STARTED = True
        thread = _threading.Thread(
            target=_refresh_once, daemon=True,
            name="mt5-live-restore")
        thread.start()
        return True
    except Exception:
        return False


# ----------------------------------------------------------------
# Pure data preparation (unit-tested offline)
# ----------------------------------------------------------------

def _num(value, default=None):
    try:
        return float(value)
    except Exception:
        return default


def snapshot_age_text(snapshot, now):
    """'updated 12s ago' / '5m ago' / '2h 05m ago' / '3d ago'
    from the snapshot's own updated_at_utc stamp."""
    ts = parse_ts((snapshot or {}).get("updated_at_utc"))
    if ts is None:
        return "update time unknown"
    secs = max(0.0, (now - ts).total_seconds())
    if secs < 60:
        return f"updated {int(secs)}s ago"
    if secs < 3600:
        return f"updated {int(secs // 60)}m ago"
    if secs < 86400:
        return (f"updated {int(secs // 3600)}h "
                f"{int((secs % 3600) // 60):02d}m ago")
    return f"updated {int(secs // 86400)}d ago"


def open_position_view(pos, now):
    """View model for one open position: the 48 h exit-horizon
    math (elapsed, time left, window progress, overdue) and the
    net-pips figure (gross - 2.5). Pure; never raises."""
    opened = parse_ts(pos.get("opened_at_utc"))
    gross = _num(pos.get("gross_pips"))
    view = {
        "ticket": pos.get("ticket"),
        "symbol": str(pos.get("symbol") or ""),
        "direction": str(pos.get("direction") or "").upper(),
        "volume": _num(pos.get("volume")),
        "entry": _num(pos.get("entry")),
        "current": _num(pos.get("current")),
        "tp": _num(pos.get("tp")),
        "sl": _num(pos.get("sl")),
        "opened_at_utc": opened,
        "gross_pips": gross,
        "net_pips": (gross - _COST_PIPS) if gross is not None
        else None,
        "elapsed_hours": None,
        "remaining_text": "opened time unknown",
        "progress": None,
        "overdue": False,
    }
    if opened is not None:
        elapsed_h = (now - opened).total_seconds() / 3600.0
        view["elapsed_hours"] = elapsed_h
        view["progress"] = max(
            0.0, min(1.0, elapsed_h / _EXIT_HORIZON_HOURS))
        remaining_h = _EXIT_HORIZON_HOURS - elapsed_h
        if remaining_h >= 0:
            total_min = int(remaining_h * 60)
            view["remaining_text"] = (
                f"{total_min // 60}h {total_min % 60:02d}m left")
        else:
            view["overdue"] = True
            over_min = int(-remaining_h * 60)
            view["remaining_text"] = (
                f"over 48h by {over_min // 60}h "
                f"{over_min % 60:02d}m")
    return view


def _closed_view(row):
    gross = _num(row.get("gross_pips"))
    return {
        "ticket": row.get("ticket"),
        "symbol": str(row.get("symbol") or ""),
        "direction": str(row.get("direction") or "").upper(),
        "volume": _num(row.get("volume")),
        "entry": _num(row.get("entry")),
        "exit": _num(row.get("exit")),
        "opened_at_utc": parse_ts(row.get("opened_at_utc")),
        "closed_at_utc": parse_ts(row.get("closed_at_utc")),
        "gross_pips": gross,
        "net_pips": (gross - _COST_PIPS) if gross is not None
        else None,
        "exit_reason": str(row.get("exit_reason") or "OTHER")
        .upper(),
    }


def _totals(views):
    """Count / exit-reason split / gross / net over closed
    views. Reasons outside TP/SL/48H count as MANUAL here only
    when the bridge said MANUAL; OTHER stays OTHER."""
    out = {"count": len(views), "tp": 0, "sl": 0, "h48": 0,
           "manual": 0, "other": 0, "gross": 0.0, "net": 0.0,
           "wins": 0, "losses": 0}
    for v in views:
        reason = v.get("exit_reason") or "OTHER"
        if reason == "TP":
            out["tp"] += 1
        elif reason == "SL":
            out["sl"] += 1
        elif reason == "48H":
            out["h48"] += 1
        elif reason == "MANUAL":
            out["manual"] += 1
        else:
            out["other"] += 1
        gross = v.get("gross_pips")
        if gross is not None:
            out["gross"] += gross
            out["net"] += gross - _COST_PIPS
            if gross > 0:
                out["wins"] += 1
            elif gross < 0:
                out["losses"] += 1
    return out


def closed_today(snapshot, now):
    """(views, totals) for positions closed on ``now``'s UTC
    calendar day."""
    views = []
    for row in (snapshot or {}).get("closed") or []:
        if not isinstance(row, dict):
            continue
        view = _closed_view(row)
        closed = view.get("closed_at_utc")
        if closed is not None and closed.date() == now.date():
            views.append(view)
    views.sort(key=lambda v: v.get("closed_at_utc")
               or now, reverse=True)
    return views, _totals(views)


def weekly_report(snapshot, now):
    """The current week (Mon-Sun, UTC) report MT5 does not
    auto-calculate, from the snapshot's closed list: trades,
    wins/losses, win %, gross/net pips, best/worst trade,
    per-symbol net, per-day net — plus an all-time totals row
    over whatever the snapshot holds. Pure; never raises."""
    monday = (now - _dt.timedelta(days=now.weekday())).replace(
        hour=0, minute=0, second=0, microsecond=0)
    next_monday = monday + _dt.timedelta(days=7)
    week_views, all_views = [], []
    for row in (snapshot or {}).get("closed") or []:
        if not isinstance(row, dict):
            continue
        view = _closed_view(row)
        all_views.append(view)
        closed = view.get("closed_at_utc")
        if closed is not None and monday <= closed < next_monday:
            week_views.append(view)
    totals = _totals(week_views)
    decided = totals["wins"] + totals["losses"]
    best = worst = None
    for v in week_views:
        if v.get("gross_pips") is None:
            continue
        if best is None or v["gross_pips"] > best["gross_pips"]:
            best = v
        if worst is None or v["gross_pips"] < worst["gross_pips"]:
            worst = v
    per_symbol = {}
    for v in week_views:
        slot = per_symbol.setdefault(
            v.get("symbol") or "—",
            {"symbol": v.get("symbol") or "—", "trades": 0,
             "gross": 0.0, "net": 0.0})
        slot["trades"] += 1
        if v.get("gross_pips") is not None:
            slot["gross"] += v["gross_pips"]
            slot["net"] += v["gross_pips"] - _COST_PIPS
    per_day = {}
    for v in week_views:
        closed = v.get("closed_at_utc")
        if closed is None or v.get("gross_pips") is None:
            continue
        day = closed.strftime("%Y-%m-%d")
        per_day[day] = per_day.get(day, 0.0) \
            + v["gross_pips"] - _COST_PIPS
    return {
        "week_start": monday,
        "trades": totals["count"],
        "wins": totals["wins"],
        "losses": totals["losses"],
        "win_pct": (100.0 * totals["wins"] / decided)
        if decided else None,
        "gross": totals["gross"],
        "net": totals["net"],
        "best": best,
        "worst": worst,
        "per_symbol": sorted(
            per_symbol.values(),
            key=lambda s: s["net"], reverse=True),
        "per_day": per_day,
        "all_time": _totals(all_views),
    }
