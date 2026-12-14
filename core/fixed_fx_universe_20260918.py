"""Authoritative fixed 28-symbol universe for StratLit.

All multi-symbol loading, Super Quick calculations, and Finder history are
restricted to this list.  Keeping the boundary in one small module prevents
stale saved selector state (for example XAUUSD) from leaking into provider
requests or historical results.

2026-10-27 (user order, 29-symbol build): the universe grew from the
original 20 FX pairs to 29 symbols -- the 8 additional FX crosses the NEW8
research programme trades (CADCHF, CADJPY, GBPAUD, GBPCAD, GBPCHF,
GBPNZD, NZDCHF, NZDJPY) plus DXY, the Twelve Data U.S. Dollar Index.
2026-10-27 (user order, two-phase update Phase 2): DXY is REMOVED from
the universe entirely -- the app reads exactly the 28 FX symbols.  No
shipped system trades the dollar index (zero dollar-trading equations,
enumerated in work_29load/UPDATE_20261027.md); three installed designs
still consume dollar data as an input FEATURE (named exceptions, left
as-is per the update record).  The FIRST/SECOND selector groups keep
their original 10 + 10 membership; the 8 NEW8 crosses form the THIRD
group.
"""
from __future__ import annotations

from collections.abc import Sequence
from typing import Any

TARGET_FX_SYMBOLS: tuple[str, ...] = (
    "AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD",
    "CHFJPY", "EURAUD", "EURCAD", "EURCHF", "EURGBP",
    "EURJPY", "EURNZD", "EURUSD", "GBPJPY", "GBPUSD",
    "NZDCAD", "NZDUSD", "USDCAD", "USDCHF", "USDJPY",
    "CADCHF", "CADJPY", "GBPAUD", "GBPCAD", "GBPCHF",
    "GBPNZD", "NZDCHF", "NZDJPY",
)
FIRST_TARGET_10: tuple[str, ...] = TARGET_FX_SYMBOLS[:10]
SECOND_TARGET_10: tuple[str, ...] = TARGET_FX_SYMBOLS[10:20]
THIRD_TARGET_8: tuple[str, ...] = TARGET_FX_SYMBOLS[20:]
TARGET_FX_SET = frozenset(TARGET_FX_SYMBOLS)
# Liam Dec 14: broker 20 auto-load/sync default; extra 8 manual only.
BROKER_20_SYMBOLS: tuple[str, ...] = TARGET_FX_SYMBOLS[:20]
EXTRA_8_SYMBOLS: tuple[str, ...] = TARGET_FX_SYMBOLS[20:]
BROKER_20_SET = frozenset(BROKER_20_SYMBOLS)


def normalize_fx_symbol(value: Any) -> str:
    return str(value or "").strip().upper().replace("/", "").replace("_", "").replace(" ", "")


def filter_target_symbols(values: Any, *, limit: int | None = None) -> list[str]:
    if isinstance(values, str):
        values = [values]
    if not isinstance(values, Sequence):
        values = []
    result: list[str] = []
    for value in values:
        symbol = normalize_fx_symbol(value)
        if symbol in TARGET_FX_SET and symbol not in result:
            result.append(symbol)
        if limit is not None and len(result) >= max(0, int(limit)):
            break
    return result


def fixed_groups() -> dict[str, list[str]]:
    return {
        "FIRST": list(FIRST_TARGET_10),
        "SECOND": list(SECOND_TARGET_10),
        "THIRD": list(THIRD_TARGET_8),
    }


__all__ = [
    "TARGET_FX_SYMBOLS", "FIRST_TARGET_10", "SECOND_TARGET_10", "THIRD_TARGET_8", "TARGET_FX_SET",
    "normalize_fx_symbol", "filter_target_symbols", "fixed_groups",
]
