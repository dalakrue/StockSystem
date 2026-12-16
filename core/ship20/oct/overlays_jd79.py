#!/usr/bin/env python3
"""overlays_jd79.py -- Round 9 20-symbol, Oct leg.
Token jd79_, disjoint from jd71_-jd78_ (new feature names/binnings/sign
lags; cells mined fresh on R4-final Oct records).
Mirrors jd78 mechanics: loss-cell flip/redeal, fixed-alt ALL-20 fill.
TP dynamic 50-<100 SL=TP/3 in driver; 48h-cap job input; 3-day blocker.
New m5 lags 997/1031/1069/1103, h1 lags 331/337/347/353 (none used jd71-78).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_R7W = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..",
    "round8-nearest", "work_augnov"))
if _R7W not in sys.path:
    sys.path.insert(0, _R7W)
import overlays_jd78 as O78  # noqa: E402
import overlays_r1 as O1  # noqa: E402
import core.pc_score as ENG  # noqa: E402


class M5Features79(O78.M5Features78):
    """+ m5sign2550/2514/2526/2538 (new _ret lags 853/877/911/953)."""

    def m5sign2550(self, sym, T):
        r = self._ret(sym, T, 997)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2562(self, sym, T):
        r = self._ret(sym, T, 1031)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2574(self, sym, T):
        r = self._ret(sym, T, 1069)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2586(self, sym, T):
        r = self._ret(sym, T, 1103)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)


class H1FromM5_79(O78.H1FromM5_78):
    """+ h1sign735/729/731/733 (new _ret lags 307/311/313/317)."""

    def h1sign735(self, sym, T):
        r = self._ret(sym, T, 331)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign737(self, sym, T):
        r = self._ret(sym, T, 337)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign739(self, sym, T):
        r = self._ret(sym, T, 347)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign741(self, sym, T):
        r = self._ret(sym, T, 353)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))


def ext_cell_vals79(row, T, feat=None, m5h1=None):
    v = O78.ext_cell_vals78(row, T, feat=feat, m5h1=m5h1)
    for nm in ("m5sign2550", "m5sign2562", "m5sign2574", "m5sign2586"):
        v[nm] = getattr(feat, nm)(row["sym"], T) \
            if (feat is not None and hasattr(feat, nm)) else 0
    for nm in ("h1sign735", "h1sign737", "h1sign739", "h1sign741"):
        v[nm] = getattr(m5h1, nm)(row["sym"], T) \
            if (m5h1 is not None and hasattr(m5h1, nm)) else 0
    _epx = row.get("entry_px")
    v["epx37_79"] = int(round(_epx * 10000)) % 37 if _epx else 0
    v["epx23_79"] = int(round(_epx * 10000)) % 23 if _epx else 0
    _r16 = row.get("ret16") or 0.0
    v["ret16s79"] = (0 if _r16 < -150 else 1 if _r16 < -75 else
                     2 if _r16 < -30 else 3 if _r16 < 30 else
                     4 if _r16 < 75 else 5 if _r16 < 150 else 6)
    _pos = row.get("pos")
    v["pos79"] = min(10, int(_pos * 11)) if _pos is not None else 0
    _grp = {"AUD": 3, "USD": 1, "EUR": 2, "CAD": 0,
            "GBP": 1, "NZD": 0, "CHF": 2, "JPY": 3}
    v["cur79"] = _grp.get(row["sym"][:3], 0)
    v["qcur79"] = _grp.get(row["sym"][3:], 0)
    v["risk79"] = (1 if row["sym"][:3] in ("AUD", "NZD") else
                   2 if row["sym"][3:] == "JPY" else
                   3 if "CHF" in row["sym"] else 0)
    _sc = row.get("score")
    import math as _math
    v["score79"] = (7 if _sc == float("inf") else
                    0 if (_sc is None or not _math.isfinite(_sc)) else
                    max(0, min(9, int(_sc * 10))))
    import datetime as _dt
    _day = _dt.datetime.utcfromtimestamp(int(T))
    v["dom79"] = (int(_day.day) - 1) // 4
    v["doy17_79"] = int(_day.strftime("%j")) % 17
    v["pent79"] = (int(_day.day) - 1) % 7
    v["qtr79"] = (int(_day.day) - 1) // 6
    v["mod79"] = int(_day.day) % 6
    v["late79"] = 1 if int(_day.day) > 21 else 0
    return v


def ext_cell_key79(row, T, family, feat=None, m5h1=None):
    v = ext_cell_vals79(row, T, feat=feat, m5h1=m5h1)
    return tuple(v[f] for f in family)


class LossCellOverlay79(O1.LossCellOverlayR1):
    def apply(self, cands, order, best_i, T, walker):
        row = cands[best_i]
        if ext_cell_key79(row, T, self.family, feat=self.feat,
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


def mine_loss_cells79(records, family, min_n=2, min_losses=2,
                      max_win_pct=0.0, feat=None, m5h1=None):
    from collections import defaultdict
    agg = defaultdict(lambda: [0, 0])
    for r in records:
        if r.get("net") is None:
            continue
        k = ext_cell_key79(r, int(r["T"]), family, feat=feat, m5h1=m5h1)
        agg[k][0] += 1
        if r["net"] > 0:
            agg[k][1] += 1
    return [(k, n, w) for k, (n, w) in sorted(agg.items())
            if n >= min_n and (n - w) >= min_losses
            and (w / n) <= max_win_pct]


class FixedAltOverlay79(O1.FixedAltOverlayR1):
    def apply(self, cands, order, best_i, T, walker):
        row = cands[best_i]
        if ext_cell_key79(row, T, self.family, feat=self.feat,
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
