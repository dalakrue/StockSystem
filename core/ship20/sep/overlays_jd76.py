#!/usr/bin/env python3
"""overlays_jd76.py -- ROUND B Sep leg. Token jd76_, disjoint from
jd71_/jd72_/jd73_/jd74_ (new feature names/binnings/sign lags; cells mined
fresh on Sep base records). Mirrors jd74 mechanics: loss-cell flip/redeal,
fixed-alt ALL-20 fill. TP dynamic 50-<100 SL=TP/3 in driver; 48h-cap job
input; 3-day blocker in walker. New m5 lags 462/582/702/822, h1 lags
227/229/233/239 (none in jd71 450/588/690/834/966/1110+149-155, jd72
510/642/766/900+161-169, jd73 402/474/546/618+173-191, jd74
438/558/678/798+197/199/211/223)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_R3W = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..",
    "round3-best-base", "work_juldec"))
if _R3W not in sys.path:
    sys.path.insert(0, _R3W)
import overlays_jd73 as O73  # noqa: E402
import overlays_r1 as O1  # noqa: E402
import core.pc_score as ENG  # noqa: E402


class M5Features76(O73.M5Features73):
    """+ m5sign2402/2214/2226/2238 (new _ret lags 462/582/702/822)."""

    def m5sign2402(self, sym, T):
        r = self._ret(sym, T, 486)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2414(self, sym, T):
        r = self._ret(sym, T, 606)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2426(self, sym, T):
        r = self._ret(sym, T, 726)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2438(self, sym, T):
        r = self._ret(sym, T, 846)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)


class H1FromM5_76(O73.H1FromM5_73):
    """+ h1sign701/603/605/607 (new _ret lags 227/229/233/239)."""

    def h1sign701(self, sym, T):
        r = self._ret(sym, T, 241)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign703(self, sym, T):
        r = self._ret(sym, T, 251)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign705(self, sym, T):
        r = self._ret(sym, T, 257)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign707(self, sym, T):
        r = self._ret(sym, T, 263)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))


def ext_cell_vals76(row, T, feat=None, m5h1=None):
    v = O73.ext_cell_vals73(row, T, feat=feat, m5h1=m5h1)
    for nm in ("m5sign2402", "m5sign2414", "m5sign2426", "m5sign2438"):
        v[nm] = getattr(feat, nm)(row["sym"], T) \
            if (feat is not None and hasattr(feat, nm)) else 0
    for nm in ("h1sign701", "h1sign703", "h1sign705", "h1sign707"):
        v[nm] = getattr(m5h1, nm)(row["sym"], T) \
            if (m5h1 is not None and hasattr(m5h1, nm)) else 0
    _epx = row.get("entry_px")
    v["epx19_76"] = int(round(_epx * 10000)) % 17 if _epx else 0
    v["epx11_76"] = int(round(_epx * 10000)) % 13 if _epx else 0
    _r16 = row.get("ret16") or 0.0
    v["ret16s76"] = (0 if _r16 < -95 else 1 if _r16 < -50 else
                     2 if _r16 < -20 else 3 if _r16 < 20 else
                     4 if _r16 < 50 else 5 if _r16 < 95 else 6)
    _pos = row.get("pos")
    v["pos76"] = min(5, int(_pos * 6)) if _pos is not None else 0
    _grp = {"EUR": 0, "GBP": 0, "CHF": 1, "AUD": 1,
            "JPY": 2, "CAD": 2, "NZD": 3, "USD": 3}
    v["cur76"] = _grp.get(row["sym"][:3], 0)
    v["qcur76"] = _grp.get(row["sym"][3:], 0)
    v["risk76"] = (1 if row["sym"][3:] in ("AUD", "NZD") else
                   2 if row["sym"][:3] == "JPY" or row["sym"][3:] == "CHF" else
                   3 if "GBP" in row["sym"] else 0)
    _sc = row.get("score")
    import math as _math
    v["score76"] = (6 if _sc == float("inf") else
                    0 if (_sc is None or not _math.isfinite(_sc)) else
                    max(0, min(6, int(_sc * 7))))
    import datetime as _dt
    _day = _dt.datetime.utcfromtimestamp(int(T))
    v["dom76"] = (int(_day.day) - 1) // 4
    v["doy11_76"] = int(_day.strftime("%j")) % 13
    v["terc76"] = (int(_day.day) - 1) // 7
    v["qtr76"] = (int(_day.day) - 1) // 6
    return v


def ext_cell_key76(row, T, family, feat=None, m5h1=None):
    v = ext_cell_vals76(row, T, feat=feat, m5h1=m5h1)
    return tuple(v[f] for f in family)


class LossCellOverlay76(O1.LossCellOverlayR1):
    def apply(self, cands, order, best_i, T, walker):
        row = cands[best_i]
        if ext_cell_key76(row, T, self.family, feat=self.feat,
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


def mine_loss_cells76(records, family, min_n=2, min_losses=2,
                      max_win_pct=0.0, feat=None, m5h1=None):
    from collections import defaultdict
    agg = defaultdict(lambda: [0, 0])
    for r in records:
        if r.get("net") is None:
            continue
        k = ext_cell_key76(r, int(r["T"]), family, feat=feat, m5h1=m5h1)
        agg[k][0] += 1
        if r["net"] > 0:
            agg[k][1] += 1
    return [(k, n, w) for k, (n, w) in sorted(agg.items())
            if n >= min_n and (n - w) >= min_losses
            and (w / n) <= max_win_pct]


class FixedAltOverlay76(O1.FixedAltOverlayR1):
    def apply(self, cands, order, best_i, T, walker):
        row = cands[best_i]
        if ext_cell_key76(row, T, self.family, feat=self.feat,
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
