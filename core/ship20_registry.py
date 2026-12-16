"""Ship20 registry Step1 all12 update (Liam Dec 16, 2026 4:04 PM Yangon).

Upload order Dec first, then month 2-loss worst-first, small STEP1_<MON>.json
per month. Values = Restart Rounds1-30 final best20 table, DISC/UNSEEN %,
month-only 2-loss/3-loss %. Target = UNSEEN>=90 + month 2-loss<30 (4/12
Jan/Feb/Mar/Apr). Registry/memory/trade-design only, proxy/unvalidated;
live MONTH_SYSTEMS replace exact 0 slots, live signal/precheck unchanged
(Dec precheck cycle separate 90.91/81.25 TP99/SL33). Broker20 auto,
extra8 manual only, RR1:3.
"""
from __future__ import annotations
import json
from pathlib import Path

SHIP20 = {  # month: (DISC%, UNSEEN%, source cycle, data files)
    1: (83.85, 95.24, "Z1-R1", ["STEP1_JAN.json", "BEST_BASE_Z1_JAN.json", "PICKS_Z1_JAN.json", "CHECK_TABLE_Z1_JAN.json"]),
    2: (82.78, 93.33, "R11", ["STEP1_FEB.json", "BEST_BASE_RM_FEB.json", "PICKS_RM_FEB.json", "CHECK_TABLE_RM_FEB.json", "SIX_TESTS_RM_FEB.json"]),
    3: (82.13, 92.42, "Z1-R1", ["STEP1_MAR.json", "BEST_BASE_Z1_MAR.json", "PICKS_Z1_MAR.json", "CHECK_TABLE_Z1_MAR.json"]),
    4: (85.71, 93.94, "R11", ["STEP1_APR.json", "BEST_BASE_Z1_APR.json", "PICKS_Z1_APR.json", "CHECK_TABLE_Z1_APR.json"]),
    5: (81.97, 92.06, "R19", ["STEP1_MAY.json", "BEST_BASE_Z1_MAY.json", "PICKS_Z1_MAY.json", "CHECK_TABLE_Z1_MAY.json"]),
    6: (82.80, 90.91, "R9", ["STEP1_JUN.json", "BEST_BASE_RO_JUN.json", "PICKS_RO_JUN.json", "CHECK_TABLE_RO_JUN.json", "SIX_TESTS_RO_JUN.json"]),
    7: (81.77, 85.51, "R9", ["STEP1_JUL.json", "BEST_BASE_R9_JUL.json", "PICKS_R9_JUL.json", "CHECK_TABLE_R9_JUL.json"]),
    8: (93.16, 85.71, "RI", ["STEP1_AUG.json", "BEST_BASE_R8_AUGNOV.json", "PICKS_R8_AUGNOV.json", "CHECK_TABLE_R8_AUGNOV.json"]),
    9: (82.87, 87.88, "R3", ["STEP1_SEP.json", "BEST_BASE_RB_SEP.json", "PICKS_RB_SEP.json", "CHECK_TABLE_RB_SEP.json", "SIX_TESTS_RB_SEP.json"]),
    10: (92.19, 78.79, "RO", ["STEP1_OCT.json"]),
    11: (91.51, 86.67, "RP", ["STEP1_NOV.json", "BEST_BASE_R8_AUGNOV.json", "PICKS_R8_AUGNOV.json", "CHECK_TABLE_R8_AUGNOV.json"]),
    12: (91.29, 82.50, "94u/94w/94x-RJ-jd33", ["STEP1_DEC.json", "BEST_BASE_RJ_DEC.json", "PICKS_RJ_DEC.json", "CHECK_TABLE_RJ_DEC.json", "SIX_TESTS_RJ_DEC.json", "BEST_BASE_RF_DEC.json", "PICKS_RF_DEC.json", "CHECK_TABLE_RF_DEC.json", "SIX_TESTS_RF_DEC.json", "BEST_BASE_R7_DEC.json", "PICKS_R7_DEC.json", "CHECK_TABLE_R7_DEC.json", "dec/DEC_BEST20_README.md", "dec/overlays_jd76.py", "dec/overlays_jd77.py", "dec/overlays_jd99.py", "dec/r6_main.py", "dec/r7_main.py", "dec/rj_main.py", "dec/ship20_engine.py", "dec/CHAINS_DEC.json", "dec/FREEZE_DEC.json", "dec/RECORD_RJ_NEWFIT.json", "dec/RECORD_RJ_UNSEEN.json", "dec/BASE_RJ_DEC.json", "dec/ROUNDS_RJ_DEC.json", "dec/ROUNDJ_FINAL.md", "dec/ROUNDF_FINAL.md", "dec/AUDIT_B.md", "dec/FREEZE_B.md"]),
}
LOSS3_PCT = {1: 0.63, 2: 1.59, 3: 2.55, 4: 1.33, 5: 2.78, 6: 4.29, 7: 16.17, 8: 14.29, 9: 9.6, 10: 39.12, 11: 11.34, 12: 29.61}  # month-only 3-loss % (updated months)
LOSS2_PCT = {1: 12.6, 2: 21.93, 3: 29.52, 4: 20.26, 5: 30.6, 6: 39.25, 7: 72.26, 8: 67.93, 9: 58.06, 10: 92.17, 11: 61.25, 12: 88.22}  # month-only 2-loss %, priority test
_DIR = Path(__file__).parent / "ship20"


def ship20_month(month: int) -> dict | None:
    row = SHIP20.get(int(month))
    if not row:
        return None
    disc, unseen, rnd, files = row
    loss2 = LOSS2_PCT.get(int(month))
    return {"month": int(month), "disc_pct": disc, "unseen_pct": unseen,
            "round": rnd, "universe": "broker20", "files": files,
            "ship_ready": disc >= 80 and unseen >= 80,
            "ship85": disc >= 80 and unseen >= 85,
            "ship90": disc >= 80 and unseen >= 90,
            "target": bool(unseen >= 90 and loss2 is not None and loss2 < 30),
            "loss3_pct": LOSS3_PCT.get(int(month)),
            "loss2_pct": loss2}


def load_ship20_data(month: int) -> dict:
    info = ship20_month(month)
    if not info:
        return {}
    out = {}
    for name in info["files"]:
        path = _DIR / name
        if path.exists() and name.endswith(".json"):
            out[name] = json.loads(path.read_text())
    return out
