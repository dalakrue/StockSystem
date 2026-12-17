#!/usr/bin/env python3
"""Jun100B Round 16 design (cycle89y) install proof.

Re-walks every June weekday slot 2020-2026 through the APP
module (core.cycle89y_best) on stored Twelve Data M5 and checks
against the Round 16 filed picks: pick-for-pick exact, grades
settled independently from the M5 forward bars
(TP99/SL33/48h-cap, SL-first, cost 2.5), check events counted.

Usage:
  python3 install_jun100b_r16_20261217/verify_install.py \
      [m5_dir] [picks_csv]
Defaults: ~/workspace/twelve-m5 and the Round 50 picks in
~/workspace/ship20-dec-rounds/jun100b-round-16/.
"""
import datetime as dt
import os
import sys
import tempfile

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from core import cycle89y_best as Y  # noqa: E402

M5_DIR = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1
                            else "~/workspace/twelve-m5")
PICKS = os.path.expanduser(
    sys.argv[2] if len(sys.argv) > 2 else
    "~/workspace/ship20-dec-rounds/jun100b-round-16/"
    "jun100b_round16_picks.csv")


def load(sym):
    fr = []
    for y in range(2020, 2027):
        f = f"{M5_DIR}/raw_ohlc_M5_{sym}_{y}.csv"
        if os.path.exists(f):
            d0 = pd.read_csv(f, usecols=["Datetime", "Open",
                                         "High", "Low",
                                         "Close"])
            fr.append(d0[d0.Datetime.str[5:7]
                         .isin(["05", "06", "07"])])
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
    """(out, net) builder settle_cap at rung 99."""
    ts, o, h, l, c = bars
    p = 0.01 if sym.endswith("JPY") else 0.0001
    ei = int(np.searchsorted(ts, T, side="left"))
    if ei < len(ts) and ts[ei] == T:
        entry, fwd = float(o[ei]), ei
    elif ei > 0 and T - ts[ei - 1] <= 3600:
        entry, fwd = float(c[ei - 1]), ei
    else:
        return 0, 0.0
    fh, fl = h[fwd:fwd + 576], l[fwd:fwd + 576]
    if side == 1:
        fav, adv = (fh - entry) / p, (entry - fl) / p
        capfav = (float(c[fwd + 575]) - entry) / p \
            if len(fh) >= 576 else 0.0
    else:
        fav, adv = (entry - fl) / p, (fh - entry) / p
        capfav = (entry - float(c[fwd + 575])) / p \
            if len(fh) >= 576 else 0.0
    n = len(fav)
    if not n:
        return 0, 0.0
    i_tp = int(np.searchsorted(np.maximum.accumulate(fav), 99,
                               side="left"))
    i_sl = int(np.searchsorted(np.maximum.accumulate(adv), 33,
                               side="left"))
    if i_sl < n and i_sl <= i_tp:
        return -1, -35.5
    if i_tp < n and i_tp < i_sl:
        return 1, 96.5
    if n >= 576:
        net = capfav - 2.5
        return (1 if net > 0 else -1), float(net)
    return 0, 0.0


def main():
    bars = {s: load(s) for s in Y.SYMBOLS}
    picks = pd.read_csv(PICKS)
    fd, tmp = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    os.remove(tmp)
    form = Y.load_state_form(path=tmp)
    results = []
    n_events = 0
    for y in range(2020, 2027):
        for d in range(1, 31):
            date = dt.date(y, 6, d)
            if date.weekday() >= 5:
                continue
            for hh, name in [(1, "jun01"), (15, "jun15"),
                             (18, "jun18")]:
                T = int(dt.datetime(y, 6, d, hh,
                                    tzinfo=dt.timezone.utc)
                        .timestamp())
                out = form.step(
                    None, pd.Timestamp(T, unit="s", tz="UTC"),
                    m5_frames=bars)
                if out:
                    r = out[0]
                    if r.get("check_event"):
                        n_events += 1
                    side = 1 if r["direction"] == "BUY" else 0
                    o, net = settle(bars[r["symbol"]],
                                    r["symbol"], T, side)
                    results.append(dict(
                        date=date.isoformat(), slot=name,
                        sym=r["symbol"],
                        side="BUY" if side else "SELL",
                        out_app=o, net_app=net))
    res = pd.DataFrame(results)
    m = picks.merge(res, on=["date", "slot"],
                    suffixes=("_filed", "_app"))
    m["side_filed"] = m.side_filed.map(
        {1: "BUY", 0: "SELL", "1": "BUY", "0": "SELL"})
    exact = (m.sym_filed == m.sym_app) & \
        (m.side_filed == m.side_app)
    print(f"walked picks {len(res)} filed {len(picks)}")
    print(f"pick-for-pick exact {int(exact.sum())}/{len(picks)}")
    if not exact.all():
        print(m[~exact].to_string())
    settle_exact = (m.out == m.out_app) & \
        np.isclose(m.net, m.net_app, atol=6e-3)
    print(f"settlement exact {int(settle_exact.sum())}"
          f"/{len(picks)}")
    print(f"check events {n_events} filed 195")

    def grade(sub):
        s = sub[sub.out_app != 0]
        return (int((s.out_app == 1).sum()), len(s),
                round(float(s.net_app.sum()), 1))

    disc = m[(m.era == "FIT")
             & (m.date.str[:4].astype(int) <= 2023)]
    print("DISC (app-settled)", grade(disc),
          "filed (227, 264, 12444.0)")
    print("UNSEEN (app-settled)",
          grade(m[m.era == "UNSEEN"]),
          "filed (54, 63, 2096.0)")
    print("FIT (app-settled)", grade(m[m.era == "FIT"]),
          "filed (271, 324, 14014.5)")
    dl = []
    for _date, g in m[m.era.isin(["FIT", "UNSEEN"])] \
            .groupby("date"):
        if len(g) != 3 or (g.out_app == 0).any():
            continue
        dl.append(int((g.out_app == -1).sum()))
    dl = np.array(dl)
    share = round(100 * dl[dl >= 2].sum() / dl.sum(), 2)
    print(f"pooled 2-loss share {share}% "
          f"({int(dl[dl >= 2].sum())}/{int(dl.sum())}, "
          f"{len(dl)} days) filed 3.23% (2/62, 129 days)")
    print("CUR26 (app-settled)", grade(m[m.era == "CUR26"]),
          "filed (25, 66, -82.3)")
    ok = (len(res) == len(picks) and exact.all()
          and settle_exact.all() and n_events == 195
          and grade(disc)[:2] == (227, 264)
          and grade(m[m.era == "UNSEEN"])[:2] == (54, 63)
          and share == 3.23)
    print("VERIFY", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
