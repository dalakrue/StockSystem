"""Shared signal bus + display helpers — app fix Dec 1, 2026.

ONE signal source for Section 1 (REAL CHECK), Section 2
(REAL PRECHECK) and Section 3 (REPLAY / TEST).

Problem fixed: Replay published only ``replay_result`` while
Sections 1/2 used different loaders, different gates and a
stateful cycle module (``processed`` slots), so Replay could
show a signal while Sections 1/2 showed nothing. Every
section now reads/writes the same dict:

    st.session_state["shared_signal_20261201"] = {
        "date": "2026-12-01", "slot": "17:30 MMT",
        "kind": "check" | "precheck",
        "pick":   {"symbol","direction","entry_px","tp_px","sl_px"},
        "second_best": {...} | None,
        "status": "SIGNAL" | "NO SIGNAL" | "DATA ERROR",
        "source": "replay" | "live" | "manual",
    }

Rules honoured: M5 only (M15 = 3xM5, H1 = 12xM5), 15-key
pool via core.replay_section, 28 symbols, no XAUUSD,
TP 90 / SL 30 pips, precheck rule (Dec 1: calc check-11m,
entry AT CHECK TIME — not check-1m; TP/SL re-calculated at
the check-time price), entries/day never reduced. No live
Twelve calls in this module — it only formats and
publishes what the caller already calculated.
No key values anywhere in this file.
"""
from __future__ import annotations

import datetime as _dt
import html as _html
import json as _json
import os as _os

SHARED_SIGNAL_KEY = "shared_signal_20261201"
LAUNCH_REQUEST_REL = "data/mt5_launch_request.json"

BUY = "#16a34a"
SELL = "#dc2626"
BLUE = "#2563eb"


def publish_signal(state, kind, side, slot, date, source):
    """Publish one calculated side to the shared bus.

    ``side`` is a replay_section side dict (picks,
    second_best, status). Never raises; a bad side still
    publishes a DATA ERROR record so Sections 1/2 show
    the failure instead of going blank.
    """
    try:
        picks = (side or {}).get("picks") or []
        pick = picks[0] if picks else None
        second = (side or {}).get("second_best")
        status = str((side or {}).get("status") or "")
        if pick:
            status = "SIGNAL"
        elif status not in ("DATA ERROR", "NO SIGNAL"):
            status = "NO SIGNAL"
        state[SHARED_SIGNAL_KEY] = {
            "date": str(date), "slot": str(slot), "kind": kind,
            "pick": pick, "second_best": second,
            "status": status, "source": source,
        }
        return state[SHARED_SIGNAL_KEY]
    except Exception:
        try:
            state[SHARED_SIGNAL_KEY] = {
                "date": str(date), "slot": str(slot),
                "kind": kind, "pick": None,
                "second_best": None, "status": "DATA ERROR",
                "source": source,
            }
        except Exception:
            pass
        return None


def get_shared_signal(state):
    try:
        return state.get(SHARED_SIGNAL_KEY) or None
    except Exception:
        return None


def _fmt_px(value):
    try:
        return f"{float(value):.5f}"
    except Exception:
        return "—"


def _pick_dict(pick):
    if not pick:
        return None
    return {
        "symbol": str(pick.get("symbol") or "—"),
        "direction": str(pick.get("direction") or ""),
        "entry": _fmt_px(pick.get("entry_px")),
        "tp": _fmt_px(pick.get("tp_px")),
        "sl": _fmt_px(pick.get("sl_px")),
    }


def big_signal_card_html(pick, second_best=None, title="SIGNAL"):
    """BIG coloured signal card: symbol+side 30px, entry
    32px, TP green / SL red 20px. HTML only — st.metric
    has no colour control."""
    p = _pick_dict(pick)
    if not p:
        return (
            "<div style='border:2px solid #64748b;border-radius:"
            "12px;padding:14px;font-size:20px;font-weight:800;"
            f"color:#64748b;'>{_html.escape(title)} — "
            "NO SIGNAL</div>")
    colour = BUY if p["direction"] == "BUY" else SELL
    second = _pick_dict(second_best) if second_best else None
    second_html = ""
    if second:
        s_colour = BUY if second["direction"] == "BUY" else SELL
        second_html = (
            "<div style='font-size:17px;margin-top:8px;'>"
            "Second-best: "
            f"<b style='color:{s_colour};'>{_html.escape(second['symbol'])} "
            f"{_html.escape(second['direction'])}</b> @ "
            f"<b>{second['entry']}</b> · "
            f"<span style='color:{BUY};'>TP {second['tp']}</span> · "
            f"<span style='color:{SELL};'>SL {second['sl']}</span>"
            "</div>")
    return (
        "<div style='border:3px solid " + colour + ";border-radius:"
        "12px;padding:14px 16px;margin:8px 0;'>"
        f"<div style='font-size:13px;color:#64748b;font-weight:700;'>"
        f"{_html.escape(title)}</div>"
        f"<div style='font-size:30px;font-weight:800;color:{colour};'>"
        f"{_html.escape(p['symbol'])} { _html.escape(p['direction'])}</div>"
        f"<div style='font-size:32px;font-weight:800;'>"
        f"Entry {p['entry']}</div>"
        "<div style='font-size:20px;font-weight:700;'>"
        f"<span style='color:{BUY};'>TP {p['tp']} (+90)</span>"
        " &nbsp;·&nbsp; "
        f"<span style='color:{SELL};'>SL {p['sl']} (−30)</span>"
        "</div>" + second_html + "</div>")


def trade_design_compare_html(pick, second_best=None,
                              past=None, settled_rows=None):
    """Trade-design comparison table (not only memory
    compare): current design vs best-symbol vs
    entry-condition-gated, for THIS slot, TODAY.

    ``settled_rows``: optional settled picks
    (symbol, direction, net) from stored Twelve memory;
    when absent the table still shows the entry-condition
    rows with the design columns, marked unmeasured.
    """
    p = _pick_dict(pick)
    rows = []
    if p:
        rows.append(("Current design (panel pick)",
                     p["symbol"], p["direction"], p["entry"],
                     p["tp"], p["sl"], "meets entry condition"))
    if second_best:
        s = _pick_dict(second_best)
        rows.append(("Second-best as main entry",
                     s["symbol"], s["direction"], s["entry"],
                     s["tp"], s["sl"], "meets entry condition"))
    if past and past.get("kind") == "pick":
        rows.append(("Recorded at the time (memory)",
                     str(past.get("symbol") or "—"),
                     str(past.get("direction") or "—"),
                     _fmt_px(past.get("entry_px")),
                     "—", "—", "recorded pick"))
    # Best symbol by settled net, from stored memory only.
    best = None
    if settled_rows:
        totals = {}
        for r in settled_rows:
            try:
                sym = str(r.get("symbol") or "")
                net = float(r.get("net") or 0.0)
                n, w, s = totals.get(sym, (0, 0, 0.0))
                totals[sym] = (n + 1, w + (1 if net > 0 else 0),
                               s + net)
            except Exception:
                continue
        if totals:
            best = max(totals.items(),
                       key=lambda kv: kv[1][2])
    if best:
        sym, (n, w, net) = best
        win = (100.0 * w / n) if n else 0.0
        rows.append((f"Best symbol (stored memory, {n} picks, "
                     f"{win:.0f}% win, net {net:+.1f})",
                     sym, "—", "—", "—", "—",
                     "best by settled net"))
    if not rows:
        return ("<div style='font-size:14px;color:#64748b;'>"
                "No design to compare for this slot yet.</div>")
    head = ("<tr><th>Design</th><th>Symbol</th><th>Side</th>"
            "<th>Entry</th><th>TP</th><th>SL</th>"
            "<th>Entry condition</th></tr>")
    body = "".join(
        "<tr>" + "".join(
            f"<td>{_html.escape(str(c))}</td>" for c in r
        ) + "</tr>" for r in rows)
    return (
        "<table style='width:100%;border-collapse:collapse;"
        "font-size:14px;'><thead>" + head + "</thead><tbody>"
        + body + "</tbody></table>")


def history_table_html(rows):
    """Previous work as a TABLE (persistent, Git-backed
    source files — not session-only). ``rows``: dicts with
    date/time, kind, symbol, direction, entry, net."""
    if not rows:
        return ("<div style='font-size:14px;color:#64748b;'>"
                "No history rows yet — history appears here "
                "after the first saved calculation.</div>")
    head = ("<tr><th>Date / time</th><th>Kind</th><th>Symbol</th>"
            "<th>Side</th><th>Entry</th><th>Net pips</th></tr>")
    body = ""
    for r in rows[:200]:
        net = r.get("net")
        net_txt = f"{float(net):+.1f}" if net is not None \
            else "—"
        try:
            net_txt = f"{float(net):+.1f}"
        except Exception:
            net_txt = "—"
        body += "<tr>" + "".join(
            f"<td>{_html.escape(str(r.get(k) or '—'))}</td>"
            for k in ("when", "kind", "symbol", "direction",
                      "entry")) + \
            f"<td>{net_txt}</td></tr>"
    return (
        "<table style='width:100%;border-collapse:collapse;"
        "font-size:14px;'><thead>" + head + "</thead><tbody>"
        + body + "</tbody></table>")


def load_history_rows(root=None):
    """Read history from the Git-backed local files
    (restored on boot by github_saveback): eval-history
    SQLite + precheck day log. Read-only, never raises."""
    rows = []
    try:
        base = _os.path.join(root or _os.getcwd(), "data")
        log_path = _os.path.join(base, "precheck_day_log.json")
        if _os.path.exists(log_path):
            with open(log_path, "r", encoding="utf-8") as fh:
                data = _json.load(fh)
            entries = data if isinstance(data, list) \
                else data.get("rows") or data.get("entries") or []
            for e in entries[-200:]:
                if not isinstance(e, dict):
                    continue
                pick = e.get("pick") or {}
                rows.append({
                    "when": str(e.get("date") or e.get("when")
                                or ""),
                    "kind": "PRECHECK",
                    "symbol": str(pick.get("symbol") or
                                  e.get("symbol") or "—"),
                    "direction": str(pick.get("direction") or
                                     e.get("direction") or ""),
                    "entry": _fmt_px(pick.get("entry_px")),
                    "net": None,
                })
    except Exception:
        pass
    try:
        import sqlite3 as _sq
        base = _os.path.join(root or _os.getcwd(), "data")
        db = _os.path.join(base, "signal_eval_history.sqlite3")
        if _os.path.exists(db):
            con = _sq.connect(f"file:{db}?mode=ro", uri=True)
            try:
                cur = con.execute(
                    "SELECT name FROM sqlite_master "
                    "WHERE type='table'")
                tables = {r[0] for r in cur.fetchall()}
                table = next((t for t in tables
                              if "eval" in t or "history" in t),
                             None)
                if table:
                    cols = [r[1] for r in con.execute(
                        f"PRAGMA table_info({table})")]
                    sel = ", ".join(
                        c for c in ("date", "slot", "symbol",
                                    "direction", "entry_px",
                                    "net", "kind", "sysid")
                        if c in cols)
                    if sel:
                        for r in con.execute(
                                f"SELECT {sel} FROM {table} "
                                "ORDER BY rowid DESC LIMIT 200"):
                            d = dict(zip(sel.split(", "), r))
                            rows.append({
                                "when": str(d.get("date") or "") +
                                        " " + str(d.get("slot") or ""),
                                "kind": str(d.get("kind") or
                                            d.get("sysid") or "CHECK"),
                                "symbol": str(d.get("symbol") or "—"),
                                "direction": str(d.get("direction") or ""),
                                "entry": _fmt_px(d.get("entry_px")),
                                "net": d.get("net"),
                            })
            finally:
                con.close()
    except Exception:
        pass
    return rows


def request_doo_prime_launch(state, bridge_url="", bridge_token=""):
    """CONNECT button action: FORCE-open Doo Prime MT5
    (terminal64.exe) on the laptop.

    Streamlit Cloud cannot run a laptop exe, so the
    button signals the laptop two ways (best effort,
    never raises):
    1. If a Doo Bridge URL is configured, POST /launch
       to it (guarded by the bridge token) — the bridge
       runs ``start terminal64.exe`` only if no
       terminal64.exe is running.
    2. Always also write data/mt5_launch_request.json
       and push it via github_saveback, so the
       autostarted bridge loop can act on a fresh
       request even when the bridge server is down.
    Returns (ok, message). No credentials in the file.
    """
    import time as _time
    req = {"action": "launch_doo_prime_mt5",
           "process": "terminal64.exe",
           "requested_at_utc": _dt.datetime.now(
               _dt.timezone.utc).isoformat(),
           "requested_at_unix": _time.time()}
    pushed = False
    try:
        from core.data import github_saveback as _gs
        pushed = bool(_gs.saveback_new_bytes(
            _json.dumps(req, indent=2).encode("utf-8"),
            LAUNCH_REQUEST_REL))
    except Exception:
        pushed = False
    try:
        local = _os.path.join(_os.getcwd(), LAUNCH_REQUEST_REL)
        _os.makedirs(_os.path.dirname(local), exist_ok=True)
        with open(local, "w", encoding="utf-8") as fh:
            _json.dump(req, fh, indent=2)
    except Exception:
        pass
    if bridge_url:
        try:
            import urllib.request as _ur
            url = bridge_url.rstrip("/") + "/launch"
            payload = _json.dumps(
                {"token": bridge_token}).encode("utf-8")
            rq = _ur.Request(url, data=payload, method="POST",
                             headers={"Content-Type":
                                      "application/json"})
            with _ur.urlopen(rq, timeout=10) as resp:
                if 200 <= resp.status < 300:
                    return True, ("Connect sent to Doo Bridge — "
                                  "Doo Prime MT5 is opening on "
                                  "the laptop.")
        except Exception as exc:
            return pushed, ("Bridge launch failed "
                            f"({type(exc).__name__}); Git flag "
                            "written — the bridge loop will act "
                            "on it." if pushed else
                            "Bridge launch failed and no Git "
                            "token — set [github_saveback] token "
                            "in Secrets.")
    if pushed:
        return True, ("Connect request pushed to GitHub — the "
                      "laptop bridge will force-open Doo Prime "
                      "MT5 (terminal64.exe) on its next poll.")
    return False, ("Connect request saved locally only — no "
                   "GitHub save-back token, so the laptop "
                   "cannot see it. Set [github_saveback] token "
                   "in Streamlit Secrets.")


def latest_28_status_html(loaded, total=28, as_of=""):
    """Small status chip for the first-open auto-load."""
    colour = BUY if loaded >= total else "#d97706"
    return (
        "<div style='display:inline-block;padding:4px 12px;"
        "border-radius:999px;background:" + colour + ";color:#fff;"
        "font-size:13px;font-weight:700;'>"
        f"Latest data: {loaded}/{total} symbols"
        + (f" · as of { _html.escape(as_of)}" if as_of else "")
        + "</div>")
