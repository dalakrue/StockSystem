#!/usr/bin/env python3
"""REPLAY PROOF for cycle94u: step the app module's _Form through
every December weekday slot 2020-2025 (11:00 UTC) on the Twelve
basis (dec_twelve/data/*.npz, the programme's own store) and compare
the delivered picks field-by-field against the programme walk of
s191_c10 (programme_picks.json)."""
import sys, os, json, datetime as dt
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.expanduser('~/workspace/ss_fix'))
import core.cycle94u_best as M

DATA = os.path.expanduser('~/workspace/dec_twelve/data')
frames, bars = {}, {}
for sym in M.SYMBOLS:
    z = np.load(os.path.join(DATA, f"{sym}.npz"))
    ts, o, h, l, c = z["m15_ts"], z["m15_o"], z["m15_h"], z["m15_l"], z["m15_c"]
    frames[sym] = pd.DataFrame({
        "datetime": pd.to_datetime(ts, unit="s", utc=True),
        "Open": o, "High": h, "Low": l, "Close": c})
    bars[sym] = (ts, o, h, l, c)

slots = []
for y in range(2020, 2026):
    d = dt.date(y, 12, 1)
    while d.month == 12:
        if d.weekday() < 5:
            slots.append(dt.datetime(y, 12, d.day, 11, tzinfo=dt.timezone.utc))
        d += dt.timedelta(days=1)
print("slots:", len(slots))

tmp = os.path.expanduser('~/workspace/ss_fix/install_94u_20261204/replay_state.json')
if os.path.exists(tmp): os.remove(tmp)
form = M._Form(path=tmp)
for chk in slots:
    form.step({}, chk, frames, (), None)
form._settle(bars)
form.save()
delivered = form.delivered
print("delivered picks:", len(delivered))

prog = json.load(open(os.path.expanduser(
    '~/workspace/ss_fix/install_94u_20261204/programme_picks.json')))
# master entry prices for the programme rows
sys.path.insert(0, os.path.expanduser('~/workspace/dec_twelve/precheck70'))
import harness as H
entry_of = {}
for i in range(H.N):
    entry_of[(int(H.T[i]), str(H.SYM[i]), int(H.SIDE[i]))] = float(H.ENTRY[i])

def key_app(r):
    T = int(pd.Timestamp(r["entry_time"]).timestamp())
    return (T, r["symbol"], 1 if r["direction"] == "BUY" else -1)
app = {key_app(r): r for r in delivered}
mism = []
if len(app) != len(prog):
    mism.append(f"count: app {len(app)} vs programme {len(prog)}")
for p in prog:
    k = (p["T"], p["sym"], p["side"])
    r = app.get(k)
    if r is None:
        mism.append(f"MISSING pick {k}"); continue
    if abs(r["entry_px"] - entry_of[k]) > 1e-9:
        mism.append(f"{k} entry_px app {r['entry_px']} vs master {entry_of[k]}")
    if r["tp_pips"] != p["tp"] or r["sl_pips"] != p["sl"]:
        mism.append(f"{k} tp/sl app {r['tp_pips']}/{r['sl_pips']} vs {p['tp']}/{p['sl']}")
    ex = int(pd.Timestamp(r["exit_time"]).timestamp())
    if ex != p["exit"]:
        mism.append(f"{k} exit app {ex} vs programme {p['exit']}")
    if r.get("net_pips") is None or abs(r["net_pips"] - p["net"]) > 0.011:
        mism.append(f"{k} net app {r.get('net_pips')} vs programme {p['net']}")
    if abs(r["score"] - p["score"]) > 1e-9:
        mism.append(f"{k} score app {r['score']} vs programme {p['score']}")
extra = set(app) - {(p["T"], p["sym"], p["side"]) for p in prog}
for k in sorted(extra):
    mism.append(f"EXTRA pick {k}")
print("MISMATCHES:", len(mism))
for m in mism[:30]: print(" ", m)
disc = sum(1 for p in prog if p["date"][:4] in ("2020","2021","2022"))
print(f"programme DISC {disc} UNSEEN {len(prog)-disc}; app delivered {len(delivered)}")
print("PROOF:", "PASS 131/131" if not mism and len(delivered) == len(prog) else "FAIL")
