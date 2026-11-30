"""mt5_bridge.py — laptop bridge for the StockSystem MT5 LIVE section.

Run on the laptop (Windows) via run_laptop.bat. Loop, every
--interval seconds (default 30):
  1. MetaTrader5.initialize(path=<terminal64.exe>) — Doo Prime MT5
     is a normal MT5 terminal: process terminal64.exe, server
     e.g. DooPrime-Live. No special "Doo Prime process" exists.
  2. account_info() + positions_get() + symbols_get() (opened
     symbols = symbols with positions, plus all selected symbols).
  3. Write data/mt5_live.json (snapshot the app reads) and
     data/mt5_bridge_heartbeat.json (terminal_open / broker /
     server / account / symbols_open / updated_at_utc) — the
     heartbeat is what makes "MT5 open" detectable even when
     there are no open trades.
  4. If GITHUB_TOKEN + GITHUB_REPO (dalakrue/StockSystem) are set,
     upload data/mt5_live.json to the repo via the Contents API
     (same route as core/data/github_saveback.py); otherwise just
     write the local files and print a reminder to copy them to
     the repo (or set the env vars).

Usage:
  python mt5_bridge.py --terminal "C:\\Program Files\\Doo Prime MT5\\terminal64.exe"
  python mt5_bridge.py --probe   # one-shot: print terminal status, exit
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import sys
import time

SNAPSHOT_REL = os.path.join("data", "mt5_live.json")
HEARTBEAT_REL = os.path.join("data", "mt5_bridge_heartbeat.json")


def _utc_now():
    return _dt.datetime.now(_dt.timezone.utc)


def _read_mt5(terminal_path=None):
    """Return (info_dict, positions, symbols_open) or raise."""
    import MetaTrader5 as mt5

    ok = mt5.initialize(path=terminal_path) if terminal_path else mt5.initialize()
    if not ok:
        raise RuntimeError(f"MT5 initialize failed: {mt5.last_error()}")
    try:
        info = mt5.account_info()
        if info is None:
            raise RuntimeError("MT5 account_info() is None — is MT5 logged in?")
        account = info._asdict()
        positions = []
        for pos in mt5.positions_get() or []:
            try:
                positions.append(pos._asdict())
            except Exception:
                pass
        symbols_open = sorted({str(p.get("symbol") or "") for p in positions if p.get("symbol")})
        return account, positions, symbols_open
    finally:
        mt5.shutdown()


def _snapshot(account, positions, symbols_open):
    now = _utc_now()
    open_rows = []
    for p in positions:
        open_rows.append({
            "ticket": p.get("ticket"),
            "symbol": p.get("symbol"),
            "direction": "BUY" if p.get("type") == 0 else "SELL",
            "volume": p.get("volume"),
            "entry": p.get("price_open"),
            "current": p.get("price_current"),
            "tp": p.get("tp"),
            "sl": p.get("sl"),
            "opened_at_utc": _dt.datetime.fromtimestamp(
                p["time"], tz=_dt.timezone.utc).isoformat() if p.get("time") else None,
            "gross_pips": None,  # app computes from entry/current
        })
    return {
        "account": account.get("login"),
        "broker": account.get("company"),
        "server": account.get("server"),
        "balance": account.get("balance"),
        "equity": account.get("equity"),
        "open": open_rows,
        "closed": [],
        "updated_at_utc": now.isoformat(),
    }


def _heartbeat(account, symbols_open, terminal_path, terminal_open=True):
    return {
        "terminal_open": bool(terminal_open),
        "process": "terminal64.exe",
        "broker": account.get("company"),
        "server": account.get("server"),
        "account": account.get("login"),
        "login": account.get("login"),
        "terminal_path": terminal_path,
        "symbols_open": symbols_open,
        "updated_at_utc": _utc_now().isoformat(),
    }


def _upload_to_github(local_path, repo_rel):
    token = os.environ.get("GITHUB_TOKEN", "")
    repo = os.environ.get("GITHUB_REPO", "dalakrue/StockSystem")
    if not token:
        return False, "GITHUB_TOKEN not set — local file only"
    import base64
    import urllib.request
    with open(local_path, "rb") as fh:
        content = base64.b64encode(fh.read()).decode()
    url = f"https://api.github.com/repos/{repo}/contents/{repo_rel}"
    sha = None
    try:
        req = urllib.request.Request(url, headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "StockSystem-MT5-bridge"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            sha = json.loads(resp.read()).get("sha")
    except Exception:
        sha = None
    body = json.dumps({"message": "MT5 live snapshot (bridge)",
                       "content": content, **({"sha": sha} if sha else {})}).encode()
    req = urllib.request.Request(url, data=body, method="PUT", headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "StockSystem-MT5-bridge",
        "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.status in (200, 201), f"HTTP {resp.status}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--terminal", default=None)
    ap.add_argument("--interval", type=int, default=30)
    ap.add_argument("--outdir", default=".")
    ap.add_argument("--probe", action="store_true")
    args = ap.parse_args()
    try:
        account, positions, symbols_open = _read_mt5(args.terminal)
    except Exception as exc:
        print(f"[bridge] MT5 NOT detected: {exc}", file=sys.stderr)
        hb = {"terminal_open": False, "process": "terminal64.exe",
              "broker": None, "server": None, "account": None,
              "terminal_path": args.terminal, "symbols_open": [],
              "updated_at_utc": _utc_now().isoformat(),
              "error": str(exc)}
        os.makedirs(os.path.dirname(os.path.join(args.outdir, HEARTBEAT_REL)) or ".", exist_ok=True)
        with open(os.path.join(args.outdir, HEARTBEAT_REL), "w") as fh:
            json.dump(hb, fh, indent=1)
        return 1 if args.probe else 0
    print(f"[bridge] MT5 OPEN — {account.get('company')} "
          f"server={account.get('server')} login={account.get('login')} "
          f"positions={len(positions)} symbols={symbols_open}")
    if args.probe:
        return 0
    snap_path = os.path.join(args.outdir, SNAPSHOT_REL)
    hb_path = os.path.join(args.outdir, HEARTBEAT_REL)
    os.makedirs(os.path.dirname(snap_path), exist_ok=True)
    while True:
        try:
            account, positions, symbols_open = _read_mt5(args.terminal)
            snap = _snapshot(account, positions, symbols_open)
            hb = _heartbeat(account, symbols_open, args.terminal)
            with open(snap_path, "w") as fh:
                json.dump(snap, fh, indent=1)
            with open(hb_path, "w") as fh:
                json.dump(hb, fh, indent=1)
            ok, msg = _upload_to_github(snap_path, SNAPSHOT_REL.replace(os.sep, "/"))
            print(f"[{_utc_now().isoformat()}] snapshot written, "
                  f"positions={len(positions)}, github={msg}")
        except Exception as exc:
            print(f"[bridge] error: {exc}", file=sys.stderr)
        time.sleep(max(10, args.interval))


if __name__ == "__main__":
    raise SystemExit(main())
