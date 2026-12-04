#!/usr/bin/env python3
"""Build the Dec 2026 main memories of the two new cycle94v
sub-cycles (data/walk_ledgers_new8/cycle94w.json and
cycle94x.json): step each sub-cycle's December 2026 season slots
that have occurred (Dec 1-3, at 13:00 / 14:00 UTC) in order,
frames built from the Twelve M5 pull (~/workspace/twelve_m5_pull/
csv) aggregated M5->M15. Cross-check first: the same aggregation
over Dec 2021 must reproduce the programme store's M15 bars
exactly. The 17:30 ledger (cycle94u.json) already exists and is
carried over untouched.
"""
import sys, os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
import core.cycle94w_best as MW
import core.cycle94x_best as MX

PULL = os.path.expanduser('~/workspace/twelve_m5_pull/csv')


def load_m5(sym, months):
    parts = []
    for mo in months:
        f = os.path.join(PULL, f"{sym}_{mo}.csv")
        if os.path.exists(f):
            parts.append(pd.read_csv(f))
    df = pd.concat(parts, ignore_index=True)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    return df.sort_values("timestamp").drop_duplicates("timestamp")


def to_m15(df):
    df = df.set_index("timestamp")
    g = df.resample("15min", origin="start_day")
    m15 = pd.DataFrame({"Open": g["open"].first(), "High": g["high"].max(),
                        "Low": g["low"].min(), "Close": g["close"].last()})
    return m15.dropna().reset_index().rename(
        columns={"timestamp": "datetime"})


# --- cross-check aggregation vs programme store (EURUSD, Dec 2021) ---
df = load_m5("EURUSD", ["2021-11", "2021-12"])
m15 = to_m15(df)
z = np.load(os.path.expanduser('~/workspace/dec_twelve/data/EURUSD.npz'))
ref = pd.DataFrame({"datetime": pd.to_datetime(z["m15_ts"], unit="s",
                                               utc=True),
                    "Open": z["m15_o"], "High": z["m15_h"],
                    "Low": z["m15_l"], "Close": z["m15_c"]})
lo = pd.Timestamp("2021-12-01", tz="UTC")
hi = pd.Timestamp("2022-01-01", tz="UTC")
a = m15[(m15["datetime"] >= lo) & (m15["datetime"] < hi)].reset_index(drop=True)
b = ref[(ref["datetime"] >= lo) & (ref["datetime"] < hi)].reset_index(drop=True)
same = len(a) == len(b) and all(
    np.allclose(a[col], b[col], atol=0, rtol=0)
    for col in ("Open", "High", "Low", "Close")) \
    and (a["datetime"] == b["datetime"]).all()
print("M5->M15 aggregation vs programme store (EURUSD Dec 2021):",
      "EXACT" if same else f"DIFFERS a={len(a)} b={len(b)}")
if not same:
    sys.exit(1)

# --- build the season frames (Oct/Nov 2026 lookback + Dec 2026) ---
frames, bars = {}, {}
for sym in MW.SYMBOLS:
    df = load_m5(sym, ["2026-10", "2026-11", "2026-12"])
    m15 = to_m15(df)
    frames[sym] = m15
    bars[sym] = MW._bars_from_frame(m15)
print("season frames built; EURUSD last bar:", frames["EURUSD"]["datetime"].iloc[-1])

for M, hour in ((MW, 13), (MX, 14)):
    path = os.path.join(
        REPO, "data", "walk_ledgers_new8", f"{M.SYSTEM_NAME}.json")
    if os.path.exists(path):
        os.remove(path)
    form = M._Form(path=path)
    for day in (1, 2, 3):
        chk = pd.Timestamp(f"2026-12-{day:02d} {hour:02d}:00:00",
                           tz="UTC")
        out = form.step({}, chk, frames, (), None)
        print(M.SYSTEM_NAME, "step", chk, "->",
              [(r["symbol"], r["direction"], r["entry_px"]) for r in out])
    form._settle(bars)
    form.save()
    print(M.SYSTEM_NAME, "processed:", form.processed)
    for r in form.delivered:
        print("  delivered:", r["check"], r["symbol"], r["direction"],
              r["entry_px"], "score", round(r["score"], 4),
              "net", r.get("net_pips"), "exit", r["exit_time"])
    print("  open_until:", {k: (v if v < 2 ** 40 else "LOCKED")
                             for k, v in form.open_until.items()})
