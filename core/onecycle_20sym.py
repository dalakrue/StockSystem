#!/usr/bin/env python3
"""cycle_one20 -- ONE whole-year cycle, ONE check time, all 20 symbols,
all 12 months (Thet Oo Maung, 2026-12-28).

ONE single shared design (year_inc snapshot C427) scores all
20 symbols x BUY/SELL = 40 candidates at the ONE check time
17:30 Yangon (11:00 UTC), same every month January-December.
Entries 1 BUY + 1 SELL, reject 0% (always enter), dup3 +
correlation max 2, TP141 / SL47 / cap48h, RR 1:3.

LABELS (plainly):
- **Forward FAIL plainly**: pooled forward 48.43% win, +2,069.7 net
  (510 picks). PASS needs win>=65% AND net>=1,000; win fails.
- **Forward was SEEN in Loop1 reporting. NOT untouched proof.**
  In this build forward was measured only AFTER check-time/variant
  selection on DISC+SEL; tests/forward never fitted/mined/selected on.
- Scoring context (standardization mu/sd, ML ridge heads, lose-pattern
  bank) is per-month FIT-trained, exactly as the Loop1 engine
  (paired_b/run_b.py) scores the shared design. The DESIGN, check
  time, TP/SL/cap and entry rules are one and the same all year;
  only that FIT context differs by month. Stated plainly, not hidden.
- Exact score reproduction needs the sidecar
  cycle_one20_context.b64 / .npz (per-month lose-pattern banks).
  Without it pat_agree falls back to neutral 0.5 and scores are
  APPROXIMATE (flagged in the return value), never silently exact.
- Engine logit centering is over the evaluated batch; this module
  centers over the rows supplied. Supply a batch (n,40,61) to match
  engine batch scoring exactly; a single day (40,61) centers over
  that day's 40 candidates (the only point-in-time choice live).

App must supply: M5 bars per symbol, point-in-time, bars strictly
BEFORE the 17:30 Yangon check bar, >=600 bars, weekend bars excluded
(market bars only, as measured), all 20 symbols time-aligned.
Entry is at the check bar open. No Twelve credits are spent here.
APP INSTALL (user order 2026-12-28): cycle_one20 replaces the app
defaults for ALL 12 months (MONTH_SYSTEMS[1..12] = "cycle_one20",
routed by core/signal_mode.py to core/cycle_one20_best.py
panel_entries). Previous month defaults are kept in the repo, not
deleted (archive/CYCLE_ONE20_REPLACE_20261228.md); restore by
routing MONTH_SYSTEMS back. Forward FAIL / forward-seen labels
above stand unchanged. Exact pat-bank context ships as
core/cycle_one20_context.b64.part01-08 (base64, in 8 parts, of the exact
ONECYCLE_20SYM_1CHECK_context.npz; decode sha256 verified in
install_cycle_one20_20261228/REPLAY_PROOF.md), with a plain .npz
fallback if present beside the package json.
"""
import datetime
import json
import math
import os

SYMS = ("AUDCAD AUDCHF AUDJPY AUDNZD AUDUSD CHFJPY EURAUD EURCAD "
        "EURCHF EURGBP EURJPY EURNZD EURUSD GBPJPY GBPUSD NZDCAD "
        "NZDUSD USDCAD USDCHF USDJPY").split()
CHECK_TIME_YANGON = "17:30"
CHECK_HOUR_UTC = 11
TP, SL, CAP_BARS, CAP_HOURS = 141.0, 47.0, 576, 48
F = 61
_HERE = os.path.dirname(os.path.abspath(__file__))


def load_package(json_path=None, npz_path=None):
    """Load cycle_one20_package.json + exact pat-bank context.

    Context resolution (exact bytes only, never approximated here):
    explicit npz_path, else the .npz named by pkg["context_npz"]
    beside the json if present, else pkg["context_b64"] (default
    cycle_one20_context.b64) beside the json, base64-decoded and
    loaded via np.load(BytesIO). If no context is found _patbanks
    stays empty and score_candidates flags neutral_0.5_approx;
    the app adapter (core/cycle_one20_best.py) refuses to emit
    picks in that case rather than approximate.
    """
    json_path = json_path or os.path.join(_HERE, "cycle_one20_package.json")
    with open(json_path) as fh:
        pkg = json.load(fh)
    base = os.path.dirname(os.path.abspath(json_path))
    pkg["_patbanks"] = {}
    z = None
    cand_npz = npz_path or os.path.join(
        base, pkg.get("context_npz", "cycle_one20_context.npz"))
    if os.path.exists(cand_npz):
        import numpy as np
        z = np.load(cand_npz)
        pkg["_context_source"] = os.path.basename(cand_npz)
    else:
        b64_path = os.path.join(
            base, pkg.get("context_b64", "cycle_one20_context.b64"))
        part_paths = sorted(
            os.path.join(base, f) for f in os.listdir(base)
            if f.startswith(os.path.basename(b64_path) + ".part"))
        if os.path.exists(b64_path) or part_paths:
            import base64
            import io

            import numpy as np
            if os.path.exists(b64_path):
                with open(b64_path, "rb") as fh:
                    blob = fh.read()
            else:  # shipped in parts (push size limit), exact concat
                blob = b"".join(open(pp, "rb").read()
                                 for pp in part_paths)
            raw = base64.b64decode(blob)
            z = np.load(io.BytesIO(raw))
            pkg["_context_source"] = os.path.basename(b64_path)
            pkg["_context_sha256"] = __import__("hashlib").sha256(
                raw).hexdigest()
    if z is not None:
        for name in pkg["month_context"]:
            pkg["_patbanks"][name] = (z[f"patbank_{name}"],
                                      z[f"patbank_w_{name}"])
    return pkg


def _pip(sym):
    return 0.01 if sym.endswith("JPY") else 0.0001


def compute_feature_rows(bars_by_symbol, month, package):
    """feat61 standardized rows X (40,61): rows 0-19 BUY, 20-39 SELL,
    SYMS order inside each side. bars_by_symbol[sym] = dict with
    'o','h','l','c' sequences of M5 bars BEFORE the check bar
    (>=600, weekend excluded, aligned). month = 1..12 or month name.
    Reproduces paired_b/run_b.py Month feature construction exactly
    (point-in-time bars < check only)."""
    import numpy as np
    names = list(package["month_context"].keys())
    mname = names[month - 1] if isinstance(month, int) else month
    ctx = package["month_context"][mname]
    RF = np.zeros((20, 30), np.float64)
    IND = np.zeros((20, 28), np.float64)
    for yi, s in enumerate(SYMS):
        b = bars_by_symbol[s]
        o = np.asarray(b["o"], float)[-600:]
        h = np.asarray(b["h"], float)[-600:]
        l = np.asarray(b["l"], float)[-600:]
        c = np.asarray(b["c"], float)[-600:]
        if len(c) < 600:
            raise ValueError(f"{s}: need >=600 M5 bars before check, got {len(c)}")
        i = 600  # check bar index in engine terms; bars are [i-600:i]
        # pad front conceptually: engine slices c[i-576:i] etc. With
        # arrays of length 600 ending at i-1, slice [600-n:600] == c[i-n:i].
        def sl(x, a, bb):
            return x[600 + a:600 + bb]
        p = _pip(s)
        atr = np.mean(sl(h, -144, 0) - sl(l, -144, 0)) / p + 1e-9

        def ret(n):
            return (c[-1] - c[-1 - n]) / p / (atr * math.sqrt(n / 12))
        ma = np.mean(sl(c, -144, 0))
        sd = np.std(sl(c, -288, 0)) + 1e-12
        diffs = np.diff(sl(c, -15, 0))
        up = np.mean(np.maximum(diffs, 0))
        dn = np.mean(np.maximum(-diffs, 0)) + 1e-12
        rsi = 100 - 100 / (1 + up / dn)
        hi, lo = np.max(sl(h, -288, 0)), np.min(sl(l, -288, 0))
        rng = hi - lo + 1e-12
        volr = (np.mean(sl(h, -48, 0) - sl(l, -48, 0)) /
                (np.mean(sl(h, -288, 0) - sl(l, -288, 0)) + 1e-12))
        ext = max(0., (c[-1] - hi) / p / atr) - max(0., (lo - c[-1]) / p / atr)
        RF[yi] = [ret(12), ret(48), ret(144), ret(288), ret(576),
                  (c[-1] - ma) / p / atr / 4,
                  (c[-1] - np.mean(sl(c, -288, 0))) / sd, (rsi - 50) / 50,
                  ((c[-1] - lo) / rng - .5) * 2, volr - 1, ret(12) - ret(48),
                  ext, math.log10(atr + 1), ret(3), ret(5), ret(10), ret(9),
                  ret(15), ret(30), ret(36), ret(60), ret(1), ret(2), ret(4),
                  ret(6), ret(8), ret(20), ret(40), ret(80), ret(100)]
        cl = sl(c, -576, 0)
        def ema(x, n):
            w = np.exp(-np.arange(len(x) - 1, -1, -1) / (n / 2.))
            return float(np.sum(x * w) / np.sum(w))
        e12, e26 = ema(cl[-144:], 12), ema(cl[-288:], 26)
        e50, e200 = ema(cl[-288:], 50), ema(cl, 200)
        macd = (e12 - e26) / p / atr
        macd_slope = ((ema(cl[-156:-12], 12) - ema(cl[-300:-12], 26))
                      - (e12 - e26)) / p / atr
        hh96, ll96 = np.max(sl(h, -96, 0)), np.min(sl(l, -96, 0))
        rng96 = hh96 - ll96 + 1e-12
        stoch = ((c[-1] - ll96) / rng96 - .5) * 2
        hh14, ll14 = np.max(sl(h, -14, 0)), np.min(sl(l, -14, 0))
        stoch14 = ((c[-1] - ll14) / (hh14 - ll14 + 1e-12) - .5) * 2
        tp20 = (sl(h, -20, 0) + sl(l, -20, 0) + sl(c, -20, 0)) / 3
        cci = ((tp20[-1] - tp20.mean()) /
               (0.015 * np.mean(np.abs(tp20 - tp20.mean())) + 1e-12) / 100.)
        willr = ((hh14 - c[-1]) / (hh14 - ll14 + 1e-12) - .5) * -2
        upm = np.maximum(np.diff(sl(h, -15, 0)), 0)
        dnm = np.maximum(-np.diff(sl(l, -15, 0)), 0)
        di_diff = (upm.mean() - dnm.mean()) / (upm.mean() + dnm.mean() + 1e-12)
        bb_mid = np.mean(sl(c, -96, 0))
        bb_sd = np.std(sl(c, -96, 0)) + 1e-12
        bb_pct = ((c[-1] - (bb_mid - 2 * bb_sd)) / (4 * bb_sd) - .5) * 2
        bb_width = 4 * bb_sd / p / atr / 10.
        donch = ((c[-1] - ll96) / rng96 - .5) * 2
        donch288 = ((c[-1] - lo) / rng - .5) * 2
        roc24, roc96 = ret(24), ret(96)
        body = (c[-1] - o[-1]) / p / atr
        body_prev = (c[-2] - o[-2]) / p / atr
        uw = (h[-1] - max(o[-1], c[-1])) / p / atr
        lw = (min(o[-1], c[-1]) - l[-1]) / p / atr
        engulf = float(np.sign(body)) if (body * body_prev < 0 and
                                          abs(body) > abs(body_prev) * 1.1) else 0.
        doji = 1. - min(abs(body) * 3, 1.)
        hammer = lw - uw
        inside = float(h[-1] < h[-2] and l[-1] > l[-2]) * np.sign(body_prev)
        outside = float(h[-1] > h[-2] and l[-1] < l[-2]) * np.sign(body)
        soldiers = float(np.sum(np.sign(np.diff(sl(c, -4, 0))))) / 3.
        consec = 0
        for k in range(1, 9):
            if (np.sign(c[-k] - c[-k - 1]) == np.sign(c[-1] - c[-2])
                    and c[-1] != c[-2]):
                consec += np.sign(c[-1] - c[-2])
            else:
                break
        eff = (abs(c[-1] - c[-145]) /
               (np.sum(np.abs(np.diff(sl(c, -145, 0)))) + 1e-12)
               * np.sign(c[-1] - c[-145]))
        squeeze = np.std(sl(c, -48, 0)) / (np.std(sl(c, -288, 0)) + 1e-12) - 1.
        pivot = (np.max(sl(h, -288, -144)) + np.min(sl(l, -288, -144))
                 + c[-145]) / 3
        piv_dist = (c[-1] - pivot) / p / atr / 4.
        sr_dist = ((hi - c[-1]) - (c[-1] - lo)) / p / atr / 10.
        IND[yi] = [macd, macd_slope, (e50 - e200) / p / atr / 4.,
                   (c[-1] - e200) / p / atr / 4., stoch, stoch14, cci, willr,
                   di_diff, bb_pct, bb_width, donch, donch288, roc24, roc96,
                   body, uw - lw, engulf, doji, hammer, inside, outside,
                   soldiers, consec / 4., eff, squeeze, piv_dist, sr_dist]
    basket = np.zeros(20)
    for yi, s in enumerate(SYMS):
        vals = []
        for yj, t in enumerate(SYMS):
            if t[:3] == s[:3]:
                vals.append(RF[yj, 2])
            elif t[3:] == s[:3]:
                vals.append(-RF[yj, 2])
            if t[3:] == s[3:]:
                vals.append(-RF[yj, 2])
            elif t[:3] == s[3:]:
                vals.append(RF[yj, 2])
        basket[yi] = np.mean(vals)
    X = np.zeros((40, F))
    for di, d in enumerate((1, -1)):
        r, b = RF, basket
        feats = [r[:, 0] * d, r[:, 1] * d, r[:, 2] * d, r[:, 3] * d,
                 r[:, 4] * d, r[:, 5] * d, -r[:, 6] * d, -r[:, 7] * d,
                 -r[:, 8] * d, r[:, 9], r[:, 10] * d, b * d, (r[:, 2] - b) * d,
                 -np.abs(r[:, 6]), -np.maximum(r[:, 11] * d, 0), r[:, 12],
                 r[:, 13] * d, r[:, 14] * d, r[:, 15] * d, r[:, 16] * d,
                 r[:, 17] * d, r[:, 18] * d, r[:, 19] * d, r[:, 20] * d,
                 r[:, 21] * d, r[:, 22] * d, r[:, 23] * d, r[:, 24] * d,
                 r[:, 25] * d, r[:, 26] * d, r[:, 27] * d, r[:, 28] * d,
                 r[:, 29] * d]
        ind = IND.copy()
        ind[:, [10, 18, 25]] = np.abs(ind[:, [10, 18, 25]])
        feats = feats + [ind[:, j] * (1 if j in (10, 18, 25) else d)
                         for j in range(28)]
        X[di * 20:(di + 1) * 20, :] = np.stack(feats, axis=1)
    mu = np.asarray(ctx["mu"], float)
    sd = np.asarray(ctx["sd"], float)
    return np.clip(((X - mu) / sd).astype(np.float32), -6, 6)


def _sigmoid(x):
    import numpy as np
    return 1 / (1 + np.exp(-np.clip(x, -30, 30)))


def score_candidates(X, month, package, pat_agree=None):
    """Score standardized feat61 rows. X (40,61) one check, or
    (n,40,61) batch (engine batch centering). Returns dict with
    'candidates' (list per check of 40 dicts: symbol, direction,
    score, p_tp, p_sl, p_cap_pos, expnet) and 'pat_agree_source'
    ('bank' exact / 'supplied' / 'neutral_0.5_approx').
    Reproduces Month.prob_components + Month.scores (non-Chan)."""
    import numpy as np
    names = list(package["month_context"].keys())
    mname = names[month - 1] if isinstance(month, int) else month
    ctx = package["month_context"][mname]
    P = package["design"]
    X = np.asarray(X, float)
    single = (X.ndim == 2)
    if single:
        X = X[None, :, :]
    n = X.shape[0]
    W = np.asarray(ctx["head_w"], float)          # (61,3) TP/SL/net heads
    ymu = np.asarray(ctx["head_ymu"], float)      # (3,)
    h = X.reshape(-1, F) @ W + ymu
    h = h.reshape(n, 40, 3)
    a_tp, a_sl = ctx["cal"]
    cs = float(P["cal"])
    logit_tp = a_tp + cs * (h[:, :, 0] - h[:, :, 0].mean())
    logit_sl = a_sl + cs * (h[:, :, 1] - h[:, :, 1].mean())
    pat_a = float(P.get("pat_a") or 0.)
    if pat_a and P.get("pat") is not None:
        ps = np.tanh((X.reshape(-1, F) @ np.asarray(P["pat"], float))
                     .reshape(n, 40) / 3.)
        logit_tp = logit_tp + pat_a * ps
        logit_sl = logit_sl - 0.7 * pat_a * ps
    if pat_agree is not None:
        agree = np.asarray(pat_agree, float).reshape(n, 40)
        source = "supplied"
    elif package.get("_patbanks", {}).get(mname) is not None:
        bank, bw = package["_patbanks"][mname]
        agree = np.zeros((n * 40,))
        Xf = X.reshape(-1, F)
        for a in range(0, len(bank), 500):
            sim = Xf @ np.asarray(bank[a:a + 500], float).T
            agree += np.einsum("np,p->n", (np.tanh(sim / 2.) + 1) / 2,
                               np.asarray(bw[a:a + 500], float))
        agree = agree.reshape(n, 40)
        source = "bank"
    else:
        agree = np.full((n, 40), 0.5)
        source = "neutral_0.5_approx"
    logit_tp = logit_tp - (agree - 0.5) * 2.
    logit_sl = logit_sl + 0.7 * (agree - 0.5) * 2.
    fsel = np.asarray(P.get("fsel", [1.] * F), float)
    vec = np.asarray(P["w"], float) * fsel
    nrm = np.linalg.norm(vec)
    if nrm > 0:
        fs = np.tanh((X.reshape(-1, F) @ (vec / nrm)).reshape(n, 40))
        logit_tp = logit_tp + 0.8 * fs
        logit_sl = logit_sl - 0.8 * fs
    symf = np.asarray(P.get("symf", [[0., 0.]] * 20), float)
    if symf.shape == (20, 2) and np.any(symf):
        sf = np.concatenate([symf[:, 0], symf[:, 1]])[None, :]
        logit_tp = logit_tp + sf
        logit_sl = logit_sl - 0.7 * sf
    p_tp, p_sl = _sigmoid(logit_tp), _sigmoid(logit_sl)
    p_cap = np.clip(1 - p_tp - p_sl, 0.02, 0.98)
    tot = p_tp + p_sl + p_cap
    p_tp, p_sl, p_cap = p_tp / tot, p_sl / tot, p_cap / tot
    cap_net = np.clip(h[:, :, 2] * TP, -TP / 3., TP)
    p_cap_pos = p_cap * _sigmoid(cap_net / (0.25 * TP))
    p_hold = 1 - p_sl
    expnet = p_tp * TP - p_sl * (TP / 3.) + p_cap * cap_net

    def logit(p):
        p = np.clip(p, 1e-4, 1 - 1e-4)
        return np.log(p / (1 - p))
    coef = P["coef"]
    sc = (-(1.5 + coef[1]) * logit(p_sl) - coef[3] * p_sl * 3
          + 0.5 * coef[0] * logit_tp + 0.5 * coef[2] * expnet / 50.
          + 0.6 * logit(p_cap_pos) + 1.2 * logit(p_hold)
          + 0.5 * logit(p_tp + p_cap_pos))
    out = []
    for k in range(n):
        cands = []
        for c in range(40):
            cands.append(dict(symbol=SYMS[c % 20],
                              direction="SELL" if c >= 20 else "BUY",
                              score=float(sc[k, c]), p_tp=float(p_tp[k, c]),
                              p_sl=float(p_sl[k, c]),
                              p_cap_pos=float(p_cap_pos[k, c]),
                              expnet=float(expnet[k, c]),
                              tp=TP, sl=SL, cap_hours=CAP_HOURS,
                              check_time_yangon=CHECK_TIME_YANGON))
        out.append(cands)
    return dict(candidates=out[0] if single else out,
                pat_agree_source=source)


def select_entries(candidates, history=(), date=None):
    """1 BUY + 1 SELL, reject 0% (always enter), dup3 + correlation
    max 2 (same-direction sharing a currency, trailing 3 days),
    engine exact_walk order/fallback. candidates: 40 dicts with
    symbol/direction/score. history: dicts symbol/direction plus
    'date' (ISO) or 'days_ago'. date: ISO date of this check
    (default today). Returns [BUY, SELL] candidate dicts."""
    if date is None:
        d_ord = datetime.date.today().toordinal()
    elif isinstance(date, datetime.date):
        d_ord = date.toordinal()
    else:
        d_ord = datetime.date.fromisoformat(str(date)).toordinal()
    hist = []
    for hh in history or ():
        if "days_ago" in hh:
            ago = int(hh["days_ago"])
        else:
            hd = hh["date"]
            if not isinstance(hd, datetime.date):
                hd = datetime.date.fromisoformat(str(hd))
            ago = d_ord - hd.toordinal()
        hist.append((ago, hh["symbol"],
                     1 if hh["direction"] == "SELL" else 0))
    order = sorted(candidates, key=lambda c: -c["score"])
    picks = {}
    sides = sorted((0, 1), key=lambda d: -max(
        c["score"] for c in candidates
        if (c["direction"] == "SELL") == bool(d)))
    for direc in sides:
        chosen = None
        for cand in order:
            if (cand["direction"] == "SELL") != bool(direc):
                continue
            sym = cand["symbol"]
            if any(ago <= 3 and hs == sym and hd == direc
                   for ago, hs, hd in hist):
                continue
            ccys = {sym[:3], sym[3:]}
            if sum(1 for ago, hs, hd in hist
                   if ago <= 3 and hd == direc
                   and ccys & {hs[:3], hs[3:]}) >= 2:
                continue
            chosen = cand
            break
        if chosen is None:  # dup3/correlation blocked all: still enter
            chosen = next(c for c in order
                          if (c["direction"] == "SELL") == bool(direc))
        picks[direc] = chosen
        hist.append((0, chosen["symbol"], direc))
    return [picks[0], picks[1]]
