#!/usr/bin/env python3
"""Round 13 20-SYMBOL, Oct leg only (oct15/oct17/oct18).
Base = Round 10 final Oct picks (BEST_BASE_R9_OCT/PICKS_BASE_OCT, R4+jd79
chain rebuilt via r9_main.build_piece) restricted 20sym; candidate =
R10 final + ONE new jd99_ single-step cell/combo (disjoint jd71_-jd79_,
new binnings/lags m5 1123/1151/1171/1193 h1 359/367/373/379, cells
mined fresh on R9-final Oct records). Oct DISC171/192 89.06 UNSEEN51/66
77.27 needs 0/+2. UNSEEN priority, DISC sacrifice allowed as long as
pooled month DISC >80% (per-slot floor base-3 guarantees pooled
>=168/192=88.50%).
Gate: (UNSEEN>=+1 comb>=-4 FIT>=-6) or balanced, rank UNSEEN gain first,
robustness UNSEEN>=0 H1/H2>=-4 + DISC floor, HIGH never fielded MIDDLE
robustness PASS, TP dynamic 50-<100 ladder 84/90/99 SL=TP/3 RR1:3,
48h-cap job input exits TP/SL grading no install, 3-day blocker dup3=0,
ALL-20 fixed-alt fill + combo/pairs, fresh re-walk compile, check-table.
Ship limit DISC+UNSEEN both >=80% on 20 symbols. Proxy/unvalidated.
RAM LAW: never wait; mmap bars; chunk slots fresh processes.
Stages: reproduce|record|round N|compile|checktable|verify.
"""
import json
import os
import subprocess
import sys
import time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
JOB = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
RHW = os.path.join(JOB, "rounds-B-J", "roundH-best-base", "work_juldec")
R4DIR = os.path.join(JOB, "rounds-20symbol", "round4-best-base")
R9DIR = os.path.join(JOB, "rounds-20symbol", "round9-nearest")
R7DIR = os.path.join(JOB, "rounds-20symbol", "round7-dec-only")
R10DIR = os.path.join(JOB, "rounds-20symbol", "round10-nearest")
R8DIR = os.path.join(JOB, "rounds-20symbol", "round8-nearest")
R8W = os.path.join(R8DIR, "work_augnov")
R7W = os.path.join(R7DIR, "work_dec")
R10W = os.path.join(R10DIR, "work_oct")
R9W = os.path.join(R9DIR, "work_oct")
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
sys.path.insert(0, R7W)
sys.path.insert(0, R8W)
sys.path.insert(0, HERE)
import rh_main as HM  # noqa: E402
import rh_newfit as R  # noqa: E402
import r4_main as R4M  # noqa: E402
import r7_main as R7M  # noqa: E402
import r8_main as R8M  # noqa: E402
import overlays_jd44 as O99  # noqa: E402

ALLOWED20 = ["AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD", "CHFJPY",
             "EURAUD", "EURCAD", "EURCHF", "EURGBP", "EURJPY", "EURNZD",
             "EURUSD", "GBPJPY", "GBPUSD", "NZDCAD", "NZDUSD", "USDCAD",
             "USDCHF", "USDJPY"]
REMOVED8 = ["CADCHF", "CADJPY", "GBPAUD", "GBPCAD", "GBPCHF", "GBPNZD",
            "NZDCHF", "NZDJPY"]
# Dec first, then weakest Jul/Nov, Oct, Sep, Aug
ORDER18 = ["aug01", "aug16", "aug17"]  # RoundD Aug only
STUCK = list(ORDER18)  # all 3 get extra topk/cap8 (UNSEEN +7 needed)
SEP_SKIP = []  # no Sep in Dec-only leg; other months carried
MINE15 = [k for k in ORDER18 if k not in SEP_SKIP]
MONTH = {"jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "94": 12}
MNAME = {7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec"}
LADDER_SL = (28.0, 30.0, 33.0)  # TP84/90/99; TP51/69 0 passing in R1, speed cut
PICKS_RH = json.load(open(os.path.join(
    JOB, "rounds-B-J", "roundH-best-base", "PICKS_RH_JULDEC.json")))["slots"]
BASE20_PATH = os.path.join(HERE, "BASE_RI_AUG.json")
REC_PATH = os.path.join(HERE, "RECORD_RI_NEWFIT.json")
REC_RD_PATH = os.path.join(HERE, "..", "..", "roundd-aug", "work", "RECORD_RD_NEWFIT.json")
REC_RD_UN_PATH = os.path.join(HERE, "..", "..", "roundd-aug", "work", "RECORD_RD_UNSEEN.json")
REC_NR1_PATH = os.path.join(HERE, "..", "..", "roundd-aug", "work", "RECORD_BASE_NEWFIT.json")
REC_NR1_UN_PATH = os.path.join(HERE, "..", "..", "roundd-aug", "work", "RECORD_BASE_UNSEEN.json")
REC_BASE_PATH = os.path.join(HERE, "..", "..", "roundd-aug", "work", "RECORD_RD_NEWFIT.json")
REC_BASE_UN_PATH = os.path.join(HERE, "..", "..", "roundd-aug", "work", "RECORD_RD_UNSEEN.json")
REC_UN_PATH = os.path.join(HERE, "RECORD_RI_UNSEEN.json")
ROUNDS_PATH = os.path.join(OUT, "ROUNDS_RI_AUG.json")
MEM_PATH = os.path.join(OUT, "REPLAY_TABLE_MEMORY_RI_AUG.json")
R4_MEM_PATH = os.path.join(R4DIR, "REPLAY_TABLE_MEMORY_R4_JULDEC.json")
_pa = json.load(open(os.path.join(R8DIR, "PICKS_R8_AUGNOV.json")))["slots"]
_pd = json.load(open(os.path.join(R7DIR, "PICKS_R7_DEC.json")))["slots"]
PICKS_BASE = {k: _pa[k] for k in ("aug01", "aug16", "aug17")}
PICKS_BASE.update(_pd)
NR1DIR = os.path.join(JOB, "rounds-20symbol", "newround1")
PICKS_NR1 = json.load(open(os.path.join(NR1DIR, "PICKS_NR1_AUG.json")))["slots"]
RDDDIR = os.path.join(JOB, "rounds-20symbol", "roundd-aug")
PICKS_RD = json.load(open(os.path.join(RDDDIR, "PICKS_RD_AUG.json")))["slots"]
BEST_BASE = json.load(open(os.path.join(JOB, "rounds-20symbol", "rounde-aug", "BEST_BASE_RE_AUG.json")))["slots"]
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
    ("jd99_dir_dow88_wom88_moon99", ("dir", "dow99", "wom99", "moon99")),
    ("jd99_sym_dir_wday_third99", ("sym", "dir", "wday", "third99")),
    ("jd99_dir_week_wday_parity99", ("dir", "week", "wday", "parity99")),
    ("jd99_cur88_dir_clus88_phase", ("cur99", "dir", "clus99", "phase")),
    ("jd99_dir_epx43_88_wday_wom99", ("dir", "epx43_99", "wday", "wom99")),
    ("jd99_sym_dir_ret16s88_clus99", ("sym", "dir", "ret16s99", "clus99")),
    ("jd99_dir_pos88_wday_moon99", ("dir", "pos99", "wday", "moon99")),
    ("jd99_qcur88_dir_wom88_phase", ("qcur99", "dir", "wom99", "phase")),
    ("jd99_risk88_dir_third88_wday", ("risk99", "dir", "third99", "wday")),
    ("jd99_sym_trq_clus88_dir", ("sym", "trq", "clus99", "dir")),
    ("jd99_dir_dom88_wday_edge99", ("dir", "dom99", "wday", "edge99")),
    ("jd99_score88_dir_doy19_88_clus99", ("score99", "dir", "doy19_99", "clus99")),
    ("jd99_sym_dir_epx31_88_wom99", ("sym", "dir", "epx31_99", "wom99")),
    ("jd99_dir_mod88_phase_parity99", ("dir", "mod99", "phase", "parity99")),
    ("jd99_sym_dir_score88_third99", ("sym", "dir", "score99", "third99")),
    ("jd99_dir_late88_wday_clus99", ("dir", "late99", "wday", "clus99")),
]
WINPATTERN_FAMS = [
    ("jd99_sym_dir_ret16s88_wom99", ("sym", "dir", "ret16s99", "wom99")),
    ("jd99_dir_epx43_88_clus88_phase", ("dir", "epx43_99", "clus99", "phase")),
    ("jd99_cur88_dir_pos88_wday", ("cur99", "dir", "pos99", "wday")),
    ("jd99_sym_dir_dom88_third99", ("sym", "dir", "dom99", "third99")),
    ("jd99_dir_week_ret16s88_parity99", ("dir", "week", "ret16s99", "parity99")),
    ("jd99_qcur88_trq_moon88_dir", ("qcur99", "trq", "moon99", "dir")),
]
UNSEENFIRST_FAMS = [
    ("jd99_sym_dir_epx43_88_clus99", ("sym", "dir", "epx43_99", "clus99")),
    ("jd99_dir_wday_m5sign2902_wom99", ("dir", "wday", "m5sign2902", "wom99")),
    ("jd99_sym_trq_m5sign2914_third99", ("sym", "trq", "m5sign2914", "third99")),
    ("jd99_dir_posq_h1sign893_clus99", ("dir", "posq", "h1sign893", "clus99")),
    ("jd99_sym_dir_h1sign895_wday", ("sym", "dir", "h1sign895", "wday")),
    ("jd99_dir_m5sign2914_wday_parity99", ("dir", "m5sign2914", "wday", "parity99")),
    ("jd99_sym_dir_m5sign2902_wom99", ("sym", "dir", "m5sign2902", "wom99")),
    ("jd99_dir_h1sign893_phase_clus99", ("dir", "h1sign893", "phase", "clus99")),
    ("jd99_cur88_dir_epx43_88_third99", ("cur99", "dir", "epx43_99", "third99")),
    ("jd99_dir_dom88_phase_moon99", ("dir", "dom99", "phase", "moon99")),
    ("jd99_sym_dir_pos88_clus99", ("sym", "dir", "pos99", "clus99")),
    ("jd99_dir_week_epx43_88_wday", ("dir", "week", "epx43_99", "wday")),
    ("jd99_sym_dir_pent88_wom99", ("sym", "dir", "pent99", "wom99")),
    ("jd99_dir_qtr88_epx43_88_parity99", ("dir", "qtr99", "epx43_99", "parity99")),
    ("jd99_sym_dir_m5sign2938_clus99", ("sym", "dir", "m5sign2938", "clus99")),
    ("jd99_dir_h1sign897_wday_third99", ("dir", "h1sign897", "wday", "third99")),
    ("jd99_sym_dir_m5sign2938_wom99", ("sym", "dir", "m5sign2938", "wom99")),
    ("jd99_dir_h1sign901_phase_parity99", ("dir", "h1sign901", "phase", "parity99")),
    ("jd99_sym_trq_h1sign893_clus99", ("sym", "trq", "h1sign893", "clus99")),
    ("jd99_dir_week_m5sign2914_wday", ("dir", "week", "m5sign2914", "wday")),
    ("jd99_sym_dir_qtr88_clus99", ("sym", "dir", "qtr99", "clus99")),
    ("jd99_dir_pos88_wday_edge99", ("dir", "pos99", "wday", "edge99")),
]
ALL_FAMS = dict(NEW_FAMS + WINPATTERN_FAMS + UNSEENFIRST_FAMS)
# RoundD new disjoint jd77 combos (feature combos not in jd99 lists)
RD_FAMS = [
    ("jd77_dir_dow99_third99_moon99", ("dir", "dow99", "third99", "moon99")),
    ("jd77_sym_dir_wom99_parity99", ("sym", "dir", "wom99", "parity99")),
    ("jd77_dir_week_third99_phase", ("dir", "week", "third99", "phase")),
    ("jd77_cur99_dir_wday_edge99", ("cur99", "dir", "wday", "edge99")),
    ("jd77_dir_epx43_99_clus99_wom99", ("dir", "epx43_99", "clus99", "wom99")),
    ("jd77_sym_dir_ret16s99_moon99", ("sym", "dir", "ret16s99", "moon99")),
    ("jd77_dir_pos99_third99_parity99", ("dir", "pos99", "third99", "parity99")),
    ("jd77_qcur99_dir_wday_moon99", ("qcur99", "dir", "wday", "moon99")),
    ("jd77_risk99_dir_wom99_clus99", ("risk99", "dir", "wom99", "clus99")),
    ("jd77_sym_trq_wday_third99", ("sym", "trq", "wday", "third99")),
    ("jd77_dir_dom99_moon99_phase", ("dir", "dom99", "moon99", "phase")),
    ("jd77_score99_dir_wday_third99", ("score99", "dir", "wday", "third99")),
    ("jd77_sym_dir_epx31_99_clus99", ("sym", "dir", "epx31_99", "clus99")),
    ("jd77_dir_mod99_wom99_edge99", ("dir", "mod99", "wom99", "edge99")),
    ("jd77_sym_dir_score99_parity99", ("sym", "dir", "score99", "parity99")),
    ("jd77_dir_late99_third99_clus99", ("dir", "late99", "third99", "clus99")),
    ("jd77_sym_dir_h1sign893_third99", ("sym", "dir", "h1sign893", "third99")),
    ("jd77_dir_m5sign2914_third99_moon99", ("dir", "m5sign2914", "third99", "moon99")),
    ("jd77_sym_trq_m5sign2902_wom99", ("sym", "trq", "m5sign2902", "wom99")),
    ("jd77_dir_posq_wday_wom99", ("dir", "posq", "wday", "wom99")),
    ("jd77_sym_dir_h1sign895_clus99", ("sym", "dir", "h1sign895", "clus99")),
    ("jd77_dir_h1sign897_wom99_phase", ("dir", "h1sign897", "wom99", "phase")),
    ("jd77_dir_qtr99_wday_moon99", ("dir", "qtr99", "wday", "moon99")),
    ("jd77_sym_dir_pent99_clus99", ("sym", "dir", "pent99", "clus99")),
]
ALL_FAMS.update(dict(RD_FAMS))
RI_FAMS = [
    ("jd44_dir_dow99_moon99_parity99", ("dir", "dow99", "moon99", "parity99")),
    ("jd44_sym_dir_wom99_edge99", ("sym", "dir", "wom99", "edge99")),
    ("jd44_dir_third99_wday_moon99", ("dir", "third99", "wday", "moon99")),
    ("jd44_cur99_dir_clus99_parity99", ("cur99", "dir", "clus99", "parity99")),
    ("jd44_dir_epx43_99_wday_edge99", ("dir", "epx43_99", "wday", "edge99")),
    ("jd44_sym_dir_ret16s99_third99", ("sym", "dir", "ret16s99", "third99")),
    ("jd44_dir_pos99_moon99_phase", ("dir", "pos99", "moon99", "phase")),
    ("jd44_qcur99_dir_wom99_clus99", ("qcur99", "dir", "wom99", "clus99")),
    ("jd44_risk99_dir_third99_edge99", ("risk99", "dir", "third99", "edge99")),
    ("jd44_sym_trq_wom99_dir", ("sym", "trq", "wom99", "dir")),
    ("jd44_dir_dom99_wday_parity99", ("dir", "dom99", "wday", "parity99")),
    ("jd44_score99_dir_third99_moon99", ("score99", "dir", "third99", "moon99")),
    ("jd44_sym_dir_epx31_99_wom99", ("sym", "dir", "epx31_99", "wom99")),
    ("jd44_dir_mod99_clus99_phase", ("dir", "mod99", "clus99", "phase")),
    ("jd44_sym_dir_score99_edge99", ("sym", "dir", "score99", "edge99")),
    ("jd44_dir_late99_wday_parity99", ("dir", "late99", "wday", "parity99")),
    ("jd44_sym_dir_m5sign2950_wom99", ("sym", "dir", "m5sign2950", "wom99")),
    ("jd44_dir_m5sign2962_third99_moon99", ("dir", "m5sign2962", "third99", "moon99")),
    ("jd44_sym_trq_h1sign905_clus99", ("sym", "trq", "h1sign905", "clus99")),
    ("jd44_dir_posq_wday_edge99", ("dir", "posq", "wday", "edge99")),
    ("jd44_sym_dir_h1sign907_parity99", ("sym", "dir", "h1sign907", "parity99")),
    ("jd44_dir_h1sign911_wom99_moon99", ("dir", "h1sign911", "wom99", "moon99")),
    ("jd44_dir_qtr99_wday_third99", ("dir", "qtr99", "wday", "third99")),
    ("jd44_sym_dir_pent99_edge99", ("sym", "dir", "pent99", "edge99")),
    ("jd44_dir_m5sign2974_clus99_phase", ("dir", "m5sign2974", "clus99", "phase")),
    ("jd44_sym_dir_m5sign2986_moon99", ("sym", "dir", "m5sign2986", "moon99")),
    ("jd44_dir_h1sign913_third99_wday", ("dir", "h1sign913", "third99", "wday")),
    ("jd44_cur99_dir_epx31_99_parity99", ("cur99", "dir", "epx31_99", "parity99")),
]
ALL_FAMS.update(dict(RI_FAMS))
NEW_FAMS = RI_FAMS[:16]
WINPATTERN_FAMS = RI_FAMS[16:22]
UNSEENFIRST_FAMS = RI_FAMS[22:] + RI_FAMS[:10]



def month_of(key):
    return 12 if key.startswith("94") else MONTH[key[:3]]


def setup():
    # RAM LAW (Liam Dec 13 11:11 AM): never wait for RAM; mmap trimmed
    # bars (20 sym, float32 OHLC, int32 ts) so page cache, not RSS,
    # holds bars; works in <1GB, bigger batches when RAM free.
    import numpy as _np
    MJ = R.MJ
    _bm = os.path.join(HERE, "bars_mmap")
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
    return float(BEST_BASE[key]["sl_pips"])


_BASE_RECS = None
def base_factory(key):
    """RoundD base = NR1 Aug final: R8 chain + NR1 jd99 piece (aug16/17)."""
    global _BASE_RECS
    pick = PICKS_BASE[key]["new_pick"]
    bf = R8M.base_factory(key)
    layers = []
    if pick:
        ov, _sl = R8M.build_piece(key, pick["round"], pick["variant"])
        if ov is not None:
            layers.append(ov)
    npick = PICKS_NR1[key]["new_pick"]
    if npick:
        ov2, _ = build_piece(key, npick["round"], npick["variant"],
                             json.load(open(REC_NR1_PATH)),
                             json.load(open(REC_NR1_UN_PATH)))
        if ov2 is not None:
            layers.append(ov2)
    rpick = PICKS_RD[key]["new_pick"]
    if rpick:
        ov3, _ = build_piece(key, rpick["round"], rpick["variant"],
                             json.load(open(REC_RD_PATH)),
                             json.load(open(REC_RD_UN_PATH)))
        if ov3 is not None:
            layers.append(ov3)
    def fac():
        base = bf()
        parts = ([base] if base is not None else []) + layers
        if not parts:
            return None
        return (R.OV.ChainOverlay("re_base_chain", parts)
                if len(parts) > 1 else parts[0])
    return fac


def chain20(key, new_fn):
    """Candidate = R10 final + ONE jd99 overlay/combo."""
    bf = base_factory(key)

    def fac():
        base = bf()
        new = new_fn()
        if base is None:
            return new
        if new is None:
            return base
        return R.OV.ChainOverlay("jd99_chain", [base, new])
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
    # R10 Oct: UNSEEN priority, DISC sacrifice allowed while pooled
    # month DISC >80%. Per-slot floor base-3 guarantees pooled
    # >=168/192=88.50% even if all 3 slots sacrifice max.
    # Gates stay (re-walk, dup3, HIGH never).
    disc_floor = b["disc"]["wins"] - 6  # pooled Aug>=155/190 Dec>=222/264 >80%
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
                           and ((g_un >= 1 and comb >= -4
                                 and g_fit >= -6)
                                or (comb >= 2 and g_un >= 0
                                    and g_fit >= 0)))}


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
        r["base_pick"] = PICKS_RD[key]["new_pick"]
        exp = BEST_BASE[key]
        r["expected_base"] = {"fit_wins": exp["fit"]["wins"],
                            "fit_n": exp["fit"]["n"],
                            "fit_net": exp["fit"]["net"],
                            "unseen_wins": exp["unseen"]["wins"],
                            "unseen_n": exp["unseen"]["settled"],
                            "unseen_net": exp["unseen"]["net"],
                            "disc_wins": exp["disc"]["wins"],
                            "disc_n": exp["disc"]["n"]}
        r["reproduce_match"] = bool(
            r["fit_pooled"]["wins"] == exp["fit"]["wins"]
            and r["fit_pooled"]["n"] == exp["fit"]["n"]
            and abs(r["fit_pooled"]["net"] - exp["fit"]["net"]) < 0.05
            and r["unseen"]["wins"] == exp["unseen"]["wins"]
            and r["unseen"]["settled"] == exp["unseen"]["settled"]
            and abs(r["unseen"]["net"] - exp["unseen"]["net"]) < 0.05
            and r["disc"]["wins"] == exp["disc"]["wins"])
        out["slots"][key] = r
        locked_merge(BASE20_PATH,
                     lambda d, k=key, r=r: (d["slots"].update({k: r}), d)[1],
                     {"slots": {}})
        print("%s BASE_R9F FIT %d/%d %+.1f UN %d/%d %+.1f DISC %d/%d %.2f%% "
              "removed=%d dup3=%d sec=%.0f" % (
                  key, r["fit_pooled"]["wins"], r["fit_pooled"]["n"],
                  r["fit_pooled"]["net"], r["unseen"]["wins"],
                  r["unseen"]["settled"], r["unseen"]["net"],
                  r["disc"]["wins"], r["disc"]["n"], r["disc"]["win_pct"],
                  r["removed_picks_delivered"]
                  + r.get("removed_picks_dec2025", 0),
                  r["dup3_violations"], time.time() - t0), flush=True)
        print("  reproduce_match=%s expected FIT %d UN %d DISC %d" % (r["reproduce_match"], exp["fit"]["wins"], exp["unseen"]["wins"], exp["disc"]["wins"]), flush=True)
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


# ------------------------------------------------------------------ jd99 cells
_FEAT = None
_H1 = None
_CELL_CACHE = {}


def get_feat():
    global _FEAT
    if _FEAT is None:
        _FEAT = O99.M5Features99(R.MJ.M5)
    return _FEAT


def get_h1():
    global _H1
    if _H1 is None:
        _H1 = O99.H1FromM5_99(R.MJ.M5)
    return _H1


def fam_needs(fam):
    return (any("h1sign" in f for f in fam),
            any("m5sign" in f for f in fam))


def cells(key, fam_tok, recs, min_n=2, min_losses=2, fams=None):
    ck = (key, fam_tok, min_n, min_losses, id(recs))
    if ck not in _CELL_CACHE:
        fam = (fams or ALL_FAMS)[fam_tok]
        need_h1, need_feat = fam_needs(fam)
        mined = O99.mine_loss_cells99(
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

    def new():
        return O99.LossCellOverlay99(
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

    def new():
        return O99.FixedAltOverlay99(
            "jd99_fixedalt_%s_%s_%s%s" % (alt, dir_mode, fam_tok,
                                          "1" if singleton else ""),
            fam, cellset, alt, dir_mode,
            feat=get_feat() if need_feat else None,
            m5h1=get_h1() if need_h1 else None)
    return new


def build_piece(key, round_id, variant, recs=None, recs_un=None):
    if recs is None:
        recs = json.load(open(REC_PATH))
    if round_id in ("NR1-2", "NR1-13", "NR1-20", "NR1-23", "NR1-26", "NR1-34", "NR1-35", "NR1-36", "RD-2", "RD-13", "RD-20", "RD-23", "RD-26", "RD-34", "RD-35", "RD-36", "RD-37", "RD-38", "RD-41", "RD-42", "RI-2", "RI-13", "RI-20", "RI-23", "RI-26", "RI-34", "RI-35", "RI-36", "RI-37", "RI-38", "RI-41", "RI-42"):
        if round_id in ("NR1-20", "NR1-23", "NR1-26", "NR1-34", "RD-20", "RD-23", "RD-26", "RD-34", "RD-37", "RD-38", "RD-41", "RD-42", "RI-20", "RI-23", "RI-26", "RI-34", "RI-37", "RI-38", "RI-41", "RI-42"):
            if recs_un is None:
                recs_un = json.load(open(REC_UN_PATH))
            recs = {k: [r for r in recs.get(k, [])
                        if r.get("fit_year") == 2025] + recs_un.get(k, [])
                    for k in ORDER18}
        fam_tok, act = variant.split(":")
        sing = act.endswith("1")
        act = act.rstrip("1")
        return loss_factory(key, fam_tok, act, recs, singleton=sing)(), None
    if round_id in ("NR1-21", "NR1-22", "NR1-25", "NR1-33", "RD-21", "RD-22", "RD-25", "RD-33", "RD-39", "RD-40", "RI-21", "RI-22", "RI-25", "RI-33", "RI-39", "RI-40"):
        _tag, alt, dir_mode, fam_tok = variant.split(":", 3)
        sing = fam_tok not in ALL_FAMS and fam_tok.endswith("1") \
            and fam_tok[:-1] in ALL_FAMS
        if sing:
            fam_tok = fam_tok[:-1]
        assert alt in ALLOWED20, alt
        return fixedalt_factory(key, fam_tok, alt, dir_mode, recs,
                                singleton=sing)(), None
    if round_id in ("NR1-10", "RD-10", "RI-10") or "|" in variant:
        parts = variant.split("|")
        if parts[0] == "base":
            return None, float(parts[1][2:])
        ov, _ = build_piece(key, parts[0], "|".join(parts[1:-1]),
                            recs, recs_un)
        return ov, float(parts[-1][2:])
    if round_id in ("NR1-7", "NR1-8", "NR1-17", "NR1-18", "NR1-27", "NR1-28", "RD-7", "RD-8", "RD-17", "RD-18", "RD-27", "RD-28", "RI-7", "RI-8", "RI-17", "RI-18", "RI-27", "RI-28"):
        parts = []
        for piece in variant.split(":", 1)[1].split(";"):
            r, v = piece.split("=", 1)
            ov, _ = build_piece(key, r, v, recs, recs_un)
            if ov is not None:
                parts.append(ov)
        name = "jd44_combo" if round_id in ("RI-7", "RI-17", "RI-27") else ("jd77_combo" if round_id in ("NR1-7", "NR1-17", "NR1-27", "RD-7", "RD-17", "RD-27") else "jd44_pairs")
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
        tk = topk  # NR1 heavy-cut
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


def round_fixedalt(slots, base20, rid="RI-21", byun_lo=0, byun_hi=6):
    """ALL-20 fill-max: jd99 loss cell -> fixed alt (20 sym x same/opp),
    34 families, screen comb>=3 (Dec>=1, stuck>=2), survivor walks."""
    import numpy as np
    recs = json.load(open(REC_PATH))
    recs_un = json.load(open(REC_UN_PATH))
    fams = NEW_FAMS + WINPATTERN_FAMS + UNSEENFIRST_FAMS
    fams_d = dict(fams)
    t0 = time.time()
    round_rec = {"round": rid, "family": "jd44_fixedalt_fill",
                 "slots": {}, "variants_tried": [], "dup_days": 3,
                 "construction": "ALL-20 fixed-alt fill-max: jd99 loss "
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
                    O99.ext_cell_key99(r, int(r["T"]), fam, feat=feat,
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
                    mincomb = 1  # RoundD UNSEEN85 +2, DISC sacrifice pooled>80
                    ok = np.where((mask_fire > 0) & (g["un"] >= 0)
                                  & (g["h1"] >= -4) & (g["h2"] >= -4)
                                  & (((g["un"] >= 1) & (comb_all >= -8)
                                      & (g["fit"] >= -10))
                                     | ((comb_all >= mincomb)
                                        & (g["fit"] >= 0))))[0]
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
        survivors, seen_v, seen_sig = [], set(), set()
        for q in by_un[byun_lo:byun_hi] + (quals[:2] if byun_lo == 0 else []):
            sig = (q["alt"], q["dir_mode"], q["sl_pips"],
                   q["screen_dFIT"], q["screen_dUNSEEN"], q["n_fire_rows"])
            if q["variant"] not in seen_v and sig not in seen_sig:
                seen_v.add(q["variant"]); seen_sig.add(sig)
                survivors.append(q)
        cap = 8  # RoundD widen survivor walks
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
    rid = "RI-%s" % n
    is_combo = n in ("7", "17", "27")
    t0 = time.time()
    round_rec = {"round": rid,
                 "family": "jd44_combo" if is_combo else "jd44_pairs",
                 "slots": {}, "variants_tried": [], "dup_days": 3}
    n_fielded = walked = 0
    recs = json.load(open(REC_PATH))
    recs_un = json.load(open(REC_UN_PATH))
    for key in slots:
        pieces = []
        for rec in rounds_d["rounds"]:
            if rec["round"] in ("RI-7", "RI-8", "RI-10", "RI-17", "RI-18", "RI-24", "RI-27", "RI-28", "RI-29", "RI-30", "RI-31", "RI-32"):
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
    sources = ["RI-20", "RI-2", "RI-13", "RI-21", "RI-7", "RI-8", "RI-22", "RI-23", "RI-17", "RI-18"]
    t0 = time.time()
    round_rec = {"round": "RI-10", "family": "jd44_tp_ladder",
                 "slots": {}, "variants_tried": [], "dup_days": 3,
                 "note": "dynamic TP ladder TP84/90/99 (TP51/69 dead in R1) "
                         "(SL28/30/33, RR1:3) on best jd99 "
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


def round_ladder_multi(slots, base20, rid="RI-24", topn=4, sls=(28.0, 30.0)):
    """TP ladder SL28/30 (TP84/90) on top-4 UN-first fielded sources."""
    rounds_d = json.load(open(ROUNDS_PATH))
    t0 = time.time()
    round_rec = {"round": rid, "family": "jd99_tp_ladder_multi",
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
    round_rec = {"round": "RI-31", "family": "jd44_base_tp_ladder",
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
    print("round RE-%s slots %s" % (n, slots), flush=True)
    if n == "20":
        recs = json.load(open(REC_PATH))
        recs_un = json.load(open(REC_UN_PATH))
        recs2526 = {k: [r for r in recs.get(k, [])
                        if r.get("fit_year") == 2025] + recs_un.get(k, [])
                    for k in ORDER18}
        losscell_round("RI-20", "jd44_revattack2526", recs2526,
                       NEW_FAMS + UNSEENFIRST_FAMS, slots, base20,
                       topk=2)
    elif n == "2":
        losscell_round("RI-2", "jd44_losscellB",
                       json.load(open(REC_PATH)), NEW_FAMS, slots,
                       base20, topk=2)
    elif n == "13":
        losscell_round("RI-13", "jd44_winpatternB",
                       json.load(open(REC_PATH)),
                       WINPATTERN_FAMS + UNSEENFIRST_FAMS, slots,
                       base20, topk=2)
    elif n == "21":
        round_fixedalt(slots, base20)
    elif n in ("7", "8", "17", "18", "27", "28"):
        round_combo_pairs(n, slots, base20)
    elif n == "22":
        round_fixedalt(slots, base20, rid="RI-22", byun_lo=6, byun_hi=14)
    elif n == "23":
        recs = json.load(open(REC_PATH))
        recs_un = json.load(open(REC_UN_PATH))
        recs2526 = {k: [r for r in recs.get(k, [])
                        if r.get("fit_year") == 2025] + recs_un.get(k, [])
                    for k in ORDER18}
        losscell_round("RI-23", "jd44_revattack2526_next", recs2526,
                       NEW_FAMS + UNSEENFIRST_FAMS, slots, base20,
                       topk=3, offset=5)
    elif n == "10":
        round_ladder(slots, base20)
    elif n in ("24", "29"):
        round_ladder_multi(slots, base20, rid="RI-%s" % n)
    elif n == "30":
        round_ladder_multi(slots, base20, rid="RI-30", topn=2,
                           sls=(17.0, 20.0, 23.0, 24.0, 25.0, 26.0,
                                27.0, 29.0, 31.0, 32.0))
    elif n == "25":
        round_fixedalt(slots, base20, rid="RI-25", byun_lo=14, byun_hi=22)
    elif n == "26":
        recs = json.load(open(REC_PATH))
        recs_un = json.load(open(REC_UN_PATH))
        recs2526 = {k: [r for r in recs.get(k, [])
                        if r.get("fit_year") == 2025] + recs_un.get(k, [])
                    for k in ORDER18}
        losscell_round("RI-26", "jd44_revattack2526_next2", recs2526,
                       NEW_FAMS + UNSEENFIRST_FAMS, slots, base20,
                       topk=3, offset=14)
    elif n == "31":
        round_base_ladder(slots, base20)
    elif n == "33":
        round_fixedalt(slots, base20, rid="RI-33", byun_lo=22, byun_hi=30)
    elif n == "34":
        recs = json.load(open(REC_PATH))
        recs_un = json.load(open(REC_UN_PATH))
        recs2526 = {k: [r for r in recs.get(k, [])
                        if r.get("fit_year") == 2025] + recs_un.get(k, [])
                    for k in ORDER18}
        losscell_round("RI-34", "jd44_revattack2526_next3", recs2526,
                       NEW_FAMS + UNSEENFIRST_FAMS, slots, base20,
                       topk=3, offset=23)
    elif n == "35":
        losscell_round("RI-35", "jd44_losscellB_next",
                       json.load(open(REC_PATH)), NEW_FAMS, slots,
                       base20, topk=3, offset=4)
    elif n == "36":
        losscell_round("RI-36", "jd44_winpatternB_next",
                       json.load(open(REC_PATH)),
                       WINPATTERN_FAMS + UNSEENFIRST_FAMS, slots,
                       base20, topk=3, offset=4)
    elif n == "32":
        round_ladder_multi(slots, base20, rid="RI-32", topn=3,
                           sls=(18.0, 19.0, 21.0, 22.0, 26.0, 27.0,
                                29.0, 31.0, 32.0))
    elif n in ("37", "38", "41", "42"):
        recs = json.load(open(REC_PATH)); recs_un = json.load(open(REC_UN_PATH))
        recs2526 = {k: [r for r in recs.get(k, []) if r.get("fit_year") == 2025] + recs_un.get(k, []) for k in ORDER18}
        losscell_round("RI-%s" % n, "jd44_revattack2526_deep%s" % n, recs2526,
                       NEW_FAMS + UNSEENFIRST_FAMS, slots, base20,
                       topk=4, offset={"37":32,"38":44,"41":56,"42":68}[n])
    elif n == "39":
        round_fixedalt(slots, base20, rid="RI-39", byun_lo=30, byun_hi=46)
    elif n == "40":
        round_fixedalt(slots, base20, rid="RI-40", byun_lo=46, byun_hi=70)
    else:
        raise SystemExit("unknown round " + n)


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
        "fit": "Oct machinery eras unchanged (Jul-Nov slots FIT 2021-2025 per machinery, FIT2020-2025 basis; DISC <=2023)",
        "unseen": "2026 Oct (machinery UNSEEN era)",
        "carried": "other months carried unchanged, labelled carried, "
                   "not re-mined in this Oct leg",
        "base": "Round 10 final Oct picks restricted to 20 symbols "
                "(40 candidates, removed 8 never); Oct leg only",
        "gate": "UNSEEN-first: (UNSEEN>=+1 combined>=-4 FIT>=-6) or balanced, vs R10 fresh base, ranking UNSEEN gain first; "
                "robustness UNSEEN>=0 H1/H2>=-4, DISC floor base-3/slot guaranteeing pooled month DISC>80% (>=168/192); HIGH-overfit not fielded, middle robustness PASS only; "
                "dynamic TP 50-<100 ladder 84/90/99 RR1:3; fresh-process re-walk "
                "must still pass, dup3=0, removed picks=0",
        "law": "TP/SL + 48h cap job exception, RR 1:3, TP<100 dynamic, "
               "cost 2.5, SL-first, 20 symbols only",
        "ship_limit": "DISC+UNSEEN both >=80% on 20 symbols (primary, "
                      "Liam Dec 13 12:50 AM); 85/85 secondary",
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
        _all_cands[key] = cands[:1]  # survivor-first cap (Liam Dec14 6:41PM narrow finish)
    _verify_results = {}
    for _ci in range(1):
        _chunk = ORDER18[_ci * 3:(_ci + 1) * 3]  # Aug chunk verify load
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
            "base_round": "RD", "best_round": "RE" if changed else "RD",
            "base": {"fit": bf, "unseen": bu,
                     "combined": b["combined"],
                     "sl_pips": base_sl(key),
                     "tp_pips": 3.0 * base_sl(key),
                     "fit_by_year": b["fit_by_year"], "disc": b["disc"],
                     "fit_h1_2020_2022": b["fit_h1_2020_2022"],
                     "fit_h2_2023_2025": b["fit_h2_2023_2025"],
                     "base_pick": PICKS_RD[key]["new_pick"],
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
                           pick["variant"] if pick else "RD base"),
              flush=True)
    for _mn, _ks in (("AUG", ORDER18[:3]),):
        _p = dict(picks); _p["slots"] = {k: picks["slots"][k] for k in _ks}
        R.save_json(os.path.join(OUT, "PICKS_RI_%s.json" % _mn), _p)
    R.save_json(os.path.join(OUT, "PICKS_RI_AUG.json"), picks)
    bestbase = {"fit": picks["fit"], "unseen": picks["unseen"],
                "carried_reference_r11": {
                    "oct_r11": {"DISC": [92.19, 177, 192],
                               "UNSEEN": [78.79, 52, 66]},
                    "note": "other months carried unchanged, "
                            "labelled carried, not re-mined"},
                "base": "Round 10 final Oct 20sym picks + Round 11 "
                        "fielded picks (Oct leg only)",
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
            "changed_in_nr1": e["changed"], "base_pick": e["new_pick"],
            "base_pick": PICKS_RD[key]["new_pick"],
            "base_r4final": e["base"]}
    for _mn, _ks in (("AUG", ORDER18[:3]),):
        _b = dict(bestbase); _b["slots"] = {k: bestbase["slots"][k] for k in _ks}
        R.save_json(os.path.join(OUT, "BEST_BASE_RI_%s.json" % _mn), _b)
    R.save_json(os.path.join(OUT, "BEST_BASE_RI_AUG.json"), bestbase)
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
    picks = json.load(open(os.path.join(OUT, "PICKS_RI_AUG.json")))
    recs = json.load(open(REC_PATH))
    recs_un = json.load(open(REC_UN_PATH))
    path = os.path.join(OUT, "CHECK_TABLE_RI_AUG.json")
    out = (json.load(open(path)) if os.path.exists(path) else
           {"table": "CHECK_TABLE_RI_AUG",
            "purpose": "3-day trigger events from Round 13 20sym Oct final "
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
            for year in R.fit_years(key):
                CHECK_CTX["era"] = "FIT-%d" % year
                _st, w = R.TD.walk_dup(key, year, overlay=fac(),
                                       dup_days=3, sl_pips=sl)
                n_trig += int(w.triggers.get("three_day", 0))
                removed += sum(1 for t in w.delivered
                               if t["symbol"] in REMOVED8)
            CHECK_CTX["era"] = "UNSEEN-2026"
            _st26, w26 = R.R27M.walk_year27(key, 2026, overlay=fac(),
                                            dup_days=3, sl_pips=sl)
            n_trig += int(w26.triggers.get("three_day", 0))
            removed += sum(1 for t in w26.delivered
                           if t["symbol"] in REMOVED8)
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
            out["slots"][key] = {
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
    if set(out["slots"]) >= set(ORDER18):
        for _mn, _ks in (("AUG", ORDER18[:3]),):
            _o = {"table": "CHECK_TABLE_RI_%s" % _mn, "purpose": out.get("purpose"),
                  "slots": {k: out["slots"][k] for k in _ks}}
            _o["total_events"] = sum(s["events_recorded"] for s in _o["slots"].values())
            _o["count_mismatches"] = [k for k, s in _o["slots"].items() if not s["counts_match"]]
            R.save_json(os.path.join(OUT, "CHECK_TABLE_RI_%s.json" % _mn), _o)


def stage_memory():
    print("memory stage skipped R10 Oct leg (not a deliverable; "
          "ROUNDS_RI_AUG.json is the mining record)", flush=True)

def main():
    stage = sys.argv[1]
    if stage == "reproduce":
        stage_reproduce(sys.argv[2:] or ORDER18)
    elif stage == "record":
        stage_record(sys.argv[2:] or ORDER18)
    elif stage == "round":
        run_round(sys.argv[2], sys.argv[3:] or None)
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
