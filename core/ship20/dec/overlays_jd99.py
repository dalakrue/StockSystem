#!/usr/bin/env python3
"""overlays_jd99.py -- Round 10 20-symbol, Oct leg.
Token jd99_, disjoint from jd71_-jd79_ (new feature names/binnings/sign
lags; cells mined fresh on R9-final Oct records).
Mirrors jd79 mechanics: loss-cell flip/redeal, fixed-alt ALL-20 fill.
TP dynamic 50-<100 SL=TP/3 in driver; 48h-cap job input; 3-day blocker.
New m5 lags 1261/1277/1291/1301, h1 lags 399/419/421/431 (none used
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


class M5Features99(O79.M5Features79):
    """+ m5sign2938/2658/2670/2682 (new _ret lags 1261/1277/1291/1301)."""

    def m5sign2902(self, sym, T):
        r = self._ret(sym, T, 1511)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2914(self, sym, T):
        r = self._ret(sym, T, 1523)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2926(self, sym, T):
        r = self._ret(sym, T, 1543)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2938(self, sym, T):
        r = self._ret(sym, T, 1553)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2942(self, sym, T):
        r = self._ret(sym, T, 1567)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2954(self, sym, T):
        r = self._ret(sym, T, 1607)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2966(self, sym, T):
        r = self._ret(sym, T, 1621)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)


class H1FromM5_99(O79.H1FromM5_79):
    """+ h1sign893/753/755/757 (new _ret lags 399/419/421/431)."""

    def h1sign893(self, sym, T):
        r = self._ret(sym, T, 399)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign895(self, sym, T):
        r = self._ret(sym, T, 547)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign897(self, sym, T):
        r = self._ret(sym, T, 557)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign901(self, sym, T):
        r = self._ret(sym, T, 499)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign905(self, sym, T):
        r = self._ret(sym, T, 571)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign909(self, sym, T):
        r = self._ret(sym, T, 587)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign913(self, sym, T):
        r = self._ret(sym, T, 593)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))


def ext_cell_vals99(row, T, feat=None, m5h1=None):
    v = O79.ext_cell_vals79(row, T, feat=feat, m5h1=m5h1)
    for nm in ("m5sign2902", "m5sign2914", "m5sign2926", "m5sign2938", "m5sign2942", "m5sign2954", "m5sign2966"):
        v[nm] = getattr(feat, nm)(row["sym"], T) \
            if (feat is not None and hasattr(feat, nm)) else 0
    for nm in ("h1sign893", "h1sign895", "h1sign897", "h1sign901", "h1sign905", "h1sign909", "h1sign913"):
        v[nm] = getattr(m5h1, nm)(row["sym"], T) \
            if (m5h1 is not None and hasattr(m5h1, nm)) else 0
    _epx = row.get("entry_px")
    v["epx43_99"] = int(round(_epx * 10000)) % 61 if _epx else 0
    v["epx31_99"] = int(round(_epx * 10000)) % 47 if _epx else 0
    _r16 = row.get("ret16") or 0.0
    v["ret16s99"] = (0 if _r16 < -257 else 1 if _r16 < -131 else
                     2 if _r16 < -67 else 3 if _r16 < 67 else
                     4 if _r16 < 131 else 5 if _r16 < 257 else 6)
    _pos = row.get("pos")
    v["pos99"] = min(13, int(_pos * 14)) if _pos is not None else 0
    _grp = {"AUD": 2, "USD": 0, "EUR": 3, "CAD": 1,
            "GBP": 0, "NZD": 2, "CHF": 3, "JPY": 1}
    v["cur99"] = _grp.get(row["sym"][:3], 0)
    v["qcur99"] = _grp.get(row["sym"][3:], 0)
    v["risk99"] = (1 if row["sym"][3:] in ("AUD", "NZD") else
                   2 if row["sym"][:3] == "JPY" else
                   3 if "GBP" in row["sym"] else 0)
    _sc = row.get("score")
    import math as _math
    v["score99"] = (10 if _sc == float("inf") else
                    0 if (_sc is None or not _math.isfinite(_sc)) else
                    max(0, min(13, int(_sc * 14))))
    import datetime as _dt
    _day = _dt.datetime.utcfromtimestamp(int(T))
    v["dom99"] = (int(_day.day) - 1) // 3
    v["doy19_99"] = int(_day.strftime("%j")) % 29
    v["pent99"] = (int(_day.day) - 1) % 11
    v["qtr99"] = (int(_day.day) - 1) // 6
    v["mod99"] = int(_day.day) % 8
    v["late99"] = 1 if int(_day.day) > 22 else 0
    _d=int(_day.day)
    v["wom99"]=(_d-1)//5
    v["clus99"]=(_d-1)//3
    v["parity99"]=_d%2
    v["third99"]=0 if _d<=10 else (1 if _d<=20 else 2)
    v["moon99"]=_d%11
    v["edge99"]=min(_d-1,31-_d)//3
    v["dow99"]=_day.weekday()
    return v


def ext_cell_key99(row, T, family, feat=None, m5h1=None):
    v = ext_cell_vals99(row, T, feat=feat, m5h1=m5h1)
    return tuple(v[f] for f in family)


class LossCellOverlay99(O1.LossCellOverlayR1):
    def apply(self, cands, order, best_i, T, walker):
        row = cands[best_i]
        if ext_cell_key99(row, T, self.family, feat=self.feat,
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


def mine_loss_cells99(records, family, min_n=2, min_losses=2,
                      max_win_pct=0.0, feat=None, m5h1=None):
    from collections import defaultdict
    agg = defaultdict(lambda: [0, 0])
    for r in records:
        if r.get("net") is None:
            continue
        k = ext_cell_key99(r, int(r["T"]), family, feat=feat, m5h1=m5h1)
        agg[k][0] += 1
        if r["net"] > 0:
            agg[k][1] += 1
    return [(k, n, w) for k, (n, w) in sorted(agg.items())
            if n >= min_n and (n - w) >= min_losses
            and (w / n) <= max_win_pct]


class FixedAltOverlay99(O1.FixedAltOverlayR1):
    def apply(self, cands, order, best_i, T, walker):
        row = cands[best_i]
        if ext_cell_key99(row, T, self.family, feat=self.feat,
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
