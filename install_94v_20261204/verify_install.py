#!/usr/bin/env python3
"""Local verification of the cycle94v combined December install:
registry, per-slot routing through the app's own entry point,
ledger byte-stability, replay-section slot offers + recorded
past + runner-up routing, active check hours."""
import sys, os, hashlib, datetime as dt
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

import core.signal_mode as sm
import core.cycle94v_best as V
import core.cycle94w_best as W
import core.cycle94x_best as X
import core.replay_section as RS

LED = os.path.join(REPO, "data", "walk_ledgers_new8")


def digest(name):
    with open(os.path.join(LED, name), "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


before = {n: digest(n) for n in
          ("cycle94u.json", "cycle94w.json", "cycle94x.json")}

print("MONTH_SYSTEMS[12]:", sm.MONTH_SYSTEMS[12])
print("month_combined_info(12):", sm.month_combined_info(12))
assert sm.MONTH_SYSTEMS[12] == "cycle94v"

sm.set_active_system("cycle94v")
print("active_check_hours (94v active):", sm.active_check_hours())
assert sm.active_check_hours() == (11, 13, 14)

# --- routing through the app's own entry point, Dec 3 2026 ---
expect = {11: ("EURCHF", "SELL", 0.91943),
          13: ("AUDCHF", "BUY", 0.56094),
          14: ("USDJPY", "BUY", 160.43137)}
for hour, (sym, side, px) in expect.items():
    chk = dt.datetime(2026, 12, 3, hour, tzinfo=dt.timezone.utc)
    entries, src = sm.evaluate_combined_entries(12, {}, chk,
                                                open_symbols=())
    assert src == "BEST" and len(entries) == 1, (hour, entries)
    r = entries.iloc[0]
    print(f"Dec 3 {hour:02d}:00 -> {r['symbol']} {r['direction']} "
          f"@ {r['entry_px']} source_system={r['source_system']}")
    assert (r["symbol"], r["direction"]) == (sym, side)
    assert abs(float(r["entry_px"]) - px) < 1e-9
    assert r["source_system"] == "cycle94v"

after = {n: digest(n) for n in before}
print("ledgers byte-identical after reads:", before == after)
assert before == after

# --- combined walk ledger: 9 rows, 3 per sub-cycle ---
led = V.walk_ledger()
bysys = {}
for r in led:
    bysys[r["system"]] = bysys.get(r["system"], 0) + 1
print("combined walk_ledger rows:", len(led), bysys)
assert bysys == {"cycle94u": 3, "cycle94w": 3, "cycle94x": 3}

# --- replay section: slot offers for a December date ---
slots = RS.slots_for_date(dt.date(2026, 12, 3))
print("replay slots Dec 3:", [lbl for _ts, lbl in slots])
assert len(slots) == 3
assert "17:30 MMT" in slots[0][1] and "11:00 UTC" in slots[0][1]
assert "19:30 MMT" in slots[1][1] and "13:00 UTC" in slots[1][1]
assert "20:30 MMT" in slots[2][1] and "14:00 UTC" in slots[2][1]

# --- replay section: recorded past per slot (ledger read) ---
_system, mod = RS._month_module(12)
print("replay month module:", _system)
assert _system == "cycle94v"
for ts, (sym, side, _px) in zip([s for s, _l in slots],
                                [expect[11], expect[13], expect[14]]):
    past = RS._recorded_past(mod, ts)
    print("recorded past", ts, "->", past.get("kind"),
          past.get("symbol"), past.get("direction"),
          "source:", past.get("source"))
    assert past["kind"] == "pick" and past["symbol"] == sym \
        and past["direction"] == side

# --- slot_scores routing: combined == owning sub-cycle ---
import numpy as np
DATA = os.path.expanduser('~/workspace/dec_twelve/data')
frames = {}
for sym in V.SYMBOLS:
    z = np.load(os.path.join(DATA, f"{sym}.npz"))
    frames[sym] = pd.DataFrame({
        "datetime": pd.to_datetime(z["m15_ts"], unit="s", utc=True),
        "Open": z["m15_o"], "High": z["m15_h"],
        "Low": z["m15_l"], "Close": z["m15_c"]})
bars = {s: V._bars_from_frame(f) for s, f in frames.items()}
for hour, sub in ((11, None), (13, W), (14, X)):
    # the programme store spans Dec 2020-2025: route-check on
    # 2025-12-03 (the store carries no 2026 bars)
    T = int(pd.Timestamp(dt.datetime(2025, 12, 3, hour,
                                     tzinfo=dt.timezone.utc)
                         ).timestamp())
    comb = V.slot_scores(bars, T, locked=())
    if sub is not None:
        own = sub.slot_scores(bars, T, locked=())
        same = len(comb) == len(own) and all(
            c["sym"] == o["sym"] and c["side"] == o["side"]
            and c["score"] == o["score"]
            for c, o in zip(comb, own))
        print(f"slot_scores {hour:02d}:00 routing == {sub.SYSTEM_NAME}:",
              same, "| cands:", len(comb))
        assert same
    top = max(comb, key=lambda c: c["score"])
    print(f"  stateless top at {hour:02d}:00: {top['sym']} "
          f"{'BUY' if top['side'] > 0 else 'SELL'} "
          f"score {top['score']:.4f}")

print("ALL VERIFICATIONS PASS")
