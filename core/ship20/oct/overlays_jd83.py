#!/usr/bin/env python3
"""overlays_jd83.py -- Round 10 20-symbol, Oct leg.
Token jd83_, disjoint from jd71_-jd79_ (new feature names/binnings/sign
lags; cells mined fresh on R9-final Oct records).
Mirrors jd79 mechanics: loss-cell flip/redeal, fixed-alt ALL-20 fill.
TP dynamic 50-<100 SL=TP/3 in driver; 48h-cap job input; 3-day blocker.
New m5 lags 1123/1151/1171/1193, h1 lags 359/367/373/379 (none used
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


class M5Features83(O79.M5Features79):
    """+ m5sign2598/2610/2622/2634 (new _ret lags 1123/1151/1171/1193)."""

    def m5sign2598(self, sym, T):
        r = self._ret(sym, T, 1123)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2610(self, sym, T):
        r = self._ret(sym, T, 1151)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2622(self, sym, T):
        r = self._ret(sym, T, 1171)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2634(self, sym, T):
        r = self._ret(sym, T, 1193)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)


class H1FromM5_83(O79.H1FromM5_79):
    """+ h1sign743/745/747/749 (new _ret lags 359/367/373/379)."""

    def h1sign743(self, sym, T):
        r = self._ret(sym, T, 359)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign745(self, sym, T):
        r = self._ret(sym, T, 367)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign747(self, sym, T):
        r = self._ret(sym, T, 373)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign749(self, sym, T):
        r = self._ret(sym, T, 379)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))


def ext_cell_vals83(row, T, feat=None, m5h1=None):
    v = O79.ext_cell_vals79(row, T, feat=feat, m5h1=m5h1)
    for nm in ("m5sign2598", "m5sign2610", "m5sign2622", "m5sign2634"):
        v[nm] = getattr(feat, nm)(row["sym"], T) \
            if (feat is not None and hasattr(feat, nm)) else 0
    for nm in ("h1sign743", "h1sign745", "h1sign747", "h1sign749"):
        v[nm] = getattr(m5h1, nm)(row["sym"], T) \
            if (m5h1 is not None and hasattr(m5h1, nm)) else 0
    _epx = row.get("entry_px")
    v["epx41_83"] = int(round(_epx * 10000)) % 41 if _epx else 0
    v["epx29_83"] = int(round(_epx * 10000)) % 29 if _epx else 0
    _r16 = row.get("ret16") or 0.0
    v["ret16s83"] = (0 if _r16 < -170 else 1 if _r16 < -85 else
                     2 if _r16 < -35 else 3 if _r16 < 35 else
                     4 if _r16 < 85 else 5 if _r16 < 170 else 6)
    _pos = row.get("pos")
    v["pos83"] = min(12, int(_pos * 13)) if _pos is not None else 0
    _grp = {"AUD": 1, "USD": 3, "EUR": 0, "CAD": 2,
            "GBP": 3, "NZD": 1, "CHF": 0, "JPY": 2}
    v["cur83"] = _grp.get(row["sym"][:3], 0)
    v["qcur83"] = _grp.get(row["sym"][3:], 0)
    v["risk83"] = (1 if row["sym"][3:] in ("AUD", "NZD") else
                   2 if row["sym"][:3] == "JPY" else
                   3 if "GBP" in row["sym"] else 0)
    _sc = row.get("score")
    import math as _math
    v["score83"] = (11 if _sc == float("inf") else
                    0 if (_sc is None or not _math.isfinite(_sc)) else
                    max(0, min(11, int(_sc * 12))))
    import datetime as _dt
    _day = _dt.datetime.utcfromtimestamp(int(T))
    v["dom83"] = (int(_day.day) - 1) // 5
    v["doy19_83"] = int(_day.strftime("%j")) % 19
    v["pent83"] = (int(_day.day) - 1) % 8
    v["qtr83"] = (int(_day.day) - 1) // 7
    v["mod83"] = int(_day.day) % 7
    v["late83"] = 1 if int(_day.day) > 23 else 0
    return v


def ext_cell_key83(row, T, family, feat=None, m5h1=None):
    v = ext_cell_vals83(row, T, feat=feat, m5h1=m5h1)
    return tuple(v[f] for f in family)


class LossCellOverlay83(O1.LossCellOverlayR1):
    def apply(self, cands, order, best_i, T, walker):
        row = cands[best_i]
        if ext_cell_key83(row, T, self.family, feat=self.feat,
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


def mine_loss_cells83(records, family, min_n=2, min_losses=2,
                      max_win_pct=0.0, feat=None, m5h1=None):
    from collections import defaultdict
    agg = defaultdict(lambda: [0, 0])
    for r in records:
        if r.get("net") is None:
            continue
        k = ext_cell_key83(r, int(r["T"]), family, feat=feat, m5h1=m5h1)
        agg[k][0] += 1
        if r["net"] > 0:
            agg[k][1] += 1
    return [(k, n, w) for k, (n, w) in sorted(agg.items())
            if n >= min_n and (n - w) >= min_losses
            and (w / n) <= max_win_pct]


class FixedAltOverlay83(O1.FixedAltOverlayR1):
    def apply(self, cands, order, best_i, T, walker):
        row = cands[best_i]
        if ext_cell_key83(row, T, self.family, feat=self.feat,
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
