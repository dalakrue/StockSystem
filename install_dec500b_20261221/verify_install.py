#!/usr/bin/env python3
"""Dec500B Round B500 (cycle94b500) install proof -- HARD GATE.

Re-walks every December weekday slot 2020-2026 through the APP
module (core.cycle94b500_best) on stored Twelve Data M5 and
checks against the B500 rounds walk (expected_picks.json,
derived from dec500b-shared/dec_candidates.csv.gz +
signals.npy + state.json elite/layers): pick-for-pick exact
on the 427 rounds slots, base-pick exact, and grades settled
independently from M5 forward bars (TP110/SL36.6667/576-bar
trading cap, SL-first, cost 2.5, builder entry law).
Gate: DISC 223/266=83.83 net 10404.68, UNSEEN 53/66=80.30
net 1119.25, forward Dec2026 (rounds slots to Dec15)
29/31=93.55 net 1091.62. App picks after 2026-12-15 are the
live continuation (rounds candidates end Dec15) and are
reported, not graded.

If the rounds artefacts are present, also verifies app
candidate features vs dec_candidates rows and app compress-8
vs signals.npy compress (max abs diffs reported).

Usage: python3 install_dec500b_20261221/verify_install.py [m5_dir]
"""
import datetime as dt
import json
import os
import sys
import tempfile

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from core import cycle94b500_best as B  # noqa: E402

M5_DIR = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1
                            else "~/workspace/twelve-m5")
ROUNDS = os.path.expanduser("~/workspace/ship20-dec-rounds")
EXPECTED = json.load(open(os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "expected_picks.json")))
TP, SL, COST = 110.0, 110.0 / 3.0, 2.5


def load(sym):
    fr = []
    for y in range(2020, 2027):
        f = f"{M5_DIR}/raw_ohlc_M5_{sym}_{y}.csv"
        if os.path.exists(f):
            fr.append(pd.read_csv(f, usecols=[
                "Datetime", "Open", "High", "Low", "Close"]))
    df = pd.concat(fr, ignore_index=True)
    ts = (pd.to_datetime(df["Datetime"], utc=True)
          .astype("int64") // 1_000_000_000).to_numpy()
    o, h, l, c = [df[k].to_numpy(np.float64)
                  for k in ["Open", "High", "Low", "Close"]]
    order = np.argsort(ts, kind="stable")
    ts, o, h, l, c = ts[order], o[order], h[order], l[order], c[order]
    keep = np.ones(len(ts), bool)
    keep[1:] = ts[1:] != ts[:-1]
    return ts[keep], o[keep], h[keep], l[keep], c[keep]


def settle(bars, sym, T, side):
    """(out, net) build_outcomes law at rung110: entry open
    at T else previous close (gap<=60m), forward 576 M5
    bars from first bar at/after T, SL-first, cost 2.5."""
    ts, o, h, l, c = bars
    p = 0.01 if sym.endswith("JPY") else 0.0001
    ei = int(np.searchsorted(ts, T, side="left"))
    if ei < len(ts) and ts[ei] == T:
        entry = float(o[ei])
    elif ei > 0 and T - ts[ei - 1] <= 3600:
        entry = float(c[ei - 1])
    else:
        return 0, 0.0
    fh, fl = h[ei:ei + 576], l[ei:ei + 576]
    if side == 1:
        fav, adv = (fh - entry) / p, (entry - fl) / p
        capfav = (float(c[ei + 575]) - entry) / p \
            if len(fh) >= 576 else 0.0
    else:
        fav, adv = (entry - fl) / p, (fh - entry) / p
        capfav = (entry - float(c[ei + 575])) / p \
            if len(fh) >= 576 else 0.0
    n = len(fav)
    if not n:
        return 0, 0.0
    i_tp = int(np.searchsorted(np.maximum.accumulate(fav), TP,
                               side="left"))
    i_sl = int(np.searchsorted(np.maximum.accumulate(adv), SL,
                               side="left"))
    if i_sl < n and i_sl <= i_tp:
        return -1, -SL - COST
    if i_tp < n and i_tp < i_sl:
        return 1, TP - COST
    if n >= 576:
        net = capfav - COST
        return (1 if net > 0 else -1), float(net)
    return 0, 0.0


def main():
    bars = {s: load(s) for s in B.SYMBOLS}
    fd, tmp = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    os.remove(tmp)
    form = B.load_state_form(path=tmp)
    results = []
    for y in range(2020, 2027):
        for d in range(1, 32):
            date = dt.date(y, 12, d)
            if date.weekday() >= 5:
                continue
            for hh, name in [(11, "94u"), (13, "94w"),
                             (14, "94x")]:
                T = int(dt.datetime(y, 12, d, hh,
                                    tzinfo=dt.timezone.utc)
                        .timestamp())
                out = form.step(
                    None, pd.Timestamp(T, unit="s", tz="UTC"),
                    m5_frames=bars)
                if out:
                    r = out[0]
                    side = 1 if r["direction"] == "BUY" else 0
                    o, net = settle(bars[r["symbol"]],
                                    r["symbol"], T, side)
                    results.append(dict(
                        slotkey=f"{date.isoformat()}_{name}",
                        date=date.isoformat(), slot=name, T=T,
                        sym=r["symbol"], side=side,
                        ci=side * 20 + B.SYM_IDX[r["symbol"]],
                        base_ci=int(r["base_ci"]),
                        event=bool(r["check_event"]),
                        out_app=o, net_app=net))
    res = pd.DataFrame(results)
    exp = pd.DataFrame(EXPECTED)
    m = exp.merge(res, on=["slotkey", "date", "slot"],
                  suffixes=("_exp", "_app"))
    exact = (m.ci_exp == m.ci_app)
    base_exact = (m.base_ci_exp == m.base_ci_app)
    print(f"app picks total {len(res)}  rounds slots {len(exp)}"
          f"  matched {len(m)}  extra app picks "
          f"{len(res) - len(m)} (live continuation after "
          f"2026-12-15 / slots with no rounds candidates)")
    if len(res) > len(m):
        print(res[~res.slotkey.isin(set(exp.slotkey))]
              [["date", "slot", "sym", "side", "out_app"]]
              .to_string(index=False))
    print(f"pick-for-pick exact {int(exact.sum())}/{len(exp)}")
    print(f"base-pick exact {int(base_exact.sum())}/{len(exp)}")
    if not exact.all():
        print(m[~exact][["date", "slot", "sym_exp", "side_exp",
                         "sym_app", "side_app"]].to_string())
    settle_exact = (m.out110 == m.out_app) & np.allclose(
        m.net110, m.net_app, atol=1e-4)
    print(f"settlement exact {int(settle_exact.sum())}"
          f"/{len(exp)}")
    if not settle_exact.all():
        print(m[~settle_exact][["date", "slot", "sym_exp",
                                "out110", "net110", "out_app",
                                "net_app"]].to_string())

    def grade(sub):
        s = sub[sub.out_app != 0]
        return (int((s.out_app == 1).sum()), len(s),
                round(float(s.net_app.sum()), 2))

    yr = m.date.str[:4].astype(int)
    disc = grade(m[yr <= 2023])
    fit = grade(m[m.era == "FIT"])
    unseen = grade(m[m.era == "UNSEEN"])
    fwd = grade(m[m.era == "CUR26"])
    print("DISC 2020-2023 (app)", disc,
          "filed (223, 266, 10404.68) 83.83%")
    print("FIT 2020-2024 (app)", fit,
          "filed (274, 328, 12665.99)")
    print("UNSEEN Dec2025 (app)", unseen,
          "filed (53, 66, 1119.25) 80.30%")
    print("FORWARD Dec2026 to Dec15 (app)", fwd,
          "filed (29, 31, 1091.62) 93.55%")
    # dup warning stats on final picks
    picks = m.sort_values("T")
    viol = 0
    hist = []
    for _, r in picks.iterrows():
        d_ord = dt.date.fromisoformat(r.date).toordinal()
        if any(ci == r.ci_app and abs(d_ord - hd) <= 3
               for hd, ci in hist[-12:]):
            viol += 1
        hist.append((d_ord, r.ci_app))
    top = picks.groupby(["sym_app", "side_app"]).size()
    print(f"final dup3 violations {viol}/{len(picks)}; "
          f"most repeated pick {top.idxmax()} x{int(top.max())}")
    # feature / compress verification vs rounds artefacts
    cand_path = f"{ROUNDS}/dec500b-shared/dec_candidates.csv.gz"
    sig_path = f"{ROUNDS}/dec500b-shared/signals.npy"
    feat_ok = True
    if os.path.exists(cand_path) and os.path.exists(sig_path):
        df = pd.read_csv(cand_path, parse_dates=["date"])
        F = np.load(sig_path)
        cell, raw = F[:, 30:42], F[:, 24:30]
        shared = np.column_stack([cell.mean(1), cell.max(1),
                                  raw.mean(1), F[:, 9], F[:, 36]])
        comp_exp = np.hstack([F[:, 12:15], shared]).astype(
            np.float32)
        feat_cols = B._memory()["feat"]
        df["slotkey"] = df.date.astype(str) + "_" + df.slot
        max_feat = max_comp = 0.0
        n_cmp = 0
        exp_by_key = {}
        for i, r in enumerate(df.itertuples()):
            exp_by_key[(r.slotkey, r.sym, r.side)] = i
        for _, prow in m.iterrows():
            rows = B._CAND_CACHE.get(int(prow["T"])) or []
            for r in rows:
                key = (prow.slotkey, r["sym"], r["side"])
                i = exp_by_key.get(key)
                if i is None:
                    continue
                er = df.iloc[i]
                max_feat = max(max_feat, max(
                    abs(float(r[c]) - float(er[c]))
                    for c in feat_cols))
                max_comp = max(max_comp, float(np.abs(
                    r["_comp8"] - comp_exp[i]).max()))
                n_cmp += 1
        print(f"feature check vs dec_candidates: {n_cmp} rows, "
              f"max abs diff {max_feat:.3e}")
        print(f"compress8 check vs signals.npy: max abs diff "
              f"{max_comp:.3e}")
        feat_ok = n_cmp == len(df) and max_feat < 1e-6 \
            and max_comp < 1e-6
    else:
        print("rounds artefacts absent: feature/compress "
              "check skipped")
    ok = (len(m) == len(exp) and exact.all()
          and base_exact.all() and settle_exact.all()
          and disc == (223, 266, 10404.68)
          and unseen == (53, 66, 1119.25)
          and fwd == (29, 31, 1091.62) and feat_ok)
    print("VERIFY", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
