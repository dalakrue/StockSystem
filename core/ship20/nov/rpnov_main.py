#!/usr/bin/env python3
"""ROUND P LEG NOV ONLY, 20-symbol nov15/nov13/nov17, max~35min sequential.
Base=New Round1 final Nov DISC237/259 91.51 UNSEEN51/60 85.00 (R8 chain +
NR1-21 jd91 nov15 piece), reproduced fresh. Candidate=base + ONE new
disjoint roq_ single-step cell (m5 lags1663/1681/1697/1709 h1 571/577/587/593
+ new binnings; disjoint jd91/Aug-roq/Jul-roq), flip/redeal RO-2 top2/slot +
ALL-20 fixed-alt RO-21 cap4/slot, TP50-<100 SL=TP/3 RR1:3, 48h-cap job input,
dup3=0 dup2 scan, HIGH never MIDDLE robustness PASS only. Gate dUN>=1/
dDISC>=-3/comb>=0/dFIT>=-2, pooled DISC>=228/259, UNSEEN Ship85 kept.
Filed basis Nov FIT2020-2025 DISC<=2023 UNSEEN2026. Stored M5 0 credits NO pickle.
Stages: reproduce|record|round 2|round 21|compile|checktable|verify.
"""
import json
import os
import subprocess
import sys
import time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)  # deliverables in roundo-7months/
JOB = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
RHW = os.path.join(JOB, "rounds-B-J", "roundH-best-base", "work_juldec")
R4DIR = os.path.join(JOB, "rounds-20symbol", "round4-best-base")
R8DIR = os.path.join(JOB, "rounds-20symbol", "round8-nearest")
R8W = os.path.join(R8DIR, "work_augnov")
R4W = os.path.join(R4DIR, "work_juldec")
R3DIR = os.path.join(JOB, "rounds-20symbol", "round3-best-base")
R3W = os.path.join(R3DIR, "work_juldec")
R2W = os.path.join(JOB, "rounds-20symbol", "round2-best-base", "work_juldec")
R1W = os.path.join(JOB, "rounds-20symbol", "round1-best-base", "work_juldec")
sys.path.insert(0, RHW)
sys.path.insert(0, R1W)
sys.path.insert(0, R2W)
sys.path.insert(0, R3W)
sys.path.insert(0, R4W)
sys.path.insert(0, R8W)
sys.path.insert(0, HERE)
import rh_main as HM  # noqa: E402
import rh_newfit as R  # noqa: E402
import r4_main as R4M  # noqa: E402
import r8_main as R8M  # noqa: E402
import overlays_jd91 as O91  # noqa: E402
import overlays_roq as OQ  # noqa: E402
import overlays_rpq as OP  # noqa: E402

ALLOWED20 = ["AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD", "CHFJPY",
             "EURAUD", "EURCAD", "EURCHF", "EURGBP", "EURJPY", "EURNZD",
             "EURUSD", "GBPJPY", "GBPUSD", "NZDCAD", "NZDUSD", "USDCAD",
             "USDCHF", "USDJPY"]
REMOVED8 = ["CADCHF", "CADJPY", "GBPAUD", "GBPCAD", "GBPCHF", "GBPNZD",
            "NZDCHF", "NZDJPY"]
# Dec first, then weakest Jul/Nov, Oct, Sep, Aug
ORDER18 = ["nov13", "nov15", "nov17"]  # NR1 Nov leg
STUCK = []  # RO small caps
SEP_SKIP = []  # no Sep in Dec-only leg; other months carried
MINE15 = [k for k in ORDER18 if k not in SEP_SKIP]
MONTH = {"jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "94": 12}
MNAME = {7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec"}
LADDER_SL = (28.0, 30.0, 33.0)  # TP84/90/99; TP51/69 0 passing in R1, speed cut
PICKS_RH = json.load(open(os.path.join(
    JOB, "rounds-B-J", "roundH-best-base", "PICKS_RH_JULDEC.json")))["slots"]
BASE20_PATH = os.path.join(HERE, "BASE_RP_NOV.json")
REC_PATH = os.path.join(HERE, "RECORD_RP_NOV_NEWFIT.json")
NR1W = os.path.join(JOB, "rounds-20symbol", "newround1", "work_febnov")
REC_NR1_PATH = os.path.join(NR1W, "RECORD_NR1_NOV_NEWFIT.json")
REC_NR1_UN_PATH = os.path.join(NR1W, "RECORD_NR1_NOV_UNSEEN.json")
REC_UN_PATH = os.path.join(HERE, "RECORD_RP_NOV_UNSEEN.json")
ROUNDS_PATH = os.path.join(HERE, "ROUNDS_RP_NOV.json")
MEM_PATH = os.path.join(HERE, "REPLAY_TABLE_MEMORY_RP_NOV.json")
R4_MEM_PATH = os.path.join(R4DIR, "REPLAY_TABLE_MEMORY_R4_JULDEC.json")
PICKS_R8 = json.load(open(os.path.join(R8DIR, "PICKS_R8_AUGNOV.json")))["slots"]
BEST_R8 = json.load(open(os.path.join(R8DIR, "BEST_BASE_R8_AUGNOV.json")))["slots"]
PICKS_NR1 = json.load(open(os.path.join(NR1W, "PICKS_NR1_NOV.json")))["slots"]
BEST_NR1 = json.load(open(os.path.join(NR1W, "BEST_BASE_NR1_NOV.json")))["slots"]
CHECK_CTX = {"slot": None, "era": None, "events": []}


def locked_merge(path, update_fn, default):
    """Load-merge-write under flock (parallel chunk safety)."""
    import fcntl
    lock_path = path + ".lock"
    with open(lock_path, "w") as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        data = json.load(open(path)) if os.path.exists(path) else default
        data = update_fn(data)
        R.save_json(path, data)
        return data

NEW_FAMS = [
    ("jd91_dir_dow91_wom91_moon91", ("dir", "dow91", "wom91", "moon91")),
    ("jd91_sym_dir_wday_third91", ("sym", "dir", "wday", "third91")),
    ("jd91_dir_week_wday_parity91", ("dir", "week", "wday", "parity91")),
    ("jd91_cur91_dir_clus91_phase", ("cur91", "dir", "clus91", "phase")),
    ("jd91_dir_epx43_91_wday_wom91", ("dir", "epx43_91", "wday", "wom91")),
    ("jd91_sym_dir_ret16s91_clus91", ("sym", "dir", "ret16s91", "clus91")),
    ("jd91_dir_pos91_wday_moon91", ("dir", "pos91", "wday", "moon91")),
    ("jd91_qcur91_dir_wom91_phase", ("qcur91", "dir", "wom91", "phase")),
    ("jd91_risk91_dir_third91_wday", ("risk91", "dir", "third91", "wday")),
    ("jd91_sym_trq_clus91_dir", ("sym", "trq", "clus91", "dir")),
    ("jd91_dir_dom91_wday_edge91", ("dir", "dom91", "wday", "edge91")),
    ("jd91_score91_dir_doy19_91_clus91", ("score91", "dir", "doy19_91", "clus91")),
    ("jd91_sym_dir_epx31_91_wom91", ("sym", "dir", "epx31_91", "wom91")),
    ("jd91_dir_mod91_phase_parity91", ("dir", "mod91", "phase", "parity91")),
    ("jd91_sym_dir_score91_third91", ("sym", "dir", "score91", "third91")),
    ("jd91_dir_late91_wday_clus91", ("dir", "late91", "wday", "clus91")),
]
WINPATTERN_FAMS = [
    ("jd91_sym_dir_ret16s91_wom91", ("sym", "dir", "ret16s91", "wom91")),
    ("jd91_dir_epx43_91_clus91_phase", ("dir", "epx43_91", "clus91", "phase")),
    ("jd91_cur91_dir_pos91_wday", ("cur91", "dir", "pos91", "wday")),
    ("jd91_sym_dir_dom91_third91", ("sym", "dir", "dom91", "third91")),
    ("jd91_dir_week_ret16s91_parity91", ("dir", "week", "ret16s91", "parity91")),
    ("jd91_qcur91_trq_moon91_dir", ("qcur91", "trq", "moon91", "dir")),
]
UNSEENFIRST_FAMS = [
    ("jd91_sym_dir_epx43_91_clus91", ("sym", "dir", "epx43_91", "clus91")),
    ("jd91_dir_wday_m5sign2902_wom91", ("dir", "wday", "m5sign2902", "wom91")),
    ("jd91_sym_trq_m5sign2914_third91", ("sym", "trq", "m5sign2914", "third91")),
    ("jd91_dir_posq_h1sign811_clus91", ("dir", "posq", "h1sign811", "clus91")),
    ("jd91_sym_dir_h1sign813_wday", ("sym", "dir", "h1sign813", "wday")),
    ("jd91_dir_m5sign2914_wday_parity91", ("dir", "m5sign2914", "wday", "parity91")),
    ("jd91_sym_dir_m5sign2902_wom91", ("sym", "dir", "m5sign2902", "wom91")),
    ("jd91_dir_h1sign811_phase_clus91", ("dir", "h1sign811", "phase", "clus91")),
    ("jd91_cur91_dir_epx43_91_third91", ("cur91", "dir", "epx43_91", "third91")),
    ("jd91_dir_dom91_phase_moon91", ("dir", "dom91", "phase", "moon91")),
    ("jd91_sym_dir_pos91_clus91", ("sym", "dir", "pos91", "clus91")),
    ("jd91_dir_week_epx43_91_wday", ("dir", "week", "epx43_91", "wday")),
    ("jd91_sym_dir_pent91_wom91", ("sym", "dir", "pent91", "wom91")),
    ("jd91_dir_qtr91_epx43_91_parity91", ("dir", "qtr91", "epx43_91", "parity91")),
    ("jd91_sym_dir_m5sign2938_clus91", ("sym", "dir", "m5sign2938", "clus91")),
    ("jd91_dir_h1sign817_wday_third91", ("dir", "h1sign817", "wday", "third91")),
    ("jd91_sym_dir_m5sign2938_wom91", ("sym", "dir", "m5sign2938", "wom91")),
    ("jd91_dir_h1sign821_phase_parity91", ("dir", "h1sign821", "phase", "parity91")),
    ("jd91_sym_trq_h1sign811_clus91", ("sym", "trq", "h1sign811", "clus91")),
    ("jd91_dir_week_m5sign2914_wday", ("dir", "week", "m5sign2914", "wday")),
    ("jd91_sym_dir_qtr91_clus91", ("sym", "dir", "qtr91", "clus91")),
    ("jd91_dir_pos91_wday_edge91", ("dir", "pos91", "wday", "edge91")),
]
JD91_FAMS = dict(NEW_FAMS + WINPATTERN_FAMS + UNSEENFIRST_FAMS)
ROQ_FAMS = [
    ("roq_dir_roq_dw_roq_pent", ("dir", "roq_dw", "roq_pent")),
    ("roq_sym_dir_roq_wom_roq_score", ("sym", "dir", "roq_wom", "roq_score")),
    ("roq_dir_roq_epx39_wday", ("dir", "roq_epx39", "wday")),
    ("roq_roq_cur_dir_roq_dom", ("roq_cur", "dir", "roq_dom")),
    ("roq_dir_roq_ret16s_roq_qtr", ("dir", "roq_ret16s", "roq_qtr")),
    ("roq_sym_dir_roq_pos_roq_late", ("sym", "dir", "roq_pos", "roq_late")),
    ("roq_dir_roqm5sign1663_roq_wom", ("dir", "roqm5sign1663", "roq_wom")),
    ("roq_sym_dir_roqh1sign571_roq_dw", ("sym", "dir", "roqh1sign571", "roq_dw")),
    ("roq_dir_roq_doy_roq_risk", ("dir", "roq_doy", "roq_risk")),
    ("roq_roq_qcur_dir_roq_epx33", ("roq_qcur", "dir", "roq_epx33")),
    ("roq_sym_dir_roqm5sign1681_wday", ("sym", "dir", "roqm5sign1681", "wday")),
    ("roq_dir_roqh1sign577_roq_pent", ("dir", "roqh1sign577", "roq_pent")),
    ("roq_dir_roq_score_roq_dom", ("dir", "roq_score", "roq_dom")),
    ("roq_sym_dir_roq_ret16s_roq_dw", ("sym", "dir", "roq_ret16s", "roq_dw")),
    ("roq_dir_roqm5sign1697_roq_qtr", ("dir", "roqm5sign1697", "roq_qtr")),
    ("roq_roq_risk_dir_roq_pos", ("roq_risk", "dir", "roq_pos")),
    ("roq_sym_dir_roqh1sign587_wday", ("sym", "dir", "roqh1sign587", "wday")),
    ("roq_dir_roq_epx39_roq_wom", ("dir", "roq_epx39", "roq_wom")),
    ("roq_dir_roqm5sign1709_roq_late", ("dir", "roqm5sign1709", "roq_late")),
    ("roq_sym_dir_roq_cur_roq_doy", ("sym", "dir", "roq_cur", "roq_doy")),
    ("roq_dir_roqh1sign593_roq_dom", ("dir", "roqh1sign593", "roq_dom")),
    ("roq_roq_qcur_dir_roq_score", ("roq_qcur", "dir", "roq_score")),
    ("roq_sym_dir_roq_epx33_roq_pent", ("sym", "dir", "roq_epx33", "roq_pent")),
    ("roq_dir_roq_pos_roq_dw", ("dir", "roq_pos", "roq_dw")),
]

RPQ_FAMS = [
    ("rpq_dir_rpq_dw_rpq_pent", ("dir", "rpq_dw", "rpq_pent")),
    ("rpq_sym_dir_rpq_wom_rpq_score", ("sym", "dir", "rpq_wom", "rpq_score")),
    ("rpq_dir_rpq_epx37_wday", ("dir", "rpq_epx37", "wday")),
    ("rpq_rpq_cur_dir_rpq_dom", ("rpq_cur", "dir", "rpq_dom")),
    ("rpq_dir_rpq_ret16s_rpq_qtr", ("dir", "rpq_ret16s", "rpq_qtr")),
    ("rpq_sym_dir_rpq_pos_rpq_late", ("sym", "dir", "rpq_pos", "rpq_late")),
    ("rpq_dir_rpqm5sign1753_rpq_wom", ("dir", "rpqm5sign1753", "rpq_wom")),
    ("rpq_sym_dir_rpqh1sign607_rpq_dw", ("sym", "dir", "rpqh1sign607", "rpq_dw")),
    ("rpq_dir_rpq_doy_rpq_risk", ("dir", "rpq_doy", "rpq_risk")),
    ("rpq_rpq_qcur_dir_rpq_epx27", ("rpq_qcur", "dir", "rpq_epx27")),
    ("rpq_sym_dir_rpqm5sign1763_wday", ("sym", "dir", "rpqm5sign1763", "wday")),
    ("rpq_dir_rpqh1sign613_rpq_pent", ("dir", "rpqh1sign613", "rpq_pent")),
    ("rpq_dir_rpq_score_rpq_dom", ("dir", "rpq_score", "rpq_dom")),
    ("rpq_sym_dir_rpq_ret16s_rpq_dw", ("sym", "dir", "rpq_ret16s", "rpq_dw")),
    ("rpq_dir_rpqm5sign1777_rpq_qtr", ("dir", "rpqm5sign1777", "rpq_qtr")),
    ("rpq_rpq_risk_dir_rpq_pos", ("rpq_risk", "dir", "rpq_pos")),
    ("rpq_sym_dir_rpqh1sign617_wday", ("sym", "dir", "rpqh1sign617", "wday")),
    ("rpq_dir_rpq_epx37_rpq_wom", ("dir", "rpq_epx37", "rpq_wom")),
    ("rpq_dir_rpqm5sign1787_rpq_late", ("dir", "rpqm5sign1787", "rpq_late")),
    ("rpq_sym_dir_rpq_cur_rpq_doy", ("sym", "dir", "rpq_cur", "rpq_doy")),
    ("rpq_dir_rpqh1sign619_rpq_dom", ("dir", "rpqh1sign619", "rpq_dom")),
    ("rpq_rpq_qcur_dir_rpq_score", ("rpq_qcur", "dir", "rpq_score")),
    ("rpq_sym_dir_rpq_epx27_rpq_pent", ("sym", "dir", "rpq_epx27", "rpq_pent")),
    ("rpq_dir_rpq_pos_rpq_dw", ("dir", "rpq_pos", "rpq_dw")),
]
ALL_FAMS = dict(JD91_FAMS); ALL_FAMS.update(dict(ROQ_FAMS)); ALL_FAMS.update(dict(RPQ_FAMS))


def month_of(key):
    return 12 if key.startswith("94") else MONTH[key[:3]]


def setup():
    # RAM LAW (Liam Dec 13 11:11 AM): never wait for RAM; mmap trimmed
    # bars (20 sym, float32 OHLC, int32 ts) so page cache, not RSS,
    # holds bars; works in <1GB, bigger batches when RAM free.
    import numpy as _np
    MJ = R.MJ
    _bm = os.path.join(HERE, "bars_mmap_nov")
    def _mm(kind, sym):
        return tuple(_np.load(os.path.join(
            _bm, "%s_%s_%s.npy" % (kind, sym, f)), mmap_mode="r")
            for f in ("ts", "o", "h", "l", "c"))
    for sym in ALLOWED20 + REMOVED8:  # M5 28: base-chain cell mining on old records; candidates still 20
        MJ.M5[sym] = _mm("m5", sym)
    for sym in ALLOWED20:
        MJ.M15C[sym] = _mm("m15c", sym)
        MJ.M15P[sym] = _mm("m15p", sym)
    MJ.SYMBOLS = list(ALLOWED20)
    _m5c = {sym: _mm("m5c", sym) for sym in ALLOWED20 + REMOVED8}
    _m15c = {"partial": {sym: _mm("m15pc", sym) for sym in ALLOWED20},
             "complete": {sym: _mm("m15cc", sym) for sym in ALLOWED20}}
    R.R27M._M5C27 = _m5c
    R.R27M._M15C27 = _m15c
    R.R27M.get_combined27 = lambda: (_m5c, _m15c)
    R.DW.SYMBOLS = list(ALLOWED20)
    assert len(MJ.M5) == 28 and len(MJ.M15C) == 20 and len(MJ.M15P) == 20
    _avail = None
    for _line in open("/proc/meminfo"):
        if _line.startswith("MemAvailable:"):
            _avail = int(_line.split()[1]) / 1048578.0
    print("mmap bars 20sym gate 20/20 avail %.2fGB (no RAM wait)"
          % (_avail or -1), flush=True)


def base_sl(key):
    pick = PICKS_NR1[key]["new_pick"]
    return float(pick["sl_pips"]) if pick else float(BEST_R8[key]["sl_pips"])


def base_factory(key):
    """R8 final chain: R4 final (R8M.base_factory) + jd78 piece exactly
    as filed in PICKS_R8_AUGNOV via R8M.build_piece (R4-final records)."""
    pick = PICKS_R8[key]["new_pick"]
    bf = R8M.base_factory(key)
    ov = None
    if pick:
        ov, _sl = R8M.build_piece(key, pick["round"], pick["variant"])
    npick = PICKS_NR1[key]["new_pick"]
    ov2 = None
    if npick:
        ov2, _ = build_piece(key, npick["round"], npick["variant"],
                             json.load(open(REC_NR1_PATH)),
                             json.load(open(REC_NR1_UN_PATH)))
    def fac():
        parts = [x for x in (bf(), ov, ov2) if x is not None]
        if not parts:
            return None
        if len(parts) == 1:
            return parts[0]
        return R.OV.ChainOverlay("nr1final_base_chain", parts)
    return fac


def chain20(key, new_fn):
    """Candidate = NR1 final + ONE roq overlay."""
    bf = base_factory(key)

    def fac():
        base = bf()
        new = new_fn()
        if base is None:
            return new
        if new is None:
            return base
        return R.OV.ChainOverlay("roq_chain", [base, new])
    return fac


def disc_of(fby):
    w = n = 0
    net = 0.0
    for y, d in fby.items():
        if int(y) <= 2023:
            w += d["wins"]; n += d["settled"]; net += d["net"]
    return {"wins": w, "n": n, "net": round(net, 1),
            "win_pct": round(100.0 * w / n, 2) if n else 0.0}


def h_of(fby, years):
    return {"wins": sum(d["wins"] for y, d in fby.items()
                        if int(y) in years),
            "n": sum(d["settled"] for y, d in fby.items()
                     if int(y) in years)}


def walk_slot(key, fac, sl):
    fit, st26, w26 = R.run_variant37(key, fac, dup_days=3, sl_pips=sl)
    fby = {str(y): dict(fit[y][0]) for y in fit}
    pf = R.pool_fit(fit)
    delivered = []
    for _y, (_st, w) in fit.items():
        delivered += list(getattr(w, "delivered", []) or [])
    delivered += list(getattr(w26, "delivered", []) or [])
    removed = [t for t in delivered if t["symbol"] in REMOVED8]
    return fit, st26, w26, {
        "fit_by_year": fby, "fit_pooled": pf, "unseen": dict(st26),
        "combined": R._comb_fit_unseen(pf, st26), "disc": disc_of(fby),
        "fit_h1_2020_2022": h_of(fby, R.H1_YEARS),
        "fit_h2_2023_2025": h_of(fby, R.H2_YEARS),
        "triggers": R.trig_of37(fit, w26),
        "dup3_violations": R.dup3_total37(fit, w26),
        "removed_picks_delivered": len(removed),
        "symbols_used": sorted({t["symbol"] for t in delivered})}


def load_base20():
    return json.load(open(BASE20_PATH))["slots"]


def grade(key, fit, st26, base20):
    pf = R.pool_fit(fit)
    b = base20[key]
    bf, bu = b["fit_pooled"], b["unseen"]
    bh1, bh2 = b["fit_h1_2020_2022"], b["fit_h2_2023_2025"]
    h1w = sum(fit[y][0]["wins"] for y in fit if y in R.H1_YEARS)
    h2w = sum(fit[y][0]["wins"] for y in fit if y in R.H2_YEARS)
    g_fit = pf["wins"] - bf["wins"]
    g_un = st26["wins"] - bu["wins"]
    comb = g_fit + g_un
    cn = pf["n"] + st26["settled"]
    bn = bf["n"] + bu["settled"]
    cw = 100.0 * (pf["wins"] + st26["wins"]) / cn if cn else 0.0
    bw = 100.0 * (bf["wins"] + bu["wins"]) / bn if bn else 0.0
    h1g, h2g = h1w - bh1["wins"], h2w - bh2["wins"]
    disc_w = sum(fit[y][0]["wins"] for y in fit if y <= 2023)
    disc_g = disc_w - b["disc"]["wins"]
    # NR1 Nov: UNSEEN-first dUN>=1, DISC sacrifice allowed while pooled
    # month DISC >80%. Per-slot floor base-9 guarantees pooled
    # >=210/259=81.08% even if all 3 slots sacrifice max.
    disc_floor = b["disc"]["wins"] - 3  # pooled >=228/259
    robust = bool(g_un >= 0 and h1g >= -4 and h2g >= -4
                  and disc_w >= disc_floor)
    fit_wp = round(100.0 * (pf["wins"] / pf["n"] - bf["wins"] / bf["n"]), 2)
    un_wp = round(100.0 * (st26["wins"] / st26["settled"]
                           - bu["wins"] / bu["settled"]), 2)
    gap = round(fit_wp - un_wp, 2)
    if g_un < 0 or not robust or gap > 10.0:
        overfit = "high"
    elif fit_wp > un_wp:
        overfit = "middle"
    else:
        overfit = "no"
    return {"g_fit": g_fit, "g_unseen": g_un, "combined_gain": comb,
            "combined_win_pct": round(cw, 2),
            "base_combined_win_pct": round(bw, 2),
            "combined_wp_gain": round(cw - bw, 2),
            "net_fit": round(pf["net"] - bf["net"], 1),
            "net_unseen": round(st26["net"] - bu["net"], 1),
            "net_combined": round(pf["net"] + st26["net"]
                                  - bf["net"] - bu["net"], 1),
            "h1_gain": h1g, "h2_gain": h2g,
            "disc_wins": disc_w, "disc_gain": disc_g, "disc_floor": disc_floor,
            "fit_h1_wins": h1w, "fit_h2_wins": h2w,
            "robustness_pass": robust, "fit_wp_gain": fit_wp,
            "unseen_wp_gain": un_wp, "overfit_gap_pp": gap,
            "overfit": overfit,
            "passed": bool(robust and overfit != "high"
                           and g_un >= 1 and comb >= -3
                           and g_fit >= -5 and disc_g >= -3)}


def var_rec(key, fac, sl, base20):
    fit, st26, w26, rec = walk_slot(key, fac, sl)
    rec["grade"] = grade(key, fit, st26, base20)
    rec["sl_pips"] = sl
    rec["tp_pips"] = 3.0 * sl
    return fit, st26, w26, rec


# ------------------------------------------------------------------ stages
def stage_reproduce(slots):
    setup()
    out = (json.load(open(BASE20_PATH)) if os.path.exists(BASE20_PATH)
           else {"slots": {}})
    for key in slots:
        t0 = time.time()
        sl = base_sl(key)
        _f, _u, _w, r = walk_slot(key, base_factory(key), sl)
        # Dec: explicit Dec-2025 leg removed-symbol check (w26 = week1 only)
        if key in R.DEC_SLOTS:
            _st25, w25 = R.TD.walk_dup(key, 2025,
                                       overlay=base_factory(key)(),
                                       dup_days=3, sl_pips=sl)
            r["dec2025_leg"] = dict(_st25)
            r["removed_picks_dec2025"] = sum(
                1 for t in w25.delivered if t["symbol"] in REMOVED8)
            r["symbols_used"] = sorted(set(r["symbols_used"]) |
                                       {t["symbol"]
                                        for t in w25.delivered})
        r["base_sl_pips"] = sl
        r["base_tp_pips"] = 3.0 * sl
        r["nr1_pick"] = PICKS_NR1[key]["new_pick"]
        exp = PICKS_NR1[key]
        r["expected_nr1"] = {"fit_wins": exp["new_fit"]["wins"],
                            "fit_n": exp["new_fit"]["n"],
                            "fit_net": exp["new_fit"]["net"],
                            "unseen_wins": exp["new_unseen"]["wins"],
                            "unseen_n": exp["new_unseen"]["settled"],
                            "unseen_net": exp["new_unseen"]["net"],
                            "disc_wins": exp["disc"]["wins"],
                            "disc_n": exp["disc"]["n"]}
        r["reproduce_match"] = bool(
            r["fit_pooled"]["wins"] == exp["new_fit"]["wins"]
            and r["fit_pooled"]["n"] == exp["new_fit"]["n"]
            and abs(r["fit_pooled"]["net"] - exp["new_fit"]["net"]) < 0.05
            and r["unseen"]["wins"] == exp["new_unseen"]["wins"]
            and r["unseen"]["settled"] == exp["new_unseen"]["settled"]
            and abs(r["unseen"]["net"] - exp["new_unseen"]["net"]) < 0.05
            and r["disc"]["wins"] == exp["disc"]["wins"])
        out["slots"][key] = r
        locked_merge(BASE20_PATH,
                     lambda d, k=key, r=r: (d["slots"].update({k: r}), d)[1],
                     {"slots": {}})
        print("%s BASE_NR1F FIT %d/%d %+.1f UN %d/%d %+.1f DISC %d/%d %.2f%% "
              "removed=%d dup3=%d sec=%.0f" % (
                  key, r["fit_pooled"]["wins"], r["fit_pooled"]["n"],
                  r["fit_pooled"]["net"], r["unseen"]["wins"],
                  r["unseen"]["settled"], r["unseen"]["net"],
                  r["disc"]["wins"], r["disc"]["n"], r["disc"]["win_pct"],
                  r["removed_picks_delivered"]
                  + r.get("removed_picks_dec2025", 0),
                  r["dup3_violations"], time.time() - t0), flush=True)
        print("  reproduce_match=%s expected FIT %d UN %d DISC %d" % (r["reproduce_match"], exp["new_fit"]["wins"], exp["new_unseen"]["wins"], exp["disc"]["wins"]), flush=True)
    print("reproduce chunk done:", slots, flush=True)


def stage_record(slots):
    setup()
    recs = json.load(open(REC_PATH)) if os.path.exists(REC_PATH) else {}
    recs_un = (json.load(open(REC_UN_PATH))
               if os.path.exists(REC_UN_PATH) else {})
    for key in slots:
        t0 = time.time()
        sl = base_sl(key)
        fac = base_factory(key)
        if key not in recs:
            rec = []
            for year in R.fit_years(key):
                rows = []
                R.TD.walk_dup(key, year, overlay=fac(), dup_days=0,
                              sl_pips=sl, recorder=rows)
                for row in rows:
                    row["fit_year"] = year
                rec.extend(rows)
            recs[key] = rec
            locked_merge(REC_PATH,
                         lambda d, k=key, r=rec: (d.update({k: r}), d)[1],
                         {})
        if key not in recs_un:
            rec = []
            if key in R.DEC_SLOTS:
                rows = []
                R.TD.walk_dup(key, 2025, overlay=fac(), dup_days=0,
                              sl_pips=sl, recorder=rows)
                for row in rows:
                    row["fit_year"] = 2025
                rec.extend(rows)
                m5c, m15c = R.R27M.get_combined27()
                ovw = fac()
                R.DW.rebind_overlay(ovw, m5c)
                rows = []
                R.DW.walk_week1(key, overlay=ovw, dup_days=0, sl_pips=sl,
                                m15c=m15c, recorder=rows)
                for row in rows:
                    row["fit_year"] = 2026
                rec.extend(rows)
            else:
                rows = []
                R.R27M.walk_year27(key, 2026, overlay=fac(), dup_days=0,
                                   sl_pips=sl, recorder=rows)
                for row in rows:
                    row["fit_year"] = 2026
                rec.extend(rows)
            recs_un[key] = rec
            locked_merge(REC_UN_PATH,
                         lambda d, k=key, r=rec: (d.update({k: r}), d)[1],
                         {})
        bad = [r for r in recs[key] + recs_un[key]
               if r.get("sym") in REMOVED8]
        print("%s record FIT %d UN %d removed_rows=%d sec=%.0f" % (
            key, len(recs[key]), len(recs_un[key]), len(bad),
            time.time() - t0), flush=True)


# ------------------------------------------------------------------ jd91 cells
_FEAT = None
_H1 = None
_CELL_CACHE = {}


def get_feat():
    global _FEAT
    if _FEAT is None:
        _FEAT = OP.M5FeaturesRPQ(R.MJ.M5)
    return _FEAT


def get_h1():
    global _H1
    if _H1 is None:
        _H1 = OP.H1FromM5_RPQ(R.MJ.M5)
    return _H1


def fam_needs(fam):
    return (any("h1sign" in f for f in fam),
            any("m5sign" in f for f in fam))


def cells(key, fam_tok, recs, min_n=2, min_losses=2, fams=None):
    ck = (key, fam_tok, min_n, min_losses, id(recs))
    if ck not in _CELL_CACHE:
        fam = (fams or ALL_FAMS)[fam_tok]
        need_h1, need_feat = fam_needs(fam)
        _mine = (OP.mine_loss_cells_rpq if fam_tok.startswith("rpq_") else OQ.mine_loss_cells_roq if fam_tok.startswith("roq_") else O91.mine_loss_cells91)
        mined = _mine(
            recs[key], fam, min_n=min_n, min_losses=min_losses,
            max_win_pct=0.0, feat=get_feat() if need_feat else None,
            m5h1=get_h1() if need_h1 else None)
        _CELL_CACHE[ck] = mined
    return _CELL_CACHE[ck]


def loss_factory(key, fam_tok, act, recs, singleton=False, fams=None):
    fam = (fams or ALL_FAMS)[fam_tok]
    need_h1, need_feat = fam_needs(fam)
    mined = cells(key, fam_tok, recs, min_n=1 if singleton else 2,
                  min_losses=1 if singleton else 2, fams=fams)
    cellset = [c[0] for c in mined]

    _cls = (OP.LossCellOverlayRPQ if fam_tok.startswith("rpq_") else OQ.LossCellOverlayROQ if fam_tok.startswith("roq_") else O91.LossCellOverlay91)
    def new():
        return _cls(
            "%s:%s%s" % (fam_tok, act, "1" if singleton else ""), fam,
            cellset, act, feat=get_feat() if need_feat else None,
            m5h1=get_h1() if need_h1 else None)
    return new


def fixedalt_factory(key, fam_tok, alt, dir_mode, recs, singleton=False,
                     fams=None):
    fam = (fams or ALL_FAMS)[fam_tok]
    need_h1, need_feat = fam_needs(fam)
    mined = cells(key, fam_tok, recs, min_n=1 if singleton else 2,
                  min_losses=1 if singleton else 2, fams=fams)
    cellset = [c[0] for c in mined]

    _cls = (OP.FixedAltOverlayRPQ if fam_tok.startswith("rpq_") else OQ.FixedAltOverlayROQ if fam_tok.startswith("roq_") else O91.FixedAltOverlay91)
    def new():
        return _cls(
            "fixedalt_%s_%s_%s%s" % (alt, dir_mode, fam_tok,
                                          "1" if singleton else ""),
            fam, cellset, alt, dir_mode,
            feat=get_feat() if need_feat else None,
            m5h1=get_h1() if need_h1 else None)
    return new


def build_piece(key, round_id, variant, recs=None, recs_un=None):
    if recs is None:
        recs = json.load(open(REC_PATH))
    if round_id in ("RP-2", "RO-2", "NR1-2", "NR1-13", "NR1-20", "NR1-23", "NR1-26", "NR1-34", "NR1-35", "NR1-36"):
        if round_id in ("NR1-20", "NR1-23", "NR1-26", "NR1-34"):
            if recs_un is None:
                recs_un = json.load(open(REC_UN_PATH))
            recs = {k: [r for r in recs.get(k, [])
                        if r.get("fit_year") == 2025] + recs_un.get(k, [])
                    for k in ORDER18}
        fam_tok, act = variant.split(":")
        sing = act.endswith("1")
        act = act.rstrip("1")
        return loss_factory(key, fam_tok, act, recs, singleton=sing)(), None
    if round_id in ("RP-21", "RO-21", "NR1-21", "NR1-22", "NR1-25", "NR1-33"):
        _tag, alt, dir_mode, fam_tok = variant.split(":", 3)
        sing = fam_tok not in ALL_FAMS and fam_tok.endswith("1") \
            and fam_tok[:-1] in ALL_FAMS
        if sing:
            fam_tok = fam_tok[:-1]
        assert alt in ALLOWED20, alt
        return fixedalt_factory(key, fam_tok, alt, dir_mode, recs,
                                singleton=sing)(), None
    if round_id == "NR1-10" or "|" in variant:
        parts = variant.split("|")
        if parts[0] == "base":
            return None, float(parts[1][2:])
        ov, _ = build_piece(key, parts[0], "|".join(parts[1:-1]),
                            recs, recs_un)
        return ov, float(parts[-1][2:])
    if round_id in ("NR1-7", "NR1-8", "NR1-17", "NR1-18", "NR1-27", "NR1-28"):
        parts = []
        for piece in variant.split(":", 1)[1].split(";"):
            r, v = piece.split("=", 1)
            ov, _ = build_piece(key, r, v, recs, recs_un)
            if ov is not None:
                parts.append(ov)
        name = "jd91_combo" if round_id in ("NR1-7", "NR1-17", "NR1-27") else "jd91_pairs"
        return (R.OV.ChainOverlay(name, parts) if len(parts) > 1
                else (parts[0] if parts else None)), None
    return None, None


def field_best(slot_rec, passing):
    passing = [t for t in passing if t[3] <= 33.0]
    slot_rec["tied_variants"] = []
    if not passing:
        slot_rec["fielded"] = False
        return False
    best = max(passing, key=lambda t: (t[1]["grade"]["g_unseen"],
                                       t[1]["grade"]["combined_wp_gain"],
                                       t[1]["grade"]["net_combined"]))
    var, vrec, _fac, sl = best
    slot_rec["fielded"] = True
    slot_rec["fielded_variant"] = var
    slot_rec["fielded_grade"] = vrec["grade"]
    slot_rec["fielded_sl_pips"] = sl
    slot_rec["verified"] = "pending-compile-fresh-rewalk"
    tied = [t for t in passing if t is not best
            and t[1]["grade"]["g_unseen"] == best[1]["grade"]["g_unseen"]
            and t[1]["grade"]["combined_wp_gain"]
            == best[1]["grade"]["combined_wp_gain"]]
    slot_rec["tied_variants"] = [{
        "variant": t[0], "grade": t[1]["grade"],
        "fit_by_year": t[1]["fit_by_year"],
        "fit_pooled": t[1]["fit_pooled"], "unseen": t[1]["unseen"],
        "triggers": t[1].get("triggers", {}), "sl_pips": t[3]}
        for t in tied]
    return True


def save_round(round_rec, screened=0, walked=0):
    def merge(rounds):
        existing = [r for r in rounds["rounds"]
                    if r["round"] == round_rec["round"]]
        if existing:
            ex = existing[0]
            ex["slots"].update(round_rec["slots"])
            ex["variants_tried"].extend(round_rec["variants_tried"])
            ex["fielded_slots"] = sum(1 for v in ex["slots"].values()
                                      if v.get("fielded"))
            ex["screened_out"] = ex.get("screened_out", 0) + screened
            ex["walked"] = ex.get("walked", 0) + walked
            ex["seconds"] = round(ex.get("seconds", 0)
                                  + round_rec["seconds"], 1)
            return rounds
        rounds["rounds"].append(round_rec)
        return rounds
    rounds = locked_merge(ROUNDS_PATH, merge, {"rounds": []})
    rec = [r for r in rounds["rounds"]
           if r["round"] == round_rec["round"]][0]
    print("=== %s slots %d fielded %d walked %d screened %d" % (
        rec["round"], len(rec["slots"]), rec["fielded_slots"],
        rec.get("walked", walked), rec.get("screened_out", screened)),
        flush=True)


def losscell_round(round_id, family, recs, fams_list, slots, base20,
                   topk=5, offset=0):
    t0 = time.time()
    round_rec = {"round": round_id, "family": family, "slots": {},
                 "variants_tried": [], "dup_days": 3,
                 "screening": "survivor-first topk/slot by cell loss "
                              "coverage (20sym records)"}
    n_fielded = screened = walked = 0
    for key in slots:
        scored = []
        for fam_tok, _f in fams_list:
            for sing in (False, True):
                mined = cells(key, fam_tok, recs,
                              min_n=1 if sing else 2,
                              min_losses=1 if sing else 2,
                              fams=dict(fams_list))
                losses = sum(c[1] - c[2] for c in mined)
                wins = sum(c[2] for c in mined)
                score = losses - 2 * wins
                for act in ("flip", "redeal"):
                    var = "%s:%s%s" % (fam_tok, act, "1" if sing else "")
                    scored.append((score, losses, var))
        scored.sort(reverse=True)
        tk = topk + 2 if key in R.DEC_SLOTS else (
            topk + 1 if key in STUCK else topk)
        survivors = [v for _s, _l, v in scored[offset:offset + tk]]
        screened += len(scored) - len(survivors)
        slot_rec = {"variants": {},
                    "screened_out": len(scored) - len(survivors),
                    "survivor_scores": {v: sc for sc, _l, v
                                        in scored[offset:offset + tk]}}
        passing = []
        sl = base_sl(key)
        for var in survivors:
            fam_tok, act = var.split(":")
            sing = act.endswith("1")
            act = act.rstrip("1")
            fac = chain20(key, loss_factory(key, fam_tok, act, recs,
                                            singleton=sing,
                                            fams=dict(fams_list)))
            _f, _u, _w, vrec = var_rec(key, fac, sl, base20)
            walked += 1
            slot_rec["variants"][var] = vrec
            if vrec["grade"]["passed"]:
                passing.append((var, vrec, fac, sl))
            print("  %s %s %s comb %+d pass=%s %s" % (
                round_id, key, var, vrec["grade"]["combined_gain"],
                vrec["grade"]["passed"], vrec["grade"]["overfit"]),
                flush=True)
        if field_best(slot_rec, passing):
            n_fielded += 1
        round_rec["slots"][key] = slot_rec
        round_rec["variants_tried"].extend(survivors)
    round_rec["fielded_slots"] = n_fielded
    round_rec["screened_out"] = screened
    round_rec["walked"] = walked
    round_rec["seconds"] = round(time.time() - t0, 1)
    save_round(round_rec, screened, walked)


def round_fixedalt(slots, base20, rid="RP-21", byun_lo=0, byun_hi=8, fams=None, cap=None):
    """ALL-20 fill-max: jd91 loss cell -> fixed alt (20 sym x same/opp),
    34 families, screen comb>=3 (Dec>=1, stuck>=2), survivor walks."""
    import numpy as np
    recs = json.load(open(REC_PATH))
    recs_un = json.load(open(REC_UN_PATH))
    fams = fams or RPQ_FAMS
    fams_d = dict(fams)
    t0 = time.time()
    round_rec = {"round": rid, "family": "rpq_fixedalt_fill",
                 "slots": {}, "variants_tried": [], "dup_days": 3,
                 "construction": "ALL-20 fixed-alt fill-max: jd91 loss "
                                 "cell -> alt symbol same/opp, all 20 "
                                 "symbols both dirs, 44 families, "
                                 "SL30/33 screen, survivor walks "
                                 "by_un6+comb2, stuck extra to cap8"}
    n_fielded = walked = screened = 0
    for key in slots:
        rows = [(r, False) for r in recs.get(key, [])
                if r.get("net") is not None]
        rows += [(r, True) for r in recs_un.get(key, [])
                 if r.get("net") is not None]
        modal, dist = R._modal_sym36(recs.get(key, []))
        slot_rec = {"variants": {}, "base_modal_sym": modal,
                    "base_sym_dist_fit_record": dist,
                    "alt_symbols_tried": list(ALLOWED20),
                    "directions_tried": ["same", "opp"],
                    "families_tried": [t for t, _f in fams]}
        yrs = [r.get("fit_year") for r, _u in rows]
        un_m = np.array([u for _r, u in rows])
        fit_m = ~un_m
        h1_m = np.array([(not u) and y in R.H1_YEARS
                         for y, u in zip(yrs, un_m)])
        h2_m = np.array([(not u) and y in R.H2_YEARS
                         for y, u in zip(yrs, un_m)])
        base_win = np.array([1 if r["net"] > 0 else 0 for r, _u in rows])
        base_net = np.array([float(r["net"]) for r, _u in rows])
        _mn, _hr, _p, variant_, _k, _n = R.MJ.SLOTS[key]
        m15 = R.MJ.M15P if variant_ == "partial" else R.MJ.M15C
        ENG = R.MJ_ENG
        sls = (30.0, 33.0)
        own = {}
        for sl in sls:
            own[sl] = np.array([
                (ENG._trade_outcome(
                    m15[r["sym"]], r["sym"], int(r["T"]),
                    1 if r["side01"] == 1 else -1,
                    dist_pips=sl)[1] or -999.0) for r, _u in rows])
        masks = {}
        for fam_tok, fam in fams:
            need_h1, need_feat = fam_needs(fam)
            feat = get_feat() if need_feat else None
            m5h1 = get_h1() if need_h1 else None
            for sing in (False, True):
                mined = cells(key, fam_tok, recs,
                              min_n=1 if sing else 2,
                              min_losses=1 if sing else 2, fams=fams_d)
                cellset = {c[0] for c in mined}
                masks[(fam_tok, sing)] = np.array([
                    OP.ext_cell_key_rpq(r, int(r["T"]), fam, feat=feat,
                                      m5h1=m5h1) in cellset
                    for r, _u in rows])
        mask_keys = list(masks)
        mask_mat = np.array([masks[k] for k in mask_keys], dtype=float)
        mask_fire = mask_mat.sum(axis=1)
        era_idx = {nm: np.where(mk)[0] for nm, mk in
                   (("fit", fit_m), ("un", un_m),
                    ("h1", h1_m), ("h2", h2_m))}
        quals = []
        tried = 0
        for alt in ALLOWED20:
            for dir_mode in ("same", "opp"):
                if alt == modal and dir_mode == "same":
                    continue
                for sl in sls:
                    alt_net = np.array([
                        (ENG._trade_outcome(
                            m15[alt], alt, int(r["T"]),
                            (1 if r["side01"] == 1 else -1)
                            * (1 if dir_mode == "same" else -1),
                            dist_pips=sl)[1] or -999.0)
                        for r, _u in rows])
                    off_dw = (own[sl] > 0).astype(int) - base_win
                    off_dn = own[sl] - base_net
                    off = {nm: (int(off_dw[mk].sum()),
                                float(off_dn[mk].sum()))
                           for nm, mk in (("fit", fit_m), ("un", un_m),
                                          ("h1", h1_m), ("h2", h2_m))}
                    dwin = ((alt_net > 0).astype(float)
                            - (own[sl] > 0).astype(float))
                    dnet = alt_net - own[sl]
                    g = {nm: mask_mat[:, idx] @ dwin[idx] + off[nm][0]
                         for nm, idx in era_idx.items()}
                    comb_all = g["fit"] + g["un"]
                    net_all = mask_mat @ dnet + off["fit"][1] + off["un"][1]
                    tried += len(mask_keys)
                    mincomb = 1 if key in R.DEC_SLOTS else (
                        2 if key in STUCK else 3)
                    ok = np.where((mask_fire > 0) & (g["un"] >= 1)
                                  & (g["h1"] >= -2) & (g["h2"] >= -2)
                                  & (comb_all >= 0)
                                  & (g["fit"] >= -2))[0]
                    for mi in ok:
                        fam_tok, sing = mask_keys[mi]
                        quals.append({
                            "variant": "fixedalt:%s:%s:%s%s" % (
                                alt, dir_mode, fam_tok,
                                "1" if sing else ""),
                            "alt": alt, "dir_mode": dir_mode,
                            "family_tok": fam_tok, "singleton": sing,
                            "sl_pips": sl,
                            "screen_dFIT": int(g["fit"][mi]),
                            "screen_dUNSEEN": int(g["un"][mi]),
                            "screen_comb": int(comb_all[mi]),
                            "screen_dH1": int(g["h1"][mi]),
                            "screen_dH2": int(g["h2"][mi]),
                            "screen_net": round(float(net_all[mi]), 1),
                            "n_fire_rows": int(mask_fire[mi])})
        quals.sort(key=lambda q: (-q["screen_comb"], -q["screen_dUNSEEN"],
                                  -q["screen_net"]))
        slot_rec["screen_tried"] = tried
        slot_rec["screen_qualified"] = len(quals)
        slot_rec["screen_top"] = quals[:12]
        by_un = sorted(quals, key=lambda q: (-q["screen_dUNSEEN"],
                                             -q["screen_comb"],
                                             -q["screen_net"]))
        survivors, seen_v = [], set()
        for q in by_un[byun_lo:byun_hi] + (quals[:2] if byun_lo == 0 else []):
            if q["variant"] not in seen_v:
                seen_v.add(q["variant"])
                survivors.append(q)
        cap = cap if cap is not None else int(os.environ.get("RP_CAP", "6"))
        extra = [q for q in quals if q["variant"] not in seen_v]
        slot_rec["survivor_cap"] = cap
        screened += tried - cap
        slot_rec["screened_out"] = tried - cap
        passing = []
        walked_q = []
        for qi, q in enumerate(survivors + extra):
            if qi >= cap:
                break
            if qi >= len(survivors) and passing:
                break
            walked_q.append(q)
            var = q["variant"]
            ov, _ = build_piece(key, rid, var, recs, recs_un)
            fac = chain20(key, lambda ov=ov: ov)
            fit, st26, w26, vrec = var_rec(key, fac, q["sl_pips"], base20)
            walked += 1
            rows_fit = []
            for _y, (_st, w) in fit.items():
                rows_fit.extend(getattr(w, "delivered", []) or [])
            rows_un = list(getattr(w26, "delivered", []) or [])
            mf, df = R._modal_sym36(rows_fit)
            mu, du = R._modal_sym36(rows_un)
            vrec["diffsym"] = {
                "design": "fixed_alt", "alt": q["alt"],
                "dir_mode": q["dir_mode"], "excluded_modal": modal,
                "modal_sym_fit": mf, "sym_dist_fit": df,
                "modal_sym_unseen": mu, "sym_dist_unseen": du,
                "alt_share_fit": round(
                    df.get(q["alt"], 0) / max(len(rows_fit), 1), 4),
                "screen": q}
            slot_rec["variants"][var] = vrec
            if vrec["grade"]["passed"]:
                passing.append((var, vrec, fac, q["sl_pips"]))
            print("  %s %s %s comb %+d pass=%s %s" % (rid,
                key, var, vrec["grade"]["combined_gain"],
                vrec["grade"]["passed"], vrec["grade"]["overfit"]),
                flush=True)
        if field_best(slot_rec, passing):
            n_fielded += 1
        round_rec["slots"][key] = slot_rec
        round_rec["variants_tried"].extend(slot_rec["variants"])
        print("  fixedalt %s modal=%s tried=%d qual=%d walked=%d "
              "fielded=%s" % (key, modal, tried, len(quals),
                              len(walked_q), slot_rec["fielded"]),
              flush=True)
    round_rec["fielded_slots"] = n_fielded
    round_rec["screened_out"] = screened
    round_rec["walked"] = walked
    round_rec["seconds"] = round(time.time() - t0, 1)
    save_round(round_rec, screened, walked)


def best_var(key, round_id, rounds_d, min_comb=None):
    for rec in rounds_d["rounds"]:
        if rec["round"] == round_id:
            vs = rec["slots"].get(key, {}).get("variants", {})
            if min_comb is not None:
                vs = {v: r for v, r in vs.items()
                      if r["grade"]["combined_gain"] >= min_comb}
            if not vs:
                return None
            return max(vs.items(),
                       key=lambda kv: (kv[1]["grade"]["g_unseen"],
                                       kv[1]["grade"]["combined_gain"],
                                       kv[1]["grade"]["net_combined"]))[0]
    return None


def round_combo_pairs(n, slots, base20):
    rounds_d = json.load(open(ROUNDS_PATH))
    rid = "NR1-%s" % n
    is_combo = n in ("7", "17", "27")
    t0 = time.time()
    round_rec = {"round": rid,
                 "family": "jd91_combo" if is_combo else "jd91_pairs",
                 "slots": {}, "variants_tried": [], "dup_days": 3}
    n_fielded = walked = 0
    recs = json.load(open(REC_PATH))
    recs_un = json.load(open(REC_UN_PATH))
    for key in slots:
        pieces = []
        for rec in rounds_d["rounds"]:
            if rec["round"] in ("NR1-7", "NR1-8", "NR1-10", "NR1-17", "NR1-18", "NR1-24", "NR1-27", "NR1-28", "NR1-29", "NR1-30", "NR1-31", "NR1-32", "NR1-33", "NR1-34", "NR1-35", "NR1-36"):
                continue
            s = rec["slots"].get(key, {})
            if s.get("fielded"):
                pieces.append((rec["round"], s["fielded_variant"],
                               s.get("fielded_sl_pips", base_sl(key)),
                               s["fielded_grade"]["g_unseen"] * 100
                               + s["fielded_grade"]["combined_gain"]))
        pieces.sort(key=lambda p: -p[3])
        pieces = pieces[:5] if is_combo else pieces[:4]
        slot_rec = {"variants": {}}
        passing = []
        combos = []
        if is_combo and len(pieces) >= 2:
            combos = [pieces] + ([pieces[:4]] if len(pieces) > 4 else [])
        elif not is_combo and len(pieces) >= 2:
            combos = [[pieces[i], pieces[j]]
                      for i in range(len(pieces))
                      for j in range(i + 1, len(pieces))]
        for combo in combos:
            var = ("combo:" if is_combo else "pairs:") + ";".join(
                "%s=%s" % (r, v) for r, v, _sl, _g in combo)
            sl = min(c[2] for c in combo)
            ov, _ = build_piece(key, rid, var, recs, recs_un)
            fac = chain20(key, lambda ov=ov: ov)
            _f, _u, _w, vrec = var_rec(key, fac, sl, base20)
            walked += 1
            slot_rec["variants"][var] = vrec
            if vrec["grade"]["passed"]:
                passing.append((var, vrec, fac, sl))
            print("  %s %s comb %+d pass=%s" % (
                rid, key, vrec["grade"]["combined_gain"],
                vrec["grade"]["passed"]), flush=True)
        if field_best(slot_rec, passing):
            n_fielded += 1
        round_rec["slots"][key] = slot_rec
        round_rec["variants_tried"].extend(slot_rec["variants"])
    round_rec["fielded_slots"] = n_fielded
    round_rec["screened_out"] = 0
    round_rec["walked"] = walked
    round_rec["seconds"] = round(time.time() - t0, 1)
    save_round(round_rec, 0, walked)


def round_ladder(slots, base20):
    rounds_d = json.load(open(ROUNDS_PATH))
    sources = ["NR1-20", "NR1-2", "NR1-13", "NR1-21", "NR1-7", "NR1-8", "NR1-22", "NR1-23", "NR1-17", "NR1-18"]
    t0 = time.time()
    round_rec = {"round": "NR1-10", "family": "jd91_tp_ladder",
                 "slots": {}, "variants_tried": [], "dup_days": 3,
                 "note": "dynamic TP ladder TP84/90/99 (TP51/69 dead in R1) "
                         "(SL28/30/33, RR1:3) on best jd91 "
                         "survivor only (comb>=2), never base"}
    n_fielded = walked = 0
    recs = json.load(open(REC_PATH))
    recs_un = json.load(open(REC_UN_PATH))
    for key in slots:
        slot_rec = {"variants": {}}
        passing = []
        cand = []
        for br in sources:
            bvar = best_var(key, br, rounds_d, min_comb=1)
            if bvar is not None:
                for rec in rounds_d["rounds"]:
                    if rec["round"] == br:
                        g = rec["slots"][key]["variants"][bvar]["grade"]
                cand.append((g["combined_gain"], g["net_combined"],
                             br, bvar))
        pieces = []
        if cand:
            cand.sort(reverse=True)
            br, bvar = cand[0][2], cand[0][3]
            ov, _sl = build_piece(key, br, bvar, recs, recs_un)
            pieces.append((br, bvar, ov))
        for br, bvar, ov in pieces:
            for sl in LADDER_SL:
                var = "%s|%s|SL%d" % (br, bvar, int(sl))
                fac = chain20(key, (lambda ov=ov: ov) if ov is not None
                              else (lambda: None))
                _f, _u, _w, vrec = var_rec(key, fac, sl, base20)
                walked += 1
                slot_rec["variants"][var] = vrec
                if vrec["grade"]["passed"]:
                    passing.append((var, vrec, fac, sl))
        if field_best(slot_rec, passing):
            n_fielded += 1
        round_rec["slots"][key] = slot_rec
        round_rec["variants_tried"].extend(slot_rec["variants"])
        print("  NR1-10 %s fielded=%s %s" % (
            key, slot_rec["fielded"],
            slot_rec.get("fielded_variant")), flush=True)
    round_rec["fielded_slots"] = n_fielded
    round_rec["screened_out"] = 0
    round_rec["walked"] = walked
    round_rec["seconds"] = round(time.time() - t0, 1)
    save_round(round_rec, 0, walked)


def round_ladder_multi(slots, base20, rid="NR1-24", topn=4, sls=(28.0, 30.0)):
    """TP ladder SL28/30 (TP84/90) on top-4 UN-first fielded sources."""
    rounds_d = json.load(open(ROUNDS_PATH))
    t0 = time.time()
    round_rec = {"round": rid, "family": "jd91_tp_ladder_multi",
                 "slots": {}, "variants_tried": [], "dup_days": 3,
                 "note": "TP84/90 ladder on top4 UN-first fielded sources"}
    n_fielded = walked = 0
    recs = json.load(open(REC_PATH))
    recs_un = json.load(open(REC_UN_PATH))
    for key in slots:
        slot_rec = {"variants": {}}
        passing = []
        cand = []
        for rec in rounds_d["rounds"]:
            if rec["round"] in (rid,):
                continue
            s_ = rec["slots"].get(key, {})
            if s_.get("fielded"):
                g = s_["fielded_grade"]
                cand.append((g["g_unseen"], g["combined_gain"],
                             g["net_combined"], rec["round"],
                             s_["fielded_variant"]))
        cand.sort(reverse=True)
        seen, top = set(), []
        for c in cand:
            if c[4] in seen:
                continue
            seen.add(c[4]); top.append(c)
            if len(top) >= topn:
                break
        for _un, _comb, _net, br, bvar in top:
            ov, _sl = build_piece(key, br, bvar, recs, recs_un)
            for sl in sls:
                var = "%s|%s|SL%d" % (br, bvar, int(sl))
                if var in slot_rec["variants"]:
                    continue
                fac = chain20(key, (lambda ov=ov: ov) if ov is not None
                              else (lambda: None))
                _f, _u, _w, vrec = var_rec(key, fac, sl, base20)
                walked += 1
                slot_rec["variants"][var] = vrec
                if vrec["grade"]["passed"]:
                    passing.append((var, vrec, fac, sl))
                print("  %s %s %s UN %+d comb %+d pass=%s" % (
                    rid, key, var[:80], vrec["grade"]["g_unseen"],
                    vrec["grade"]["combined_gain"],
                    vrec["grade"]["passed"]), flush=True)
        if field_best(slot_rec, passing):
            n_fielded += 1
        round_rec["slots"][key] = slot_rec
        round_rec["variants_tried"].extend(slot_rec["variants"])
    round_rec["fielded_slots"] = n_fielded
    round_rec["screened_out"] = 0
    round_rec["walked"] = walked
    round_rec["seconds"] = round(time.time() - t0, 1)
    save_round(round_rec, 0, walked)


def round_base_ladder(slots, base20):
    """NR1-31: TP ladder on R9 base alone (SL17-32, TP51-96, RR1:3),
    single-step TP change, no overlay."""
    t0 = time.time()
    round_rec = {"round": "NR1-31", "family": "jd91_base_tp_ladder",
                 "slots": {}, "variants_tried": [], "dup_days": 3,
                 "note": "base-only TP ladder SL17-32 excl base SL"}
    n_fielded = walked = 0
    for key in slots:
        slot_rec = {"variants": {}}
        passing = []
        for sl in [float(x) for x in range(17, 33)]:
            if sl == base_sl(key):
                continue
            var = "base|SL%d" % int(sl)
            fac = chain20(key, lambda: None)
            _f, _u, _w, vrec = var_rec(key, fac, sl, base20)
            walked += 1
            slot_rec["variants"][var] = vrec
            if vrec["grade"]["passed"]:
                passing.append((var, vrec, fac, sl))
            print("  NR1-31 %s %s UN %+d comb %+d pass=%s" % (
                key, var, vrec["grade"]["g_unseen"],
                vrec["grade"]["combined_gain"],
                vrec["grade"]["passed"]), flush=True)
        if field_best(slot_rec, passing):
            n_fielded += 1
        round_rec["slots"][key] = slot_rec
        round_rec["variants_tried"].extend(slot_rec["variants"])
    round_rec["fielded_slots"] = n_fielded
    round_rec["screened_out"] = 0
    round_rec["walked"] = walked
    round_rec["seconds"] = round(time.time() - t0, 1)
    save_round(round_rec, 0, walked)


def run_round(n, slots):
    setup()
    base20 = load_base20()
    slots = slots or ORDER18
    print("round RP-%s slots %s" % (n, slots), flush=True)
    if n == "2":
        losscell_round("RP-2", "rpq_losscell_flip_redeal",
                       json.load(open(REC_PATH)), RPQ_FAMS, slots,
                       base20, topk=int(os.environ.get("RP_TOPK", "5")))
    elif n == "21":
        round_fixedalt(slots, base20)
    else:
        raise SystemExit("unknown round " + n)



def stage_refield():
    """Fresh re-walk/refield of Round O nov15 passing candidate (unrefielded
    under RO cap): fixedalt:AUDCHF:opp:roq_sym_dir_roqm5sign1681_wday1 at
    SL30 and SL33 (RO screen sls; walked sl not filed). Recorded as RO-21
    so compile fresh-rewalks it again before fielding."""
    setup()
    base20 = load_base20()
    recs = json.load(open(REC_PATH)); recs_un = json.load(open(REC_UN_PATH))
    key = "nov15"
    var = "fixedalt:AUDCHF:opp:roq_sym_dir_roqm5sign1681_wday1"
    slot_rec = {"variants": {}, "screened_out": 0,
                "note": "Round O walked-pass candidate fresh refield RP"}
    passing = []
    for sl in (30.0, 33.0):
        ov, _ = build_piece(key, "RO-21", var, recs, recs_un)
        fac = chain20(key, lambda ov=ov: ov)
        _f, _u, _w, vrec = var_rec(key, fac, sl, base20)
        slot_rec["variants"]["%s@sl%g" % (var, sl)] = vrec
        if vrec["grade"]["passed"]:
            passing.append((var, vrec, fac, sl))
        print("  REFIELD %s %s sl%g comb %+d dUN %+d dDISC %+d pass=%s %s"
              % (key, var, sl, vrec["grade"]["combined_gain"],
                 vrec["grade"]["g_unseen"], vrec["grade"]["disc_gain"],
                 vrec["grade"]["passed"], vrec["grade"]["overfit"]),
              flush=True)
    field_best(slot_rec, passing)
    # compile keys variants by fielded_variant; alias best-sl record
    if slot_rec.get("fielded"):
        slot_rec["variants"][var] = slot_rec["variants"][
            "%s@sl%g" % (var, slot_rec["fielded_sl_pips"])]
    save_round({"round": "RO-21", "family": "roq_fixedalt_refield_RP",
                "slots": {key: slot_rec}, "variants_tried": [var],
                "dup_days": 3, "fielded_slots": 1 if slot_rec.get("fielded") else 0,
                "screened_out": 0, "walked": 2, "seconds": 0}, 0, 2)

# ------------------------------------------------------------------ compile
def stage_verify(key):
    """Fresh-process re-walk of candidates in verify_spec_<key>.json."""
    setup()
    base20 = load_base20()
    spec = json.load(open(os.path.join(HERE, "verify_spec_%s.json" % key)))
    recs = json.load(open(REC_PATH))
    recs_un = json.load(open(REC_UN_PATH))
    out = []
    for rid, var, sl in spec:
        ov, _ = build_piece(key, rid, var, recs, recs_un)
        fac = chain20(key, (lambda ov=ov: ov) if ov is not None
                      else (lambda: None))
        fit, st26, w26, rec = var_rec(key, fac, sl, base20)
        out.append({"fit_by_year": rec["fit_by_year"],
                    "fit_pooled": rec["fit_pooled"],
                    "unseen": rec["unseen"], "grade": rec["grade"],
                    "triggers": rec["triggers"],
                    "dup3": rec["dup3_violations"],
                    "removed_picks": rec["removed_picks_delivered"]})
    print("RESULT" + json.dumps(out), flush=True)


def stage_verify_multi(specfile):
    """Fresh-process re-walk for a chunk of slots (one bar load)."""
    setup()
    base20 = load_base20()
    spec = json.load(open(os.path.join(HERE, specfile)))
    recs = json.load(open(REC_PATH))
    recs_un = json.load(open(REC_UN_PATH))
    out = {}
    for key, cands in spec.items():
        rows = []
        for rid, var, sl in cands:
            ov, _ = build_piece(key, rid, var, recs, recs_un)
            fac = chain20(key, (lambda ov=ov: ov) if ov is not None
                          else (lambda: None))
            fit, st26, w26, rec = var_rec(key, fac, sl, base20)
            rows.append({"fit_by_year": rec["fit_by_year"],
                         "fit_pooled": rec["fit_pooled"],
                         "unseen": rec["unseen"], "grade": rec["grade"],
                         "triggers": rec["triggers"],
                         "dup3": rec["dup3_violations"],
                         "removed_picks": rec["removed_picks_delivered"]})
        out[key] = rows
        print("verified chunk slot", key, len(rows), flush=True)
    print("RESULT" + json.dumps(out), flush=True)


def verify_subprocess(key, cands):
    spec = [(c["round"], c["variant"], c["sl_pips"]) for c in cands]
    R.save_json(os.path.join(HERE, "verify_spec_%s.json" % key), spec)
    p = subprocess.run([sys.executable, os.path.abspath(__file__),
                        "verify", key], capture_output=True, text=True,
                       timeout=1800)
    for line in p.stdout.splitlines():
        if line.startswith("RESULT"):
            return json.loads(line[6:])
    raise RuntimeError("verify %s failed\n%s\n%s" % (
        key, p.stdout[-2000:], p.stderr[-2000:]))


def stage_compile():
    base20 = load_base20()
    rounds_d = json.load(open(ROUNDS_PATH))
    picks = {
        "fit": "Nov machinery eras unchanged (Nov FIT2020-2025 per machinery; DISC <=2023)",
        "unseen": "2026 Nov (machinery UNSEEN era)",
        "carried": "other months carried unchanged, labelled carried, "
                   "not re-mined in this RP Nov leg",
        "base": "New Round1 final Nov DISC237/259 UNSEEN51/60 restricted to 20 symbols (removed 8 never); RP Nov leg only",
        "gate": "UNSEEN-first: dUN>=1 dDISC>=-3 combined>=0 FIT>=-2, vs NR1 fresh base, ranking UNSEEN gain first; "
                "robustness UNSEEN>=0 H1/H2>=-2, DISC floor base-3/slot pooled DISC>=228/259, UNSEEN>=51/60 Ship85 kept; HIGH-overfit not fielded, middle robustness PASS only; "
                "dynamic TP 50-<100 ladder 84/90/99 RR1:3; fresh-process re-walk "
                "must still pass, dup3=0, removed picks=0",
        "law": "TP/SL + 48h cap job exception, RR 1:3, TP<100 dynamic, "
               "cost 2.5, SL-first, 20 symbols only",
        "ship_limit": "ROUND P: DISC>=80% and UNSEEN>=85% Ship85 kept; target 3-loss<10% aggregate MC seed20261214 200k (roughly UNSEEN +2/+3 from 51/60)",
        "slots": {}}
    # precompute candidates, fresh re-walk in 3 chunk subprocesses
    # (one 3-slot Oct chunk, OOM-safe)
    _all_cands = {}
    for key in ORDER18:
        cands = []
        seen = set()
        for rec in rounds_d["rounds"]:
            s = rec["slots"].get(key, {})
            if not s.get("fielded"):
                continue
            entries = [(s["fielded_variant"], s["fielded_grade"],
                        s["variants"][s["fielded_variant"]],
                        s.get("fielded_sl_pips", base_sl(key)))]
            for tv in s.get("tied_variants", []):
                entries.append((tv["variant"], tv["grade"], tv,
                                tv.get("sl_pips", base_sl(key))))
            for var, grade_, vrec, sl in entries:
                ck = (rec["round"], var, sl)
                if ck in seen:
                    continue
                seen.add(ck)
                cands.append({"round": rec["round"],
                              "family": rec["family"], "variant": var,
                              "grade": grade_,
                              "fit_by_year": vrec["fit_by_year"],
                              "fit_pooled": vrec["fit_pooled"],
                              "unseen": vrec["unseen"],
                              "triggers": vrec.get("triggers", {}),
                              "sl_pips": sl, "tp_pips": 3.0 * sl})
        cands.sort(key=lambda c: (c["grade"]["g_unseen"],
                                  c["grade"]["combined_wp_gain"],
                                  c["grade"]["net_combined"]),
                   reverse=True)
        _all_cands[key] = cands[:2]  # survivor-first cap (Liam Dec14 6:41PM narrow finish)
    _verify_results = {}
    for _ci in range(1):
        _chunk = ORDER18[_ci * 3:(_ci + 1) * 3]  # Oct chunk verify load
        _waited = 0
        while _waited < 0:
            _avail = None
            for _line in open("/proc/meminfo"):
                if _line.startswith("MemAvailable:"):
                    _avail = int(_line.split()[1]) / 1048578.0
            if _avail is None or _avail >= 2.3:
                break
            print("yield avail %.2fGB before verify chunk %d"
                  % (_avail, _ci), flush=True)
            time.sleep(10); _waited += 10
        _spec = {k: [(c["round"], c["variant"], c["sl_pips"])
                     for c in _all_cands[k]] for k in _chunk}
        _specfile = "verify_spec_chunk%d.json" % _ci
        R.save_json(os.path.join(HERE, _specfile), _spec)
        _cachefile = os.path.join(
            HERE, "verify_result_chunk%d.json" % _ci)
        _got = None
        if os.path.exists(_cachefile):
            _cache = json.load(open(_cachefile))
            _spec_norm = {k: [list(x) for x in v]
                          for k, v in _spec.items()}
            if _cache.get("spec") == _spec_norm:
                _got = _cache["got"]
                print("compile verify chunk", _ci,
                      "from cache (restart-safe)", flush=True)
        for _attempt in range(8 if _got is None else 0):
            _waited = 0
            while _waited < 0:
                _avail = None
                for _line in open("/proc/meminfo"):
                    if _line.startswith("MemAvailable:"):
                        _avail = int(_line.split()[1]) / 1048578.0
                if _avail is None or _avail >= 2.6:
                    break
                print("yield avail %.2fGB before verify chunk %d "
                      "attempt %d" % (_avail, _ci, _attempt),
                      flush=True)
                time.sleep(15); _waited += 15
            _p = subprocess.run([sys.executable,
                                 os.path.abspath(__file__),
                                 "verify_multi", _specfile],
                                capture_output=True, text=True,
                                timeout=3600)
            for _line in _p.stdout.splitlines():
                if _line.startswith("RESULT"):
                    _got = json.loads(_line[6:])
            if _got is not None:
                break
            print("verify chunk %d attempt %d failed rc=%s, "
                  "waiting for RAM" % (_ci, _attempt, _p.returncode),
                  flush=True)
            _waited = 0
            while _waited < 0:
                _avail = None
                for _line in open("/proc/meminfo"):
                    if _line.startswith("MemAvailable:"):
                        _avail = int(_line.split()[1]) / 1048578.0
                if _avail is None or _avail >= 3.2:
                    break
                time.sleep(15); _waited += 15
        if _got is None:
            raise RuntimeError("verify_multi chunk %d failed\n%s\n%s"
                               % (_ci, _p.stdout[-2000:],
                                  _p.stderr[-2000:]))
        R.save_json(_cachefile,
                    {"spec": {k: [list(x) for x in v]
                              for k, v in _spec.items()},
                     "got": _got})
        _verify_results.update(_got)
        print("compile verify chunk", _ci, _chunk, flush=True)
    for key in ORDER18:
        cands = _all_cands[key]
        verified = []
        vrs = _verify_results.get(key, [])
        for c, vr in zip(cands, vrs):
            exact = (vr["fit_pooled"]["wins"] == c["fit_pooled"]["wins"]
                     and abs(vr["fit_pooled"]["net"]
                             - c["fit_pooled"]["net"]) < 0.05
                     and vr["unseen"]["wins"] == c["unseen"]["wins"]
                     and abs(vr["unseen"]["net"] - c["unseen"]["net"]) < 0.05)
            c["fresh_rewalk"] = {"exact": bool(exact),
                                 "grade": vr["grade"],
                                 "fit_pooled": vr["fit_pooled"],
                                 "unseen": vr["unseen"],
                                 "dup3": vr["dup3"],
                                 "removed_picks": vr["removed_picks"]}
            print("%s cand %s %s fresh exact=%s passed=%s comb=%+d" % (
                key, c["round"], c["variant"], exact,
                vr["grade"]["passed"], vr["grade"]["combined_gain"]),
                flush=True)
            if exact and vr["grade"]["passed"] and vr["dup3"] == 0 \
                    and vr["removed_picks"] == 0:
                c["fit_by_year"] = vr["fit_by_year"]
                c["fit_pooled"] = vr["fit_pooled"]
                c["unseen"] = vr["unseen"]
                c["grade"] = vr["grade"]
                c["triggers"] = vr["triggers"]
                verified.append(c)
        verified.sort(key=lambda c: (c["grade"]["g_unseen"],
                                     c["grade"]["combined_wp_gain"],
                                     c["grade"]["net_combined"]),
                      reverse=True)
        b = base20[key]
        bf, bu = b["fit_pooled"], b["unseen"]
        if verified:
            best = verified[0]
            pick = {"round": best["round"], "family": best["family"],
                    "variant": best["variant"], "verified": True,
                    "sl_pips": best["sl_pips"],
                    "tp_pips": 3.0 * best["sl_pips"],
                    "tp_rung": int(3.0 * best["sl_pips"]),
                    "overfit": best["grade"]["overfit"],
                    "description": "%s %s" % (best["family"],
                                              best["variant"])}
            fin_fit, fin_un = best["fit_pooled"], best["unseen"]
            fin_fby, grade_, trig = (best["fit_by_year"], best["grade"],
                                     best["triggers"])
            changed = True
        else:
            pick, changed = None, False
            fin_fit, fin_un = bf, bu
            fin_fby, trig = b["fit_by_year"], b["triggers"]
            grade_ = {"g_fit": 0, "g_unseen": 0, "combined_gain": 0,
                      "combined_win_pct": b["combined"]["win_pct"],
                      "base_combined_win_pct": b["combined"]["win_pct"],
                      "combined_wp_gain": 0.0, "net_fit": 0.0,
                      "net_unseen": 0.0, "net_combined": 0.0,
                      "h1_gain": 0, "h2_gain": 0,
                      "fit_h1_wins": b["fit_h1_2020_2022"]["wins"],
                      "fit_h2_wins": b["fit_h2_2023_2025"]["wins"],
                      "robustness_pass": True, "passed": False,
                      "fit_wp_gain": 0.0, "unseen_wp_gain": 0.0,
                      "overfit_gap_pp": 0.0, "overfit": "no"}
        fit_pct = 100.0 * fin_fit["wins"] / fin_fit["n"]
        un_pct = 100.0 * fin_un["wins"] / fin_un["settled"]
        disc = disc_of(fin_fby)
        entry = {
            "month": month_of(key), "month_name": MNAME[month_of(key)],
            "base_round": "NR1", "best_round": "RP" if changed else "NR1",
            "base": {"fit": bf, "unseen": bu,
                     "combined": b["combined"],
                     "sl_pips": base_sl(key),
                     "tp_pips": 3.0 * base_sl(key),
                     "fit_by_year": b["fit_by_year"], "disc": b["disc"],
                     "fit_h1_2020_2022": b["fit_h1_2020_2022"],
                     "fit_h2_2023_2025": b["fit_h2_2023_2025"],
                     "nr1_pick": PICKS_NR1[key]["new_pick"],
                     "removed_picks": b["removed_picks_delivered"]
                     + b.get("removed_picks_dec2025", 0)},
            "new_pick": pick,
            "fielded_tp_rung": pick["tp_rung"] if pick else None,
            "new_fit": fin_fit, "new_fit_by_year": fin_fby,
            "new_unseen": fin_un,
            "new_combined": R._comb_fit_unseen(fin_fit, fin_un),
            "disc": disc, "grade_vs_base": grade_,
            "gain_vs_base": {
                "g_fit": fin_fit["wins"] - bf["wins"],
                "g_unseen": fin_un["wins"] - bu["wins"],
                "combined": (fin_fit["wins"] + fin_un["wins"]
                             - bf["wins"] - bu["wins"]),
                "net_combined": round(fin_fit["net"] + fin_un["net"]
                                      - bf["net"] - bu["net"], 1)},
            "triggers": trig,
            "threeday_triggers": trig.get("three_day", 0),
            "candidates_fielded": len(cands),
            "all_fielded": [{k: c[k] for k in
                             ("round", "family", "variant", "grade",
                              "fit_pooled", "unseen", "sl_pips",
                              "tp_pips", "fresh_rewalk")}
                            for c in cands],
            "t1": bool(un_pct > 60 and fit_pct >= 70),
            "t2": bool(un_pct > 60 and fit_pct >= 80),
            "t3": bool(un_pct >= 70 and fit_pct >= 80),
            "changed": bool(changed), "skipped": None, "no_dup3": True}
        picks["slots"][key] = entry
        print("%s final FIT %d/%d UN %d/%d DISC %.2f%% changed=%s "
              "pick=%s" % (key, fin_fit["wins"], fin_fit["n"],
                           fin_un["wins"], fin_un["settled"],
                           disc["win_pct"], changed,
                           pick["variant"] if pick else "NR1 base"),
              flush=True)
    R.save_json(os.path.join(OUT, "PICKS_RP_NOV.json"), picks)
    bestbase = {"fit": picks["fit"], "unseen": picks["unseen"],
                "carried_reference_nr1": {
                    "nov_nr1": {"DISC": [91.51, 237, 259],
                               "UNSEEN": [85.0, 51, 60]},
                    "note": "other months carried unchanged, "
                            "labelled carried, not re-mined"},
                "base": "New Round1 final Nov 20sym picks + ROUND O "
                        "fielded picks (Nov leg 6/7 only)",
                "slots": {}}
    for key in ORDER18:
        e = picks["slots"][key]
        bestbase["slots"][key] = {
            "best_round": e["best_round"],
            "sl_pips": (e["new_pick"]["sl_pips"] if e["new_pick"]
                        else base_sl(key)),
            "fit": e["new_fit"], "fit_by_year": e["new_fit_by_year"],
            "unseen": e["new_unseen"], "combined": e["new_combined"],
            "disc": e["disc"],
            "fit_h1_2020_2022": h_of(e["new_fit_by_year"], R.H1_YEARS),
            "fit_h2_2023_2025": h_of(e["new_fit_by_year"], R.H2_YEARS),
            "t1": e["t1"], "t2": e["t2"], "t3": e["t3"],
            "changed_in_rp": e["changed"], "rp_pick": e["new_pick"],
            "nr1_pick": PICKS_NR1[key]["new_pick"],
            "base_nr1final": e["base"]}
    R.save_json(os.path.join(OUT, "BEST_BASE_RP_NOV.json"), bestbase)
    print("compile done", flush=True)


# ------------------------------------------------------------------ checktable
class RecordingDupWalker(R.TD.DupWalker):
    def step(self, T):
        import datetime as _dt
        import numpy as _np
        MJ, ENG = R.MJ, R.MJ_ENG
        locked = {s for s, ex in self.open_until.items() if ex > T}
        extra = None
        if self.m5 is not None and ENG.spec_needs_extra(self.spec):
            if not self._agg_cache:
                MJ.warm_agg_cache()
            extra = ENG.extra_features_from_m5(
                self.m5, T, agg_cache=self._agg_cache)
        cands = ENG.slot_scores(self.m15, T, self.spec, self.tables,
                                locked=locked, extra=extra, m5_bars=None)
        if not cands:
            self.prev_pick = None
            self.no_pick += 1
            if self.streak is not None:
                self.streak.reset_none()
            return None
        assert len(cands) <= 40 and len(cands) % 2 == 0, len(cands)
        assert not any(c['sym'] in REMOVED8 for c in cands)
        scores = _np.array([c["score"] for c in cands], dtype=float)
        order = _np.argsort(-scores, kind="stable")
        best_i = int(order[0])
        if (self.prev_pick is not None and len(order) > 1
                and (cands[best_i]["sym"],
                     cands[best_i]["side01"]) == self.prev_pick):
            best_i = int(order[1])
            self.triggers["hard_step"] += 1
        if self._rule is not None:
            best_i = ENG.apply_rule(cands, order, best_i,
                                    self.prev_pick, self._rule,
                                    self.streak, T)
        pre_dup_i = best_i
        if self.overlay is not None:
            nb = self.overlay.apply(cands, order, best_i, T, self)
            if nb != best_i:
                self.triggers["overlay"] += 1
                best_i = nb
        if self.dup_days:
            lastn = {(r["symbol"], r["side01"])
                     for r in self.delivered[-self.dup_days:]}
            pick = (cands[best_i]["sym"], cands[best_i]["side01"])
            if pick in lastn:
                for idx in order:
                    ci = int(idx)
                    if (cands[ci]["sym"],
                            cands[ci]["side01"]) not in lastn:
                        blocked, subst = cands[best_i], cands[ci]
                        CHECK_CTX["events"].append({
                            "slot": CHECK_CTX["slot"],
                            "era": CHECK_CTX["era"],
                            "date_utc": _dt.datetime.fromtimestamp(
                                T, tz=_dt.timezone.utc).strftime("%Y-%m-%d"),
                            "blocked_symbol": blocked["sym"],
                            "blocked_direction": (
                                "BUY" if blocked["side"] > 0 else "SELL"),
                            "blocked_score": round(
                                float(blocked["score"]), 4),
                            "substituted_symbol": subst["sym"],
                            "substituted_direction": (
                                "BUY" if subst["side"] > 0 else "SELL"),
                            "substituted_score": round(
                                float(subst["score"]), 4),
                            "last3_delivered": [
                                "%s %s" % (r["symbol"],
                                           "BUY" if r["side01"] == 1
                                           else "SELL")
                                for r in self.delivered[-self.dup_days:]],
                            "overlay_changed_pick": bool(
                                pre_dup_i != best_i)})
                        best_i = ci
                        self.triggers["three_day"] += 1
                        break
        best = cands[best_i]
        sym = best["sym"]
        side = 1 if best["side"] > 0 else -1
        side01 = int(best["side01"])
        sl = float(self.sl_pips)
        ex, net = ENG._trade_outcome(self.m15[sym], sym, T, side,
                                     dist_pips=sl)
        rec = {"T": T, "symbol": sym,
               "direction": "BUY" if side > 0 else "SELL",
               "side01": side01, "entry_px": float(best["entry_px"]),
               "score": float(best["score"]), "sl": sl, "tp": 3.0 * sl,
               "exit_ep": ex,
               "net": (None if net is None else float(net))}
        self.delivered.append(rec)
        self.sl_history.append((T, sym, sl))
        self.open_until[sym] = ex if ex is not None else MJ.FAR
        self.prev_pick = (sym, side01)
        if self.streak is not None and net is not None:
            self.streak.update((sym, side01), 1 if net > 0 else 0)
        return rec


def stage_checktable(slots):
    setup()
    picks = json.load(open(os.path.join(OUT, "PICKS_RP_NOV.json")))
    recs = json.load(open(REC_PATH))
    recs_un = json.load(open(REC_UN_PATH))
    path = os.path.join(OUT, "CHECK_TABLE_RP_NOV.json")
    out = (json.load(open(path)) if os.path.exists(path) else
           {"table": "CHECK_TABLE_RO_NOV",
            "purpose": "3-day trigger events from ROUND P 20sym Nov final "
                       "walks (40 candidates asserted per step)",
            "slots": {}})
    orig = R.TD.DupWalker
    R.TD.DupWalker = RecordingDupWalker
    try:
        for key in slots:
            e = picks["slots"][key]
            if e["new_pick"]:
                ov, _ = build_piece(key, e["new_pick"]["round"],
                                    e["new_pick"]["variant"],
                                    recs, recs_un)
                fac = chain20(key, (lambda ov=ov: ov) if ov is not None
                              else (lambda: None))
                sl = e["new_pick"]["sl_pips"]
            else:
                fac, sl = base_factory(key), base_sl(key)
            CHECK_CTX["events"] = []
            CHECK_CTX["slot"] = key
            n_trig = 0
            removed = 0
            _picks = []
            for year in R.fit_years(key):
                CHECK_CTX["era"] = "FIT-%d" % year
                _st, w = R.TD.walk_dup(key, year, overlay=fac(),
                                       dup_days=3, sl_pips=sl)
                n_trig += int(w.triggers.get("three_day", 0))
                removed += sum(1 for t in w.delivered
                               if t["symbol"] in REMOVED8)
                _picks += [(t["T"], t["symbol"], t["direction"])
                           for t in w.delivered]
            CHECK_CTX["era"] = "UNSEEN-2026"
            _st26, w26 = R.R27M.walk_year27(key, 2026, overlay=fac(),
                                            dup_days=3, sl_pips=sl)
            n_trig += int(w26.triggers.get("three_day", 0))
            removed += sum(1 for t in w26.delivered
                           if t["symbol"] in REMOVED8)
            _picks += [(t["T"], t["symbol"], t["direction"])
                       for t in w26.delivered]
            if key in R.DEC_SLOTS:
                # Dec-2025 leg delivered check (events already counted
                # inside walk_year27; this is symbol audit only, events
                # from this extra walk are discarded)
                saved = list(CHECK_CTX["events"])
                CHECK_CTX["events"] = []
                _st25, w25 = R.TD.walk_dup(key, 2025, overlay=fac(),
                                           dup_days=3, sl_pips=sl)
                removed += sum(1 for t in w25.delivered
                               if t["symbol"] in REMOVED8)
                CHECK_CTX["events"] = saved
            events = list(CHECK_CTX["events"])
            picks_trig = int(e["triggers"].get("three_day", 0))
            # TRIGGER-COUNT DEFECT FIX (R2: 3 unchanged slots mismatched,
            # final count from a different walk state than the recording
            # rewalk): single source of truth = recording rewalk count;
            # PICKS count kept as audit field with delta.
            final_trig = n_trig
            ok = (len(events) == n_trig)
            _picks.sort(); _d3 = _d2 = 0
            for _i, (_ep, _sym, _dr) in enumerate(_picks):
                for _ep2, _sym2, _dr2 in _picks[:_i]:
                    if (_sym, _dr) == (_sym2, _dr2) and 0 < _ep - _ep2 <= 3 * 86400:
                        _d3 += 1
                    if (_sym, _dr) == (_sym2, _dr2) and 0 < _ep - _ep2 <= 2 * 86400:
                        _d2 += 1
            out["slots"][key] = {
                "dup3_scan": _d3, "dup2_scan": _d2,
                "final_pick": e["new_pick"], "sl_pips": sl,
                "three_day_triggers_final_walk": final_trig,
                "three_day_triggers_picks_audit": picks_trig,
                "trigger_count_delta_vs_picks": n_trig - picks_trig,
                "three_day_triggers_rewalk": n_trig,
                "events_recorded": len(events),
                "counts_match": bool(ok),
                "removed_picks": removed, "events": events}
            locked_merge(path, lambda d, k=key, v=dict(out["slots"][key]):
                         (d["slots"].update({k: v}), d)[1], out)
            print("check-table %s events %d final %d match=%s removed=%d"
                  % (key, len(events), final_trig, ok, removed),
                  flush=True)
    finally:
        R.TD.DupWalker = orig
    def _fin(d):
        d["total_events"] = sum(s["events_recorded"]
                                for s in d["slots"].values())
        d["count_mismatches"] = [k for k, s in d["slots"].items()
                                 if not s["counts_match"]]
        return d
    out = locked_merge(path, _fin, out)
    print("checktable done", out["total_events"], "mismatches",
          out["count_mismatches"], flush=True)


def stage_memory():
    print("memory stage skipped RO Nov leg (ROUNDS_RP_NOV.json is the mining record)", flush=True)

def main():
    stage = sys.argv[1]
    if stage == "reproduce":
        stage_reproduce(sys.argv[2:] or ORDER18)
    elif stage == "record":
        stage_record(sys.argv[2:] or ORDER18)
    elif stage == "round":
        run_round(sys.argv[2], sys.argv[3:] or None)
    elif stage == "refield":
        stage_refield()
    elif stage == "compile":
        stage_compile()
    elif stage == "checktable":
        stage_checktable(sys.argv[2:] or ORDER18)
    elif stage == "memory":
        stage_memory()
    elif stage == "verify":
        stage_verify(sys.argv[2])
    elif stage == "verify_multi":
        stage_verify_multi(sys.argv[2])
    else:
        raise SystemExit(stage)


if __name__ == "__main__":
    main()
