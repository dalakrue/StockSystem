#!/usr/bin/env python3
"""overlays_jd88.py -- Round 10 20-symbol, Oct leg.
Token jd88_, disjoint from jd71_-jd79_ (new feature names/binnings/sign
lags; cells mined fresh on R9-final Oct records).
Mirrors jd79 mechanics: loss-cell flip/redeal, fixed-alt ALL-20 fill.
TP dynamic 50-<100 SL=TP/3 in driver; 48h-cap job input; 3-day blocker.
New m5 lags 1261/1277/1291/1301, h1 lags 388/419/421/431 (none used
jd71-79). Base chain (R4+jd79) built by r9_main, untouched here.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_R9W = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..",
    "round9-nearest", "work_oct"))
if _R9W not in sys.path:
    sys.path.insert(0, _R9W)
import overlays_jd79 as O79  # noqa: E402
import overlays_r1 as O1  # noqa: E402
import core.pc_score as ENG  # noqa: E402


class M5Features88(O79.M5Features79):
    """+ m5sign2838/2658/2670/2682 (new _ret lags 1261/1277/1291/1301)."""

    def m5sign2802(self, sym, T):
        r = self._ret(sym, T, 1451)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2814(self, sym, T):
        r = self._ret(sym, T, 1471)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2826(self, sym, T):
        r = self._ret(sym, T, 1487)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2838(self, sym, T):
        r = self._ret(sym, T, 1499)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)


class H1FromM5_88(O79.H1FromM5_79):
    """+ h1sign793/753/755/757 (new _ret lags 388/419/421/431)."""

    def h1sign793(self, sym, T):
        r = self._ret(sym, T, 388)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign795(self, sym, T):
        r = self._ret(sym, T, 503)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign797(self, sym, T):
        r = self._ret(sym, T, 509)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign801(self, sym, T):
        r = self._ret(sym, T, 488)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))


def ext_cell_vals88(row, T, feat=None, m5h1=None):
    v = O79.ext_cell_vals79(row, T, feat=feat, m5h1=m5h1)
    for nm in ("m5sign2802", "m5sign2814", "m5sign2826", "m5sign2838"):
        v[nm] = getattr(feat, nm)(row["sym"], T) \
            if (feat is not None and hasattr(feat, nm)) else 0
    for nm in ("h1sign793", "h1sign795", "h1sign797", "h1sign801"):
        v[nm] = getattr(m5h1, nm)(row["sym"], T) \
            if (m5h1 is not None and hasattr(m5h1, nm)) else 0
    _epx = row.get("entry_px")
    v["epx43_88"] = int(round(_epx * 10000)) % 59 if _epx else 0
    v["epx31_88"] = int(round(_epx * 10000)) % 43 if _epx else 0
    _r16 = row.get("ret16") or 0.0
    v["ret16s88"] = (0 if _r16 < -231 else 1 if _r16 < -119 else
                     2 if _r16 < -61 else 3 if _r16 < 61 else
                     4 if _r16 < 119 else 5 if _r16 < 231 else 6)
    _pos = row.get("pos")
    v["pos88"] = min(12, int(_pos * 13)) if _pos is not None else 0
    _grp = {"AUD": 2, "USD": 0, "EUR": 3, "CAD": 1,
            "GBP": 0, "NZD": 2, "CHF": 3, "JPY": 1}
    v["cur88"] = _grp.get(row["sym"][:3], 0)
    v["qcur88"] = _grp.get(row["sym"][3:], 0)
    v["risk88"] = (1 if row["sym"][3:] in ("AUD", "NZD") else
                   2 if row["sym"][:3] == "JPY" else
                   3 if "GBP" in row["sym"] else 0)
    _sc = row.get("score")
    import math as _math
    v["score88"] = (10 if _sc == float("inf") else
                    0 if (_sc is None or not _math.isfinite(_sc)) else
                    max(0, min(12, int(_sc * 13))))
    import datetime as _dt
    _day = _dt.datetime.utcfromtimestamp(int(T))
    v["dom88"] = (int(_day.day) - 1) // 4
    v["doy19_88"] = int(_day.strftime("%j")) % 31
    v["pent88"] = (int(_day.day) - 1) % 13
    v["qtr88"] = (int(_day.day) - 1) // 7
    v["mod88"] = int(_day.day) % 9
    v["late88"] = 1 if int(_day.day) > 23 else 0
    _d=int(_day.day)
    v["wom88"]=(_d-1)//6
    v["clus88"]=(_d-1)//4
    v["parity88"]=_d%2
    v["third88"]=0 if _d<=11 else (1 if _d<=21 else 2)
    v["moon88"]=_d%13
    v["edge88"]=min(_d-1,31-_d)//3
    v["dow88"]=_day.weekday()
    return v


def ext_cell_key88(row, T, family, feat=None, m5h1=None):
    v = ext_cell_vals88(row, T, feat=feat, m5h1=m5h1)
    return tuple(v[f] for f in family)


class LossCellOverlay88(O1.LossCellOverlayR1):
    def apply(self, cands, order, best_i, T, walker):
        row = cands[best_i]
        if ext_cell_key88(row, T, self.family, feat=self.feat,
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


def mine_loss_cells88(records, family, min_n=2, min_losses=2,
                      max_win_pct=0.0, feat=None, m5h1=None):
    from collections import defaultdict
    agg = defaultdict(lambda: [0, 0])
    for r in records:
        if r.get("net") is None:
            continue
        k = ext_cell_key88(r, int(r["T"]), family, feat=feat, m5h1=m5h1)
        agg[k][0] += 1
        if r["net"] > 0:
            agg[k][1] += 1
    return [(k, n, w) for k, (n, w) in sorted(agg.items())
            if n >= min_n and (n - w) >= min_losses
            and (w / n) <= max_win_pct]


class FixedAltOverlay88(O1.FixedAltOverlayR1):
    def apply(self, cands, order, best_i, T, walker):
        row = cands[best_i]
        if ext_cell_key88(row, T, self.family, feat=self.feat,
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
