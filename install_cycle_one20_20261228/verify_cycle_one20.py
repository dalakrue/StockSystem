#!/usr/bin/env python3
"""Light verification for the cycle_one20 app adapter package.

Staging layout assumed: <root>/core/{cycle_one20_best.py,
onecycle_20sym.py, cycle_one20_package.json,
cycle_one20_context.b64} and this script in
<root>/install_cycle_one20_20261228/. No Twelve credits, no live
app. Ledger writes go to temp files only.

Checks:
1. py_compile staged modules; package JSON loads; b64 decode
   sha256 == source npz sha256 (constant + package field).
2. Synthetic frames: 20 sym x >=700 weekday M5 bars -> 2 rows
   1 BUY + 1 SELL, TP141/SL47, hour/weekend/short gates,
   idempotent same-check repeat.
3. December 2026 replay through the adapter: stored Twelve M5
   (replay2026/data_dec npz + hunt50/data_dec26_m5 csv, csv wins,
   weekend UTC excluded -- same loading as
   replay_dec2026_cycle_one20.py) -> 28 picks 1-18 Dec must match
   LIVE_REPLAY_DEC2026_CYCLE_ONE20.md exactly (symbol, direction,
   entry price). Frames are sliced to the last 2000 bars before
   each check + the check bar (adapter uses last 600 + entry bar;
   slicing changes nothing it consumes).
"""
import base64
import csv
import datetime as dt
import hashlib
import json
import os
import py_compile
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
SRC_NPZ_SHA = ("d6d71f8d04c4da80506c0e94583d5f0b901b4946ac16"
               "f359537764c95fd4d96f")
FAIL = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name +
          (f" -- {detail}" if detail else ""))
    if not ok:
        FAIL.append(name)


# ---------------------------------------------------------- 1. static
for mod in ("core/cycle_one20_best.py", "core/onecycle_20sym.py"):
    try:
        py_compile.compile(os.path.join(ROOT, mod), doraise=True)
        check(f"py_compile {mod}", True)
    except Exception as e:
        check(f"py_compile {mod}", False, repr(e))

pkg = json.load(open(os.path.join(
    ROOT, "core/cycle_one20_package.json")))
check("package json loads", pkg["name"] == "cycle_one20"
      and len(pkg["month_context"]) == 12
      and pkg["tp"] == 141.0 and pkg["sl"] == 47.0)
raw = base64.b64decode(open(os.path.join(
    ROOT, "core/cycle_one20_context.b64"), "rb").read())
sha = hashlib.sha256(raw).hexdigest()
check("b64 decode sha256 == source npz", sha == SRC_NPZ_SHA, sha)
check("package context sha matches", pkg.get(
    "context_npz_sha256") == SRC_NPZ_SHA)

os.environ["CYCLE_ONE20_LEDGER_PATH"] = os.path.join(
    tempfile.mkdtemp(), "cycle_one20_synth.json")
from core import cycle_one20_best as A  # noqa: E402
check("adapter constants", A.SYSTEM_NAME == "cycle_one20"
      and A.CHECK_HOURS_UTC == (11,) and A.TP_PIPS == 141.0
      and A.SL_PIPS == 47.0 and A.MAX_HOLD_HOURS == 48
      and len(A.SYMBOLS) == 20)

# ---------------------------------------------------------- 2. synthetic
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

rng = np.random.default_rng(20261228)
check_dt = dt.datetime(2026, 12, 1, 11, tzinfo=dt.timezone.utc)
# 800 weekday M5 bar starts ending 10:55 on check day, + check bar
starts, t = [], check_dt
while len(starts) < 801:
    if t.weekday() < 5:
        starts.append(t)
    t -= dt.timedelta(minutes=5)
starts = starts[::-1]
frames = {}
for i, sym in enumerate(A.SYMBOLS):
    base = 150.0 if sym.endswith("JPY") else 1.0 + i * 0.01
    step = base * 0.0004
    c = base + np.cumsum(rng.normal(0, step, len(starts)))
    o = np.concatenate([[base], c[:-1]])
    h = np.maximum(o, c) + abs(rng.normal(0, step, len(starts)))
    l = np.minimum(o, c) - abs(rng.normal(0, step, len(starts)))
    if i % 2 == 0:   # DataFrame form
        frames[sym] = pd.DataFrame(
            {"datetime": starts, "Open": o, "High": h,
             "Low": l, "Close": c})
    else:            # tuple form (ts, o, h, l, c)
        frames[sym] = (starts, o, h, l, c)

rows = A.panel_entries(frames, check_dt)
check("synthetic 2 rows 1BUY+1SELL", len(rows) == 2
      and sorted(rows["direction"]) == ["BUY", "SELL"],
      str(rows[["symbol", "direction", "score"]].values.tolist())
      if len(rows) else "empty")
check("synthetic TP/SL/system/exact",
      len(rows) == 2 and (rows["tp_pips"] == 141.0).all()
      and (rows["sl_pips"] == 47.0).all()
      and (rows["system"] == "cycle_one20").all()
      and rows["entry_exact"].all()
      and (rows["pat_agree_source"] == "bank").all())
again = A.panel_entries(frames, check_dt)
check("idempotent same check",
      again[["symbol", "direction", "entry_px"]].values.tolist()
      == rows[["symbol", "direction", "entry_px"]].values.tolist())
check("hour gate 12:00 empty", len(A.panel_entries(
    frames, check_dt + dt.timedelta(hours=1))) == 0)
check("weekend gate empty", len(A.panel_entries(
    frames, dt.datetime(2026, 12, 5, 11,
                        tzinfo=dt.timezone.utc))) == 0)
short = {s: (f.iloc[-100:] if hasattr(f, "iloc")
             else tuple(x[-100:] for x in f))
         for s, f in frames.items()}
check("short history empty (no guessed pick)", len(
    A.panel_entries(short, dt.datetime(
        2026, 12, 2, 11, tzinfo=dt.timezone.utc))) == 0)
check("ledger written", os.path.exists(
    os.environ["CYCLE_ONE20_LEDGER_PATH"]))

# ---------------------------------------------------------- 3. replay
EXPECTED = [
    ("2026-12-01", "NZDUSD", "BUY", 0.54414),
    ("2026-12-01", "EURGBP", "SELL", 0.83484),
    ("2026-12-02", "EURGBP", "BUY", 0.83380),
    ("2026-12-02", "USDJPY", "SELL", 161.354),
    ("2026-12-03", "EURCHF", "BUY", 0.91945),
    ("2026-12-03", "NZDCAD", "SELL", 0.77167),
    ("2026-12-04", "NZDCAD", "BUY", 0.76646),
    ("2026-12-04", "USDCHF", "SELL", 0.85410),
    ("2026-12-07", "GBPJPY", "BUY", 208.405),
    ("2026-12-07", "EURGBP", "SELL", 0.83608),
    ("2026-12-08", "EURGBP", "BUY", 0.83453),
    ("2026-12-08", "NZDUSD", "SELL", 0.54039),
    ("2026-12-09", "USDCHF", "BUY", 0.85551),
    ("2026-12-09", "EURCAD", "SELL", 1.54958),
    ("2026-12-10", "NZDUSD", "BUY", 0.54149),
    ("2026-12-10", "AUDCHF", "SELL", 0.56536),
    ("2026-12-11", "AUDCHF", "BUY", 0.56007),
    ("2026-12-11", "EURGBP", "SELL", 0.83599),
    ("2026-12-14", "AUDCAD", "BUY", 0.93519),
    ("2026-12-14", "USDJPY", "SELL", 161.977),
    ("2026-12-15", "AUDNZD", "BUY", 1.20413),
    ("2026-12-15", "NZDCAD", "SELL", 0.77216),
    ("2026-12-16", "EURUSD", "BUY", 1.07100),
    ("2026-12-16", "USDCHF", "SELL", 0.87132),
    ("2026-12-17", "USDCHF", "BUY", 0.86883),
    ("2026-12-17", "AUDCAD", "SELL", 0.92803),
    ("2026-12-18", "EURGBP", "BUY", 0.83754),
    ("2026-12-18", "EURUSD", "SELL", 1.07178),
]


def load_bars():
    bars = {}
    for s in A.SYMBOLS:
        z = np.load(os.path.expanduser(
            f"~/workspace/dec_twelve/replay2026/data_dec/{s}.npz"))
        d = {int(t): (o, h, l, c) for t, o, h, l, c in zip(
            z["m5_ts"], z["m5_o"], z["m5_h"], z["m5_l"], z["m5_c"])}
        p = os.path.expanduser(
            f"~/workspace/dec_twelve/hunt50/data_dec26_m5/{s}_m5.csv")
        with open(p) as f:
            for r in csv.DictReader(f):
                tt = dt.datetime.strptime(
                    r["timestamp"], "%Y-%m-%d %H:%M:%S").replace(
                    tzinfo=dt.timezone.utc)
                d[int(tt.timestamp())] = (
                    float(r["open"]), float(r["high"]),
                    float(r["low"]), float(r["close"]))
        ts = np.array(sorted(d))
        ts = ts[((ts // 86400) + 3) % 7 < 5]
        arr = np.array([d[t] for t in ts])
        bars[s] = dict(ts=ts, o=arr[:, 0], h=arr[:, 1],
                       l=arr[:, 2], c=arr[:, 3],
                       pos={int(t): i for i, t in enumerate(ts)})
    return bars


os.environ["CYCLE_ONE20_LEDGER_PATH"] = os.path.join(
    tempfile.mkdtemp(), "cycle_one20_replay.json")
bars = load_bars()
got = []
day = dt.date(2026, 12, 1)
while day <= dt.date(2026, 12, 18):
    if day.weekday() < 5:
        cdt = dt.datetime(day.year, day.month, day.day, 11,
                          tzinfo=dt.timezone.utc)
        T = int(cdt.timestamp())
        fr = {}
        for s in A.SYMBOLS:
            i = bars[s]["pos"][T]
            lo = max(0, i - 2000)
            fr[s] = (bars[s]["ts"][lo:i + 1], bars[s]["o"][lo:i + 1],
                     bars[s]["h"][lo:i + 1], bars[s]["l"][lo:i + 1],
                     bars[s]["c"][lo:i + 1])
        rows = A.panel_entries(fr, cdt)
        for _, r in rows.iterrows():
            nd = 3 if r["symbol"].endswith("JPY") else 5
            got.append((day.isoformat(), r["symbol"],
                        r["direction"], round(float(r["entry_px"]),
                                               nd)))
    day += dt.timedelta(days=1)

exp = [(d, s, dr, round(e, 5)) for d, s, dr, e in EXPECTED]
check("Dec2026 replay through adapter 28/28 picks+entries",
      got == exp, f"got {len(got)} picks")
if got != exp:
    for g, e in zip(got, exp):
        if g != e:
            print("  mismatch got", g, "expected", e)
check("first check day 2026-12-01 NZDUSD BUY / EURGBP SELL",
      got[:2] == exp[:2], str(got[:2]))

print("RESULT:", "ALL PASS" if not FAIL else f"FAILURES {FAIL}")
sys.exit(1 if FAIL else 0)
