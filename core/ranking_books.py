#!/usr/bin/env python3
"""Ranking books for the Dec score system (cycle94t, live in the app).

The score engine is the CORE engine (Liam, Dec 3, 2026): score all 56
(symbol, direction) candidates at every slot, the best-scoring enters,
NO threshold, NO entry-condition function, every slot produces an entry,
NO fill. This module builds the three ranking books the score needs and
the dynamic all-12-months memory terms of the deployed S3A variant
(Round 66: score = 0.5 * strength + 0.3 * dyn_mem_wr + 0.2 * dyn_exp_norm,
hl = 75d). It contains NO entry condition, NO threshold and NO trade
execution — it only ranks candidates and scores memory.

BOOKS (deterministic causal rankings from prior DELIVERED picks + a
momentum tie-break from M5 bars; every book uses ONLY picks strictly
before the slot date — nothing after the slot date, no peeking):
  CJ4 (Round 24): per-combo score = decay_net75 / decay_count75 ** 0.30,
    decay_net75   = sum of prior picks' net x 0.5 ** (days / 75),
    decay_count75 = sum of 0.5 ** (days / 75),
    over prior Dec delivered picks, same (symbol, direction). None when
    the combo has no prior delivered pick. Order: valued combos by
    (CJ4 desc, mom desc), stable; unvalued after, by mom. If NO combo is
    valued, the whole list is mom-ordered — and CJ4 has NO pick at that
    slot (book_ranks reports cj4 = None there, strength contribution 0).
  DR4 (Round 32): rank-sum ordering where A = decay_net75 of prior picks
    of the BASE currency (same direction, same ISO week) and B =
    decay_net75 of prior picks of the QUOTE currency (same direction,
    same ISO week). Rank by (rankA + rankB, -mom); combos missing A or B
    rank after, by mom. If NO combo has both A and B, the whole list is
    mom-ordered and DR4 has no pick (rank None).
  BA8 (Round 26): rank-sum ordering where A = decay_score75 (decayed
    win-count: sum of 0.5 ** (days / 75) over winning picks) of prior
    picks of the same (symbol, direction) and B = decay_net75 of the
    same (symbol, direction). Same rank-sum rule as DR4.

  mom = ret12 x sgn, ret12 = closes[idx-2] / closes[idx-14] - 1,
  sgn = +1 for BUY, -1 for SELL. Ranks are 0-based inside the rank-sum
  (ties keep candidate order — stable sort, same as the round scripts);
  book_ranks reports 1-based positions in the full ordering.

  strength_from_ranks: DR4/BA8 top-1 1.0, top-2 0.66, top-3 0.33, else 0;
  CJ4 top-1 1.0, top-2 0.5, else 0; strength = mean of the three,
  rounded to 4 decimals (Round 66 convention). A book with no pick
  contributes 0.

DYNAMIC MEMORY TERMS (S3A, Round 66): decayed (symbol, direction)
win-rate / expectancy over ALL 12 months' delivered picks strictly
before the slot date, hl = 75d. Fallback 0.5 if the decayed weight
sum < 1.0. Expectancy = decayed net / decayed weight, clipped to
[-30, +30], mapped to (exp + 30) / 60. Both rounded to 4 decimals
(Round 66 convention).

PER-DIRECTION TERM (S25C, Round 109): dyn_dir_wr / dyn_dir_term pool
the SAME all-12 pool by DIRECTION across all symbols (not by
(symbol, direction)): decayed win-rate of that direction strictly
before the slot date, hl = 75d, same decay primitives and the same
< 1.0 weight fallback. dyn_dir_term = round(0.20 * (2 * wr - 1), 4),
or 0.0 on fallback (S15B term, graded Round 99). This is the ONLY
addition in this module versus the S3A version: the books, the dyn
pair terms, the loaders and the settlement path are unchanged.

DATA (stored files only — this module never calls any API):
  data/dec_precheck_memory.json — 121 Dec delivered picks, 2020-12-01
    to 2025-12-26 (DISC 83 / AUDIT 38), compacted from the R4 file.
  data/all12_memory.json — 1,509 settled picks over all 12 months,
    2020-04-08 to 2025-11-26 (DISC 957 / AUDIT 552, 587 wins, 56 pairs),
    built from the 80 mode-CHECK files in StockSystem data/twelve_memory/
    (fill.picks, net not None; year 2026 excluded — 2026 data is never
    used in research). Dec's own history contributes only 3 picks to
    this pool, so the dyn terms are effectively cross-month memory for
    Dec slots (Round 66 finding, kept, not hidden).

STALENESS (P3 — settlement, minimal path in this module):
  The stored books go stale without settlement: at Dec 3, 2026 the
  newest stored Dec pick (2025-12-26) weighs 0.5 ** (342 / 75) = 0.042,
  and the newest all-12 pick (2025-11-26) weighs 0.032. The minimal
  append path is append_settled_pick(): when one of the app's own new
  picks settles (TP/SL hit), the app appends it as one JSON line to
  data/settled_picks_live.jsonl; both loaders merge the appended picks
  (dedup by (date, symbol, direction), appended wins) so the books
  start learning from live settlements without any change to the live
  trading path. Until the app wires that call in, the books run on
  stored memory only and this staleness note applies.

REPO-READY: no hard-coded paths (data_dir defaults to data/ next to
this module's parent dir), no imports of modules outside the repo,
pure standard library (datetime / json / math / pathlib).

Verified Dec 3, 2026 (see ../tests/verify_books.py): the books
reproduce the stored Round 61 CJ4 top-1/top-2 and Round 62 DR4/BA8
top-1/top-2/top-3 dumps, and the Round 66 S3A winners, on all 349
Dec slots (310 stored + 39 kept, from stored M5).
"""
import datetime
import json
import math
import os
from pathlib import Path

# ---------------------------------------------------------------------------
# Universe (28 symbols, NO XAUUSD — Liam correction Dec 1, 2026)
# ---------------------------------------------------------------------------
SYMS = ["AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD", "CHFJPY",
        "EURAUD", "EURCAD", "EURCHF", "EURGBP", "EURJPY", "EURNZD",
        "EURUSD", "GBPJPY", "GBPUSD", "NZDCAD", "NZDUSD", "USDCAD",
        "USDCHF", "USDJPY", "CADCHF", "CADJPY", "GBPAUD", "GBPCAD",
        "GBPCHF", "GBPNZD", "NZDCHF", "NZDJPY"]
DIRS = ("BUY", "SELL")
# Canonical candidate order: symbol-major, BUY then SELL per symbol —
# the same order as the stored Round 10 raw dump (stable-sort ties keep
# this order, exactly as in the round scripts).
CANDS = [(s, d) for s in SYMS for d in DIRS]

HL = 75.0            # decay half-life in days (all books + dyn terms)
CJ4_COUNT_EXP = 0.30  # CJ4 denominator exponent (Round 24)
DYN_FALLBACK_WEIGHT = 1.0  # dyn terms fall back to 0.5 below this weight
EXP_CLIP = 30.0      # dyn expectancy clip bound, mapped (exp+30)/60

DEC_MEMORY_FILE = "dec_precheck_memory.json"
ALL12_MEMORY_FILE = "all12_memory.json"
SETTLED_LIVE_FILE = "settled_picks_live.jsonl"


# ---------------------------------------------------------------------------
# Paths / loading
# ---------------------------------------------------------------------------
def default_data_dir():
    """data/ next to this module's parent dir (core/ -> repo root / data/).

    When installed in the app repo as core/ranking_books.py this resolves
    to <repo>/data/. No hard-coded paths anywhere in this module.
    """
    return Path(__file__).resolve().parent.parent / "data"


def _resolve_data_dir(data_dir=None):
    return Path(data_dir) if data_dir is not None else default_data_dir()


def _as_date(value):
    """Normalize a date / datetime / ISO string to a datetime.date."""
    if isinstance(value, datetime.datetime):
        return value.date()
    if isinstance(value, datetime.date):
        return value
    if isinstance(value, str):
        return datetime.date.fromisoformat(value[:10])
    raise TypeError(f"cannot interpret as a date: {value!r}")


def _pick_date(pick):
    return _as_date(pick["date"])


def _pick_iso_week(pick):
    """ISO week of a pick: stored field if present, else from its date."""
    if pick.get("iso_week") is not None:
        return int(pick["iso_week"])
    return _pick_date(pick).isocalendar()[1]


def _load_json_picks(path):
    with open(path, "r", encoding="utf-8") as fh:
        doc = json.load(fh)
    if isinstance(doc, dict):
        return doc["picks"]
    return doc


def load_settled_live(data_dir=None):
    """Appended settled picks (P3), in file order. [] if none yet."""
    path = _resolve_data_dir(data_dir) / SETTLED_LIVE_FILE
    if not path.exists():
        return []
    out = []
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def _merge_appended(stored, appended):
    """Merge stored + appended picks.

    Stored rows are kept VERBATIM, in order — the all-12 pool
    legitimately contains 19 duplicate (date, symbol, direction) keys
    (two picks the same day, or the same pick in two files), and the
    decay sums count every row (Round 66's pool is a plain 1,509-row
    list). Only APPENDED rows dedup: an appended pick replaces every
    stored row with its (date, symbol, direction) key, and among
    appended rows the later line wins. Appended picks are new live
    settlements (2026 dates), so in practice they never collide with
    stored 2020-2025 rows.
    """
    if not appended:
        return list(stored)
    app_by_key = {}
    for p in appended:
        app_by_key[(_as_date(p["date"]).isoformat(), p["symbol"], p["direction"])] = p
    out = [p for p in stored
           if (_as_date(p["date"]).isoformat(), p["symbol"], p["direction"]) not in app_by_key]
    out.extend(app_by_key.values())
    out.sort(key=lambda p: (_as_date(p["date"]).isoformat(), p["symbol"], p["direction"]))
    return out


def load_dec_memory(data_dir=None):
    """121 Dec delivered picks (2020-2025) + any appended settled picks.

    Returns list[dict] with date (ISO str), symbol, direction, net (float),
    iso_week (int), era (str). Sorted by (date, symbol, direction).
    """
    ddir = _resolve_data_dir(data_dir)
    stored = _load_json_picks(ddir / DEC_MEMORY_FILE)
    norm = []
    for p in stored:
        norm.append({"date": _as_date(p["date"]).isoformat(),
                     "symbol": p["symbol"], "direction": p["direction"],
                     "net": float(p["net"]), "iso_week": int(_pick_iso_week(p)),
                     "era": p.get("era", "")})
    merged = _merge_appended(norm, load_settled_live(ddir))
    out = []
    for p in merged:
        out.append({"date": _as_date(p["date"]).isoformat(),
                    "symbol": p["symbol"], "direction": p["direction"],
                    "net": float(p["net"]), "iso_week": int(_pick_iso_week(p)),
                    "era": p.get("era", "")})
    return out


def load_all12_memory(data_dir=None):
    """1,509 settled picks over all 12 months (2020-2025) + appended picks.

    Returns list[dict] with date (ISO str), symbol, direction, net (float),
    era (str), outcome ("WIN"/"LOSS"). Sorted by (date, symbol, direction).
    """
    ddir = _resolve_data_dir(data_dir)
    stored = _load_json_picks(ddir / ALL12_MEMORY_FILE)
    norm = []
    for p in stored:
        net = float(p["net"])
        norm.append({"date": _as_date(p["date"]).isoformat(),
                     "symbol": p["symbol"], "direction": p["direction"],
                     "net": net, "era": p.get("era", ""),
                     "outcome": p.get("outcome") or ("WIN" if net > 0 else "LOSS")})
    merged = _merge_appended(norm, load_settled_live(ddir))
    out = []
    for p in merged:
        net = float(p["net"])
        out.append({"date": _as_date(p["date"]).isoformat(),
                    "symbol": p["symbol"], "direction": p["direction"],
                    "net": net, "era": p.get("era", ""),
                    "outcome": p.get("outcome") or ("WIN" if net > 0 else "LOSS")})
    return out


# ---------------------------------------------------------------------------
# Settlement append path (P3, minimal — see module docstring)
# ---------------------------------------------------------------------------
def append_settled_pick(pick, data_dir=None):
    """Append ONE settled pick of the app's own to the live settlement log.

    pick: dict with date (ISO str / date / datetime), symbol, direction
    ("BUY"/"SELL") and net (float, not None). iso_week is derived from
    the date when absent. The record is appended as one JSON line to
    data/settled_picks_live.jsonl; both loaders merge it on the next
    load (dedup by (date, symbol, direction), appended wins).

    This is the ONLY write this module ever does, and it touches no
    live trading path — the app calls it when a pick settles (TP/SL
    hit). Returns the stored record.
    """
    if not isinstance(pick, dict):
        raise TypeError("pick must be a dict")
    for field in ("date", "symbol", "direction", "net"):
        if pick.get(field) is None:
            raise ValueError(f"settled pick is missing {field!r}: {pick!r}")
    if pick["symbol"] not in SYMS:
        raise ValueError(f"unknown symbol {pick['symbol']!r} (28-symbol universe, no XAUUSD)")
    if pick["direction"] not in DIRS:
        raise ValueError(f"direction must be BUY or SELL, got {pick['direction']!r}")
    rec = {"date": _as_date(pick["date"]).isoformat(),
           "symbol": pick["symbol"], "direction": pick["direction"],
           "net": float(pick["net"]),
           "iso_week": int(_pick_iso_week(pick)),
           "era": pick.get("era", "LIVE"),
           "settled_at": datetime.datetime.now(datetime.timezone.utc).isoformat()}
    ddir = _resolve_data_dir(data_dir)
    ddir.mkdir(parents=True, exist_ok=True)
    with open(ddir / SETTLED_LIVE_FILE, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")
    return rec


# ---------------------------------------------------------------------------
# Decay primitives (causal: only picks strictly before slot_date)
# ---------------------------------------------------------------------------
def decay_weight(days, hl=HL):
    """0.5 ** (days / hl). days >= 0; hl = 75 by default."""
    return 0.5 ** (days / hl)


def _prior(picks, slot_date):
    """(date, symbol, direction, net, iso_week) tuples for picks strictly
    before slot_date. Parsing happens once per call, not per candidate."""
    sd = _as_date(slot_date)
    out = []
    for p in picks:
        d = _pick_date(p)
        if d < sd:
            out.append((d, p["symbol"], p["direction"], float(p["net"]),
                        _pick_iso_week(p)))
    return out, sd


def decay_net75(picks, slot_date, key_fn, hl=HL):
    """Sum of prior picks' net x decay_weight(days), picks selected by
    key_fn(pick) and strictly before slot_date. (Round 26/52 decay_net.)"""
    prior, sd = _prior(picks, slot_date)
    tot = 0.0
    for (d, sym, direction, net, _iw) in prior:
        probe = {"date": d.isoformat(), "symbol": sym, "direction": direction,
                 "net": net}
        if key_fn(probe):
            tot += net * decay_weight((sd - d).days, hl)
    return tot


def decay_count75(picks, slot_date, key_fn, hl=HL):
    """Sum of decay_weight(days) over prior picks selected by key_fn."""
    prior, sd = _prior(picks, slot_date)
    tot = 0.0
    for (d, sym, direction, net, _iw) in prior:
        probe = {"date": d.isoformat(), "symbol": sym, "direction": direction,
                 "net": net}
        if key_fn(probe):
            tot += decay_weight((sd - d).days, hl)
    return tot


def decay_score75(picks, slot_date, key_fn, hl=HL):
    """Decayed win-count: sum of decay_weight(days) over prior WINNING
    picks (net > 0) selected by key_fn. (Round 26 decay_score.)"""
    prior, sd = _prior(picks, slot_date)
    tot = 0.0
    for (d, sym, direction, net, _iw) in prior:
        probe = {"date": d.isoformat(), "symbol": sym, "direction": direction,
                 "net": net}
        if net > 0 and key_fn(probe):
            tot += decay_weight((sd - d).days, hl)
    return tot


# ---------------------------------------------------------------------------
# Momentum (tie-break, from M5 closes)
# ---------------------------------------------------------------------------
def mom_ret12(closes, idx):
    """ret12 = closes[idx-2] / closes[idx-14] - 1. (Round 24 definition:
    the last closed 15-min candle's ret12 uses cl[idx-2] over cl[idx-14].)"""
    if idx < 14:
        raise ValueError(f"mom_ret12 needs idx >= 14, got {idx}")
    return float(closes[idx - 2]) / float(closes[idx - 14]) - 1.0


def mom_for(sym, direction, closes_by_sym, idx):
    """ret12 x sgn for one candidate: +1 for BUY, -1 for SELL."""
    if direction not in DIRS:
        raise ValueError(f"direction must be BUY or SELL, got {direction!r}")
    sgn = 1 if direction == "BUY" else -1
    return mom_ret12(closes_by_sym[sym], idx) * sgn


# ---------------------------------------------------------------------------
# Book orderings
# ---------------------------------------------------------------------------
def _mom_of(mom, sym, direction):
    try:
        return float(mom[(sym, direction)])
    except KeyError:
        raise ValueError(f"mom is missing candidate {(sym, direction)}") from None


def _cj4_scores(cands, picks, slot_date):
    """{(sym, dir): score | None} — None when the combo has no prior picks."""
    prior, sd = _prior(picks, slot_date)
    by_pair = {}
    for (d, sym, direction, net, _iw) in prior:
        by_pair.setdefault((sym, direction), []).append((d, net))
    out = {}
    for (sym, direction) in cands:
        lst = by_pair.get((sym, direction))
        if not lst:
            out[(sym, direction)] = None
            continue
        dn = sum(net * decay_weight((sd - d).days) for (d, net) in lst)
        dc = sum(decay_weight((sd - d).days) for (d, _net) in lst)
        out[(sym, direction)] = dn / (dc ** CJ4_COUNT_EXP) if dc else None
    return out


def cj4_order(cands, picks, slot_date, mom):
    """Full CJ4 ordering of the candidates at one slot, best first.

    Valued combos (CJ4 not None) by (CJ4 desc, mom desc), stable — ties
    keep the input candidate order; unvalued combos after, by mom. If NO
    combo is valued, the whole list is mom-ordered (the mom_fallback
    path — CJ4 then has NO pick at that slot; see book_ranks).
    """
    scores = _cj4_scores(cands, picks, slot_date)
    entries = [(sym, direction, scores[(sym, direction)],
                _mom_of(mom, sym, direction)) for (sym, direction) in cands]
    valued = [e for e in entries if e[2] is not None]
    unvalued = [e for e in entries if e[2] is None]
    if not valued:
        return [(sym, direction) for (sym, direction, _s, m) in
                sorted(entries, key=lambda e: -e[3])]
    valued.sort(key=lambda e: (-e[2], -e[3]))
    unvalued.sort(key=lambda e: -e[3])
    return [(sym, direction) for (sym, direction, _s, _m) in valued + unvalued]


def _ranksum_order(entries):
    """Shared DR4/BA8 rank-sum ordering.

    entries: list of dicts with symbol, direction, A, B, mom (A/B None
    when the combo has no matching prior picks). Returns (ordered list
    of (symbol, direction), mode): combos with both A and B by
    (rankA + rankB, -mom), stable — ranks are 0-based positions in the
    value-desc ordering, ties keep input order; combos missing A or B
    rank after, by mom. If NO combo has both, the whole list is
    mom-ordered ("mom_fallback" — the book then has NO pick).
    """
    def rank_of(key):
        vals = [(i, e[key]) for i, e in enumerate(entries) if e[key] is not None]
        vals.sort(key=lambda t: t[1], reverse=True)  # stable: ties keep input order
        return {i: r for r, (i, _v) in enumerate(vals)}

    ra = rank_of("A")
    rb = rank_of("B")
    both_idx = [i for i in range(len(entries)) if i in ra and i in rb]
    if not both_idx:
        ordered = sorted(entries, key=lambda e: -e["mom"])
        return [(e["symbol"], e["direction"]) for e in ordered], "mom_fallback"
    both_idx.sort(key=lambda i: (ra[i] + rb[i], -entries[i]["mom"]))
    rest_idx = [i for i in range(len(entries)) if i not in ra or i not in rb]
    rest_idx.sort(key=lambda i: -entries[i]["mom"])
    ordered = [entries[i] for i in both_idx + rest_idx]
    return [(e["symbol"], e["direction"]) for e in ordered], "rank_sum"


def dr4_order(cands, picks, slot_date, mom):
    """Full DR4 ordering of the candidates at one slot, best first.

    A = decay_net75 of prior picks of the BASE currency (same direction,
    same ISO week as the slot); B = decay_net75 of prior picks of the
    QUOTE currency (same direction, same ISO week). The slot's ISO week
    is derived from the slot date (verified: it equals the stored slot
    iso_week on all 349 Dec slots). Rank-sum rule, see _ranksum_order.
    """
    prior, sd = _prior(picks, slot_date)
    iso_week = sd.isocalendar()[1]
    entries = []
    for (sym, direction) in cands:
        base, quote = sym[:3], sym[3:]
        bl = [(d, net) for (d, s, dr, net, iw) in prior
              if s[:3] == base and dr == direction and iw == iso_week]
        ql = [(d, net) for (d, s, dr, net, iw) in prior
              if s[3:] == quote and dr == direction and iw == iso_week]
        a = (sum(net * decay_weight((sd - d).days) for (d, net) in bl)
             if bl else None)
        b = (sum(net * decay_weight((sd - d).days) for (d, net) in ql)
             if ql else None)
        entries.append({"symbol": sym, "direction": direction,
                        "A": a, "B": b, "mom": _mom_of(mom, sym, direction)})
    ordered, _mode = _ranksum_order(entries)
    return ordered


def ba8_order(cands, picks, slot_date, mom):
    """Full BA8 ordering of the candidates at one slot, best first.

    A = decay_score75 (decayed win-count) of prior picks of the same
    (symbol, direction); B = decay_net75 of the same (symbol,
    direction). Rank-sum rule, see _ranksum_order.
    """
    prior, sd = _prior(picks, slot_date)
    by_pair = {}
    for (d, sym, direction, net, _iw) in prior:
        by_pair.setdefault((sym, direction), []).append((d, net))
    entries = []
    for (sym, direction) in cands:
        lst = by_pair.get((sym, direction))
        if lst:
            a = sum(decay_weight((sd - d).days) for (d, net) in lst if net > 0)
            b = sum(net * decay_weight((sd - d).days) for (d, net) in lst)
        else:
            a = b = None
        entries.append({"symbol": sym, "direction": direction,
                        "A": a, "B": b, "mom": _mom_of(mom, sym, direction)})
    ordered, _mode = _ranksum_order(entries)
    return ordered


# ---------------------------------------------------------------------------
# Ranks + strength (what the score system consumes)
# ---------------------------------------------------------------------------
def book_ranks(cands, picks, slot_date, mom):
    """1-based ranks of every candidate in each book, best first.

    Returns {(sym, dir): {'dr4': int | None, 'ba8': int | None,
    'cj4': int | None}}. The rank is the candidate's 1-based position
    in the book's full ordering (tail candidates included).

    Asymmetry (faithful to the round scripts, and to how Round 66
    graded the deployed S3A variant):
    - CJ4 is None for ALL candidates when no combo is valued (Round 61:
      CJ4 then has NO pick at the slot; Round 66: CJ4 absent, strength
      contribution 0). This happens at 3/349 Dec slots.
    - DR4/BA8 are NEVER None: even on mom_fallback slots (no combo
      with both A and B) the book's ordering is the mom-ordered list
      and its top-1/top-2/top-3 are real, recorded picks (Round 62
      records dr4_top1/2/3 and ba8_top1/2/3 unconditionally and grades
      them; Round 66's stored strengths count them at 1.0/0.66/0.33).
      The live score system must reproduce the graded S3A variant, so
      fallback DR4/BA8 tops earn strength exactly as graded.
    """
    cj4_scores = _cj4_scores(cands, picks, slot_date)
    cj4 = cj4_order(cands, picks, slot_date, mom)
    dr4 = dr4_order(cands, picks, slot_date, mom)
    ba8 = ba8_order(cands, picks, slot_date, mom)
    cj4_valued = any(v is not None for v in cj4_scores.values())
    pos = {}
    for name, ordered, has in (("cj4", cj4, cj4_valued),
                               ("dr4", dr4, True),
                               ("ba8", ba8, True)):
        for i, key in enumerate(ordered):
            pos.setdefault(key, {})[name] = (i + 1) if has else None
    return pos


def strength_from_ranks(ranks):
    """Strength of one candidate from its book ranks (Round 66 mapping).

    ranks: {'dr4': int | None, 'ba8': int | None, 'cj4': int | None}.
    DR4/BA8: top-1 1.0, top-2 0.66, top-3 0.33, else 0. CJ4: top-1 1.0,
    top-2 0.5, else 0. A book with no pick (None) contributes 0.
    Returns the mean of the three, rounded to 4 decimals.
    """
    def _map(rank, table):
        if rank is None:
            return 0.0
        return table.get(rank, 0.0)

    d4 = _map(ranks.get("dr4"), {1: 1.0, 2: 0.66, 3: 0.33})
    b8 = _map(ranks.get("ba8"), {1: 1.0, 2: 0.66, 3: 0.33})
    c4 = _map(ranks.get("cj4"), {1: 1.0, 2: 0.5})
    return round((d4 + b8 + c4) / 3.0, 4)


# ---------------------------------------------------------------------------
# Dynamic all-12-months memory terms (S3A, Round 66)
# ---------------------------------------------------------------------------
def _dyn_sums(pool, slot_date, sym, direction, hl=HL):
    """(weight, wins_weighted, net_weighted) over pool picks of the exact
    (symbol, direction) strictly before slot_date."""
    sd = _as_date(slot_date)
    w = ww = wn = 0.0
    for p in pool:
        if p["symbol"] != sym or p["direction"] != direction:
            continue
        d = _pick_date(p)
        days = (sd - d).days
        if days <= 0:
            continue
        f = decay_weight(days, hl)
        w += f
        if float(p["net"]) > 0:
            ww += f
        wn += float(p["net"]) * f
    return w, ww, wn


def dyn_mem_wr(slot_date, sym, direction, pool, hl=HL):
    """Decayed win-rate of (sym, direction) over the all-12 pool,
    strictly before slot_date, hl = 75d. 0.5 if decayed weight < 1.0.
    Rounded to 4 decimals (Round 66 convention)."""
    w, ww, _wn = _dyn_sums(pool, slot_date, sym, direction, hl)
    if w < DYN_FALLBACK_WEIGHT:
        return 0.5
    return round(ww / w, 4)


def dyn_exp_norm(slot_date, sym, direction, pool, hl=HL):
    """Decayed expectancy of (sym, direction) over the all-12 pool,
    strictly before slot_date, hl = 75d: decayed net / decayed weight,
    clipped to [-30, +30], mapped to (exp + 30) / 60. 0.5 if decayed
    weight < 1.0. Rounded to 4 decimals (Round 66 convention)."""
    w, _ww, wn = _dyn_sums(pool, slot_date, sym, direction, hl)
    if w < DYN_FALLBACK_WEIGHT:
        return 0.5
    exp = wn / w
    exp_c = max(-EXP_CLIP, min(EXP_CLIP, exp))
    return round((exp_c + EXP_CLIP) / (2 * EXP_CLIP), 4)


# ---------------------------------------------------------------------------
# Per-direction dynamic term (S25C, Round 109) -- ONLY addition vs S3A
# ---------------------------------------------------------------------------
def _dyn_dir_sums(pool, slot_date, direction, hl=HL):
    """(weight, wins_weighted, net_weighted) over pool picks of the given
    DIRECTION (all symbols pooled), strictly before slot_date. Same
    decay primitives as _dyn_sums (Round 99 dyn_dir_terms)."""
    if direction not in DIRS:
        raise ValueError(f"direction must be BUY or SELL, got {direction!r}")
    sd = _as_date(slot_date)
    w = ww = wn = 0.0
    for p in pool:
        if p["direction"] != direction:
            continue
        d = _pick_date(p)
        days = (sd - d).days
        if days <= 0:
            continue
        f = decay_weight(days, hl)
        w += f
        if float(p["net"]) > 0:
            ww += f
        wn += float(p["net"]) * f
    return w, ww, wn


def dyn_dir_wr(slot_date, direction, pool, hl=HL):
    """Decayed win-rate pooled by DIRECTION across all symbols over the
    all-12 pool, strictly before slot_date, hl = 75d (S15B term, graded
    Round 99; used by the S25C score). Returns (wr, has_memory, weight):
    wr rounded to 4 decimals (0.5 on fallback, same convention as
    dyn_mem_wr), has_memory True iff decayed weight >= 1.0, weight
    rounded to 4 decimals. The win-rate is computed from the ROUNDED
    wr in dyn_dir_term, exactly as the Round 109 grading script did
    (dir75 values are stored rounded to 4dp there)."""
    w, ww, _wn = _dyn_dir_sums(pool, slot_date, direction, hl)
    if w < DYN_FALLBACK_WEIGHT:
        return 0.5, False, round(w, 4)
    return round(ww / w, 4), True, round(w, 4)


def dyn_dir_term(slot_date, direction, pool, hl=HL, weight=0.20):
    """S15B per-direction strength term for the S25C score:
    round(weight * (2 * dir_wr75 - 1), 4), or 0.0 when the direction's
    decayed weight < 1.0 (fallback). Default weight 0.20 (Round 99
    peak; the 0.10/0.30/0.40 ladder graded lower). dir_wr75 is the
    4dp-rounded value from dyn_dir_wr, exactly as graded."""
    wr, has_memory, _w = dyn_dir_wr(slot_date, direction, pool, hl)
    if not has_memory:
        return 0.0
    return round(weight * (2.0 * wr - 1.0), 4)
