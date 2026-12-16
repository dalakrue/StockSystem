#!/usr/bin/env python3
"""overlays_jd91.py -- NEW ROUND1 Nov leg, 20-symbol.
Token jd91_, disjoint jd71_-jd91_ (new feature names/binnings/sign lags;
cells mined fresh on R8-final Nov records). Loss-cell flip/redeal +
fixed-alt ALL-20 fill. TP50-<100 SL=TP/3 in driver; 48h-cap job input;
3-day blocker. New m5 lags 1601/1673/1621/1637, h1 lags 523/541/547/557.
Base chain (R4+jd78) built by r8_main, untouched here.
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


class M5Features91(O79.M5Features79):
    """+ m5sign2938/2658/2670/2682 (new _ret lags 1267/1277/1291/1301)."""

    def m5sign2902(self, sym, T):
        r = self._ret(sym, T, 1601)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2914(self, sym, T):
        r = self._ret(sym, T, 1673)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2926(self, sym, T):
        r = self._ret(sym, T, 1621)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2938(self, sym, T):
        r = self._ret(sym, T, 1637)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)


class H1FromM5_91(O79.H1FromM5_79):
    """+ h1sign811/753/755/757 (new _ret lags 391/419/421/431)."""

    def h1sign811(self, sym, T):
        r = self._ret(sym, T, 523)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign813(self, sym, T):
        r = self._ret(sym, T, 541)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign817(self, sym, T):
        r = self._ret(sym, T, 547)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign821(self, sym, T):
        r = self._ret(sym, T, 557)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))


def ext_cell_vals91(row, T, feat=None, m5h1=None):
    v = O79.ext_cell_vals79(row, T, feat=feat, m5h1=m5h1)
    for nm in ("m5sign2902", "m5sign2914", "m5sign2926", "m5sign2938"):
        v[nm] = getattr(feat, nm)(row["sym"], T) \
            if (feat is not None and hasattr(feat, nm)) else 0
    for nm in ("h1sign811", "h1sign813", "h1sign817", "h1sign821"):
        v[nm] = getattr(m5h1, nm)(row["sym"], T) \
            if (m5h1 is not None and hasattr(m5h1, nm)) else 0
    _epx = row.get("entry_px")
    v["epx43_91"] = int(round(_epx * 10000)) % 67 if _epx else 0
    v["epx31_91"] = int(round(_epx * 10000)) % 47 if _epx else 0
    _r16 = row.get("ret16") or 0.0
    v["ret16s91"] = (0 if _r16 < -241 else 1 if _r16 < -127 else
                     2 if _r16 < -67 else 3 if _r16 < 67 else
                     4 if _r16 < 127 else 5 if _r16 < 241 else 6)
    _pos = row.get("pos")
    v["pos91"] = min(14, int(_pos * 15)) if _pos is not None else 0
    _grp = {"AUD": 3, "USD": 1, "EUR": 0, "CAD": 2,
            "GBP": 1, "NZD": 0, "CHF": 2, "JPY": 3}
    v["cur91"] = _grp.get(row["sym"][:3], 0)
    v["qcur91"] = _grp.get(row["sym"][3:], 0)
    v["risk91"] = (1 if row["sym"][3:] in ("AUD", "NZD") else
                   2 if row["sym"][:3] == "JPY" else
                   3 if "GBP" in row["sym"] else 0)
    _sc = row.get("score")
    import math as _math
    v["score91"] = (10 if _sc == float("inf") else
                    0 if (_sc is None or not _math.isfinite(_sc)) else
                    max(0, min(14, int(_sc * 15))))
    import datetime as _dt
    _day = _dt.datetime.utcfromtimestamp(int(T))
    v["dom91"] = (int(_day.day) - 1) // 5
    v["doy19_91"] = int(_day.strftime("%j")) % 37
    v["pent91"] = (int(_day.day) - 1) % 14
    v["qtr91"] = (int(_day.day) - 1) // 8
    v["mod91"] = int(_day.day) % 10
    v["late91"] = 1 if int(_day.day) > 24 else 0
    _d=int(_day.day)
    v["wom91"]=(_d-1)//7
    v["clus91"]=(_d-1)//5
    v["parity91"]=_d%2
    v["third91"]=0 if _d<=10 else (1 if _d<=20 else 2)
    v["moon91"]=_d%14
    v["edge91"]=min(_d-1,31-_d)//4
    v["dow91"]=_day.weekday()
    return v


def ext_cell_key91(row, T, family, feat=None, m5h1=None):
    v = ext_cell_vals91(row, T, feat=feat, m5h1=m5h1)
    return tuple(v[f] for f in family)


class LossCellOverlay91(O1.LossCellOverlayR1):
    def apply(self, cands, order, best_i, T, walker):
        row = cands[best_i]
        if ext_cell_key91(row, T, self.family, feat=self.feat,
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


def mine_loss_cells91(records, family, min_n=2, min_losses=2,
                      max_win_pct=0.0, feat=None, m5h1=None):
    from collections import defaultdict
    agg = defaultdict(lambda: [0, 0])
    for r in records:
        if r.get("net") is None:
            continue
        k = ext_cell_key91(r, int(r["T"]), family, feat=feat, m5h1=m5h1)
        agg[k][0] += 1
        if r["net"] > 0:
            agg[k][1] += 1
    return [(k, n, w) for k, (n, w) in sorted(agg.items())
            if n >= min_n and (n - w) >= min_losses
            and (w / n) <= max_win_pct]


class FixedAltOverlay91(O1.FixedAltOverlayR1):
    def apply(self, cands, order, best_i, T, walker):
        row = cands[best_i]
        if ext_cell_key91(row, T, self.family, feat=self.feat,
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
