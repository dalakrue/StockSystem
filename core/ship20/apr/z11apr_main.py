#!/usr/bin/env python3
"""ROUND 10 20-SYMBOL, APRIL leg only (apr16/apr17/apr18).
Base = R9 Apr final chain exact-wrap (R4 final + r9q_ layer),
reproduced fresh first vs R9 fielded walks.
Candidate = R9 Apr final + ONE new disjoint r10q_ cell (decile
binning vs nonile in R9, new lags
307/1151/1877/2711/523/2333/167/461/1783/1021/263/181 disjoint
from r1q-r4q/r9q, cell must contain an r10q_ term; flip / ALL-20
fixed-alt), TP 51-99 ladder SL=TP/3 RR1:3. DISC priority
(Apr DISC 79.37% needs +2, UNSEEN 87.88% may sacrifice pooled>80):
DISC-first gate dDISC>=+1, comb>=-4, UNSEEN/slot>=17/22 and
pooled Apr UNSEEN>=53/66 (>80%), OR balanced comb>=+2/dFIT>=0/
dUN>=0. Robustness adapted: H1>=0,H2>=0,UN floor (not dUN>=0).
HIGH-overfit never fielded (UN<17 or robust fail or gap>10pp),
MIDDLE only robustness PASS. FIT 2021-2025, UNSEEN 2026,
DISC 2021-2023. 48h-cap input no install, cost 2.5, SL-first,
3-day blocker dup3=0, removed8 never. Stored M5 only, 0 credits.
Modes: base|baseverify|features|mine|verify|refield|all [slots...]
Weakest-first, survivor-first, small chunks (RAM LAW never wait).
"""
import itertools, os, re, sys, time, gc
from collections import Counter
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.dirname(HERE)
JOBDIR = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
JJ = os.path.join(JOBDIR, 'janjun')
R37WORK = os.path.join(JOBDIR, 'rounds-19-38', 'round37-best-base', 'work_janjun')
R38WORK = os.path.join(JOBDIR, 'rounds-19-38', 'round38-best-base', 'work_janjun')
RBWORK = os.path.join(JOBDIR, 'rounds-B-J', 'roundB-best-base', 'work_janjun')
RCWORK = os.path.join(JOBDIR, 'rounds-B-J', 'roundC-best-base', 'work_janjun')
RDWORK = os.path.join(JOBDIR, 'rounds-B-J', 'roundD-best-base', 'work_janjun')
RGWORK = os.path.join(JOBDIR, 'rounds-B-J', 'roundG-best-base', 'work_janjun')
RHWORK = os.path.join(JOBDIR, 'rounds-B-J', 'roundH-best-base', 'work_janjun')
VALDIR = os.path.join(JOBDIR, 'rounds-B-J', 'validation-12month-21test')
R1DIR = os.path.join(JOBDIR, 'rounds-20symbol', 'round1-best-base')
R1WORK = os.path.join(R1DIR, 'work_janjun')
R2DIR = os.path.join(JOBDIR, 'rounds-20symbol', 'round2-best-base')
R2WORK = os.path.join(R2DIR, 'work_janjun')
R3DIR = os.path.join(JOBDIR, 'rounds-20symbol', 'round3-best-base')
R3WORK = os.path.join(R3DIR, 'work_janjun')
R4DIR = os.path.join(JOBDIR, 'rounds-20symbol', 'round4-best-base')
R4WORK = os.path.join(R4DIR, 'work_janjun')
R9DIR = os.path.join(JOBDIR, 'rounds-20symbol', 'round9-nearest')
R9WORK = os.path.join(R9DIR, 'work_apr')
APR_SLOTS = ['apr16', 'apr17', 'apr18']
for p in (JJ, R37WORK, R38WORK, RBWORK, RCWORK, RDWORK, RGWORK, RHWORK, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
import jj_common as C
import r37_common as R37
import rh_common as RF          # Round H layer (rgq/rhq sets, ladder)
import rh_base                  # make_flipRF: RG-final + RH cell
import rg_base, rf_base
import r36_walk as W
from r37_common import eval_cell, robustness_newfit
from r37_flip import ctx_feats
from r38_features import outcome
from r6_common import parse_cell_str

ALLOWED = ['AUDCAD','AUDCHF','AUDJPY','AUDNZD','AUDUSD','CHFJPY','EURAUD',
 'EURCAD','EURCHF','EURGBP','EURJPY','EURNZD','EURUSD','GBPJPY','GBPUSD',
 'NZDCAD','NZDUSD','USDCAD','USDCHF','USDJPY']
REMOVED = ['CADCHF','CADJPY','GBPAUD','GBPCAD','GBPCHF','GBPNZD','NZDCHF','NZDJPY']
FIT_YEARS = RF.FIT_YEARS; ALL_YEARS = RF.ALL_YEARS; DISC_YEARS = RF.DISC_YEARS
LADDER_SL = RF.LADDER_SL
PICKS_RH = C.load_json(os.path.join(os.path.dirname(RHWORK),
                                    'PICKS_RH_JANJUN.json'))['slots']
PICKS_R1 = C.load_json(os.path.join(R1DIR, 'PICKS_R1_JANJUN.json'))['slots']
PICKS_R2 = C.load_json(os.path.join(R2DIR, 'PICKS_R2_JANJUN.json'))['slots']
PICKS_R3 = C.load_json(os.path.join(R3DIR, 'PICKS_R3_JANJUN.json'))['slots']
PICKS_R4 = C.load_json(os.path.join(R4DIR, 'PICKS_R4_JANJUN.json'))['slots']
PICKS_R9 = C.load_json(os.path.join(R9DIR, 'PICKS_R9_APR.json'))['slots']

QFEATS_R1 = ['r1q_ret941','r1q_ret1249','r1q_ret1673','r1q_ret2909',
          'r1q_rng1451','r1q_rng1993','r1q_wick613','r1q_vol1499',
          'r1q_vol3079','r1q_pos1973','r1q_atr911','r1q_h1ret593']
QFEATS_R2 = ['r2q_ret733','r2q_ret1031','r2q_ret1459','r2q_ret2011',
          'r2q_rng877','r2q_rng1787','r2q_wick389','r2q_vol997',
          'r2q_vol2011','r2q_pos1301','r2q_atr613','r2q_h1ret389']
QFEATS_R3 = ['r3q_ret499','r3q_ret857','r3q_ret1217','r3q_ret1741',
          'r3q_rng701','r3q_rng1601','r3q_body271','r3q_vol719',
          'r3q_vol1699','r3q_pos1103','r3q_atr449','r3q_h1ret277']
QFEATS_R4 = ['r4q_ret401','r4q_ret967','r4q_ret1367','r4q_ret2287',
          'r4q_rng557','r4q_rng1901','r4q_wick197','r4q_vol587',
          'r4q_vol1439','r4q_pos823','r4q_atr337','r4q_h1ret199']
QFEATS_R9 = ['r9q_ret353','r9q_ret1069','r9q_ret1543','r9q_ret3371',
          'r9q_rng601','r9q_rng2143','r9q_wick211','r9q_vol673',
          'r9q_vol1559','r9q_pos887','r9q_atr349','r9q_h1ret223']
QFEATS = ['r10q_ret307','r10q_ret1151','r10q_ret1877','r10q_ret2711',
          'r10q_rng523','r10q_rng2333','r10q_wick167','r10q_vol461',
          'r10q_vol1783','r10q_pos1021','r10q_atr263','r10q_h1ret181']
QFEATS_Z1 = ['z11q_ret701','z11q_ret1511','z11q_ret2621','z11q_ret4987','z11q_rng1151','z11q_rng4093','z11q_wick373','z11q_vol1597','z11q_vol3463','z11q_pos1901','z11q_atr521','z11q_h1ret389']
VFEATS = ['r10q_mom1877','r10q_trend2711','r10q_h1mom181']
DYN = {'dyn_r10qvol': ('r10q_vol461', {0:33,1:33,2:33,3:30,4:28,5:25,6:20,7:20,8:20,9:20}),
       'dyn_r10qpos': ('r10q_pos1021', {0:20,1:20,2:20,3:25,4:28,5:30,6:33,7:33,8:33,9:33}),
       'dyn_r10qrng': ('r10q_rng523', {0:20,1:20,2:20,3:25,4:28,5:30,6:33,7:33,8:33,9:33})}
CTX = ['wday','dir','week','symjpy','isoband','symidx']
REP = re.compile(r'_(repwin2?|replose|verfail|threeday|winlose)$')

def rh_spec(slot):
    s = PICKS_RH[slot]; v = s.get('variant')
    if v:
        return {'sl': v['sl'], 'dyn': v['dyn'], 'rh_cell': v['new_cell'],
                'rh_variant': v['variant'], 'rh_diff': v.get('diff')}
    bs = s['base_spec']
    return {'sl': bs['sl'], 'dyn': bs['dyn'], 'rh_cell': None,
            'rh_variant': None, 'rh_diff': None}

_BARS=None
def load_bars_f32():
    global _BARS
    if _BARS is not None:
        return _BARS
    # float64 default: float32 flipped 5 mar16 base trades vs val20
    # (quintile-bin edge effects); f64 bars ~540MB, one slot/process.
    # R1_F32=1 forces float32.
    # RAM adapt: mmap exact f64 bars (evictable) vs in-RAM copies;
    # R4-exact 28 bars for cross-symbol feats, walk/cands 20 only.
    bd = os.path.join(HERE, 'bars_mmap')
    def mm(name): return np.load(os.path.join(bd, name + '.npy'), mmap_mode='r')
    M5 = {s: (mm(s+'_m5_ts'), mm(s+'_m5_o'), mm(s+'_m5_h'),
              mm(s+'_m5_l'), mm(s+'_m5_c')) for s in C.SYMBOLS}
    M15 = {s: (mm(s+'_m15u_ts'), mm(s+'_m15u_o'), mm(s+'_m15u_h'),
               mm(s+'_m15u_l'), mm(s+'_m15u_c')) for s in ALLOWED}
    _BARS=(M5,M15)
    return M5, M15

def r1q_raw(M5, sym, T):
    ts, o, h, l, c = M5[sym]
    idx = int(np.searchsorted(ts, T))
    if idx < 6600:
        return None
    lo = max(0, idx - 6800)
    cc, hh, ll, oo = (c[lo:idx].astype(float), h[lo:idx].astype(float),
                      l[lo:idx].astype(float), o[lo:idx].astype(float))
    pip = C.pip_of(sym)
    def ret(n): return float((cc[-1]/cc[-1-n]-1.0)/pip)
    def rng(n): return float((hh[-n:].max()-ll[-n:].min())/cc[-1]/pip)
    up = (hh[-613:]-np.maximum(oo[-613:], cc[-613:]))/np.maximum(hh[-613:]-ll[-613:], 1e-12)
    h1c = cc[-6372:].reshape(-1, 12)[:, -1]
    tr = np.maximum(hh[1:]-ll[1:], np.maximum(np.abs(hh[1:]-cc[:-1]),
                                              np.abs(ll[1:]-cc[:-1])))
    r1673, r2909 = ret(1673), ret(2909)
    return {'r1q_ret941': ret(941), 'r1q_ret1249': ret(1249),
            'r1q_ret1673': r1673, 'r1q_ret2909': r2909,
            'r1q_rng1451': rng(1451), 'r1q_rng1993': rng(1993),
            'r1q_wick613': float(up.mean()),
            'r1q_vol1499': float(np.std(np.diff(np.log(cc[-1500:])))),
            'r1q_vol3079': float(np.std(np.diff(np.log(cc[-3080:])))),
            'r1q_pos1973': float((cc[-1]-ll[-1973:].min())/
                                 max(hh[-1973:].max()-ll[-1973:].min(), 1e-12)),
            'r1q_atr911': float(tr[-911:].mean()/pip),
            'r1q_h1ret593': float((h1c[-1]/h1c[-594]-1.0)/pip) if len(h1c) >= 594 else 0.0,
            '_ret1673': r1673,
            'r1q_trend2909': 1 if (r1673 > 0) == (r2909 > 0) and r1673 and r2909 else 0}

def r1q_feats(M5, sym, side01, T, edges):
    q = r1q_raw(M5, sym, T)
    if q is None:
        return None
    side = 1 if side01 == 1 else -1
    feats = {}
    ex = edges.get('edges_r1q') or {}
    for qf in QFEATS_R1:
        feats[qf] = int(np.searchsorted(ex[qf], q[qf])) if qf in ex else 0
    feats['r1q_mom1673'] = 1 if (q['_ret1673'] > 0) == (side > 0) else 0
    feats['r1q_trend2909'] = int(q['r1q_trend2909'])
    feats['r1q_h1mom593'] = 1 if (q['r1q_h1ret593'] > 0) == (side > 0) else 0
    feats.update(ctx_feats(sym, side01, T))
    return feats

def r2q_raw(M5, sym, T):
    ts, o, h, l, c = M5[sym]
    idx = int(np.searchsorted(ts, T))
    if idx < 6600:
        return None
    lo = max(0, idx - 6800)
    cc, hh, ll, oo = (c[lo:idx].astype(float), h[lo:idx].astype(float),
                      l[lo:idx].astype(float), o[lo:idx].astype(float))
    pip = C.pip_of(sym)
    def ret(n): return float((cc[-1]/cc[-1-n]-1.0)/pip)
    def rng(n): return float((hh[-n:].max()-ll[-n:].min())/cc[-1]/pip)
    dn = (np.minimum(oo[-389:], cc[-389:])-ll[-389:])/np.maximum(hh[-389:]-ll[-389:], 1e-12)
    h1c = cc[-4668:].reshape(-1, 12)[:, -1]
    tr = np.maximum(hh[1:]-ll[1:], np.maximum(np.abs(hh[1:]-cc[:-1]),
                                              np.abs(ll[1:]-cc[:-1])))
    r1459, r2011 = ret(1459), ret(2011)
    return {'r2q_ret733': ret(733), 'r2q_ret1031': ret(1031),
            'r2q_ret1459': r1459, 'r2q_ret2011': r2011,
            'r2q_rng877': rng(877), 'r2q_rng1787': rng(1787),
            'r2q_wick389': float(dn.mean()),
            'r2q_vol997': float(np.std(np.diff(np.log(cc[-998:])))),
            'r2q_vol2011': float(np.std(np.diff(np.log(cc[-2012:])))),
            'r2q_pos1301': float((cc[-1]-ll[-1301:].min())/
                                 max(hh[-1301:].max()-ll[-1301:].min(), 1e-12)),
            'r2q_atr613': float(tr[-613:].mean()/pip),
            'r2q_h1ret389': float((h1c[-1]/h1c[-390]-1.0)/pip) if len(h1c) >= 390 else 0.0,
            '_ret1459': r1459,
            'r2q_trend2011': 1 if (r1459 > 0) == (r2011 > 0) and r1459 and r2011 else 0}

def r2q_feats(M5, sym, side01, T, edges):
    q = r2q_raw(M5, sym, T)
    if q is None:
        return None
    side = 1 if side01 == 1 else -1
    feats = {}
    ex = edges.get('edges_r2q') or {}
    for qf in QFEATS_R2:
        feats[qf] = int(np.searchsorted(ex[qf], q[qf])) if qf in ex else 0
    feats['r2q_mom1459'] = 1 if (q['_ret1459'] > 0) == (side > 0) else 0
    feats['r2q_trend2011'] = int(q['r2q_trend2011'])
    feats['r2q_h1mom389'] = 1 if (q['r2q_h1ret389'] > 0) == (side > 0) else 0
    feats.update(ctx_feats(sym, side01, T))
    return feats

def r1_spec(slot):
    v = PICKS_R1[slot]['variant']
    return {'sl': v['sl'], 'dyn': v.get('dyn'), 'r1_cell': v['new_cell'],
            'r1_variant': v['variant'], 'r1_diff': v.get('diff')}

def r3q_raw(M5, sym, T):
    ts, o, h, l, c = M5[sym]
    idx = int(np.searchsorted(ts, T))
    if idx < 6600:
        return None
    lo = max(0, idx - 6800)
    cc, hh, ll, oo = (c[lo:idx].astype(float), h[lo:idx].astype(float),
                      l[lo:idx].astype(float), o[lo:idx].astype(float))
    pip = C.pip_of(sym)
    def ret(n): return float((cc[-1]/cc[-1-n]-1.0)/pip)
    def rng(n): return float((hh[-n:].max()-ll[-n:].min())/cc[-1]/pip)
    body = np.abs(cc[-271:]-oo[-271:])/np.maximum(hh[-271:]-ll[-271:], 1e-12)
    h1c = cc[-3336:].reshape(-1, 12)[:, -1]
    tr = np.maximum(hh[1:]-ll[1:], np.maximum(np.abs(hh[1:]-cc[:-1]),
                                              np.abs(ll[1:]-cc[:-1])))
    r1217, r1741 = ret(1217), ret(1741)
    return {'r3q_ret499': ret(499), 'r3q_ret857': ret(857),
            'r3q_ret1217': r1217, 'r3q_ret1741': r1741,
            'r3q_rng701': rng(701), 'r3q_rng1601': rng(1601),
            'r3q_body271': float(body.mean()),
            'r3q_vol719': float(np.std(np.diff(np.log(cc[-720:])))),
            'r3q_vol1699': float(np.std(np.diff(np.log(cc[-1700:])))),
            'r3q_pos1103': float((cc[-1]-ll[-1103:].min())/
                                 max(hh[-1103:].max()-ll[-1103:].min(), 1e-12)),
            'r3q_atr449': float(tr[-449:].mean()/pip),
            'r3q_h1ret277': float((h1c[-1]/h1c[-278]-1.0)/pip) if len(h1c) >= 278 else 0.0,
            '_ret1217': r1217,
            'r3q_trend1741': 1 if (r1217 > 0) == (r1741 > 0) and r1217 and r1741 else 0}

def r3q_feats(M5, sym, side01, T, edges):
    q = r3q_raw(M5, sym, T)
    if q is None:
        return None
    side = 1 if side01 == 1 else -1
    feats = {}
    ex = edges.get('edges_r3q') or {}
    for qf in QFEATS_R3:
        feats[qf] = int(np.searchsorted(ex[qf], q[qf])) if qf in ex else 0
    feats['r3q_mom1217'] = 1 if (q['_ret1217'] > 0) == (side > 0) else 0
    feats['r3q_trend1741'] = int(q['r3q_trend1741'])
    feats['r3q_h1mom277'] = 1 if (q['r3q_h1ret277'] > 0) == (side > 0) else 0
    feats.update(ctx_feats(sym, side01, T))
    return feats

def r2_spec(slot):
    v = PICKS_R2[slot]['variant']
    return {'sl': v['sl'], 'dyn': v.get('dyn'), 'r2_cell': v['new_cell'],
            'r2_variant': v['variant'], 'r2_diff': v.get('diff')}

def r4q_raw(M5, sym, T):
    ts, o, h, l, c = M5[sym]
    idx = int(np.searchsorted(ts, T))
    if idx < 6600:
        return None
    lo = max(0, idx - 6800)
    cc, hh, ll, oo = (c[lo:idx].astype(float), h[lo:idx].astype(float),
                      l[lo:idx].astype(float), o[lo:idx].astype(float))
    pip = C.pip_of(sym)
    def ret(n): return float((cc[-1]/cc[-1-n]-1.0)/pip)
    def rng(n): return float((hh[-n:].max()-ll[-n:].min())/cc[-1]/pip)
    dn = (np.minimum(oo[-197:], cc[-197:])-ll[-197:])/np.maximum(hh[-197:]-ll[-197:], 1e-12)
    h1c = cc[-2388:].reshape(-1, 12)[:, -1]
    tr = np.maximum(hh[1:]-ll[1:], np.maximum(np.abs(hh[1:]-cc[:-1]),
                                              np.abs(ll[1:]-cc[:-1])))
    r1367, r2287 = ret(1367), ret(2287)
    return {'r4q_ret401': ret(401), 'r4q_ret967': ret(967),
            'r4q_ret1367': r1367, 'r4q_ret2287': r2287,
            'r4q_rng557': rng(557), 'r4q_rng1901': rng(1901),
            'r4q_wick197': float(dn.mean()),
            'r4q_vol587': float(np.std(np.diff(np.log(cc[-588:])))),
            'r4q_vol1439': float(np.std(np.diff(np.log(cc[-1440:])))),
            'r4q_pos823': float((cc[-1]-ll[-823:].min())/
                                 max(hh[-823:].max()-ll[-823:].min(), 1e-12)),
            'r4q_atr337': float(tr[-337:].mean()/pip),
            'r4q_h1ret199': float((h1c[-1]/h1c[-200]-1.0)/pip) if len(h1c) >= 200 else 0.0,
            '_ret1367': r1367,
            'r4q_trend2287': 1 if (r1367 > 0) == (r2287 > 0) and r1367 and r2287 else 0}

def r4q_feats(M5, sym, side01, T, edges):
    q = r4q_raw(M5, sym, T)
    if q is None:
        return None
    side = 1 if side01 == 1 else -1
    feats = {}
    ex = edges.get('edges_r4q') or {}
    for qf in QFEATS_R4:
        feats[qf] = int(np.searchsorted(ex[qf], q[qf])) if qf in ex else 0
    feats['r4q_mom1367'] = 1 if (q['_ret1367'] > 0) == (side > 0) else 0
    feats['r4q_trend2287'] = int(q['r4q_trend2287'])
    feats['r4q_h1mom199'] = 1 if (q['r4q_h1ret199'] > 0) == (side > 0) else 0
    feats.update(ctx_feats(sym, side01, T))
    return feats

def r3_spec(slot):
    s_ = PICKS_R3[slot]; v = s_.get('variant')
    if v:
        return {'sl': v['sl'], 'dyn': v.get('dyn'), 'r3_cell': v['new_cell'],
                'r3_variant': v['variant'], 'r3_diff': v.get('diff')}
    return {'sl': s_['sl_pips'], 'dyn': None, 'r3_cell': None,
            'r3_variant': 'base_kept_r2final', 'r3_diff': None}

def r9q_raw(M5, sym, T):
    ts, o, h, l, c = M5[sym]
    idx = int(np.searchsorted(ts, T))
    if idx < 6600:
        return None
    lo = max(0, idx - 6800)
    cc, hh, ll, oo = (c[lo:idx].astype(float), h[lo:idx].astype(float),
                      l[lo:idx].astype(float), o[lo:idx].astype(float))
    pip = C.pip_of(sym)
    def ret(n): return float((cc[-1]/cc[-1-n]-1.0)/pip)
    def rng(n): return float((hh[-n:].max()-ll[-n:].min())/cc[-1]/pip)
    dn = (np.minimum(oo[-211:], cc[-211:])-ll[-211:])/np.maximum(hh[-211:]-ll[-211:], 1e-12)
    h1c = cc[-2688:].reshape(-1, 12)[:, -1]
    tr = np.maximum(hh[1:]-ll[1:], np.maximum(np.abs(hh[1:]-cc[:-1]),
                                              np.abs(ll[1:]-cc[:-1])))
    r1543, r3371 = ret(1543), ret(3371)
    return {'r9q_ret353': ret(353), 'r9q_ret1069': ret(1069),
            'r9q_ret1543': r1543, 'r9q_ret3371': r3371,
            'r9q_rng601': rng(601), 'r9q_rng2143': rng(2143),
            'r9q_wick211': float(dn.mean()),
            'r9q_vol673': float(np.std(np.diff(np.log(cc[-674:])))),
            'r9q_vol1559': float(np.std(np.diff(np.log(cc[-1560:])))),
            'r9q_pos887': float((cc[-1]-ll[-887:].min())/
                                 max(hh[-887:].max()-ll[-887:].min(), 1e-12)),
            'r9q_atr349': float(tr[-349:].mean()/pip),
            'r9q_h1ret223': float((h1c[-1]/h1c[-224]-1.0)/pip) if len(h1c) >= 224 else 0.0,
            '_ret1543': r1543,
            'r9q_trend3371': 1 if (r1543 > 0) == (r3371 > 0) and r1543 and r3371 else 0}

def r9q_feats(M5, sym, side01, T, edges):
    q = r9q_raw(M5, sym, T)
    if q is None:
        return None
    side = 1 if side01 == 1 else -1
    feats = {}
    ex = edges.get('edges_r9q') or {}
    for qf in QFEATS_R9:
        feats[qf] = int(np.searchsorted(ex[qf], q[qf])) if qf in ex else 0
    feats['r9q_mom1543'] = 1 if (q['_ret1543'] > 0) == (side > 0) else 0
    feats['r9q_trend3371'] = int(q['r9q_trend3371'])
    feats['r9q_h1mom223'] = 1 if (q['r9q_h1ret223'] > 0) == (side > 0) else 0
    feats.update(ctx_feats(sym, side01, T))
    return feats

def r4_spec(slot):
    s_ = PICKS_R4[slot]; v = s_.get('variant')
    if v:
        return {'sl': v['sl'], 'dyn': v.get('dyn'), 'r4_cell': v['new_cell'],
                'r4_variant': v['variant'], 'r4_diff': v.get('diff')}
    return {'sl': s_['sl_pips'], 'dyn': None, 'r4_cell': None,
            'r4_variant': 'base_kept_r3final', 'r4_diff': None}

def r10q_raw(M5, sym, T):
    ts, o, h, l, c = M5[sym]
    idx = int(np.searchsorted(ts, T))
    if idx < 6600:
        return None
    lo = max(0, idx - 6800)
    cc, hh, ll, oo = (c[lo:idx].astype(float), h[lo:idx].astype(float),
                      l[lo:idx].astype(float), o[lo:idx].astype(float))
    pip = C.pip_of(sym)
    def ret(n): return float((cc[-1]/cc[-1-n]-1.0)/pip)
    def rng(n): return float((hh[-n:].max()-ll[-n:].min())/cc[-1]/pip)
    up = (hh[-167:]-np.maximum(oo[-167:], cc[-167:]))/np.maximum(hh[-167:]-ll[-167:], 1e-12)
    h1c = cc[-2184:].reshape(-1, 12)[:, -1]
    tr = np.maximum(hh[1:]-ll[1:], np.maximum(np.abs(hh[1:]-cc[:-1]),
                                              np.abs(ll[1:]-cc[:-1])))
    r1877, r2711 = ret(1877), ret(2711)
    return {'r10q_ret307': ret(307), 'r10q_ret1151': ret(1151),
            'r10q_ret1877': r1877, 'r10q_ret2711': r2711,
            'r10q_rng523': rng(523), 'r10q_rng2333': rng(2333),
            'r10q_wick167': float(up.mean()),
            'r10q_vol461': float(np.std(np.diff(np.log(cc[-462:])))),
            'r10q_vol1783': float(np.std(np.diff(np.log(cc[-1784:])))),
            'r10q_pos1021': float((cc[-1]-ll[-1021:].min())/
                                 max(hh[-1021:].max()-ll[-1021:].min(), 1e-12)),
            'r10q_atr263': float(tr[-263:].mean()/pip),
            'r10q_h1ret181': float((h1c[-1]/h1c[-182]-1.0)/pip) if len(h1c) >= 182 else 0.0,
            '_ret1877': r1877,
            'r10q_trend2711': 1 if (r1877 > 0) == (r2711 > 0) and r1877 and r2711 else 0}

def r10q_feats(M5, sym, side01, T, edges):
    q = r10q_raw(M5, sym, T)
    if q is None:
        return None
    side = 1 if side01 == 1 else -1
    feats = {}
    ex = edges.get('edges_r10q') or {}
    for qf in QFEATS:
        feats[qf] = int(np.searchsorted(ex[qf], q[qf])) if qf in ex else 0
    feats['r10q_mom1877'] = 1 if (q['_ret1877'] > 0) == (side > 0) else 0
    feats['r10q_trend2711'] = int(q['r10q_trend2711'])
    feats['r10q_h1mom181'] = 1 if (q['r10q_h1ret181'] > 0) == (side > 0) else 0
    feats.update(ctx_feats(sym, side01, T))
    return feats


def z11q_raw(M5, sym, T):
    ts, o, h, l, c = M5[sym]
    idx = int(np.searchsorted(ts, T))
    if idx < 6600:
        return None
    lo = max(0, idx - 6800)
    cc, hh, ll, oo = (c[lo:idx].astype(float), h[lo:idx].astype(float),
                      l[lo:idx].astype(float), o[lo:idx].astype(float))
    pip = C.pip_of(sym)
    def ret(n): return float((cc[-1]/cc[-1-n]-1.0)/pip)
    def rng(n): return float((hh[-n:].max()-ll[-n:].min())/cc[-1]/pip)
    dn = (np.minimum(oo[-193:], cc[-193:])-ll[-193:])/np.maximum(hh[-193:]-ll[-193:], 1e-12)
    h1c = cc[-5088:].reshape(-1, 12)[:, -1]
    tr = np.maximum(hh[1:]-ll[1:], np.maximum(np.abs(hh[1:]-cc[:-1]),
                                              np.abs(ll[1:]-cc[:-1])))
    r2621, r4987 = ret(2721), ret(5087)
    # indicator extras: RSI14 on M5 closes, EMA slope proxy
    d = np.diff(cc[-200:])
    up = np.where(d > 0, d, 0.0).mean(); dnw = np.where(d < 0, -d, 0.0).mean()
    rsi = 100.0 if dnw == 0 else 100.0 - 100.0/(1.0 + up/max(dnw, 1e-12))
    return {'z11q_ret701': ret(801), 'z11q_ret1511': ret(1611),
            'z11q_ret2621': r2621, 'z11q_ret4987': r4987,
            'z11q_rng1151': rng(1251), 'z11q_rng4093': rng(4464),
            'z11q_wick373': float(dn.mean()),
            'z11q_vol1597': float(np.std(np.diff(np.log(cc[-1698:])))),
            'z11q_vol3463': float(np.std(np.diff(np.log(cc[-3564:])))),
            'z11q_pos1901': float((cc[-1]-ll[-2001:].min())/
                                 max(hh[-2001:].max()-ll[-2001:].min(), 1e-12)),
            'z11q_atr521': float(tr[-621:].mean()/pip),
            'z11q_h1ret389': float((h1c[-1]/h1c[-210]-1.0)/pip) if len(h1c) >= 210 else 0.0,
            '_ret2621': r2621, '_rsi': float(rsi),
            'z11q_trend4987': 1 if (r2621 > 0) == (r4987 > 0) and r2621 and r4987 else 0}


def z11q_feats(M5, sym, side01, T, edges):
    q = z11q_raw(M5, sym, T)
    if q is None:
        return None
    side = 1 if side01 == 1 else -1
    feats = {}
    ex = edges.get('edges_z11q') or {}
    for qf in QFEATS_Z1:
        feats[qf] = int(np.searchsorted(ex[qf], q[qf])) if qf in ex else 0
    feats['z11q_mom2621'] = 1 if (q['_ret2621'] > 0) == (side > 0) else 0
    feats['z11q_trend4987'] = int(q['z11q_trend4987'])
    feats['z11q_h1mom389'] = 1 if (q['z11q_h1ret389'] > 0) == (side > 0) else 0
    feats['z11q_rsi_band'] = int(min(4, q['_rsi'] // 20))
    feats['z11q_rsi_side'] = 1 if (q['_rsi'] > 55) == (side > 0) else 0
    import datetime as _dt
    _d = _dt.datetime.utcfromtimestamp(int(T))
    _wom = (_d.day - 1) // 7
    feats['z11q_wom3'] = _wom
    feats['z11q_dom6'] = (_d.day - 1) // 6
    feats['z11q_dw3'] = _d.weekday() * 5 + _wom
    feats['z11q_clusdw3'] = ((_d.day - 1) // 6) * 7 + _d.weekday()
    feats['z11q_sixth'] = (_d.day - 1) // 5
    feats['z11q_dommod4'] = _d.day % 4
    feats['z11q_wdmod4'] = _d.weekday() % 4
    feats['z11q_dommod5'] = _d.day % 5
    feats['z11q_wom2'] = (_d.day - 1) // 10
    feats.update(ctx_feats(sym, side01, T))
    return feats


def r9_spec(slot):
    s_ = PICKS_R9[slot]; v = s_.get('variant')
    if v:
        return {'sl': v['sl'], 'dyn': v.get('dyn'), 'r9_cell': v['new_cell'],
                'r9_variant': v['variant'], 'r9_diff': v.get('diff')}
    return {'sl': s_['sl_pips'], 'dyn': None, 'r9_cell': None,
            'r9_variant': 'base_kept_r4final', 'r9_diff': None}

def edges_for(slot):
    e = dict(rh_base.load_edgesRF(slot))
    p = os.path.join(R1WORK, 'FEATURES_R1_%s.json' % slot)
    if os.path.exists(p):
        d = C.load_json(p)
        if 'edges_r1q' in d:
            e['edges_r1q'] = d['edges_r1q']
    p2 = os.path.join(R2WORK, 'FEATURES_R2_%s.json' % slot)
    if os.path.exists(p2):
        d = C.load_json(p2)
        if 'edges_r2q' in d:
            e['edges_r2q'] = d['edges_r2q']
    p3 = os.path.join(R3WORK, 'FEATURES_R3_%s.json' % slot)
    if os.path.exists(p3):
        d = C.load_json(p3)
        if 'edges_r3q' in d:
            e['edges_r3q'] = d['edges_r3q']
    p4 = os.path.join(R4WORK, 'FEATURES_R4_%s.json' % slot)
    if os.path.exists(p4):
        d = C.load_json(p4)
        if 'edges_r4q' in d:
            e['edges_r4q'] = d['edges_r4q']
    p7 = os.path.join(R9WORK, 'FEATURES_R9APR_%s.json' % slot)
    if os.path.exists(p7):
        d = C.load_json(p7)
        if 'edges_r9q' in d:
            e['edges_r9q'] = d['edges_r9q']
    p10 = os.path.join(HERE, 'PREVFEATURES_Z11APR_%s.json' % slot)
    if os.path.exists(p10):
        d = C.load_json(p10)
        if 'edges_r10q' in d:
            e['edges_r10q'] = d['edges_r10q']
    pz = os.path.join(HERE, 'FEATURES_Z11APR_%s.json' % slot)
    if os.path.exists(pz):
        dz = C.load_json(pz)
        if 'edges_z11q' in dz:
            e['edges_z11q'] = dz['edges_z11q']
        if 'edges_r10q' in dz and 'edges_r10q' not in e:
            e['edges_r10q'] = dz['edges_r10q']
    return e

def base_flip(M5, slot, edges, sets):
    spec = rh_spec(slot)
    cell = parse_cell_str(spec['rh_cell']) if spec['rh_cell'] else None
    return rh_base.make_flipRF(M5, slot, edges, sets, new_cell=cell,
                               diff=spec['rh_diff'])

def apply_layer(M5, slot, edges, sets, prev_fn, new_cell, diff, extra):
    if not new_cell:
        return prev_fn
    def flip_fn(T, sym, side01, cands, order):
        cur_sym, cur = sym, side01
        tgt = prev_fn(T, sym, side01, cands, order)
        if tgt is not None and (tgt[0], int(tgt[1])) in \
                {(cc['sym'], int(cc['side01'])) for cc in cands}:
            cur_sym, cur = tgt[0], int(tgt[1])
        feats = rh_base.full_featsRF(M5, slot, cur_sym, cur, T, edges, sets)
        if feats is not None:
            feats = dict(feats)
            for fn in extra:
                xk = (fn.__name__, slot, cur_sym, cur, int(T))
                if xk in _XFEAT_CACHE:
                    xf = _XFEAT_CACHE[xk]
                else:
                    xf = fn(M5, cur_sym, cur, T, edges)
                    if len(_XFEAT_CACHE) > 1500:
                        _XFEAT_CACHE.clear()
                    _XFEAT_CACHE[xk] = xf
                if xf:
                    feats.update(xf)
            if eval_cell(feats, new_cell):
                if diff and diff['mode'] == 'fixed_alt':
                    alt_dir = cur if diff['dir_mode'] == 'same' else 1-cur
                    return (diff['alt'], alt_dir)
                cur = 1-cur
        return (cur_sym, cur) if (cur_sym, cur) != (sym, side01) else None
    return flip_fn

def r1_flip(M5, slot, edges, sets):
    spec = r1_spec(slot)
    cell = parse_cell_str(spec['r1_cell']) if spec['r1_cell'] else None
    return apply_layer(M5, slot, edges, sets, base_flip(M5, slot, edges, sets),
                       cell, spec['r1_diff'], (r1q_feats,))

def r2_flip(M5, slot, edges, sets):
    spec = r2_spec(slot)
    cell = parse_cell_str(spec['r2_cell']) if spec['r2_cell'] else None
    return apply_layer(M5, slot, edges, sets, r1_flip(M5, slot, edges, sets),
                       cell, spec['r2_diff'], (r1q_feats, r2q_feats))

def r3_flip(M5, slot, edges, sets):
    spec = r3_spec(slot)
    cell = parse_cell_str(spec['r3_cell']) if spec['r3_cell'] else None
    return apply_layer(M5, slot, edges, sets, r2_flip(M5, slot, edges, sets),
                       cell, spec['r3_diff'], (r1q_feats, r2q_feats, r3q_feats))

def r4_flip(M5, slot, edges, sets):
    spec = r4_spec(slot)
    cell = parse_cell_str(spec['r4_cell']) if spec['r4_cell'] else None
    return apply_layer(M5, slot, edges, sets, r3_flip(M5, slot, edges, sets),
                       cell, spec['r4_diff'],
                       (r1q_feats, r2q_feats, r3q_feats, r4q_feats))

def r9_flip(M5, slot, edges, sets):
    spec = r9_spec(slot)
    cell = parse_cell_str(spec['r9_cell']) if spec['r9_cell'] else None
    return apply_layer(M5, slot, edges, sets, r4_flip(M5, slot, edges, sets),
                       cell, spec['r9_diff'],
                       (r1q_feats, r2q_feats, r3q_feats, r4q_feats,
                        r9q_feats))


PREV_CHOSEN = {'apr16': {'cell': 'r10q_trend2711=0&ooo_ret888=1', 'diff': {'mode': 'fixed_alt', 'alt': 'NZDCAD', 'dir_mode': 'opp'}, 'sl': 33}, 'apr17': {'cell': 'r10q_atr263=0&symidx=14', 'diff': {'mode': 'fixed_alt', 'alt': 'GBPUSD', 'dir_mode': 'same'}, 'sl': 33}, 'apr18': {'cell': 'r10q_mom1877=0&r4q_wick197=1', 'diff': {'mode': 'fixed_alt', 'alt': 'USDCAD', 'dir_mode': 'same'}, 'sl': 33}}
PREV_FINAL = {'apr16': {'FIT': {'wins': 82, 'n': 107, 'net': 2896.0, 'win_pct': 76.64}, 'UNSEEN': {'wins': 19, 'n': 22, 'net': 597.0, 'win_pct': 86.36}, 'DISC': {'wins': 52, 'n': 63, 'net': 2081.5, 'win_pct': 82.54}, 'combined': {'wins': 101, 'n': 129, 'net': 3493.0, 'win_pct': 78.29}}, 'apr17': {'FIT': {'wins': 89, 'n': 107, 'net': 4229.0, 'win_pct': 83.18}, 'UNSEEN': {'wins': 20, 'n': 22, 'net': 722.6, 'win_pct': 90.91}, 'DISC': {'wins': 55, 'n': 63, 'net': 2818.5, 'win_pct': 87.3}, 'combined': {'wins': 109, 'n': 129, 'net': 4951.6, 'win_pct': 84.5}}, 'apr18': {'FIT': {'wins': 74, 'n': 107, 'net': 3046.2, 'win_pct': 69.16}, 'UNSEEN': {'wins': 20, 'n': 22, 'net': 743.4, 'win_pct': 90.91}, 'DISC': {'wins': 47, 'n': 63, 'net': 2077.0, 'win_pct': 74.6}, 'combined': {'wins': 94, 'n': 129, 'net': 3789.6, 'win_pct': 72.87}}}

def cand_flip(M5, slot, edges, sets, new_cell=None, diff=None):
    bfn = r9_flip(M5, slot, edges, sets)
    pc = PREV_CHOSEN.get(slot)
    if pc and pc.get('cell'):
        bfn = apply_layer(M5, slot, edges, sets, bfn,
                          parse_cell_str(pc['cell']), pc.get('diff'), (r1q_feats, r2q_feats, r3q_feats, r4q_feats,
                        r9q_feats, r10q_feats))
    if not new_cell:
        return bfn
    return apply_layer(M5, slot, edges, sets, bfn, new_cell, diff, (r1q_feats, r2q_feats, r3q_feats, r4q_feats,
                        r9q_feats, r10q_feats, z11q_feats))

_WRAP_CACHES = []
_XFEAT_CACHE = {}
def _install_feat_caches():
    # Cache deterministic feature functions across chain layers/variants.
    # Key includes slot (full_feats) or edge-object ids (compute_feats),
    # so per-slot quintile edges cannot leak across slots. Cleared per slot.
    for mod in list(sys.modules.values()):
        if mod is None or not hasattr(mod, '__dict__'):
            continue
        for name, fn in list(vars(mod).items()):
            if not callable(fn) or getattr(fn, '_r4_wrapped', False):
                continue
            if not name.startswith('compute_feats'):
                continue
            cache = {}
            _WRAP_CACHES.append(cache)
            def make(fn=fn, name=name, cache=cache):
                def wrapped(*args, **kwargs):
                    try:
                        if name.startswith('full_feats'):
                            key = (args[1], args[2], int(args[3]), int(args[4]),
                                   id(args[5]), id(args[6]))
                        else:
                            # include ALL edge args (positional + kwargs):
                            # layers pass different edge subsets for same
                            # sym/T/side; omitting any causes collisions.
                            key = (args[3], int(args[4]), int(args[5]),
                                   tuple(id(a) for a in args[1:3]),
                                   tuple(id(a) for a in args[6:]),
                                   tuple(sorted((k, id(v)) for k, v
                                                in kwargs.items())))
                    except Exception:
                        return fn(*args, **kwargs)
                    if key in cache:
                        v = cache[key]
                        return dict(v) if isinstance(v, dict) else v
                    out = fn(*args, **kwargs)
                    if len(cache) > 1500:
                        cache.clear()
                    cache[key] = dict(out) if isinstance(out, dict) else out
                    return out
                wrapped._r4_wrapped = True
                wrapped.__name__ = name
                return wrapped
            try:
                setattr(mod, name, make())
            except Exception:
                pass
if not os.environ.get('R4_NOCACHE'):
    _install_feat_caches()

def clear_light():
    for m in list(sys.modules.values()):
        if m is None:
            continue
        for attr in ('_FEAT_CACHE', '_BASE_FN'):
            v = getattr(m, attr, None)
            if isinstance(v, dict):
                v.clear()

KEEP_CACHE=False
def clear_caches(slot=None, force=False):
    if KEEP_CACHE and not force:
        return
    for c in _WRAP_CACHES:
        c.clear()
    _XFEAT_CACHE.clear()
    for m in list(sys.modules.values()):
        if m is None:
            continue
        for attr in ('_FEAT_CACHE', '_BASE_FN'):
            v = getattr(m, attr, None)
            if isinstance(v, dict):
                v.clear()
    gc.collect()

def walk20(slot, M5, M15, flip_fn, sl, tag):
    M5_20 = {s: M5[s] for s in ALLOWED}
    per, walks = {}, {}
    for year in ALL_YEARS:
        r = W.run_walk(slot, year, M5_20, M15, flip_fn=flip_fn,
                       threeday=True, tag=tag, dist_sl=sl)
        st = r['stats']
        per[year] = {'wins': st['wins'], 'n': st['settled'],
                     'net': round(st['net'], 1),
                     'triggers': len(r['threeday_triggers'])}
        walks[year] = r
        clear_light()
    return per, walks

def agg(per):
    def s(years):
        w = sum(per[y]['wins'] for y in years); n = sum(per[y]['n'] for y in years)
        net = round(sum(per[y]['net'] for y in years), 1)
        return {'wins': w, 'n': n, 'net': net,
                'win_pct': round(100.0*w/n, 2) if n else None}
    fit, un, disc = s(FIT_YEARS), s([2026]), s(DISC_YEARS)
    comb = {'wins': fit['wins']+un['wins'], 'n': fit['n']+un['n'],
            'net': round(fit['net']+un['net'], 1)}
    comb['win_pct'] = round(100.0*comb['wins']/comb['n'], 2) if comb['n'] else None
    return {'FIT': fit, 'UNSEEN': un, 'DISC': disc, 'combined': comb}

# ---------------- base ----------------
def do_base(slots, verify=False):
    t0 = time.time(); M5, M15 = load_bars_f32()
    print('bars %.0fs' % (time.time()-t0), flush=True)
    for slot in slots:
        spec = r9_spec(slot); edges = edges_for(slot); sets = RF.setsRF_for(slot)
        flip = cand_flip(M5, slot, edges, sets)
        per, walks = walk20(slot, M5, M15, flip, (PREV_CHOSEN.get(slot) or {}).get('sl') or spec['sl'], 'r10aprbase')
        a = agg(per)
        syms = sorted({t['symbol'] for y in ALL_YEARS for t in walks[y]['trades']})
        assert not (set(syms) & set(REMOVED)), syms
        if verify:
            old = C.load_json(os.path.join(HERE, 'REPRO_Z11APR_%s.json' % slot))
            exact = True
            for y in ALL_YEARS:
                saved = C.load_json(os.path.join(HERE, 'Z11APR_BASE_%s_%d.json' % (slot, y)))
                ka = [(t['entry_ep'], t['symbol'], t['direction'],
                       round(t['net'], 4) if t['net'] is not None else None)
                      for t in saved['trades']]
                kb = [(t['entry_ep'], t['symbol'], t['direction'],
                       round(t['net'], 4) if t['net'] is not None else None)
                      for t in walks[y]['trades']]
                ta = [(t['T'], tuple(t['dup']), tuple(t['to']))
                      for t in saved['threeday_triggers']]
                tb = [(t['T'], tuple(t['dup']), tuple(t['to']))
                      for t in walks[y]['threeday_triggers']]
                exact = exact and ka == kb and ta == tb
            old['fresh_reproduce_exact'] = bool(exact)
            C.save_json(old, os.path.join(HERE, 'REPRO_Z11APR_%s.json' % slot))
            print('[BASEVERIFY %s] exact=%s comb %d/%d %.0fs' %
                  (slot, exact, a['combined']['wins'], a['combined']['n'],
                   time.time()-t0), flush=True)
            assert exact
            continue
        for y in ALL_YEARS:
            C.save_json(walks[y], os.path.join(HERE, 'Z11APR_BASE_%s_%d.json' % (slot, y)))
        # exact vs R9 fielded walks (R9 base walks if unfielded); drift vs fresh
        exact_r1 = True
        for y in ALL_YEARS:
            _fn = ('VERIFY_Z11APR_fielded_%s_%d.json' % (slot, y) if PREV_CHOSEN.get(slot) else 'Z11APR_BASE_%s_%d.json' % (slot, y))
            saved = C.load_json(os.path.join(HERE, _fn))
            ka = [(t['entry_ep'], t['symbol'], t['direction'],
                   round(t['net'], 4) if t['net'] is not None else None)
                  for t in saved['trades']]
            kb = [(t['entry_ep'], t['symbol'], t['direction'],
                   round(t['net'], 4) if t['net'] is not None else None)
                  for t in walks[y]['trades']]
            ta = [(t['T'], tuple(t['dup']), tuple(t['to']))
                  for t in saved['threeday_triggers']]
            tb = [(t['T'], tuple(t['dup']), tuple(t['to']))
                  for t in walks[y]['threeday_triggers']]
            exact_r1 = exact_r1 and ka == kb and ta == tb
        agg_exact = all(a[e]['wins'] == PREV_FINAL[slot][e]['wins']
                        and a[e]['n'] == PREV_FINAL[slot][e]['n']
                        for e in ('FIT','UNSEEN','DISC','combined'))
        val20 = {'r9_fielded_exact': bool(exact_r1), 'agg_exact_r9': bool(agg_exact),
                 'r9_val20_reuse': PICKS_R9[slot].get('val20_reuse')}
        if not (exact_r1 and agg_exact):
            print('[BASE DRIFT %s] fresh walk != R9 filed final; '
                  'grading vs fresh base, drift reported' % slot, flush=True)
        rec = {'slot': slot, 'spec': spec, 'per_year': {str(y): per[y] for y in ALL_YEARS},
               **a, 'symbols_used': syms, 'val20_reuse': val20,
               'r9_final': PREV_FINAL[slot], 'r9_variant': PICKS_R9[slot]['variant']}
        C.save_json(rec, os.path.join(HERE, 'REPRO_Z11APR_%s.json' % slot))
        print('[BASE_R9FINAL %s] FIT %d/%d UNSEEN %d/%d DISC %d/%d comb %d/%d (%.2f%%) net %+.1f val20=%s %.0fs' %
              (slot, a['FIT']['wins'], a['FIT']['n'], a['UNSEEN']['wins'],
               a['UNSEEN']['n'], a['DISC']['wins'], a['DISC']['n'],
               a['combined']['wins'], a['combined']['n'], a['combined']['win_pct'],
               a['combined']['net'], val20, time.time()-t0), flush=True)
        clear_caches()

# ---------------- features ----------------
def do_features(slots):
    clear_light()
    t0 = time.time(); M5, M15 = load_bars_f32()
    for slot in slots:
        trades = []
        for year in ALL_YEARS:
            _fn = ('VERIFY_Z11APR_fielded_%s_%d.json' % (slot, year) if PREV_CHOSEN.get(slot) else 'Z11APR_BASE_%s_%d.json' % (slot, year))
            d = C.load_json(os.path.join(HERE, _fn))
            for tr in d['trades']:
                if tr['net'] is not None:
                    trades.append((year, tr))
        raw = {qf: [] for qf in QFEATS_Z1}
        for year, tr in trades:
            if year in FIT_YEARS:
                q = z11q_raw(M5, tr['symbol'], int(tr['entry_ep']))
                if q:
                    for qf in QFEATS_Z1:
                        raw[qf].append(q[qf])
        edges_r9q = {qf: ([float(np.quantile(v, qq)) for qq in
                           (1/10,2/10,3/10,4/10,5/10,6/10,7/10,8/10,9/10)]
                          if v else [0,0,0,0,0,0,0,0,0]) for qf, v in raw.items()}
        edges = edges_for(slot); edges['edges_r9q'] = edges_r9q
        sets = RF.setsRF_for(slot)
        feat_cache = {}
        for fn in ('FEATURES_R9APR_%s.json' % slot,):
            p = os.path.join(R9WORK, fn)
            if os.path.exists(p):
                fr = C.load_json(p)
                for r in fr['rows']:
                    feat_cache[(r['sym'], r['dir'], int(r['T']))] = r['feats']
        rows, opp, hits = [], [], 0
        for year, tr in trades:
            sym, T = tr['symbol'], int(tr['entry_ep'])
            side01 = 1 if tr['direction'] == 'BUY' else 0
            cached = feat_cache.get((sym, tr['direction'], T))
            if cached is not None:
                hits += 1; feats = dict(cached)
            else:
                f = rh_base.full_featsRF(M5, slot, sym, side01, T, edges, sets)
                feats = dict(f) if f else {}
            if not any(k.startswith('r1q_') for k in feats):
                xf = r1q_feats(M5, sym, side01, T, edges)
                if xf:
                    feats.update({k: v for k, v in xf.items() if k.startswith('r1q_')})
            if not any(k.startswith('r2q_') for k in feats):
                xf = r2q_feats(M5, sym, side01, T, edges)
                if xf:
                    feats.update({k: v for k, v in xf.items() if k.startswith('r2q_')})
            if not any(k.startswith('r3q_') for k in feats):
                xf = r3q_feats(M5, sym, side01, T, edges)
                if xf:
                    feats.update({k: v for k, v in xf.items() if k.startswith('r3q_')})
            if not any(k.startswith('r4q_') for k in feats):
                xf = r4q_feats(M5, sym, side01, T, edges)
                if xf:
                    feats.update({k: v for k, v in xf.items() if k.startswith('r4q_')})
            if not any(k.startswith('r9q_') for k in feats):
                xf = r9q_feats(M5, sym, side01, T, edges)
                if xf:
                    feats.update({k: v for k, v in xf.items() if k.startswith('r9q_')})
            xf = r10q_feats(M5, sym, side01, T, edges)
            if xf:
                feats.update({k: v for k, v in xf.items() if k.startswith('r10q_')})
            xf = z11q_feats(M5, sym, side01, T, edges)
            if xf:
                feats.update({k: v for k, v in xf.items() if k.startswith('z11q_')})
            rows.append({'year': year, 'T': T, 'sym': sym, 'dir': tr['direction'],
                         'net': tr['net'], 'feats': feats})
            side = 1 if side01 else -1
            rec = {'year': year, 'T': T, 'net': tr['net'],
                   'net_by_sl': {}, 'opp_by_sl': {}, 'alt': {}}
            for sl in LADDER_SL:
                rec['net_by_sl'][str(sl)] = outcome(M15, sym, T, side, sl)
                rec['opp_by_sl'][str(sl)] = outcome(M15, sym, T, -side, sl)
            for alt in ALLOWED:
                if alt == sym:
                    continue
                rec['alt'][alt] = {
                    'same': [outcome(M15, alt, T, side, sl) for sl in LADDER_SL],
                    'opp': [outcome(M15, alt, T, -side, sl) for sl in LADDER_SL]}
            opp.append(rec)
        C.save_json({'edges_r9q': edges_r9q, 'rows': rows},
                    os.path.join(HERE, 'FEATURES_Z11APR_%s.json' % slot))
        C.save_json(opp, os.path.join(HERE, 'OPP_Z11APR_%s.json' % slot))
        print(slot, 'rows', len(rows), 'feats', len(rows[0]['feats']),
              'cache_hits', hits, 'base_wins',
              sum(1 for r in rows if r['net'] > 0), '%.0fs' % (time.time()-t0),
              flush=True)
        clear_caches()

# ---------------- mine ----------------
def slot_data(slot):
    f = C.load_json(os.path.join(HERE, 'FEATURES_Z11APR_%s.json' % slot))
    opp = C.load_json(os.path.join(HERE, 'OPP_Z11APR_%s.json' % slot))
    rows = f['rows']; assert len(rows) == len(opp)
    feats = {}
    for r in rows:
        for k, v in r['feats'].items():
            feats.setdefault(k, []).append(v)
    years = np.array([int(r['year']) for r in rows])
    data = {'rows': rows, 'opp': opp,
            'feats': {k: np.array(v) for k, v in feats.items() if len(v) == len(rows)},
            'years': years, 'fit': years < 2026, 'un': years == 2026,
            'disc': (years >= 2021) & (years <= 2023),
            'h1': (years >= 2021) & (years <= 2022),
            'h2': (years >= 2023) & (years <= 2025),
            'w2425': (years >= 2024) & (years <= 2025),
            'base_win': np.array([1 if r['net'] > 0 else 0 for r in rows]),
            'base_net': np.array([r['net'] for r in rows], dtype=float),
            'modal': Counter(r['sym'] for r in rows).most_common(1)[0][0],
            'base_un_wins': int(sum(1 for r in rows if r['year'] == 2026 and r['net'] > 0)),
            'base_disc_wins': int(sum(1 for r in rows if r['year'] <= 2023 and r['net'] > 0))}
    for sl in LADDER_SL:
        data['own%d' % sl] = np.array(
            [o['net_by_sl'][str(sl)] if o['net_by_sl'][str(sl)] is not None else -999
             for o in opp], dtype=float)
        data['opp%d' % sl] = np.array(
            [o['opp_by_sl'][str(sl)] if o['opp_by_sl'][str(sl)] is not None else -999
             for o in opp], dtype=float)
    return data

def eras(data):
    return {'fit': data['fit'], 'un': data['un'], 'disc': data['disc'],
            'h1': data['h1'], 'h2': data['h2'], 'w2425': data['w2425']}

def grade_arrays(data, dwin, dnet, mask, offset):
    g = {}
    for era, m in eras(data).items():
        g[era] = (int(dwin[mask & m].sum()) + offset[era][0],
                  round(float(dnet[mask & m].sum()) + offset[era][1], 1))
    return {'dFIT': g['fit'][0], 'd26': g['un'][0], 'dDISC': g['disc'][0],
            'comb': g['fit'][0]+g['un'][0],
            'dNetFIT': g['fit'][1], 'dNet26': g['un'][1], 'dH1': g['h1'][0],
            'dH2': g['h2'][0], 'dWin2425': g['w2425'][0], 'n_fire': int(mask.sum())}

def rung_offset(data, sl):
    own = data['own%d' % sl]
    dw = (own > 0).astype(int) - data['base_win']; dn = own - data['base_net']
    return {era: (int(dw[m].sum()), round(float(dn[m].sum()), 1))
            for era, m in eras(data).items()}

def _qual_ok(data, dfit, dun, ddisc, comb, dh1, dh2):
    """DISC-first screen (robustness proxy H1/H2>=0) OR balanced."""
    if dh1 < 0 or dh2 < 0:
        return False
    un_floor_ok = (data['base_un_wins'] + dun) >= 17
    disc_path = ddisc >= 1 and comb >= -4 and un_floor_ok
    balanced = comb >= 2 and dfit >= 0 and dun >= 0
    return disc_path or balanced

def _rank_key(r):
    return (-r.get('dDISC', 0), -r['comb'], -r['d26'],
            -(r['dNetFIT'] + r['dNet26']))

def gram_quals(slot, data, sl, dwin, dnet, offset, a_pref, b_pref, family,
               round_tag, min_comb=2):
    cache = data.setdefault('_bcache', {})
    ckey = (a_pref, b_pref)
    if ckey in cache:
        cols, B, a_idx = cache[ckey]
    else:
        cols = []
        for f in sorted(data['feats']):
            if REP.search(f):
                continue
            if b_pref and not (f.startswith(b_pref) or f in CTX):
                continue
            for v in sorted(set(int(x) for x in data['feats'][f])):
                cols.append((f, v))
        B = np.zeros((len(data['years']), len(cols)), dtype=np.float32)
        for j, (f, v) in enumerate(cols):
            B[:, j] = (data['feats'][f] == v)
        a_idx = [j for j, (f, v) in enumerate(cols)
                 if f.startswith(a_pref) or f in CTX]
        cache[ckey] = (cols, B, a_idx)
    A = B[:, a_idx]; em = eras(data)
    grams = {era: A[m].T @ (dwin[m][:, None].astype(np.float32) * B[m])
             for era, m in em.items()}
    gnf = A[data['fit']].T @ (dnet[data['fit']][:, None].astype(np.float32) * B[data['fit']])
    gnu = A[data['un']].T @ (dnet[data['un']][:, None].astype(np.float32) * B[data['un']])
    gram_n = A.T @ B
    fit_g = grams['fit'] + offset['fit'][0]; un_g = grams['un'] + offset['un'][0]
    disc_g = grams['disc'] + offset['disc'][0]
    h1_g = grams['h1'] + offset['h1'][0]; h2_g = grams['h2'] + offset['h2'][0]
    comb_g = fit_g + un_g
    un_floor = 17 - data['base_un_wins']  # min allowed dun
    disc_path = (disc_g >= 1) & (comb_g >= -4) & (un_g >= un_floor)
    balanced = (comb_g >= 2) & (fit_g >= 0) & (un_g >= 0)
    ii, jj = np.where((disc_path | balanced) & (h1_g >= 0) & (h2_g >= 0)
                      & (gram_n > 0))
    quals = []
    for i, j in zip(ii.tolist(), jj.tolist()):
        f1, v1 = cols[a_idx[i]]; f2, v2 = cols[j]
        if f1 == f2:
            continue
        if not (f1.startswith('z11q_') or f2.startswith('z11q_')):
            continue  # new disjoint family: cell must contain r10q_ term
        quals.append({'slot': slot, 'round': round_tag, 'family': family,
                      'cell': '%s=%d&%s=%d' % (f1, v1, f2, v2), 'sl': sl, 'tp': 3*sl,
                      'dFIT': int(round(fit_g[i, j])), 'd26': int(round(un_g[i, j])),
                      'dDISC': int(round(disc_g[i, j])),
                      'comb': int(round(comb_g[i, j])),
                      'dNetFIT': round(float(gnf[i, j]) + offset['fit'][1], 1),
                      'dNet26': round(float(gnu[i, j]) + offset['un'][1], 1),
                      'dH1': int(round(h1_g[i, j])),
                      'dH2': int(round(h2_g[i, j])),
                      'dWin2425': int(round(grams['w2425'][i, j])) + offset['w2425'][0],
                      'n_fire': int(round(gram_n[i, j]))})
    sing = {era: A[m].T @ dwin[m].astype(np.float32) for era, m in em.items()}
    snf = A[data['fit']].T @ dnet[data['fit']].astype(np.float32)
    snu = A[data['un']].T @ dnet[data['un']].astype(np.float32)
    nfire = A.sum(axis=0)
    for i in range(len(a_idx)):
        f1, v1 = cols[a_idx[i]]
        if not f1.startswith('z11q_'):
            continue
        dfit = int(round(sing['fit'][i])) + offset['fit'][0]
        dun = int(round(sing['un'][i])) + offset['un'][0]
        ddisc = int(round(sing['disc'][i])) + offset['disc'][0]
        dh1 = int(round(sing['h1'][i])) + offset['h1'][0]
        dh2 = int(round(sing['h2'][i])) + offset['h2'][0]
        if _qual_ok(data, dfit, dun, ddisc, dfit + dun, dh1, dh2) and nfire[i] > 0:
            quals.append({'slot': slot, 'round': round_tag,
                          'family': family+'-single', 'cell': '%s=%d' % (f1, v1),
                          'sl': sl, 'tp': 3*sl, 'dFIT': dfit, 'd26': dun,
                          'dDISC': ddisc, 'comb': dfit+dun,
                          'dNetFIT': round(float(snf[i]) + offset['fit'][1], 1),
                          'dNet26': round(float(snu[i]) + offset['un'][1], 1),
                          'dH1': dh1, 'dH2': dh2,
                          'dWin2425': int(round(sing['w2425'][i])) + offset['w2425'][0],
                          'n_fire': int(nfire[i])})
    seen, dq = set(), []
    for q in sorted(quals, key=_rank_key):
        key = tuple(sorted(q['cell'].split('&')))
        if key in seen:
            continue
        seen.add(key); dq.append(q)
    return len(a_idx)*len(cols)+len(a_idx), dq

def do_mine(slots):
    t0 = time.time()
    sp = os.path.join(HERE, 'MINING_SUMMARY_Z11APR.json')
    summary = C.load_json(sp) if os.path.exists(sp) else {}
    repro = {s: C.load_json(os.path.join(HERE, 'REPRO_Z11APR_%s.json' % s))
             for s in APR_SLOTS if os.path.exists(os.path.join(HERE, 'REPRO_Z11APR_%s.json' % s))}
    order = sorted(slots, key=lambda s: repro[s]['DISC']['win_pct']
                   if s in repro else 0)
    print('mine order DISC-weakest-first', order, flush=True)
    for slot in order:
        data = slot_data(slot)
        quals_all, alt_all = [], []
        tried = qual_count = alt_tried = alt_count = 0
        ladder = {}
        for sl in LADDER_SL:
            off = rung_offset(data, sl)
            ladder[str(sl)] = {'tp': 3*sl, 'dDISC': off['disc'][0],
                               'dFIT': off['fit'][0], 'd26': off['un'][0],
                               'comb': off['fit'][0]+off['un'][0],
                               'dNetFIT': off['fit'][1], 'dNet26': off['un'][1],
                               'dH1': off['h1'][0], 'dH2': off['h2'][0]}
            if sl in (33, 30):
                own, op = data['own%d' % sl], data['opp%d' % sl]
                t, q = gram_quals(slot, data, sl, (op > 0).astype(int)-(own > 0).astype(int),
                                  op-own, off,
                                  ('z11q_',),
                                  None, 'r9q-ctx-x-all-pair', 'Z11APR-R1')
                tried += t; qual_count += len(q); quals_all += q[:500]
        # r9q ctx triples SL33
        sl = 33; off = rung_offset(data, sl)
        own, op = data['own33'], data['opp33']
        dwin = (op > 0).astype(int)-(own > 0).astype(int); dnet = op-own
        for f in [x for x in data['feats'] if x.startswith('z11q_') and not REP.search(x)]:
            for v in sorted(set(int(x) for x in data['feats'][f])):
                for c in ('wday', 'dir', 'symjpy'):
                    for cv in sorted(set(int(x) for x in data['feats'][c])):
                        for c2 in ('week', 'isoband'):
                            for cv2 in sorted(set(int(x) for x in data['feats'][c2])):
                                tried += 1
                                mask = ((data['feats'][f] == v) & (data['feats'][c] == cv)
                                        & (data['feats'][c2] == cv2))
                                if not mask.sum():
                                    continue
                                g = grade_arrays(data, dwin, dnet, mask, off)
                                if _qual_ok(data, g['dFIT'], g['d26'], g['dDISC'],
                                            g['comb'], g['dH1'], g['dH2']):
                                    qual_count += 1
                                    quals_all.append({'slot': slot, 'round': 'Z11APR-R2',
                                        'family': 'r9q-ctx-triple',
                                        'cell': '%s=%d&%s=%d&%s=%d' % (f, v, c, cv, c2, cv2),
                                        'sl': sl, 'tp': 99, **g})
        # ALL-20 fixed-alt fill, both dirs, SL33
        sli = LADDER_SL.index(33)
        for alt in ALLOWED:
            for dir_mode in ('same', 'opp'):
                def _an(o, r, alt=alt, dir_mode=dir_mode):
                    if alt in o['alt']:
                        v = o['alt'][alt][dir_mode][sli]
                        return v if v is not None else -999
                    if r['sym'] == alt:
                        v = (o['net_by_sl'] if dir_mode == 'same'
                             else o['opp_by_sl'])['33']
                        return v if v is not None else -999
                    return -999
                alt_net = np.array([_an(o, r) for o, r in zip(data['opp'], data['rows'])],
                                   dtype=float)
                t, q = gram_quals(slot, data, 33,
                                  (alt_net > 0).astype(int)-(own > 0).astype(int),
                                  alt_net-own, off,
                                  ('z11q_',),
                                  None,
                                  'diffsymbol-fixed-alt-20', 'Z11APR-R3', min_comb=3)
                alt_tried += t; alt_count += len(q)
                for rec in q[:10]:
                    rec = dict(rec); rec['alt'] = alt; rec['dir_mode'] = dir_mode
                    alt_all.append(rec)
        alt_all.sort(key=_rank_key)
        dyn_recs = []
        for scheme, (fname, mapping) in DYN.items():
            if fname not in data['feats']:
                continue
            sls = np.array([mapping[int(v)] for v in data['feats'][fname]])
            net = np.zeros(len(data['years']))
            for sl2 in LADDER_SL:
                net = np.where(sls == sl2, data['own%d' % sl2], net)
            dw = (net > 0).astype(int)-data['base_win']; dn = net-data['base_net']
            rec = {'slot': slot, 'scheme': scheme, 'max_sl': int(sls.max()),
                   'dDISC': int(dw[data['disc']].sum()),
                   'dFIT': int(dw[data['fit']].sum()), 'd26': int(dw[data['un']].sum()),
                   'dNetFIT': round(float(dn[data['fit']].sum()), 1),
                   'dNet26': round(float(dn[data['un']].sum()), 1),
                   'dH1': int(dw[data['h1']].sum()), 'dH2': int(dw[data['h2']].sum())}
            rec['comb'] = rec['dFIT']+rec['d26']; dyn_recs.append(rec)
        quals_all.sort(key=_rank_key)
        C.save_json(quals_all[:2000], os.path.join(HERE, 'QUAL_Z11APR_%s.json' % slot))
        C.save_json(alt_all[:500], os.path.join(HERE, 'QUAL_Z11APR_ALT_%s.json' % slot))
        summary[slot] = {'modal': data['modal'], 'rows': len(data['rows']),
                         'base_wins': int(data['base_win'].sum()),
                         'losing_rows': int((1-data['base_win']).sum()),
                         'ladder_nocell': ladder, 'tried': tried,
                         'qualified': qual_count, 'alt_tried': alt_tried,
                         'alt_qualified': alt_count, 'alt_symbols_tried': ALLOWED,
                         'dyn_screen': dyn_recs,
                         'best_qual': quals_all[0] if quals_all else None,
                         'best_alt': alt_all[0] if alt_all else None}
        C.save_json(summary[slot], os.path.join(
            HERE, 'MINING_SUMMARY_Z11APR_%s.json' % slot))
        print(slot, 'modal', data['modal'], 'baseDISC', data['base_disc_wins'],
              'baseUN', data['base_un_wins'],
              'tried', tried, 'qual', qual_count,
              'alt_tried', alt_tried, 'alt_qual', alt_count,
              'best', (quals_all[0]['cell'], quals_all[0]['sl'],
                       quals_all[0]['dDISC'], quals_all[0]['comb'], quals_all[0]['d26'])
              if quals_all else None,
              'best_alt', (alt_all[0]['alt'], alt_all[0]['dir_mode'],
                           alt_all[0]['cell'], alt_all[0]['dDISC'],
                           alt_all[0]['comb'], alt_all[0]['d26']) if alt_all else None,
              '%.0fs' % (time.time()-t0), flush=True)
        del data; gc.collect()

# ---------------- verify / refield ----------------
def repro(slot):
    return C.load_json(os.path.join(HERE, 'REPRO_Z11APR_%s.json' % slot))

def walk_variant(slot, M5, M15, variant, cell_str, sl, diff, edges, sets,
                 save_tag=None):
    cell = parse_cell_str(cell_str) if cell_str else None
    flip = cand_flip(M5, slot, edges, sets, new_cell=cell, diff=diff)
    per, walks = walk20(slot, M5, M15, flip, sl, 'r10aprver')
    base = repro(slot)
    base_per = {int(y): v for y, v in base['per_year'].items()}
    per_out = {}
    for y in ALL_YEARS:
        per_out[y] = {**per[y], 'dW': per[y]['wins']-base_per[y]['wins'],
                      'dNet': round(per[y]['net']-base_per[y]['net'], 1)}
    dfit = sum(per_out[y]['dW'] for y in FIT_YEARS); d26 = per_out[2026]['dW']
    ddisc = sum(per_out[y]['dW'] for y in DISC_YEARS)
    comb = dfit+d26
    robust_raw = robustness_newfit({y: per_out[y]['dW'] for y in ALL_YEARS},
                                   {y: per_out[y]['n'] for y in ALL_YEARS})
    a = agg(per)
    un_wins = a['UNSEEN']['wins']
    # adapted robustness: H1>=0, H2>=0, UNSEEN floor >=17/22 (not d26>=0)
    rpass = bool(robust_raw['dW_H1'] >= 0 and robust_raw['dW_H2'] >= 0
                 and un_wins >= 17)
    robust = dict(robust_raw); robust['pass'] = rpass
    robust['adapted'] = 'H1>=0,H2>=0,UN>=17/22'
    robust['un_wins'] = un_wins
    fit_pp = round(a['FIT']['win_pct']-base['FIT']['win_pct'], 2)
    un_pp = round(a['UNSEEN']['win_pct']-base['UNSEEN']['win_pct'], 2)
    gap = round(fit_pp-un_pp, 2)
    if un_wins < 17 or not rpass or gap > 10.0:
        oclass = 'high'
    elif un_pp >= fit_pp:
        oclass = 'no'
    else:
        oclass = 'middle'
    tp_ok = sl is not None and 17 <= sl <= 33
    disc_path = ddisc >= 1 and comb >= -4 and un_wins >= 17
    balanced = comb >= 2 and dfit >= 0 and d26 >= 0
    gate = disc_path or balanced
    verdict = 'PASS' if (gate and rpass and oclass != 'high' and tp_ok) else 'FAIL'
    spec = r9_spec(slot)
    chain = 'R9FINAL[%s|%s]' % (spec['r9_variant'], spec['r9_cell'])
    if spec.get('r9_diff'):
        chain += '+R9DIFF[%s]' % spec['r9_diff']
    if diff:
        chain += '+DIFF[%s]' % diff
    if cell_str:
        chain += '+Z11APR[%s]' % cell_str
    chain += '+TP%d/SL%d' % (3*sl, sl)
    rec = {'slot': slot, 'variant': variant, 'cell': chain, 'new_cell': cell_str,
           'sl': sl, 'tp': 3*sl, 'dyn': None, 'diff': diff, 'tp_lt_100': bool(tp_ok),
           'dFIT': dfit, 'd26': d26, 'dDISC': ddisc, 'comb': comb,
           'gate_path': ('disc' if disc_path else
                         'balanced' if balanced else None),
           'dNetFIT': round(sum(per_out[y]['dNet'] for y in FIT_YEARS), 1),
           'dNet26': per_out[2026]['dNet'],
           'dW_by_year': {str(y): per_out[y]['dW'] for y in ALL_YEARS},
           'per_year': {str(y): per_out[y] for y in ALL_YEARS},
           'agg': a, 'robustness': robust,
           'overfit': {'fit_pp': fit_pp, 'unseen_pp': un_pp, 'gap_pp': gap,
                       'robust_pass': rpass, 'class': oclass},
           'gate_vs_r9': bool(gate), 'verdict': verdict}
    if save_tag:
        for y in ALL_YEARS:
            C.save_json(walks[y], os.path.join(
                HERE, 'VERIFY_Z11APR_%s_%s_%d.json' % (save_tag, slot, y)))
    return rec, walks

def _mask(data, cell_str):
    mask = np.ones(len(data['years']), dtype=bool)
    for kv in cell_str.split('&'):
        f, v = kv.split('=')
        mask &= (data['feats'][f] == int(v))
    return mask

def rung_grades(slot, cell_str, alt=None, dir_mode=None):
    data = slot_data(slot); mask = _mask(data, cell_str); out = {}
    for sl in LADDER_SL:
        own = data['own%d' % sl]
        if alt is None:
            op = data['opp%d' % sl]
            dwin = (op > 0).astype(int)-(own > 0).astype(int); dnet = op-own
        else:
            sli = LADDER_SL.index(sl)
            def _an(o, r):
                if alt in o['alt']:
                    v = o['alt'][alt][dir_mode][sli]
                    return v if v is not None else -999
                if r['sym'] == alt:
                    v = (o['net_by_sl'] if dir_mode == 'same'
                         else o['opp_by_sl'])[str(sl)]
                    return v if v is not None else -999
                return -999
            an = np.array([_an(o, r) for o, r in zip(data['opp'], data['rows'])],
                          dtype=float)
            dwin = (an > 0).astype(int)-(own > 0).astype(int); dnet = an-own
        out[sl] = grade_arrays(data, dwin, dnet, mask, rung_offset(data, sl))
    del data; gc.collect()
    return out

def _dedupe_quals(qs):
    """Drop near-duplicate screen quals: same alt/dir + same non-r10q
    term(s) + same screen signature (identical fire set in practice)."""
    seen, out = set(), []
    for q in qs:
        terms = tuple(sorted(t for t in q['cell'].split('&')
                             if not t.startswith('z11q_')))
        key = (q.get('alt'), q.get('dir_mode'), q['sl'], terms,
               q.get('dDISC'), q.get('dFIT'), q.get('d26'), q.get('n_fire'))
        if key in seen:
            continue
        seen.add(key); out.append(q)
    return out

def select_candidates(slot, limit=36):
    """DISC-first interleaved flip/alt candidates, distinct cells.
    Screen quals already DISC-first ranked + robustness-proxy filtered."""
    quals = C.load_json(os.path.join(HERE, 'QUAL_Z11APR_%s.json' % slot))
    alts = C.load_json(os.path.join(HERE, 'QUAL_Z11APR_ALT_%s.json' % slot))
    quals.sort(key=_rank_key); alts.sort(key=_rank_key)
    quals = _dedupe_quals(quals); alts = _dedupe_quals(alts)
    flips, seen = [], set()
    for q in quals:
        if q['cell'] in seen:
            continue
        seen.add(q['cell']); flips.append(q)
        if len(flips) >= 28:
            break
    alt_list, seen_a = [], set()
    for q in alts:
        key = (q['alt'], q['dir_mode'], q['cell'])
        if key in seen_a:
            continue
        seen_a.add(key); alt_list.append(q)
        if len(alt_list) >= 28:
            break
    cands = []
    def add(variant, cell, sl, diff, q):
        key = (cell, sl, str(diff))
        if any((c[1], c[2], str(c[3])) == key for c in cands):
            return
        cands.append((variant, cell, sl, diff, q))
    # rung screen (TP ladder 51-99) for top flip + top alt
    rung_variants = []
    _vp = os.path.join(HERE, 'VERIFY_Z11APR_%s.json' % slot)
    _resume = os.path.exists(_vp) and C.load_json(_vp).get('variants')
    if flips and not _resume:  # RAM adapt: skip rung re-screen on resume
        grades = rung_grades(slot, flips[0]['cell'])
        data_un = repro(slot)['UNSEEN']['wins']
        ok = [(sl_, g) for sl_, g in grades.items()
              if g['dH1'] >= 0 and g['dH2'] >= 0 and
              ((g['dDISC'] >= 1 and g['comb'] >= -4 and
                data_un + g['d26'] >= 17) or
               (g['comb'] >= 2 and g['dFIT'] >= 0 and g['d26'] >= 0))]
        if ok:
            ok.sort(key=lambda kv: (-kv[1]['dDISC'], -kv[1]['comb']))
            if ok[0][0] != flips[0]['sl']:
                rung_variants.append(
                    ('flip_rung_sl%d' % ok[0][0], flips[0]['cell'], ok[0][0],
                     None, {**flips[0],
                            'cell_rung_screen': {str(k): v for k, v in grades.items()}}))
    if alt_list and not _resume:
        q0 = alt_list[0]
        grades = rung_grades(slot, q0['cell'], q0['alt'], q0['dir_mode'])
        data_un = repro(slot)['UNSEEN']['wins']
        ok = [(sl_, g) for sl_, g in grades.items()
              if g['dH1'] >= 0 and g['dH2'] >= 0 and
              ((g['dDISC'] >= 1 and g['comb'] >= -4 and
                data_un + g['d26'] >= 17) or
               (g['comb'] >= 2 and g['dFIT'] >= 0 and g['d26'] >= 0))]
        if ok:
            ok.sort(key=lambda kv: (-kv[1]['dDISC'], -kv[1]['comb']))
            if ok[0][0] != q0['sl']:
                rung_variants.append(
                    ('fixedalt_rung_sl%d' % ok[0][0], q0['cell'], ok[0][0],
                     {'mode': 'fixed_alt', 'alt': q0['alt'],
                      'dir_mode': q0['dir_mode']},
                     {**q0, 'alt_rung_screen': {str(k): v for k, v in grades.items()}}))
    fi = ai = 0
    while len(cands) < limit and (fi < len(flips) or ai < len(alt_list)):
        # pick next by screen rank between heads
        take_flip = False
        if fi < len(flips) and ai < len(alt_list):
            take_flip = _rank_key(flips[fi]) <= _rank_key(alt_list[ai])
        elif fi < len(flips):
            take_flip = True
        if take_flip:
            q = flips[fi]; fi += 1
            add('flip%d_sl%d' % (fi, q['sl']), q['cell'], q['sl'], None, q)
        else:
            q = alt_list[ai]; ai += 1
            add('fixedalt%d_sl%d' % (ai, q['sl']), q['cell'], q['sl'],
                {'mode': 'fixed_alt', 'alt': q['alt'],
                 'dir_mode': q['dir_mode']}, q)
    for v in rung_variants:
        add(*v)
    return cands

def _pass_rank(v):
    return (-v.get('dDISC', 0), -v['comb'], -v['d26'],
            -(v['dNetFIT'] + v['dNet26']))

def dup_scan(walks):
    dup3 = dup2 = 0
    for y, r in walks.items():
        picks = [(t['entry_ep'], t['symbol'], t['direction']) for t in r['trades']]
        for i, (ep, sym, d) in enumerate(picks):
            for ep2, sym2, d2 in picks[:i]:
                if (sym, d) == (sym2, d2) and ep > ep2:
                    if ep-ep2 <= 3*86400: dup3 += 1
                    if ep-ep2 <= 2*86400: dup2 += 1
    return dup3, dup2

def do_verify(slots):
    t0 = time.time(); M5, M15 = load_bars_f32()
    order = sorted(slots, key=lambda s_: repro(s_)['DISC']['win_pct'])
    print('verify order DISC-weakest-first', order, flush=True)
    for slot in order:
        out_path = os.path.join(HERE, 'VERIFY_Z11APR_%s.json' % slot)
        if (os.path.exists(out_path) and C.load_json(out_path).get('_done')
                and not os.environ.get('Z11APR_REDO')):
            print(slot, 'already done', flush=True); continue
        edges = edges_for(slot); sets = RF.setsRF_for(slot)
        _mp = os.path.join(HERE, 'MINING_SUMMARY_Z11APR_%s.json' % slot)
        modal = C.load_json(_mp)['modal'] if os.path.exists(_mp) else None
        recs = []
        if os.path.exists(out_path) and not os.environ.get('Z11APR_REDO'):
            recs = C.load_json(out_path).get('variants', [])
        done_keys = {(r['new_cell'], r['sl'], str(r.get('diff'))) for r in recs}
        cands = select_candidates(slot)
        # fill pool: more distinct flip/alt beyond select limit
        quals = C.load_json(os.path.join(HERE, 'QUAL_Z11APR_%s.json' % slot))
        alts = C.load_json(os.path.join(HERE, 'QUAL_Z11APR_ALT_%s.json' % slot))
        quals.sort(key=_rank_key); alts.sort(key=_rank_key)
        quals = _dedupe_quals(quals); alts = _dedupe_quals(alts)
        extra, qi, ai = [], 0, 0
        seen_cells = {c[1] for c in cands}
        while len(extra) < 36 and (qi < len(quals) or ai < len(alts)):
            if ai < len(alts):
                q = alts[ai]; ai += 1
                diff = {'mode': 'fixed_alt', 'alt': q['alt'],
                        'dir_mode': q['dir_mode']}
                if (q['cell'], q['sl'], str(diff)) not in done_keys and \
                        q['cell'] not in seen_cells:
                    seen_cells.add(q['cell'])
                    extra.append(('fixedalt_fill%d_sl%d' % (len(extra) + 1, q['sl']),
                                  q['cell'], q['sl'], diff, q))
            if len(extra) >= 36:
                break
            if qi < len(quals):
                q = quals[qi]; qi += 1
                if (q['cell'], q['sl'], 'None') not in done_keys and \
                        q['cell'] not in seen_cells:
                    seen_cells.add(q['cell'])
                    extra.append(('flip_fill%d_sl%d' % (len(extra) + 1, q['sl']),
                                  q['cell'], q['sl'], None, q))
        walked = 0
        for variant, cell_str, sl, diff, q in cands + extra:
            if (cell_str, sl, str(diff)) in done_keys:
                continue
            if walked >= 36 and any(r['verdict'] == 'PASS' for r in recs):
                break
            if walked >= 36 or len(recs) >= int(os.environ.get('Z11APR_WALKCAP', '48')):
                break
            tag = 'cand%d' % len(recs)
            rec, _w = walk_variant(slot, M5, M15, variant, cell_str, sl, diff,
                                   edges, sets, save_tag=tag)
            rec['walk_tag'] = tag
            rec['mining'] = q; recs.append(rec); walked += 1
            print('[VERIFY %s %s %s sl=%s diff=%s] dDISC %+d dFIT %+d d26 %+d '
                  'comb %+d UN %d/22 %s overfit=%s %.0fs' %
                  (slot, variant, cell_str, sl, diff, rec['dDISC'], rec['dFIT'],
                   rec['d26'], rec['comb'], rec['agg']['UNSEEN']['wins'],
                   rec['verdict'], rec['overfit']['class'],
                   time.time() - t0), flush=True)
            C.save_json({'modal_sym': modal, 'variants': recs}, out_path)
            clear_caches() if walked % 12 == 0 else clear_light()  # RAM adapt cadence
            passes = [r for r in recs if r['verdict'] == 'PASS']
            if passes:
                best = min(passes, key=_pass_rank)
                # early stop: strong DISC pass in hand
                if best['dDISC'] >= 6 and len(recs) >= 14:
                    print(slot, 'early-stop best PASS dDISC', best['dDISC'],
                          flush=True); break
                if best['dDISC'] >= 5 and best['comb'] >= 2 and len(recs) >= 20:
                    print(slot, 'early-stop best PASS dDISC', best['dDISC'],
                          'comb', best['comb'], flush=True); break
                if best['dDISC'] >= 2 and best['comb'] >= 1 and len(recs) >= 24:
                    print(slot, 'early-stop best PASS dDISC', best['dDISC'],
                          'comb', best['comb'], flush=True); break
                if best['dDISC'] >= 3 and best['comb'] >= 0 and len(recs) >= 20:
                    print(slot, 'early-stop best PASS dDISC', best['dDISC'],
                          'comb', best['comb'], flush=True); break
                if best['dDISC'] >= 4 and len(recs) >= 26:
                    print(slot, 'early-stop best PASS dDISC', best['dDISC'],
                          flush=True); break
        C.save_json({'modal_sym': modal, 'variants': recs, '_done': True}, out_path)
        print(slot, 'done variants', len(recs), 'pass',
              sum(1 for r in recs if r['verdict'] == 'PASS'),
              'best_pass', (lambda ps: (min(ps, key=_pass_rank)['variant'],
                                        min(ps, key=_pass_rank)['dDISC'],
                                        min(ps, key=_pass_rank)['comb'])
                            if ps else None)(
                  [r for r in recs if r['verdict'] == 'PASS']),
              '%.0fs' % (time.time() - t0), flush=True)
        clear_caches()

def choose_fielded():
    """Pooled-optimal PASS combo: max total dDISC, then comb, then dUN,
    s.t. per-slot UN>=17 (gate) and pooled Apr UN>=53/66. Base kept is
    an option per slot (d=0). Returns {slot: variant_rec or None}."""
    import itertools as _it
    options = {}
    for slot in APR_SLOTS:
        vp = os.path.join(HERE, 'VERIFY_Z11APR_%s.json' % slot)
        verify = C.load_json(vp) if os.path.exists(vp) else {'variants': []}
        passes = [v for v in verify.get('variants', [])
                  if v['verdict'] == 'PASS']
        passes.sort(key=_pass_rank)
        options[slot] = [None] + passes[:12]
    best, best_key = None, None
    for combo in _it.product(*[options[s_] for s_ in APR_SLOTS]):
        un = sum((c['agg']['UNSEEN']['wins'] if c else
                  repro(s_)['UNSEEN']['wins'])
                 for c, s_ in zip(combo, APR_SLOTS))
        dun0 = sum(c['d26'] if c else 0 for c in combo)
        ddisc0 = sum(c['dDISC'] if c else 0 for c in combo)
        if un < 53 or dun0 < 1 or ddisc0 < -2:
            continue
        if any(c and c['agg']['UNSEEN']['wins'] < 17 for c in combo):
            continue
        ddisc = sum(c['dDISC'] if c else 0 for c in combo)
        comb = sum(c['comb'] if c else 0 for c in combo)
        dun = sum(c['d26'] if c else 0 for c in combo)
        dnet = sum((c['dNetFIT'] + c['dNet26']) if c else 0 for c in combo)
        # prefer fielding a PASS over base at equal gains only if comb>=0
        key = (min(dun,2), dun, comb, ddisc, dnet)
        if best_key is None or key > best_key:
            best_key, best = key, combo
    if best is None:  # pooled floor unreachable even keeping base: keep base
        return {s_: None for s_ in APR_SLOTS}, None
    return {s_: c for s_, c in zip(APR_SLOTS, best)}, best_key

def do_refield(slots):
    clear_light()
    t0 = time.time(); M5, M15 = load_bars_f32()
    chosen, key = choose_fielded()
    print('pooled choice key (dDISC,comb,dUN,dNet)', key,
          {s_: (c['variant'] if c else None) for s_, c in chosen.items()},
          flush=True)
    C.save_json({'key': key,
                 'chosen': {s_: (c['variant'] if c else None)
                            for s_, c in chosen.items()}},
                os.path.join(HERE, 'CHOSEN_Z11APR.json'))
    for slot in slots:
        v = chosen.get(slot)
        out_path = os.path.join(HERE, 'REFIELD_Z11APR_%s.json' % slot)
        if not v:
            C.save_json({'slot': slot, 'fielded': None}, out_path)
            print(slot, 'no fielded (base kept)', flush=True); continue
        edges = edges_for(slot); sets = RF.setsRF_for(slot)
        rec, walks = walk_variant(slot, M5, M15, v['variant'], v['new_cell'],
                                  v['sl'], v.get('diff'), edges, sets,
                                  save_tag='fielded')
        match = (rec['dFIT'] == v['dFIT'] and rec['d26'] == v['d26']
                 and rec['dDISC'] == v['dDISC'] and rec['comb'] == v['comb']
                 and rec['per_year'] == v['per_year'])
        dup3, dup2 = dup_scan(walks)
        C.save_json({'slot': slot, 'fielded': v['variant'],
                     'match_verify': bool(match),
                     'dup3': dup3, 'dup2': dup2,
                     'per': {str(y): rec['per_year'][str(y)] for y in ALL_YEARS}},
                    out_path)
        print(slot, v['variant'], 'match', match, 'dup3', dup3, 'dup2', dup2,
              '%.0fs' % (time.time() - t0), flush=True)
        clear_caches()

def do_all(slots):
    for slot in slots:
        t0 = time.time()
        if os.path.exists(os.path.join(HERE, 'REPRO_Z11APR_%s.json' % slot)):
            print(slot, 'base already done, skip', flush=True)
        else:
            do_base([slot])
        if (os.path.exists(os.path.join(HERE, 'FEATURES_Z11APR_%s.json' % slot))
                and not os.environ.get('Z11APR_REDO')):
            print(slot, 'features already done, skip', flush=True)
        else:
            do_features([slot])
        if (os.path.exists(os.path.join(HERE, 'MINING_SUMMARY_Z11APR_%s.json' % slot))
                and not os.environ.get('Z11APR_REDO')):
            print(slot, 'mine already done, skip', flush=True)
        else:
            do_mine([slot])
        do_verify([slot])
        print('[ALL %s] done %.0fs' % (slot, time.time() - t0), flush=True)
        clear_caches(force=True)
    do_refield(slots)

def main():
    mode = sys.argv[1]; slots = sys.argv[2:] or list(APR_SLOTS)
    assert set(slots) <= set(APR_SLOTS), slots
    if mode == 'base':
        do_base(slots)
    elif mode == 'baseverify':
        do_base(slots, verify=True)
    elif mode == 'features':
        do_features(slots)
    elif mode == 'mine':
        do_mine(slots)
    elif mode == 'verify':
        do_verify(slots)
    elif mode == 'refield':
        do_refield(slots)
    elif mode == 'all':
        do_all(slots)
    else:
        raise SystemExit('mode base|baseverify|features|mine|verify|refield|all')

if __name__ == '__main__':
    main()
