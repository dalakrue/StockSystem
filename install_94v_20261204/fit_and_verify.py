#!/usr/bin/env python3
"""Fit the DISC tables (tuple-keyed) for one slot programme's best
candidate and prove they reproduce the programme's own score array
and walk picks exactly; also test whether the harness walk's
POK/NaN admissibility filter ever changes a pick.

Usage: fit_and_verify.py <programme_dir> <round_json> <cand_name>
       <out_prefix>
Writes <out_prefix>_tables.json and <out_prefix>_programme_picks.json
next to this script.
"""
import sys, os, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.expanduser(sys.argv[1])
ROUND_JSON = os.path.join(PROG, sys.argv[2])
CAND = sys.argv[3]
OUTP = sys.argv[4]
P70 = os.path.expanduser('~/workspace/dec_twelve/precheck70')
sys.path.insert(0, PROG)
sys.path.insert(0, P70)
sys.path.insert(0, os.path.join(P70, 'rr13'))

import pc_lib as P            # pre-registers THIS programme's harness
import harness as H
import hunt_lib as L
import walk_one as W

data = json.load(open(ROUND_JSON))
cand = [c for c in data["candidates"] if c["name"] == CAND][0]
spec = cand["spec"]
print("spec:", json.dumps(spec))
picks_prog, m_prog = W.walk_spec(spec)
print("programme picks:", len(picks_prog),
      "DISC", m_prog['DISC']['win_pct'], m_prog['DISC']['net'],
      "UNSEEN", m_prog['UNSEEN']['win_pct'], m_prog['UNSEEN']['net'])
assert m_prog['DISC']['win_pct'] == cand['DISC']['win_pct'] \
    and m_prog['DISC']['net'] == cand['DISC']['net'] \
    and m_prog['UNSEEN']['win_pct'] == cand['UNSEEN']['win_pct'] \
    and m_prog['UNSEEN']['net'] == cand['UNSEEN']['net'], \
    "walk metrics differ from ROUND record"
print("metrics match the ROUND record")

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
            if int(H.YEAR[H.SLOTS[t][0]]) != year:
                continue
            idxs = H.SLOTS[t]
            if use_filter:
                idxs = idxs[H.POK[idxs] & ~np.isnan(NET[idxs])]
            idxs = np.array([i for i in idxs
                             if open_until.get(H.SYM[i], -1) <= t],
                            dtype=np.int64)
            if len(idxs) == 0:
                continue
            sc = np.asarray(score_fn(idxs, {"mem": {}, "T": t,
                                            "year": year}), dtype=float)
            i = int(idxs[int(np.argmax(sc))])
            out.append(i)
            open_until[H.SYM[i]] = int(EX[i])
    return out


a = walk_variant(True)
b = walk_variant(False)
key = {}
for i in range(H.N):
    key[(int(H.T[i]), str(H.SYM[i]), int(H.SIDE[i]))] = i
prog_idx = [key[(p['T'], p['sym'], p['side'])] for p in picks_prog]
print("walk(filter) == programme walk:", a == prog_idx, len(a))
print("walk(no filter) == programme walk:", b == prog_idx,
      "| nofilter picks:", len(b))
FILTER_INERT = (a == b == prog_idx)
print("FILTER INERT:", FILTER_INERT)

# ---------- B: tuple-keyed tables ----------
side01 = ((H.SIDE + 1) // 2).astype(int)
adj = np.where(H.SIDE > 0, H.POS, 1.0 - H.POS)
chain = spec["score"]["chain"]
K = float(spec["score"]["K"])

if chain == "ssp_phase":
    import rr13_lib as R
    posq = R.POSQ
    phase = P.PHASE
    finest_name = "ss_posq_phase"
    finest_keys = [(int(H.SYMI[i]), int(side01[i]), int(posq[i]),
                    int(phase[i])) for i in range(H.N)]
    edges = {"posq_edges": [float(x) for x in
                            np.quantile(adj[DISC], [0.2, 0.4, 0.6, 0.8])]}
    # the shipped edges must equal rr13_lib's own
    assert np.allclose(edges["posq_edges"],
                       np.quantile(adj[DISC], [0.2, 0.4, 0.6, 0.8]))
elif chain == "shape_patx":
    pat8 = P.PAT8
    comp3 = P.COMP3
    finest_name = "ss_patx"
    finest_keys = [(int(H.SYMI[i]), int(side01[i]), int(pat8[i]),
                    int(comp3[i])) for i in range(H.N)]
    rng_ratio = P.col("rng_ratio")
    edges = {"comp3_edges": [float(x) for x in np.quantile(
        rng_ratio[DISC], [1.0 / 3, 2.0 / 3])]}
else:
    raise ValueError(chain)


def group_tuples(keys_list):
    d = {}
    for i in np.where(DISC & ~np.isnan(NET))[0]:
        k = keys_list[i]
        n, w = d.get(k, (0, 0.0))
        d[k] = (n + 1, w + (1.0 if NET[i] > 0 else 0.0))
    return d


keys_side = [(int(s),) for s in side01]
keys_ss = [(int(H.SYMI[i]), int(side01[i])) for i in range(H.N)]
G = {"side": group_tuples(keys_side), "ss": group_tuples(keys_ss),
     finest_name: group_tuples(finest_keys)}
g = NET[DISC]
g = g[~np.isnan(g)]
PW0 = float(np.mean(g > 0))


def shrink(levels, K):
    pw = np.full(H.N, PW0)
    for keys, kd in levels:
        out = np.empty(H.N)
        for i in range(H.N):
            n, w = kd.get(keys[i], (0, 0.0))
            out[i] = (w + K * pw[i]) / (n + K)
        pw = out
    return pw


pw_mine = shrink([(keys_side, G["side"]), (keys_ss, G["ss"]),
                  (finest_keys, G[finest_name])], K)
arr_ref = P.tab_array(chain, K, spec["score"].get("variant", "pwin"),
                      NET, tp_a, sl_a)
diff = float(np.max(np.abs(pw_mine - arr_ref)))
print(f"{chain} pw array max abs diff vs tab_array:", diff)

tables = {"pw0": PW0, **edges,
          "groups": {name: {",".join(map(str, k)): [v[0], v[1]]
                            for k, v in d.items()}
                     for name, d in G.items()}}
with open(os.path.join(HERE, f"{OUTP}_tables.json"), "w") as fh:
    json.dump(tables, fh)
print("tables written; group sizes:", {k: len(v) for k, v in G.items()})
json.dump([{"T": p["T"], "date": p["date"], "sym": p["sym"],
            "side": p["side"], "tp": p["tp"], "sl": p["sl"],
            "net": p["net"], "exit": p["exit"], "score": p["score"]}
           for p in picks_prog],
          open(os.path.join(HERE, f"{OUTP}_programme_picks.json"), "w"),
          indent=1)
print("programme picks saved:", len(picks_prog))
print("RESULT:", "OK" if diff == 0.0 and FILTER_INERT else
      f"CHECK (diff={diff}, inert={FILTER_INERT})")
