"""Ship-ready 20-symbol cycles (Liam Dec 14, 2026 Step 1 integrate).

Sequence2 Step1 (Liam Dec 15, 10:02 AM): Jan/Feb/Apr/Sep Ship85 + 3-loss<10% installed in registry. Update Dec 15, 1:24 PM: Mar/May/Jun added, total 7. 9 months at DISC+UNSEEN >=80% on broker-20 universe (Apr added R10,
Feb added R12, Liam Dec 14, 9:54 PM sequence resume). Memory/trade-design
JSON (BEST_BASE/PICKS/CHECK_TABLE) lives in core/ship20/ and is the
respective month's main-cycle design record, synced across dashboard
sections. Broker-20 is the auto-load/sync universe; extra 8 manual only.
Proxy/unvalidated until Step 2 (21-test) -- do not present as validated.
"""
from __future__ import annotations
import json
from pathlib import Path

SHIP20 = {  # month: (DISC%, UNSEEN%, source round, data files)
    1: (83.33, 92.06, "RL", ["BEST_BASE_RL_JAN.json", "PICKS_RL_JAN.json", "CHECK_TABLE_RL_JAN.json", "SIX_TESTS_RL_JAN.json"]),
    2: (81.67, 90.00, "RM", ["BEST_BASE_RM_FEB.json", "PICKS_RM_FEB.json", "CHECK_TABLE_RM_FEB.json", "SIX_TESTS_RM_FEB.json"]),
    3: (82.13, 89.39, "RO", ["BEST_BASE_RO_MAR.json", "PICKS_RO_MAR.json", "CHECK_TABLE_RO_MAR.json", "SIX_TESTS_RO_MAR.json"]),
    4: (81.48, 89.39, "R10", ["BEST_BASE_R10_APR.json", "PICKS_R10_APR.json", "CHECK_TABLE_R10_APR.json"]),
    5: (81.42, 88.89, "RO", ["BEST_BASE_RO_MAY.json", "PICKS_RO_MAY.json", "CHECK_TABLE_RO_MAY.json", "SIX_TESTS_RO_MAY.json"]),
    6: (82.80, 89.39, "RO", ["BEST_BASE_RO_JUN.json", "PICKS_RO_JUN.json", "CHECK_TABLE_RO_JUN.json", "SIX_TESTS_RO_JUN.json"]),
    7: (81.77, 85.51, "R9", ["BEST_BASE_R9_JUL.json", "PICKS_R9_JUL.json", "CHECK_TABLE_R9_JUL.json"]),
    8: (91.05, 80.95, "R8", ["BEST_BASE_R8_AUGNOV.json", "PICKS_R8_AUGNOV.json", "CHECK_TABLE_R8_AUGNOV.json"]),
    9: (82.32, 87.88, "RB", ["BEST_BASE_RB_SEP.json", "PICKS_RB_SEP.json", "CHECK_TABLE_RB_SEP.json", "SIX_TESTS_RB_SEP.json"]),
    11: (91.51, 83.33, "R8", ["BEST_BASE_R8_AUGNOV.json", "PICKS_R8_AUGNOV.json", "CHECK_TABLE_R8_AUGNOV.json"]),
    12: (90.91, 81.25, "R7", ["BEST_BASE_R7_DEC.json", "PICKS_R7_DEC.json", "CHECK_TABLE_R7_DEC.json"]),
}
LOSS3_PCT = {1: 2.74, 2: 5.12, 3: 6.69, 4: 9.43, 5: 7.28, 6: 6.69, 9: 9.43}  # Ship85+loss pass months
_DIR = Path(__file__).parent / "ship20"


def ship20_month(month: int) -> dict | None:
    row = SHIP20.get(int(month))
    if not row:
        return None
    disc, unseen, rnd, files = row
    return {"month": int(month), "disc_pct": disc, "unseen_pct": unseen,
            "round": rnd, "universe": "broker20", "files": files,
            "ship_ready": disc >= 80 and unseen >= 80,
            "ship85": disc >= 80 and unseen >= 85,
            "loss3_pct": LOSS3_PCT.get(int(month))}


def load_ship20_data(month: int) -> dict:
    info = ship20_month(month)
    if not info:
        return {}
    out = {}
    for name in info["files"]:
        path = _DIR / name
        if path.exists():
            out[name] = json.loads(path.read_text())
    return out
