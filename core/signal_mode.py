"""Live-signal router -- cycle_one20 ONLY.

2026-12-28 (explicit user orders): replace all 12 month defaults
with cycle_one20, then delete all other cycles from the app --
only cycle_one20 remains working. Every other cycle system was
removed from this router: no other system is selectable, no other
system is evaluated, MONTH_SYSTEMS maps every month 1..12 to
cycle_one20. Previous month defaults (1 cycle60v, 2 cycle85v,
3 cycle86v, 4 cycle87v, 5 cycle88v, 6 cycle89y, 7 cycle78v,
8 cycle67y, 9 cycle91v2, 10 cycle92y, 11 cycle93y,
12 cycle94b500) are recorded in
archive/CYCLE_ONE20_REPLACE_20261228.md.

cycle_one20: Dept R71 design (installed 2026-12-31 user order make R71
main, replacing per-symbol combined cycle_one20v4 bc94093), ONE check
time 17:30 Yangon (11:00 UTC) same every month, 20 symbols,
1 BUY + 1 SELL, reject 0% (always enter), dup3 + correlation
max 2, TP150 / SL50 / cap48h, RR 1:3.
Measured pooled all 12 months: DISC 43.16% +5,079.8,
SEL 48.08% +3,461.6, FORWARD 45.29% +2,521.1.
**Forward FAIL plainly** (PASS needs win >=65% AND net >=1000;
net passes, win fails). Forward was SEEN in round reporting --
NOT untouched proof. MR5/20 Cluster5/20 recomputed.
**December-selected override plainly**: chosen after Dec2026 diagnostic
replay holding +440.8; December seen, NOT proof; worse Forward than
previous combined frozen 52.16% +4,171.4 MR11/20 Cluster5/20.
Live convention: frozen DISC/month centers
(core/cycle_one20_combined.py score_batch_r71).
"""
from __future__ import annotations

import pandas as pd

SYSTEM_CYCLE_ONE20 = "cycle_one20"

# The ONLY system in the app, every month.
MONTH_SYSTEMS = {month: SYSTEM_CYCLE_ONE20 for month in range(1, 13)}

# Sizing carried (no sizing study for cycle_one20 -- live sizing
# stays 0.01 lots flat under the standing live law).
SYSTEM_BEST_N_FULL = {SYSTEM_CYCLE_ONE20: 150}  # TP150 COMBINED
SYSTEM_BEST_N = {SYSTEM_CYCLE_ONE20: 50.0}  # 150 / 3

_ACTIVE = SYSTEM_CYCLE_ONE20

ENTRY_WINDOW_MINUTES = 5


def best_n_for_system(name=None):
    """Best N (divided by 3) for cycle_one20, else None."""
    n = _ACTIVE if name is None else str(name).strip().lower()
    return SYSTEM_BEST_N.get(n)


def best_n_full_for_system(name=None):
    """Original Best N for cycle_one20, else None."""
    n = _ACTIVE if name is None else str(name).strip().lower()
    return SYSTEM_BEST_N_FULL.get(n)


def set_active_system(name: str) -> str:
    """Only cycle_one20 exists in the app (2026-12-28 delete order)."""
    global _ACTIVE
    n = str(name).strip().lower()
    if n != SYSTEM_CYCLE_ONE20:
        raise ValueError(
            f"unknown system {name!r}; only cycle_one20 remains "
            f"in the app (all other cycles deleted 2026-12-28)")
    _ACTIVE = n
    return _ACTIVE


def active_system() -> str:
    return _ACTIVE


def describe_active() -> str:
    return ("cycle_one20 -- ONE cycle all 12 months, ONE check "
            "17:30 Yangon (11:00 UTC) same every month, 20 symbols, "
            "1 BUY + 1 SELL reject 0%, TP150/SL50 RR 1:3 cap48h; "
            "per-symbol COMBINED ensemble batch DISC 45.80% +9452.7, SEL 49.81% "
            "+3692.7, FORWARD 51.57% +5002.2 FAIL plainly "
            "(win <65%, net passes), live frozen FWD 52.16% +4171.4, "
            "forward-selected/seen not untouched proof; "
            "only cycle in the app since 2026-12-28")


def _evaluate_and_select_for(system_name, frames, check_time_utc,
                             open_symbols=(), m5_frames=None):
    """Evaluate cycle_one20 (the only system) through its panel."""
    if str(system_name).strip().lower() != SYSTEM_CYCLE_ONE20:
        raise ValueError(
            f"unknown system {system_name!r}; only cycle_one20 "
            f"remains in the app")
    from core.cycle_one20_best import panel_entries
    entries = panel_entries(frames, check_time_utc,
                            open_symbols=open_symbols,
                            m5_frames=m5_frames)
    if entries is None or not isinstance(entries, pd.DataFrame):
        entries = pd.DataFrame()
    _saveback_ledgers()
    return entries


def _saveback_ledgers():
    """Best-effort GitHub save-back of walk-ledger state files.
    Dormant unless a save-back token is configured in the app
    secrets; never raises, never blocks the signal path."""
    try:
        from core.data.github_saveback import saveback_walk_ledgers
        saveback_walk_ledgers()
    except Exception:
        pass


def evaluate_signals(frames: dict, check_time_utc) -> pd.DataFrame:
    """cycle_one20 entries at one check time (only system)."""
    return _evaluate_and_select_for(
        SYSTEM_CYCLE_ONE20, frames, check_time_utc)


def select_entries(signals: pd.DataFrame, open_symbols=(),
                   k=2) -> pd.DataFrame:
    """cycle_one20 panel already returns the selected 1 BUY +
    1 SELL entries; pass them through unchanged."""
    if signals is None or not isinstance(signals, pd.DataFrame):
        return pd.DataFrame()
    return signals


def _tag_combined(entries, system_name, is_second_best):
    out = entries.copy()
    out["source_system"] = system_name
    out["is_second_best"] = bool(is_second_best)
    return out


def evaluate_combined_entries(month, frames, check_time_utc,
                              open_symbols=(), m5_frames=None):
    """Entries for one month at one check time: cycle_one20 only.

    Returns (entries_df, 'BEST'); name kept for call-site
    compatibility. Every month maps to cycle_one20."""
    month = int(month)
    if month not in MONTH_SYSTEMS:
        raise ValueError(f"unknown month {month!r}; expected 1..12")
    entries = _evaluate_and_select_for(
        SYSTEM_CYCLE_ONE20, frames, check_time_utc,
        open_symbols=open_symbols, m5_frames=m5_frames)
    return _tag_combined(entries, SYSTEM_CYCLE_ONE20, False), "BEST"


def month_combined_info(month):
    """(cycle_one20, None) for every month."""
    month = int(month)
    if month not in MONTH_SYSTEMS:
        raise ValueError(f"unknown month {month!r}; expected 1..12")
    return SYSTEM_CYCLE_ONE20, None


def active_check_hours():
    """UTC hours of cycle_one20: 11:00 UTC = 17:30 Yangon,
    same every month. Entries fire at the 11:00 UTC candle open."""
    return (11,)


def is_active_check_time(ts) -> bool:
    """True during the ENTRY window 11:00:00-11:04:59 UTC, weekdays."""
    t = pd.Timestamp(ts)
    if t.tzinfo is None:
        t = t.tz_localize("UTC")
    else:
        t = t.tz_convert("UTC")
    t = t.tz_localize(None)
    return (t.weekday() < 5 and t.hour in active_check_hours()
            and t.minute < ENTRY_WINDOW_MINUTES)


def next_entry_time(now_utc=None):
    """Next 11:00 UTC entry window at/after now (weekdays)."""
    now = (pd.Timestamp.now(tz="UTC") if now_utc is None
           else pd.Timestamp(now_utc))
    if now.tzinfo is None:
        now = now.tz_localize("UTC")
    else:
        now = now.tz_convert("UTC")
    now = now.tz_localize(None).replace(second=0, microsecond=0)
    for day_off in range(0, 8):
        day = (now + pd.Timedelta(days=day_off)).normalize()
        if day.weekday() >= 5:
            continue
        ts = day + pd.Timedelta(hours=11)
        if ts >= now:
            return ts
    return None


def entry_windows_mmt():
    """Human MMT labels for the entry window: 17:30-17:34."""
    return [f"17:30-17:{30 + ENTRY_WINDOW_MINUTES - 1:02d}"]
