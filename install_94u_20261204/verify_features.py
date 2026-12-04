#!/usr/bin/env python3
"""Compute pos/ret16 from the raw Twelve M15 store (dec_twelve/data/*.npz)
for every master row and compare against master.npz values; then rebuild
both score arrays from bar features + fitted tables and compare."""
import sys, os, json
import numpy as np
P70 = os.path.expanduser('~/workspace/dec_twelve/precheck70')
DATA = os.path.expanduser('~/workspace/dec_twelve/data')
sys.path.insert(0, P70)
import harness as H

SYMBOLS = ["AUDCAD","AUDCHF","AUDJPY","AUDNZD","AUDUSD","CADCHF","CADJPY",
           "CHFJPY","EURAUD","EURCAD","EURCHF","EURGBP","EURJPY","EURNZD",
           "EURUSD","GBPAUD","GBPCAD","GBPCHF","GBPJPY","GBPNZD","GBPUSD",
           "NZDCAD","NZDCHF","NZDJPY","NZDUSD","USDCAD","USDCHF","USDJPY"]
def pip_of(s): return 0.01 if "JPY" in s else 0.0001
def pos32(h, l, c, idx):
    if idx < 31: return None
    hh = float(np.max(h[idx-31:idx+1])); ll = float(np.min(l[idx-31:idx+1]))
    if hh <= ll: return None
    return (float(c[idx]) - ll) / (hh - ll)

stores = {}
for s in SYMBOLS:
    z = np.load(os.path.join(DATA, f"{s}.npz"))
    stores[s] = (z["m15_ts"], z["m15_h"], z["m15_l"], z["m15_c"])
FN = {n: i for i, n in enumerate(H.FEAT_NAMES)}
ret16_ref = H.F[:, FN["ret16"]].astype(float)

pos_mine = np.full(H.N, np.nan); ret_mine = np.zeros(H.N)
slot_rows = {}
for i in range(H.N):
    slot_rows.setdefault(int(H.T[i]), []).append(i)
for i in range(H.N):
    sym = str(H.SYM[i]); T = int(H.T[i])
    ts, h, l, c = stores[sym]
    ip = int(np.searchsorted(ts, T - 1800))
    assert ip < len(ts) and ts[ip] == T - 1800, (sym, T)
    p = pos32(h, l, c, ip)
    pos_mine[i] = round(float(p), 4) if p is not None else np.nan
    if ip >= 96:
        ret_mine[i] = float(np.float32((c[ip] - c[ip-16]) / pip_of(sym)))
print("pos max abs diff:", float(np.nanmax(np.abs(pos_mine - H.POS))))
print("ret16 max abs diff:", float(np.max(np.abs(ret_mine - ret16_ref))))

tables = json.load(open(os.path.expanduser(
    '~/workspace/ss_fix/install_94u_20261204/tables_fitted.json')))
def gget(name, key):
    return tables["groups"][name].get(",".join(map(str, key)), [0, 0.0])
side01 = ((H.SIDE + 1)//2).astype(int)
adj = np.where(H.SIDE > 0, pos_mine, 1.0 - pos_mine)
posq = np.digitize(adj, tables["posq10_edges"])
bmom = {}
for t, idxs in slot_rows.items():
    lg = [i for i in idxs if H.SIDE[i] > 0]
    bmom[t] = float(np.mean(ret_mine[lg]))
trq_row = np.array([int(np.digitize(bmom[int(H.T[i])], tables["trq_edges"])) for i in range(H.N)])
def shrink(keys_list, K):
    pw = np.full(H.N, tables["pw0"])
    for keys, gname in keys_list:
        out = np.empty(H.N)
        for i in range(H.N):
            n, w = gget(gname, keys[i])
            out[i] = (w + K*pw[i]) / (n + K)
        pw = out
    return pw
ks_side = [(int(s),) for s in side01]
ks_ss = [(int(H.SYMI[i]), int(side01[i])) for i in range(H.N)]
ks_trq = [(int(H.SYMI[i]), int(side01[i]), int(trq_row[i])) for i in range(H.N)]
ks_posq = [(int(H.SYMI[i]), int(side01[i]), int(posq[i])) for i in range(H.N)]
pw_b = shrink([(ks_side,"side"),(ks_ss,"ss"),(ks_trq,"ss_trq")], 5.0)
pw_s = shrink([(ks_side,"side"),(ks_ss,"ss"),(ks_posq,"ss_posq")], 15.0)
np.savez(os.path.expanduser('~/workspace/ss_fix/install_94u_20261204/bar_arrays.npz'),
         ev=pw_b*90.0-(1.0-pw_b)*30.0, pw=pw_s)
print("bar-feature arrays saved")
