#!/usr/bin/env python3
"""overlays_jd77.py -- Round 7 20-symbol, December-only leg.
Token jd77_, disjoint from jd71_/jd72_/jd73_/jd74_/jd75_/jd76_ (new feature
names/binnings/sign lags; cells mined fresh on R6-final Dec records).
Mirrors jd76 mechanics: loss-cell flip/redeal, fixed-alt ALL-20 fill.
TP dynamic 50-<100 SL=TP/3 in driver; 48h-cap job input; 3-day blocker.
New m5 lags 389/503/607/739, h1 lags 269/277/283/293 (none used before).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_R6W = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..",
    "round6-dec-only", "work_dec"))
if _R6W not in sys.path:
    sys.path.insert(0, _R6W)
import overlays_jd76 as O76  # noqa: E402
import overlays_r1 as O1  # noqa: E402
import core.pc_score as ENG  # noqa: E402


class M5Features77(O76.M5Features76):
    """+ m5sign2450/2462/2474/2486 (new _ret lags 389/503/607/739)."""

    def m5sign2450(self, sym, T):
        r = self._ret(sym, T, 389)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2462(self, sym, T):
        r = self._ret(sym, T, 503)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2474(self, sym, T):
        r = self._ret(sym, T, 607)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2486(self, sym, T):
        r = self._ret(sym, T, 739)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)


class H1FromM5_77(O76.H1FromM5_76):
    """+ h1sign719/721/723/725 (new _ret lags 269/277/283/293)."""

    def h1sign719(self, sym, T):
        r = self._ret(sym, T, 269)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign721(self, sym, T):
        r = self._ret(sym, T, 277)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign723(self, sym, T):
        r = self._ret(sym, T, 283)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign725(self, sym, T):
        r = self._ret(sym, T, 293)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))


def ext_cell_vals77(row, T, feat=None, m5h1=None):
    v = O76.ext_cell_vals76(row, T, feat=feat, m5h1=m5h1)
    for nm in ("m5sign2450", "m5sign2462", "m5sign2474", "m5sign2486"):
        v[nm] = getattr(feat, nm)(row["sym"], T) \
            if (feat is not None and hasattr(feat, nm)) else 0
    for nm in ("h1sign719", "h1sign721", "h1sign723", "h1sign725"):
        v[nm] = getattr(m5h1, nm)(row["sym"], T) \
            if (m5h1 is not None and hasattr(m5h1, nm)) else 0
    _epx = row.get("entry_px")
    v["epx29_77"] = int(round(_epx * 10000)) % 29 if _epx else 0
    v["epx17_77"] = int(round(_epx * 10000)) % 17 if _epx else 0
    _r16 = row.get("ret16") or 0.0
    v["ret16s77"] = (0 if _r16 < -110 else 1 if _r16 < -55 else
                     2 if _r16 < -22 else 3 if _r16 < 22 else
                     4 if _r16 < 55 else 5 if _r16 < 110 else 6)
    _pos = row.get("pos")
    v["pos77"] = min(8, int(_pos * 9)) if _pos is not None else 0
    _grp = {"AUD": 1, "USD": 2, "EUR": 0, "CAD": 3,
            "GBP": 3, "NZD": 0, "CHF": 1, "JPY": 2}
    v["cur77"] = _grp.get(row["sym"][:3], 0)
    v["qcur77"] = _grp.get(row["sym"][3:], 0)
    v["risk77"] = (1 if row["sym"][:3] in ("AUD", "NZD") else
                   2 if row["sym"][3:] == "JPY" else
                   3 if "CHF" in row["sym"] else 0)
    _sc = row.get("score")
    import math as _math
    v["score77"] = (7 if _sc == float("inf") else
                    0 if (_sc is None or not _math.isfinite(_sc)) else
                    max(0, min(7, int(_sc * 8))))
    import datetime as _dt
    _day = _dt.datetime.utcfromtimestamp(int(T))
    v["dom77"] = (int(_day.day) - 1) // 2
    v["doy11_77"] = int(_day.strftime("%j")) % 11
    v["pent77"] = (int(_day.day) - 1) % 5
    v["qtr77"] = (int(_day.day) - 1) // 5
    v["mod77"] = int(_day.day) % 5
    v["late77"] = 1 if int(_day.day) > 20 else 0
    return v


def ext_cell_key77(row, T, family, feat=None, m5h1=None):
    v = ext_cell_vals77(row, T, feat=feat, m5h1=m5h1)
    return tuple(v[f] for f in family)


class LossCellOverlay77(O1.LossCellOverlayR1):
    def apply(self, cands, order, best_i, T, walker):
        row = cands[best_i]
        if ext_cell_key77(row, T, self.family, feat=self.feat,
                          m5h1=self.m5h1) not in self.cells:
            return best_i
        rows_idx = [(r["sym"], r["side01"]) for r in cands]
        prev = walker.prev_pick
        if self.action == "flip":
            alt = (row["sym"], 1 - row["side01"])
            if alt in rows_idx and alt != prev:
                self.fired += 1
                return rows_idx.index(alt)
        nb = ENG._redeal_target(rows_idx, order, best_i, prev, skip=0)
        if nb != best_i:
            self.fired += 1
        return nb


def mine_loss_cells77(records, family, min_n=2, min_losses=2,
                      max_win_pct=0.0, feat=None, m5h1=None):
    from collections import defaultdict
    agg = defaultdict(lambda: [0, 0])
    for r in records:
        if r.get("net") is None:
            continue
        k = ext_cell_key77(r, int(r["T"]), family, feat=feat, m5h1=m5h1)
        agg[k][0] += 1
        if r["net"] > 0:
            agg[k][1] += 1
    return [(k, n, w) for k, (n, w) in sorted(agg.items())
            if n >= min_n and (n - w) >= min_losses
            and (w / n) <= max_win_pct]


class FixedAltOverlay77(O1.FixedAltOverlayR1):
    def apply(self, cands, order, best_i, T, walker):
        row = cands[best_i]
        if ext_cell_key77(row, T, self.family, feat=self.feat,
                          m5h1=self.m5h1) not in self.cells:
            return best_i
        side01 = row["side01"] if self.dir_mode == "same" \
            else 1 - row["side01"]
        for i, c in enumerate(cands):
            if c["sym"] == self.alt and c["side01"] == side01:
                if i != best_i:
                    self.fired += 1
                return i
        return best_i
