#!/usr/bin/env python3
"""overlays_rpq.py RP Nov leg: ONE new disjoint rpq_ family.
Disjoint Nov roq (m5 1663/1681/1697/1709, h1 571/577/587/593, epx39/33),
jd91 (m5sign lags 1267/1277/1291/1301 + 1601/1673/1621/1637, h1 lags
391/419/421/431 + 523/541/547/557), Jul rpq (m5 1151/1163/1171/1181,
h1 389/397/401/409, epx43/31), Aug rpq (m5 1711/1723/1733/1741,
h1 577/587/593/601, epx41/29). New m5 lags 1753/1763/1777/1787,
h1 lags 607/613/617/619, new binnings rpq_epx37/27, ret16s/pos/cur/
qcur/risk/score/dom/doy/pent/qtr/dw/wom/late (shifted constants).
Cells mined fresh on NR1-final Nov records. Subclasses roq overlays so
the Round O roq candidate refields through the same feat objects."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import overlays_roq as OQ
import core.pc_score as ENG


class M5FeaturesRPQ(OQ.M5FeaturesROQ):
    def rpqm5sign1753(self, sym, T):
        r = self._ret(sym, T, 1753)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)
    def rpqm5sign1763(self, sym, T):
        r = self._ret(sym, T, 1763)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)
    def rpqm5sign1777(self, sym, T):
        r = self._ret(sym, T, 1777)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)
    def rpqm5sign1787(self, sym, T):
        r = self._ret(sym, T, 1787)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)


class H1FromM5_RPQ(OQ.H1FromM5_ROQ):
    def rpqh1sign607(self, sym, T):
        r = self._ret(sym, T, 607)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))
    def rpqh1sign613(self, sym, T):
        r = self._ret(sym, T, 613)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))
    def rpqh1sign617(self, sym, T):
        r = self._ret(sym, T, 617)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))
    def rpqh1sign619(self, sym, T):
        r = self._ret(sym, T, 619)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))


def ext_cell_vals_rpq(row, T, feat=None, m5h1=None):
    v = OQ.ext_cell_vals_roq(row, T, feat=feat, m5h1=m5h1)
    for nm in ("rpqm5sign1753", "rpqm5sign1763", "rpqm5sign1777",
               "rpqm5sign1787"):
        v[nm] = getattr(feat, nm)(row["sym"], T) \
            if (feat is not None and hasattr(feat, nm)) else 0
    for nm in ("rpqh1sign607", "rpqh1sign613", "rpqh1sign617",
               "rpqh1sign619"):
        v[nm] = getattr(m5h1, nm)(row["sym"], T) \
            if (m5h1 is not None and hasattr(m5h1, nm)) else 0
    _epx = row.get("entry_px")
    v["rpq_epx37"] = int(round(_epx * 10000)) % 37 if _epx else 0
    v["rpq_epx27"] = int(round(_epx * 10000)) % 27 if _epx else 0
    _r16 = row.get("ret16") or 0.0
    v["rpq_ret16s"] = (0 if _r16 < -149 else 1 if _r16 < -73 else
                       2 if _r16 < -29 else 3 if _r16 < 29 else
                       4 if _r16 < 73 else 5 if _r16 < 149 else 6)
    _pos = row.get("pos")
    v["rpq_pos"] = min(10, int(_pos * 11)) if _pos is not None else 0
    _grp = {"AUD": 2, "USD": 0, "EUR": 3, "CAD": 1,
            "GBP": 0, "NZD": 3, "CHF": 1, "JPY": 2}
    v["rpq_cur"] = _grp.get(row["sym"][:3], 0)
    v["rpq_qcur"] = _grp.get(row["sym"][3:], 0)
    v["rpq_risk"] = (0 if row["sym"][:3] in ("AUD", "NZD") else
                     1 if row["sym"][3:] == "JPY" else
                     2 if "CHF" in row["sym"] else 3)
    _sc = row.get("score")
    import math as _m
    v["rpq_score"] = (18 if _sc == float("inf") else
                      0 if (_sc is None or not _m.isfinite(_sc)) else
                      max(0, min(18, int(_sc * 19))))
    import datetime as _dt
    _day = _dt.datetime.utcfromtimestamp(int(T))
    _d = int(_day.day)
    v["rpq_dom"] = (_d + 1) // 3
    v["rpq_doy"] = int(_day.strftime("%j")) % 31
    v["rpq_pent"] = (_d + 3) % 11
    v["rpq_qtr"] = _d // 4
    v["rpq_dw"] = (_d + 5) % 11
    v["rpq_late"] = 1 if _d > 19 else 0
    v["rpq_wom"] = _d // 6
    return v


def ext_cell_key_rpq(row, T, family, feat=None, m5h1=None):
    v = ext_cell_vals_rpq(row, T, feat=feat, m5h1=m5h1)
    return tuple(v[f] for f in family)


class LossCellOverlayRPQ(OQ.LossCellOverlayROQ):
    def apply(self, cands, order, best_i, T, walker):
        row = cands[best_i]
        if ext_cell_key_rpq(row, T, self.family, feat=self.feat,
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


def mine_loss_cells_rpq(records, family, min_n=2, min_losses=2,
                        max_win_pct=0.0, feat=None, m5h1=None):
    from collections import defaultdict
    agg = defaultdict(lambda: [0, 0])
    for r in records:
        if r.get("net") is None:
            continue
        k = ext_cell_key_rpq(r, int(r["T"]), family, feat=feat, m5h1=m5h1)
        agg[k][0] += 1
        if r["net"] > 0:
            agg[k][1] += 1
    return [(k, n, w) for k, (n, w) in sorted(agg.items())
            if n >= min_n and (n - w) >= min_losses
            and (w / n) <= max_win_pct]


class FixedAltOverlayRPQ(OQ.FixedAltOverlayROQ):
    def apply(self, cands, order, best_i, T, walker):
        row = cands[best_i]
        if ext_cell_key_rpq(row, T, self.family, feat=self.feat,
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
