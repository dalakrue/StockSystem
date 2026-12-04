#!/usr/bin/env python3
"""Fit s191_c10's DISC tables (tuple-keyed) and prove they reproduce the
programme's own score arrays and walk picks exactly. Also test whether
the harness walk's POK/NaN admissibility filter ever changes a pick."""
import sys, os, json
import numpy as np
R3 = os.path.expanduser('~/workspace/dec_twelve/precheck70/rounds3')
P70 = os.path.expanduser('~/workspace/dec_twelve/precheck70')
sys.path.insert(0, R3); sys.path.insert(0, P70); sys.path.insert(0, os.path.join(P70,'rr13'))
import harness as H
import hunt_lib as L
import pc_lib as P
import walk_one as W

spec = {"engine":"score","score":{"kind":"tab","chain":"board_tr","K":5,
        "variant":"ev","blend":{"with":"ssp10:15:pwin","w":0.5}},"sl":30.0,
        "name":"s191_c10"}
picks_prog, m_prog = W.walk_spec(spec)
print("programme picks:", len(picks_prog), "DISC", m_prog['DISC']['win_pct'],
      m_prog['DISC']['net'], "UNSEEN", m_prog['UNSEEN']['win_pct'], m_prog['UNSEEN']['net'])

tp_a, sl_a = P.resolve_geometry(spec)
NET, EX = H.outcomes_perrow(tp_a, sl_a)
DISC = L.DISC

# ---------- A: is the POK/NaN filter inert? ----------
score_fn, _ = P.build_score(spec, NET, tp_a, sl_a)
def walk_variant(use_filter):
    out = []
    for year in range(2020, 2026):
        open_until = {}
        for t in H.SLOT_TS:
            if int(H.YEAR[H.SLOTS[t][0]]) != year: continue
            idxs = H.SLOTS[t]
            if use_filter:
                idxs = idxs[H.POK[idxs] & ~np.isnan(NET[idxs])]
            idxs = np.array([i for i in idxs if open_until.get(H.SYM[i], -1) <= t], dtype=np.int64)
            if len(idxs) == 0: continue
            sc = np.asarray(score_fn(idxs, {"mem": {}, "T": t, "year": year}), dtype=float)
            i = int(idxs[int(np.argmax(sc))])
            out.append(i); open_until[H.SYM[i]] = int(EX[i])
    return out
a = walk_variant(True); b = walk_variant(False)
prog_rows = []
for year in range(2020,2026):
    pass
# programme pick rows: match by (T, sym, side)
key = {}
for i in range(H.N): key[(int(H.T[i]), str(H.SYM[i]), int(H.SIDE[i]))] = i
prog_idx = [key[(p['T'], p['sym'], p['side'])] for p in picks_prog]
print("walk(filter) == programme walk:", a == prog_idx, len(a))
print("walk(no filter) == programme walk:", b == prog_idx, "| nofilter picks:", len(b))
if b != prog_idx:
    sa, sb = set(a), set(b)
    print(" only-with-filter:", sorted(sa-sb)[:10]); print(" only-no-filter:", sorted(sb-sa)[:10])

# ---------- B: tuple-keyed tables ----------
side01 = ((H.SIDE + 1)//2).astype(int)
adj = np.where(H.SIDE > 0, H.POS, 1.0 - H.POS)
posq10 = P.POSQ10
# TRQ per row from pc_lib
trq = P.TRQ
def group_tuples(keys_list):
    """keys_list: list of per-row tuples -> dict key->(n, wins) over DISC non-NaN."""
    d = {}
    net = NET
    for i in np.where(DISC & ~np.isnan(net))[0]:
        k = keys_list[i]
        n, w = d.get(k, (0, 0.0))
        d[k] = (n+1, w + (1.0 if net[i] > 0 else 0.0))
    return d
keys_side = [(int(s),) for s in side01]
keys_ss   = [(int(H.SYMI[i]), int(side01[i])) for i in range(H.N)]
keys_trq  = [(int(H.SYMI[i]), int(side01[i]), int(trq[i])) for i in range(H.N)]
keys_posq = [(int(H.SYMI[i]), int(side01[i]), int(posq10[i])) for i in range(H.N)]
G = {"side": group_tuples(keys_side), "ss": group_tuples(keys_ss),
     "ss_trq": group_tuples(keys_trq), "ss_posq": group_tuples(keys_posq)}
g = NET[DISC]; g = g[~np.isnan(g)]
PW0 = float(np.mean(g > 0))
def shrink(levels, K):
    pw = np.full(H.N, PW0)
    for keys, kd in levels:
        out = np.empty(H.N)
        for i in range(H.N):
            n, w = kd.get(keys[i], (0, 0.0))
            out[i] = (w + K*pw[i]) / (n + K)
        pw = out
    return pw
pw_board = shrink([(keys_side, G["side"]), (keys_ss, G["ss"]), (keys_trq, G["ss_trq"])], 5.0)
pw_ssp   = shrink([(keys_side, G["side"]), (keys_ss, G["ss"]), (keys_posq, G["ss_posq"])], 15.0)
arr_board_ref = P.tab_array("board_tr", 5, "ev", NET, tp_a, sl_a)
arr_ssp_ref   = P.tab_array("ssp10", 15, "pwin", NET, tp_a, sl_a)
ev_mine = pw_board*tp_a - (1.0-pw_board)*sl_a
print("board ev array max abs diff:", float(np.max(np.abs(ev_mine - arr_board_ref))))
print("ssp10 pw array max abs diff:", float(np.max(np.abs(pw_ssp - arr_ssp_ref))))

# ---------- C: edges ----------
edges_posq = [float(x) for x in P._edges10]
bmom_by_slot = {}
for t in H.SLOT_TS:
    idxs = H.SLOTS[t]; lg = idxs[H.SIDE[idxs] > 0]
    bmom_by_slot[int(t)] = float(np.mean(P.col("ret16")[lg]))
disc_slots = [t for t in H.SLOT_TS if int(H.YEAR[H.SLOTS[t][0]]) in H.DISC_YEARS]
edges_trq = [float(x) for x in np.quantile([bmom_by_slot[t] for t in disc_slots], [0.2,0.4,0.6,0.8])]
print("posq edges:", edges_posq)
print("trq edges:", edges_trq, "| pc_lib TRQ check:", bool(np.array_equal(np.digitize([bmom_by_slot[int(t)] for t in H.T], edges_trq), trq)))

tables = {"pw0": PW0, "posq10_edges": edges_posq, "trq_edges": edges_trq,
          "groups": {name: {",".join(map(str,k)): [v[0], v[1]] for k, v in d.items()}
                     for name, d in G.items()}}
with open(os.path.expanduser('~/workspace/ss_fix/install_94u_20261204/tables_fitted.json'), 'w') as fh:
    json.dump(tables, fh)
print("tables written; group sizes:", {k: len(v) for k, v in G.items()})
json.dump([{"T": p["T"], "date": p["date"], "sym": p["sym"], "side": p["side"],
            "tp": p["tp"], "sl": p["sl"], "net": p["net"], "exit": p["exit"],
            "score": p["score"]} for p in picks_prog],
          open(os.path.expanduser('~/workspace/ss_fix/install_94u_20261204/programme_picks.json'), 'w'), indent=1)
print("programme picks saved:", len(picks_prog))
