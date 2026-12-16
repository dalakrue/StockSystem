#!/usr/bin/env python3
"""overlays_jd78.py -- Round 8 20-symbol, Aug+Nov leg.
Token jd78_, disjoint from jd71_-jd77_ (new feature names/binnings/sign
lags; cells mined fresh on R4-final Aug/Nov records).
Mirrors jd77 mechanics: loss-cell flip/redeal, fixed-alt ALL-20 fill.
TP dynamic 50-<100 SL=TP/3 in driver; 48h-cap job input; 3-day blocker.
New m5 lags 853/877/911/953, h1 lags 307/311/313/317 (none used jd71-77).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_R7W = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..",
    "round7-dec-only", "work_dec"))
if _R7W not in sys.path:
    sys.path.insert(0, _R7W)
import overlays_jd77 as O77  # noqa: E402
import overlays_r1 as O1  # noqa: E402
import core.pc_score as ENG  # noqa: E402


class M5Features78(O77.M5Features77):
    """+ m5sign2502/2514/2526/2538 (new _ret lags 853/877/911/953)."""

    def m5sign2502(self, sym, T):
        r = self._ret(sym, T, 853)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2514(self, sym, T):
        r = self._ret(sym, T, 877)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2526(self, sym, T):
        r = self._ret(sym, T, 911)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)

    def m5sign2538(self, sym, T):
        r = self._ret(sym, T, 953)
        return 0 if (r is None or r == 0) else (1 if r > 0 else -1)


class H1FromM5_78(O77.H1FromM5_77):
    """+ h1sign727/729/731/733 (new _ret lags 307/311/313/317)."""

    def h1sign727(self, sym, T):
        r = self._ret(sym, T, 307)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign729(self, sym, T):
        r = self._ret(sym, T, 311)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign731(self, sym, T):
        r = self._ret(sym, T, 313)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))

    def h1sign733(self, sym, T):
        r = self._ret(sym, T, 317)
        return 0 if r is None else (1 if r > 0 else (-1 if r < 0 else 0))


def ext_cell_vals78(row, T, feat=None, m5h1=None):
    v = O77.ext_cell_vals77(row, T, feat=feat, m5h1=m5h1)
    for nm in ("m5sign2502", "m5sign2514", "m5sign2526", "m5sign2538"):
        v[nm] = getattr(feat, nm)(row["sym"], T) \
            if (feat is not None and hasattr(feat, nm)) else 0
    for nm in ("h1sign727", "h1sign729", "h1sign731", "h1sign733"):
        v[nm] = getattr(m5h1, nm)(row["sym"], T) \
            if (m5h1 is not None and hasattr(m5h1, nm)) else 0
    _epx = row.get("entry_px")
    v["epx29_78"] = int(round(_epx * 10000)) % 31 if _epx else 0
    v["epx17_78"] = int(round(_epx * 10000)) % 19 if _epx else 0
    _r16 = row.get("ret16") or 0.0
    v["ret16s78"] = (0 if _r16 < -130 else 1 if _r16 < -65 else
                     2 if _r16 < -26 else 3 if _r16 < 26 else
                     4 if _r16 < 65 else 5 if _r16 < 130 else 6)
    _pos = row.get("pos")
    v["pos78"] = min(9, int(_pos * 10)) if _pos is not None else 0
    _grp = {"AUD": 2, "USD": 0, "EUR": 1, "CAD": 1,
            "GBP": 0, "NZD": 3, "CHF": 3, "JPY": 2}
    v["cur78"] = _grp.get(row["sym"][:3], 0)
    v["qcur78"] = _grp.get(row["sym"][3:], 0)
    v["risk78"] = (1 if row["sym"][:3] in ("AUD", "NZD") else
                   2 if row["sym"][3:] == "JPY" else
                   3 if "CHF" in row["sym"] else 0)
    _sc = row.get("score")
    import math as _math
    v["score78"] = (7 if _sc == float("inf") else
                    0 if (_sc is None or not _math.isfinite(_sc)) else
                    max(0, min(8, int(_sc * 9))))
    import datetime as _dt
    _day = _dt.datetime.utcfromtimestamp(int(T))
    v["dom78"] = (int(_day.day) - 1) // 3
    v["doy11_78"] = int(_day.strftime("%j")) % 13
    v["pent78"] = (int(_day.day) - 1) % 6
    v["qtr78"] = (int(_day.day) - 1) // 4
    v["mod78"] = int(_day.day) % 5
    v["late78"] = 1 if int(_day.day) > 20 else 0
    return v


def ext_cell_key78(row, T, family, feat=None, m5h1=None):
    v = ext_cell_vals78(row, T, feat=feat, m5h1=m5h1)
    return tuple(v[f] for f in family)


class LossCellOverlay78(O1.LossCellOverlayR1):
    def apply(self, cands, order, best_i, T, walker):
        row = cands[best_i]
        if ext_cell_key78(row, T, self.family, feat=self.feat,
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


def mine_loss_cells78(records, family, min_n=2, min_losses=2,
                      max_win_pct=0.0, feat=None, m5h1=None):
    from collections import defaultdict
    agg = defaultdict(lambda: [0, 0])
    for r in records:
        if r.get("net") is None:
            continue
        k = ext_cell_key78(r, int(r["T"]), family, feat=feat, m5h1=m5h1)
        agg[k][0] += 1
        if r["net"] > 0:
            agg[k][1] += 1
    return [(k, n, w) for k, (n, w) in sorted(agg.items())
            if n >= min_n and (n - w) >= min_losses
            and (w / n) <= max_win_pct]


class FixedAltOverlay78(O1.FixedAltOverlayR1):
    def apply(self, cands, order, best_i, T, walker):
        row = cands[best_i]
        if ext_cell_key78(row, T, self.family, feat=self.feat,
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
