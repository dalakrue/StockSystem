#!/usr/bin/env python3
"""overlays_roq.py RO Nov leg 6/7: ONE new disjoint roq_ family.
Disjoint jd91 (m5 1601/1673/1621/1637, h1 523/541/547/557), Aug roq
(1613/1627/1637/1657, h1 547/557/563/569), Jul roq (1061/1087/1103/1129,
h1 359/367/373/379). New m5 lags 1663/1681/1697/1709, h1 571/577/587/593,
new binnings roq_epx39/33, ret16s/pos/cur/qcur/risk/score/dom/doy/pent/
qtr/dw/wom/late. Cells mined fresh on NR1-final Nov records."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import overlays_jd91 as O91
import overlays_r1 as O1
import core.pc_score as ENG


class M5FeaturesROQ(O91.M5Features91):
    def roqm5sign1663(self, sym, T):
        r = self._ret(sym, T, 1663)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)
    def roqm5sign1681(self, sym, T):
        r = self._ret(sym, T, 1681)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)
    def roqm5sign1697(self, sym, T):
        r = self._ret(sym, T, 1697)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)
    def roqm5sign1709(self, sym, T):
        r = self._ret(sym, T, 1709)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)


class H1FromM5_ROQ(O91.H1FromM5_91):
    def roqh1sign571(self, sym, T):
        r = self._ret(sym, T, 571)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))
    def roqh1sign577(self, sym, T):
        r = self._ret(sym, T, 577)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))
    def roqh1sign587(self, sym, T):
        r = self._ret(sym, T, 587)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))
    def roqh1sign593(self, sym, T):
        r = self._ret(sym, T, 593)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))


def ext_cell_vals_roq(row, T, feat=None, m5h1=None):
    v = O91.ext_cell_vals91(row, T, feat=feat, m5h1=m5h1)
    for nm in ("roqm5sign1663", "roqm5sign1681", "roqm5sign1697",
               "roqm5sign1709"):
        v[nm] = getattr(feat, nm)(row["sym"], T) \
            if (feat is not None and hasattr(feat, nm)) else 0
    for nm in ("roqh1sign571", "roqh1sign577", "roqh1sign587",
               "roqh1sign593"):
        v[nm] = getattr(m5h1, nm)(row["sym"], T) \
            if (m5h1 is not None and hasattr(m5h1, nm)) else 0
    _epx = row.get("entry_px")
    v["roq_epx39"] = int(round(_epx * 10000)) % 39 if _epx else 0
    v["roq_epx33"] = int(round(_epx * 10000)) % 33 if _epx else 0
    _r16 = row.get("ret16") or 0.0
    v["roq_ret16s"] = (0 if _r16 < -173 else 1 if _r16 < -89 else
                       2 if _r16 < -37 else 3 if _r16 < 37 else
                       4 if _r16 < 89 else 5 if _r16 < 173 else 6)
    _pos = row.get("pos")
    v["roq_pos"] = min(12, int(_pos * 13)) if _pos is not None else 0
    _grp = {"AUD": 1, "USD": 3, "EUR": 2, "CAD": 0,
            "GBP": 3, "NZD": 2, "CHF": 0, "JPY": 1}
    v["roq_cur"] = _grp.get(row["sym"][:3], 0)
    v["roq_qcur"] = _grp.get(row["sym"][3:], 0)
    v["roq_risk"] = (0 if row["sym"][3:] in ("AUD", "NZD") else
                     1 if row["sym"][:3] == "JPY" else
                     2 if "EUR" in row["sym"] else 3)
    _sc = row.get("score")
    import math as _m
    v["roq_score"] = (16 if _sc == float("inf") else
                      0 if (_sc is None or not _m.isfinite(_sc)) else
                      max(0, min(16, int(_sc * 17))))
    import datetime as _dt
    _day = _dt.datetime.utcfromtimestamp(int(T))
    _d = int(_day.day)
    v["roq_dom"] = (_d - 1) // 3
    v["roq_doy"] = int(_day.strftime("%j")) % 29
    v["roq_pent"] = (_d - 1) % 13
    v["roq_qtr"] = (_d - 1) // 4
    v["roq_dw"] = _d % 13
    v["roq_late"] = 1 if _d > 17 else 0
    v["roq_wom"] = (_d - 1) // 5
    return v


def ext_cell_key_roq(row, T, family, feat=None, m5h1=None):
    v = ext_cell_vals_roq(row, T, feat=feat, m5h1=m5h1)
    return tuple(v[f] for f in family)


class LossCellOverlayROQ(O1.LossCellOverlayR1):
    def apply(self, cands, order, best_i, T, walker):
        row = cands[best_i]
        if ext_cell_key_roq(row, T, self.family, feat=self.feat,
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


def mine_loss_cells_roq(records, family, min_n=2, min_losses=2,
                        max_win_pct=0.0, feat=None, m5h1=None):
    from collections import defaultdict
    agg = defaultdict(lambda: [0, 0])
    for r in records:
        if r.get("net") is None:
            continue
        k = ext_cell_key_roq(r, int(r["T"]), family, feat=feat, m5h1=m5h1)
        agg[k][0] += 1
        if r["net"] > 0:
            agg[k][1] += 1
    return [(k, n, w) for k, (n, w) in sorted(agg.items())
            if n >= min_n and (n - w) >= min_losses
            and (w / n) <= max_win_pct]


class FixedAltOverlayROQ(O1.FixedAltOverlayR1):
    def apply(self, cands, order, best_i, T, walker):
        row = cands[best_i]
        if ext_cell_key_roq(row, T, self.family, feat=self.feat,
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
