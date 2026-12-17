"""Aggregate Field 3 section for every loaded symbol.

This surface deliberately ignores the active display symbol.

Main features:
    - Middle / Lower aggregate regime views
    - Middle Regime RAS static ALLOW / DISALLOW
    - Strategy Decision: exactly four hourly selected symbols when four or more are loaded
    - Colored XLSX export
    - Persistent Middle Regime history
"""

from __future__ import annotations

from collections.abc import Mapping, MutableMapping
from io import BytesIO
from pathlib import Path
import re
from typing import Any

import numpy as np
import pandas as pd
from core.monthly_strategy_columns import STRATEGY_COLUMNS
from core.monthly_runtime import MONTHLY_METADATA

try:
    from streamlit_autorefresh import st_autorefresh
except Exception:
    st_autorefresh = None

from core.global_symbol_context import get_global_symbol_context
from core.pullback_engine_s1_s3_upgrade import (
    STRATEGY_NAMES,
    evaluate_pullback_strategies,
    strategy_decision,
    ranked_pullback_scores,
)
# NOTE: the old monthly S1-S240 table renderer (ui.field3_table_renderer_20260918)
# is intentionally NOT imported anymore -- the Cycle 22 signals table below is
# the only signals table in the UI.
from core.regime_age_columns_20260722 import (
    CANDLE_AGE_COLUMN,
    RECENT_CHANGE_RANK_COLUMN,
    REGIME_START_AGE_RANK_COLUMN,
    REGIME_START_STANDARD_COLUMN,
    STANDARD_AGE_COLUMNS,
    enrich_evidence,
    enrich_ranking,
)


# ============================================================================
# DataFrame safety helpers
# ============================================================================

def _sanitize_index_column_collision(frame: Any) -> pd.DataFrame:
    """Return a safe copy when a DataFrame index name duplicates a column.

    Pandas raises ``ValueError: cannot insert <name>, already exists`` when
    ``reset_index()`` is called on a frame whose index is named the same as an
    existing column. Field 3 receives frames from several persisted/cached
    paths, so the index metadata is treated as presentation metadata and is
    cleared whenever it collides with a real column name.
    """
    if not isinstance(frame, pd.DataFrame):
        return pd.DataFrame()
    out = frame.copy()
    # Persisted snapshots can contain repeated labels after concatenation
    # (most commonly ``Datetime``).  Pandas treats a repeated label as a
    # DataFrame instead of a Series and later ``insert``/``reset_index`` calls
    # then fail with the misleading duplicate-column error.  Keep the latest
    # published value for each label before any renderer touches the frame.
    if out.columns.duplicated().any():
        out = out.loc[:, ~out.columns.duplicated(keep="last")].copy()
    index_name = out.index.name
    if index_name is not None and index_name in out.columns:
        out.index = out.index.rename(None)
    return out


def _sanitize_frame_collection(frames: list[pd.DataFrame]) -> list[pd.DataFrame]:
    """Sanitize every persisted frame before concatenation/rendering."""
    return [_sanitize_index_column_collision(frame) for frame in frames
            if isinstance(frame, pd.DataFrame)]


# ============================================================================
# Optional Excel support
# ============================================================================

try:
    from openpyxl import Workbook
    from openpyxl.styles import (
        Alignment,
        Font,
        PatternFill,
    )
    from openpyxl.utils import get_column_letter
except Exception:
    Workbook = None
    Alignment = None
    Font = None
    PatternFill = None
    get_column_letter = None


# ============================================================================
# Constants
# ============================================================================

AGE_ONLY_RANK_COLUMN = "Regime Age Rank"

# Higher Standard is published separately from the Middle table, but both
# tables use the same canonical ranking snapshot.  Keep the legacy
# ``Regime Age Rank`` alias for older consumers while exposing an explicit
# higher-standard rank/age pair for the new Open/Close sections.
HIGHER_AGE_RANK_COLUMN = "Higher Regime Age Rank"
HIGHER_AGE_DISPLAY_COLUMN = "Higher Candle After Regime Start"

FIELD3_CANONICAL_TABLES_KEY = "field3_canonical_regime_tables_20260823"

MIDDLE_AGE_RANK_COLUMN = "Avg Regime Candle Rank"

# Exact hybrid execution filter requested for the Middle Standard ranking.
# The names intentionally match the supplied pandas reference implementation
# so that CSV/XLSX exports can be consumed by the same backtest/live adapter.
RISK_SCORE_COLUMN = "Risk_Score"
IS_POTENTIAL_BLOCK_COLUMN = "Is_Potential_Block"
HOURLY_BLOCK_COUNT_COLUMN = "Hourly_Block_Count"
FINAL_ACTION_COLUMN = "Final_Action"
RISK_SCORE_THRESHOLD = 1.0
HOURLY_BLOCK_QUOTA = 4
# Maximum weighted-risk SL exits per hour. Remaining exits are ranked by highest risk first.
HOURLY_SL_EXIT_QUOTA = 6

# Weighted regime-age guard.  This replaces the previous historical-loss rank
# with the user-supplied causal score:
#
#     ln(MS**1.5 * CC + 1) / ln(SA + 1)
#
# where MS is Regime Maturity Score, CC is the average completed-regime
# candle-count basis, and SA is the current Middle Standard candle age.
WEIGHTED_RISK_SCORE_COLUMN = "Weighted_Risk_Score"
WEIGHTED_RISK_DECISION_COLUMN = "Weighted Risk Decision"
WEIGHTED_RISK_THRESHOLD = 1.545

# Stop-loss permission derived from the current Middle Standard age (SA).
SL_DECISION_COLUMN = "SL"

MIDDLE_AGE_DISPLAY_COLUMN = (
    "Middle Candle After Regime Start"
)

# Price at the first candle of the current Middle Standard regime.
STARTING_PRICE_COLUMN = "Starting Price"

MIDDLE_AVG_SOURCE_COLUMN = (
    "Middle Avg Regime Candle Count Before Regime Change"
)

AVG_REGIME_CANDLE_COLUMN = (
    "Avg Regime Candle Count Before Regime Change"
)

CANDLE_STATISTICS_COLUMN = (
    "Regime Maturity Score"
)

MIDDLE_COMPLETED_SAMPLE_COLUMN = (
    "Middle Completed Regime Sample Count"
)

COMPLETED_SAMPLE_DISPLAY_COLUMN = (
    "Completed Regime Samples"
)

# --------------------------------------------------------------------------
# RAS
# --------------------------------------------------------------------------

RAS_DECISION_COLUMN = "RAS Decision"

# RAS now intentionally displays only:
#       ALLOW
#       DISALLOW
#
# The score and BUY/SELL explanation are NOT shown in the table.

# --------------------------------------------------------------------------
# Strategy Decision
# --------------------------------------------------------------------------

STRATEGY_DECISION_COLUMN = (
    "Strategy Decision"
)

# Every strategy has its own auditable condition, signal and reason.  Legacy
# Static/Statistical/Volatility/Exhaustion columns are intentionally absent.
STRATEGY_AUDIT_COLUMNS = {
    label: {
        "condition": f"{label} Entry Condition",
        "signal": f"{label} Signal",
        "reason": f"{label} Reason",
    }
    for label in STRATEGY_NAMES
}
STRATEGY_SCORE_COLUMNS = {label: f"{label} Score" for label in STRATEGY_NAMES}
STRATEGY_EXPORT_COLUMNS = tuple(
    col for label in STRATEGY_NAMES for col in STRATEGY_AUDIT_COLUMNS[label].values()
)
STATIC_PULLBACK_COLUMNS = {}
AUDIT_OHLC_COLUMNS = ("Open Price", "Close Price", "Highest Price", "Lowest Price")
REMOVED_MIDDLE_COLUMNS = (
    SL_DECISION_COLUMN, WEIGHTED_RISK_DECISION_COLUMN, WEIGHTED_RISK_SCORE_COLUMN,
    RISK_SCORE_COLUMN, IS_POTENTIAL_BLOCK_COLUMN, HOURLY_BLOCK_COUNT_COLUMN, FINAL_ACTION_COLUMN,
    "Starting Price", "Starting Process", "Middle Standard Regime State",
    "Lower Standard Regime State", "Higher Standard Regime State",
    "Posterior Probability", "Persistence Probability", "Expected Duration",
    "Changepoint Probability", "Transition Rank Probability", "Calibrated Probability",
    "Calibrated Reliability", "Data Quality Grade",
)

STRATEGY_EXPORT_COLUMNS = list(STRATEGY_COLUMNS)

def _ensure_required_audit_columns(frame):
    from core.strategy_audit_20260924 import recompute_family_evidence
    if not isinstance(frame,pd.DataFrame):return pd.DataFrame()
    out=_sanitize_index_column_collision(frame)
    for target,names in {"Open Price":("open","Open"),"Close Price":("close","Close"),"Highest Price":("high","High"),"Lowest Price":("low","Low")}.items():
        if target not in out:
            source=next((x for x in names if x in out),None)
            out[target]=pd.to_numeric(out[source],errors="coerce") if source else np.nan
    out=recompute_family_evidence(out)
    if "Strategy Decision" not in out:out["Strategy Decision"]="None"
    return out

def _load_saved_if_needed(
    state: MutableMapping[str, Any],
) -> None:

    ranking = state.get(
        "field3_multisymbol_regime_20260708"
    )

    evidence = state.get(
        "field3_regime_evidence_v2"
    )

    if (
        isinstance(ranking, pd.DataFrame)
        and not ranking.empty
        and isinstance(evidence, pd.DataFrame)
        and not evidence.empty
    ):
        return

    try:

        from core.field3_three_regime_engine import (
            load_saved_field3_v2,
        )

        load_saved_field3_v2(state)

    except Exception as exc:

        state[
            "field3_summary_reload_error_20260722"
        ] = (
            f"{type(exc).__name__}: {exc}"
        )


def _scope_to_loaded(
    frame: pd.DataFrame,
    loaded: list[str],
) -> pd.DataFrame:

    if (
        not isinstance(
            frame,
            pd.DataFrame,
        )
        or frame.empty
        or "Symbol" not in frame.columns
        or not loaded
    ):
        return frame.copy()

    allowed = {
        str(symbol).upper()
        for symbol in loaded
    }

    return frame.loc[
        frame["Symbol"]
        .astype(str)
        .str.upper()
        .isin(allowed)
    ].copy()


def _fill_middle_starting_prices_from_loaded_candles(
    ranking: pd.DataFrame,
    state: MutableMapping[str, Any],
) -> pd.DataFrame:
    """Backfill Starting Price for older saved rankings when candles exist.

    New calculation generations persist the value directly. This fallback
    keeps an older saved ranking useful by reading the already-loaded exact
    symbol candles, without fetching data or changing any calculation.
    """
    if not isinstance(ranking, pd.DataFrame) or ranking.empty or "Symbol" not in ranking.columns:
        return ranking.copy() if isinstance(ranking, pd.DataFrame) else pd.DataFrame()
    out = ranking.copy()
    if STARTING_PRICE_COLUMN not in out.columns:
        out[STARTING_PRICE_COLUMN] = pd.Series(pd.NA, index=out.index, dtype="Float64")
    prices = pd.to_numeric(out[STARTING_PRICE_COLUMN], errors="coerce")
    if prices.notna().all():
        out[STARTING_PRICE_COLUMN] = prices.round(5)
        return out
    frames = state.get("canonical_symbol_candles") if isinstance(state, Mapping) else None
    if not isinstance(frames, Mapping):
        out[STARTING_PRICE_COLUMN] = prices.round(5)
        return out
    age_col = _first_existing_column(
        out,
        ("Middle Candle After Regime Start", "Middle Regime Age", "Regime Age"),
    )
    if age_col is None:
        out[STARTING_PRICE_COLUMN] = prices.round(5)
        return out
    evaluated: dict[Any, dict[str, dict[str, Any]]] = {}
    for idx, row in out.iterrows():
        if pd.notna(prices.loc[idx]):
            continue
        symbol = str(row.get("Symbol") or "").strip().upper()
        frame = frames.get(symbol)
        if not isinstance(frame, pd.DataFrame):
            frame = frames.get(symbol.replace("/", ""))
        if not isinstance(frame, pd.DataFrame) or frame.empty:
            continue
        age = pd.to_numeric(pd.Series([row.get(age_col)]), errors="coerce").iloc[0]
        if pd.isna(age) or float(age) < 1:
            continue
        source = next((c for c in ("open", "Open", "close", "Close") if c in frame.columns), None)
        if source is None:
            continue
        try:
            position = max(0, len(frame) - int(round(float(age))))
            value = float(pd.to_numeric(frame[source], errors="coerce").iloc[position])
            if np.isfinite(value):
                prices.loc[idx] = value
        except Exception:
            continue
    out[STARTING_PRICE_COLUMN] = prices.round(5)
    return out


def _first_existing_column(
    frame: pd.DataFrame,
    candidates: tuple[str, ...],
) -> str | None:

    if not isinstance(
        frame,
        pd.DataFrame,
    ):
        return None

    for column in candidates:
        if column in frame.columns:
            return column

    normalized = {
        str(column)
        .strip()
        .upper(): column
        for column in frame.columns
    }

    for candidate in candidates:

        found = normalized.get(
            str(candidate)
            .strip()
            .upper()
        )

        if found is not None:
            return found

    return None


# ============================================================================
# Bias normalization
# ============================================================================

def _normalize_bias(
    value: Any,
) -> str:

    if value is None:
        return "NEUTRAL"

    try:
        if pd.isna(value):
            return "NEUTRAL"
    except Exception:
        pass

    normalized = (
        str(value)
        .strip()
        .upper()
    )

    if normalized in {
        "BUY",
        "SELL",
        "NEUTRAL",
    }:
        return normalized

    if normalized in {
        "BULLISH",
        "LONG",
        "UP",
        "STRONG BUY",
    }:
        return "BUY"

    if normalized in {
        "BEARISH",
        "SHORT",
        "DOWN",
        "STRONG SELL",
    }:
        return "SELL"

    return "NEUTRAL"


# ============================================================================
# RAS calculation
# ============================================================================

def _ras_score_for_direction(
    hrb: str,
    mrb: str,
    lrb: str,
    direction: str,
) -> int:

    score = 0

    # Higher regime weight = 2
    if hrb == direction:
        score += 2
    elif hrb in {
        "BUY",
        "SELL",
    }:
        score -= 2

    # Middle regime weight = 1
    if mrb == direction:
        score += 1
    elif mrb in {
        "BUY",
        "SELL",
    }:
        score -= 1

    # Lower regime weight = 1
    if lrb == direction:
        score += 1
    elif lrb in {
        "BUY",
        "SELL",
    }:
        score -= 1

    return score


def get_ras_status(
    row: pd.Series,
) -> str:
    """
    Return ONLY:

        ALLOW
        DISALLOW

    A direction is valid when:
        score >= 1
        AND Higher Regime Bias does not oppose it.
    """

    lrb = _normalize_bias(
        row.get(
            "Lower Regime Bias"
        )
    )

    mrb = _normalize_bias(
        row.get(
            "Middle Regime Bias"
        )
    )

    hrb = _normalize_bias(
        row.get(
            "Higher Standard Regime Bias"
        )
    )

    buy_score = _ras_score_for_direction(
        hrb=hrb,
        mrb=mrb,
        lrb=lrb,
        direction="BUY",
    )

    sell_score = _ras_score_for_direction(
        hrb=hrb,
        mrb=mrb,
        lrb=lrb,
        direction="SELL",
    )

    buy_valid = (
        buy_score >= 1
        and hrb != "SELL"
    )

    sell_valid = (
        sell_score >= 1
        and hrb != "BUY"
    )

    if buy_valid or sell_valid:
        return "ALLOW"

    return "DISALLOW"


def _add_ras_decision_column(
    frame: pd.DataFrame,
) -> pd.DataFrame:

    if not isinstance(
        frame,
        pd.DataFrame,
    ):
        return pd.DataFrame()

    result = frame.copy()

    if result.empty:

        result[
            RAS_DECISION_COLUMN
        ] = pd.Series(
            dtype="object"
        )

        return result

    required_columns = {
        "Lower Regime Bias",
        "Middle Regime Bias",
        "Higher Standard Regime Bias",
    }

    if not required_columns.issubset(
        set(result.columns)
    ):

        result[
            RAS_DECISION_COLUMN
        ] = "DISALLOW"

        return result

    result[
        RAS_DECISION_COLUMN
    ] = result.apply(
        get_ras_status,
        axis=1,
    )

    return result


# ============================================================================
# Strategy Decision
# ============================================================================

def _resolve_strategy_source_columns(
    frame: pd.DataFrame,
) -> dict[str, str | None]:

    return {
        "START_AGE": _first_existing_column(
            frame,
            (
                CANDLE_AGE_COLUMN,
                "Starting Age",
                "Regime Age",
                "Candle After Regime Start",
            ),
        ),
        "LRB": _first_existing_column(
            frame,
            (
                "Lower Regime Bias",
                "LRB",
                "Lower Bias",
            ),
        ),
        "MRB": _first_existing_column(
            frame,
            (
                "Middle Regime Bias",
                "MRB",
                "Middle Bias",
            ),
        ),
        "HRB": _first_existing_column(
            frame,
            (
                "Higher Standard Regime Bias",
                "Higher Regime Bias",
                "HRB",
                "Higher Bias",
            ),
        ),
    }


def _numeric_row_value(
    row: pd.Series,
    column: str | None,
) -> float | None:

    if column is None:
        return None

    value = pd.to_numeric(
        row.get(column),
        errors="coerce",
    )

    if pd.isna(value):
        return None

    return float(value)


def _row_bias(
    row: pd.Series,
    column: str | None,
) -> str:

    if column is None:
        return "NEUTRAL"

    return _normalize_bias(
        row.get(column)
    )


def _add_historical_pullback_scores(frame):
    return _ensure_required_audit_columns(frame)

def _add_strategy_decision_column(frame):
    return _ensure_required_audit_columns(frame)

def _attach_live_pullback_data(frame,state=None):
    from core.finder_history_store_20260924 import collect_loaded_frames
    from core.monthly_runtime import live_table,latest_check,ENGINE_VERSION
    if frame.empty or state is None:return _ensure_required_audit_columns(frame)
    tf=str(state.get("timeframe") or "H1")
    out=_sanitize_index_column_collision(frame)
    if tf.upper() not in ("H1","1H"):
        return _ensure_required_audit_columns(out)
    frames,_=collect_loaded_frames(state,tf)
    check=state.get("monthly_check_time") or latest_check()
    calculated=live_table(frames,check,quotes=state.get("monthly_executable_quotes"),strict_only=state.get("monthly_strict_only",False))
    keep=[c for c in out if c=="Symbol" or c not in calculated]
    out=out[keep].merge(calculated,on="Symbol",how="left",validate="one_to_one")
    if hasattr(state,"__setitem__"):
        state["monthly_live_signals"]=calculated
        state["field3_live_audit_cache_20260924"]={"engine":ENGINE_VERSION,"check":str(check)}
    return _ensure_required_audit_columns(out)

def _first_numeric_column(frame: pd.DataFrame, names: tuple[str, ...]) -> str | None:
    """Return the first present column that contains at least one number."""
    if not isinstance(frame, pd.DataFrame):
        return None
    for name in names:
        if name not in frame.columns:
            continue
        values = pd.to_numeric(frame[name], errors="coerce")
        if values.notna().any():
            return name
    return None


def get_strategy_decision(row):
    from core.monthly_runtime import decision_text
    return decision_text(row.get("Direction"),row.get("Active S Column",""),row.get("Equation ID",""),row.get("TP Price"),row.get("SL Price")) if int(row.get("Strategy Hit Count",0) or 0)==1 else "None"

def _add_weighted_risk_score(
    table: pd.DataFrame,
    state: Mapping[str, Any] | None = None,
) -> pd.DataFrame:
    """Add the supplied MS/CC/SA weighted risk score and decision.

    Formula::

        Weighted_Risk_Score = ln(MS**1.5 * CC + 1) / ln(SA + 1)

    A score at or above ``1.545`` is a ``BLOCK``.  Missing/invalid inputs are
    deliberately treated as ``ALLOW`` so an incomplete snapshot is never
    silently converted into a hard trading veto.  The score is still exposed
    as ``NaN`` in that case for transparent diagnostics.
    """
    if not isinstance(table, pd.DataFrame):
        return pd.DataFrame()

    result = table.copy()
    if result.empty:
        result[WEIGHTED_RISK_SCORE_COLUMN] = pd.Series(dtype="Float64")
        result[WEIGHTED_RISK_DECISION_COLUMN] = pd.Series(dtype="object")
        result[SL_DECISION_COLUMN] = pd.Series(dtype="object")
        return _add_hourly_capped_risk_filter(result, state)

    # MS = Regime Maturity Score; CC = completed-regime candle-count basis;
    # SA = current Middle Standard candle age.  Accept legacy aliases so old
    # saved generations gain the new column without a recalculation.
    ms_column = _first_numeric_column(
        result,
        (
            CANDLE_STATISTICS_COLUMN,
            "MS (Regime Maturity Score)",
            "MS",
            "Middle Regime Maturity Score",
        ),
    )
    cc_column = _first_numeric_column(
        result,
        (
            AVG_REGIME_CANDLE_COLUMN,
            MIDDLE_AVG_SOURCE_COLUMN,
            "Candle Count Before Regime Change",
            "CC (Candle Count Before Regime Change)",
            "CC",
        ),
    )
    sa_column = _first_numeric_column(
        result,
        (
            CANDLE_AGE_COLUMN,
            "Starting Age",
            "SA (Starting Age)",
            "SA",
        ),
    )

    ms = pd.to_numeric(result[ms_column], errors="coerce") if ms_column else pd.Series(np.nan, index=result.index)
    cc = pd.to_numeric(result[cc_column], errors="coerce") if cc_column else pd.Series(np.nan, index=result.index)
    sa = pd.to_numeric(result[sa_column], errors="coerce") if sa_column else pd.Series(np.nan, index=result.index)
    valid = ms.ge(0) & cc.ge(0) & sa.gt(0)
    numerator = np.log(np.maximum(ms.clip(lower=0).to_numpy(dtype=float) ** 1.5 * cc.clip(lower=0).to_numpy(dtype=float) + 1.0, 1.0))
    denominator = np.log(sa.clip(lower=0).to_numpy(dtype=float) + 1.0)
    valid_array = valid.fillna(False).to_numpy(dtype=bool)
    score_values = np.full(len(result), np.nan, dtype=float)
    safe_denominator = valid_array & np.isfinite(denominator) & (denominator > 0)
    np.divide(numerator, denominator, out=score_values, where=safe_denominator)
    score = pd.Series(score_values, index=result.index, dtype="Float64")
    result[WEIGHTED_RISK_SCORE_COLUMN] = score.round(4)
    result[WEIGHTED_RISK_DECISION_COLUMN] = np.where(score.ge(WEIGHTED_RISK_THRESHOLD).fillna(False), "BLOCK", "ALLOW")

    # Keep the existing SL display.  The legacy weighted score remains a
    # diagnostic column, while the exact capped MS/CC/SA rule below is the
    # authoritative execution gate for this table.
    result[SL_DECISION_COLUMN] = np.where(sa < 15, "No SL", "Allowed")
    result = _add_ras_decision_column(result)
    result = _add_hourly_capped_risk_filter(result, state)
    # Apply the four-per-hour priority cap to the public decision column too.
    # Final_Action is retained as a diagnostic/execution alias, but rows that
    # lose the quota must not continue to display BLOCK in Weighted Risk Decision.
    if FINAL_ACTION_COLUMN in result.columns:
        result[WEIGHTED_RISK_DECISION_COLUMN] = np.where(
            result[FINAL_ACTION_COLUMN].astype(str).eq("BLOCK"), "BLOCK", "ALLOW"
        )
    result.loc[result[FINAL_ACTION_COLUMN].eq("BLOCK"), RAS_DECISION_COLUMN] = "DISALLOW"

    # Exit protection: block decisions and a direction flip from the previous
    # hourly snapshot of the same symbol invalidate the current trade bias.
    if isinstance(state, Mapping):
        history = state.get(MIDDLE_HISTORY_STATE_KEY)
        if isinstance(history, pd.DataFrame) and not history.empty and "Symbol" in result.columns:
            hist = history.copy()
            if "Datetime" in hist.columns:
                hist["Datetime"] = pd.to_datetime(hist["Datetime"], errors="coerce")
            if STRATEGY_DECISION_COLUMN in hist.columns:
                for idx, row in result.iterrows():
                    current_symbol = row.get("Symbol")
                    previous = hist[hist["Symbol"].eq(current_symbol)]
                    if "Datetime" in previous.columns and "Datetime" in result.columns:
                        previous = previous[previous["Datetime"] < pd.to_datetime(row.get("Datetime"), errors="coerce")]
                    if not previous.empty:
                        old_bias = str(previous.iloc[-1].get(STRATEGY_DECISION_COLUMN, "")).split("—")[0].strip()
                        new_bias = str(row.get(STRATEGY_DECISION_COLUMN, "")).split("—")[0].strip()
                        if old_bias in {"BUY", "SELL"} and new_bias in {"BUY", "SELL"} and old_bias != new_bias:
                            result.at[idx, SL_DECISION_COLUMN] = "Exit (Bias Change)"
    result.loc[result[WEIGHTED_RISK_DECISION_COLUMN].eq("BLOCK"), SL_DECISION_COLUMN] = "Exit (Risk Block)"
    result[STRATEGY_DECISION_COLUMN] = result.apply(get_strategy_decision, axis=1)
    result = _apply_hourly_sl_exit_cap(result)
    retired_columns = [
        column for column in result.columns
        if str(column).strip().lower() in {"historical_loss_pattern_risk_rank", "historicalriskrank"}
    ]
    return result.drop(
        columns=retired_columns + ["_HistoricalRiskScore", "_HistoricalRiskHour", "HistoricalRiskHour"],
        errors="ignore",
    )



def _apply_hourly_sl_exit_cap(table: pd.DataFrame) -> pd.DataFrame:
    """Limit SL exits to six per hour and prioritize highest Weighted_Risk_Score."""
    if not isinstance(table, pd.DataFrame) or table.empty or SL_DECISION_COLUMN not in table.columns:
        return table
    result = table.copy()
    dt_col = _find_datetime_column(result)
    if dt_col:
        hours = _normalize_datetime_series(result[dt_col]).dt.floor("h")
    else:
        hours = pd.Series("CURRENT_HOUR", index=result.index)
    result["_SL_Hour"] = hours.astype("object").where(hours.notna(), "CURRENT_HOUR")
    exit_mask = result[SL_DECISION_COLUMN].astype(str).str.contains("Exit", case=False, na=False)
    if WEIGHTED_RISK_SCORE_COLUMN in result.columns:
        priority = pd.to_numeric(result[WEIGHTED_RISK_SCORE_COLUMN], errors="coerce").fillna(-1)
    else:
        priority = pd.Series(-1, index=result.index)
    result["_SL_Priority"] = priority
    keep = pd.Series(False, index=result.index)
    for _, group in result[exit_mask].groupby("_SL_Hour", dropna=False):
        chosen = group.sort_values("_SL_Priority", ascending=False, kind="mergesort").head(HOURLY_SL_EXIT_QUOTA)
        keep.loc[chosen.index] = True
    result.loc[exit_mask & ~keep, SL_DECISION_COLUMN] = "Hold (SL Exit Hourly Cap)"
    return result.drop(columns=["_SL_Hour", "_SL_Priority"], errors="ignore")


def _add_hourly_capped_risk_filter(
    table: pd.DataFrame,
    state: Mapping[str, Any] | None = None,
) -> pd.DataFrame:
    """Apply the exact ``MS * CC / SA`` rule with a four-block hourly cap.

    A potential block is counted only when it is actually blocked.  Once four
    blocks have been issued in a calendar hour, later potential blocks in that
    hour are allowed, exactly as the requested execution rule specifies.  The
    calculation is deterministic for a historical table: rows are evaluated
    chronologically (with the incoming row order as a stable tie-breaker) and
    then returned in their original order.
    """
    del state  # reserved for a live adapter; historical tables are self-contained
    if not isinstance(table, pd.DataFrame):
        return pd.DataFrame()

    result = table.copy()
    if result.empty:
        result[RISK_SCORE_COLUMN] = pd.Series(dtype="Float64")
        result[IS_POTENTIAL_BLOCK_COLUMN] = pd.Series(dtype="boolean")
        result[HOURLY_BLOCK_COUNT_COLUMN] = pd.Series(dtype="Int64")
        result[FINAL_ACTION_COLUMN] = pd.Series(dtype="object")
        return result

    ms_column = _first_numeric_column(
        result,
        (
            CANDLE_STATISTICS_COLUMN,
            "MS (Regime Maturity Score)",
            "MS",
            "Middle Regime Maturity Score",
        ),
    )
    cc_column = _first_numeric_column(
        result,
        (
            AVG_REGIME_CANDLE_COLUMN,
            MIDDLE_AVG_SOURCE_COLUMN,
            "Candle Count Before Regime Change",
            "CC (Candle Count Before Regime Change)",
            "CC",
        ),
    )
    sa_column = _first_numeric_column(
        result,
        (
            CANDLE_AGE_COLUMN,
            "Starting Age",
            "SA (Starting Age)",
            "SA",
        ),
    )

    ms = (
        pd.to_numeric(result[ms_column], errors="coerce")
        if ms_column
        else pd.Series(np.nan, index=result.index)
    )
    cc = (
        pd.to_numeric(result[cc_column], errors="coerce")
        if cc_column
        else pd.Series(np.nan, index=result.index)
    )
    sa = (
        pd.to_numeric(result[sa_column], errors="coerce")
        if sa_column
        else pd.Series(np.nan, index=result.index)
    )

    valid = ms.ge(0) & cc.ge(0) & sa.gt(0)
    with np.errstate(divide="ignore", invalid="ignore"):
        scores = (ms * cc).div(sa)
    scores = scores.where(valid & np.isfinite(scores), np.nan)
    result[RISK_SCORE_COLUMN] = scores.round(6).astype("Float64")
    potential = result[RISK_SCORE_COLUMN].ge(RISK_SCORE_THRESHOLD).fillna(False).astype(bool)
    result[IS_POTENTIAL_BLOCK_COLUMN] = potential.astype("boolean")

    # ``Completed Candle`` is the standard table's timestamp.  Support the
    # broader aliases used by historical exports and live adapters as well.
    datetime_column = _find_datetime_column(result)
    if datetime_column is not None:
        timestamps = _normalize_datetime_series(result[datetime_column])
    else:
        timestamps = pd.Series(pd.NaT, index=result.index, dtype="datetime64[ns]")

    # A current ranking can legitimately omit a timestamp.  Treat all such
    # rows as one current-hour bucket instead of silently resetting the quota
    # for every symbol.
    hour_values = timestamps.dt.floor("h")
    hour_values = hour_values.astype("object").where(hour_values.notna(), "CURRENT_HOUR")
    result["Hour"] = hour_values

    working = pd.DataFrame(
        {
            "__original_order": np.arange(len(result), dtype=int),
            "__timestamp": timestamps,
            "__hour": hour_values,
            "__potential": potential.to_numpy(dtype=bool),
        },
        index=result.index,
    )
    working = working.sort_values(
        ["__timestamp", "__original_order"],
        na_position="last",
        kind="mergesort",
    )

    # Priority rule: when more than four symbols qualify in the same hour,
    # keep only the four largest Risk_Score values. This prevents row order
    # from deciding which symbols receive protection.
    working["__risk_score"] = result[RISK_SCORE_COLUMN].reindex(working.index)
    working["__selected"] = False
    for hour_key, group in working.groupby("__hour", dropna=False):
        candidates = group[group["__potential"]].sort_values(
            ["__risk_score", "__original_order"],
            ascending=[False, True],
            kind="mergesort",
        )
        working.loc[candidates.head(HOURLY_BLOCK_QUOTA).index, "__selected"] = True

    counts: dict[Any, int] = {}
    actions: dict[Any, str] = {}
    for row_index, row in working.iterrows():
        hour_key = row["__hour"]
        if bool(row["__selected"]):
            actions[row_index] = "BLOCK"
        else:
            actions[row_index] = "ALLOW"
        counts[row_index] = int(working.loc[(working["__hour"] == hour_key) & working["__selected"]].shape[0])

    result[HOURLY_BLOCK_COUNT_COLUMN] = pd.Series(
        [counts.get(index, 0) for index in result.index],
        index=result.index,
        dtype="Int64",
    )
    result[FINAL_ACTION_COLUMN] = pd.Series(
        [actions.get(index, "ALLOW") for index in result.index],
        index=result.index,
        dtype="object",
    )
    return result
# ============================================================================
# Standard table
# ============================================================================

def _standard_table(
    evidence: pd.DataFrame,
    ranking: pd.DataFrame,
    standard: str,
) -> pd.DataFrame:

    standard_series = evidence.get(
        "Standard",
        pd.Series(
            "",
            index=evidence.index,
        ),
    )

    scoped = evidence.loc[
        standard_series
        .astype(str)
        .str.upper()
        .eq(
            standard
        )
    ].copy()

    if scoped.empty:
        return scoped

    current_rank = ranking[
        [
            c
            for c in (
                "Symbol",
                "Rank",
            )
            if c in ranking.columns
        ]
    ].copy()

    if set(
        current_rank.columns
    ) == {
        "Symbol",
        "Rank",
    }:

        scoped = scoped.merge(
            current_rank.rename(
                columns={
                    "Rank": "Final Rank"
                }
            ),
            on="Symbol",
            how="left",
        )

    if CANDLE_AGE_COLUMN in scoped.columns:

        age = pd.to_numeric(
            scoped[
                CANDLE_AGE_COLUMN
            ],
            errors="coerce",
        )

        scoped[
            REGIME_START_AGE_RANK_COLUMN
        ] = (
            age.rank(
                method="min",
                ascending=False,
                na_option="bottom",
            )
            .astype("Int64")
        )

        scoped[
            RECENT_CHANGE_RANK_COLUMN
        ] = (
            age.rank(
                method="min",
                ascending=True,
                na_option="bottom",
            )
            .astype("Int64")
        )

    columns = [
        REGIME_START_AGE_RANK_COLUMN,
        RECENT_CHANGE_RANK_COLUMN,
        "Final Rank",
        "Symbol",
        "Regime State",
        "Bias",
        "Posterior Probability",
        "Persistence Probability",
        "Expected Duration",
        CANDLE_AGE_COLUMN,
        "Changepoint Probability",
        "Transition Risk",
        "Sample Count",
        "Data Quality Grade",
        "Completed Candle",
    ]

    table = scoped[
        [
            c
            for c in columns
            if c in scoped.columns
        ]
    ].copy()

    sort_cols = [
        c
        for c in (
            RECENT_CHANGE_RANK_COLUMN,
            "Final Rank",
            "Symbol",
        )
        if c in table.columns
    ]

    if sort_cols:

        return (
            table
            .sort_values(
                sort_cols,
                kind="mergesort",
            )
            .reset_index(
                drop=True
            )
        )

    return table.reset_index(
        drop=True
    )


# ============================================================================
# Higher regime ranking
# ============================================================================

def _age_only_ranking(
    ranking: pd.DataFrame,
) -> pd.DataFrame:
    """Build the Higher Standard ranking from the same snapshot as Middle.

    This used to be a dead compatibility helper: it calculated a frame but
    the main renderer never called it, so opening/closing the higher section
    could not show anything.  The function now keeps a dedicated higher age
    column/rank and adds the same RAS/Strategy columns used by Middle.  No
    calculation or provider call is performed here; ``ranking`` is already
    the enriched, saved Field 3 snapshot.
    """

    if not isinstance(ranking, pd.DataFrame) or ranking.empty:
        return pd.DataFrame()

    higher_age_column = STANDARD_AGE_COLUMNS["HIGHER"]
    source_age = (
        higher_age_column
        if higher_age_column in ranking.columns
        else CANDLE_AGE_COLUMN
        if CANDLE_AGE_COLUMN in ranking.columns
        else None
    )
    if "Symbol" not in ranking.columns or source_age is None:
        return pd.DataFrame()

    source_columns = [
        "Symbol",
        source_age,
        REGIME_START_STANDARD_COLUMN,
        "Lower Regime",
        "Lower Bias",
        "Middle Regime",
        "Middle Bias",
        "Higher Regime",
        "Higher Bias",
        "Completed Candle",
        "Timeframe",
    ]
    table = ranking[[column for column in source_columns if column in ranking.columns]].copy()
    table = table.rename(columns={source_age: HIGHER_AGE_DISPLAY_COLUMN})
    table[HIGHER_AGE_DISPLAY_COLUMN] = pd.to_numeric(
        table[HIGHER_AGE_DISPLAY_COLUMN], errors="coerce"
    )
    table = (
        table.dropna(subset=[HIGHER_AGE_DISPLAY_COLUMN])
        .drop_duplicates(subset=["Symbol"], keep="first")
    )
    if table.empty:
        return table

    table[HIGHER_AGE_RANK_COLUMN] = (
        table[HIGHER_AGE_DISPLAY_COLUMN]
        .rank(method="min", ascending=True, na_option="bottom")
        .astype("Int64")
    )
    # The shared strategy resolver reads the canonical age alias.  Point it at
    # Higher's age for this table without changing the Middle table's value.
    table[CANDLE_AGE_COLUMN] = table[HIGHER_AGE_DISPLAY_COLUMN]
    # Preserve the old key for external exports that still expect it.
    table[AGE_ONLY_RANK_COLUMN] = table[HIGHER_AGE_RANK_COLUMN]

    table = table.rename(
        columns={
            "Higher Regime": "Higher Standard Regime State",
            "Higher Bias": "Higher Standard Regime Bias",
            "Middle Regime": "Middle Standard Regime State",
            "Middle Bias": "Middle Regime Bias",
            "Lower Regime": "Lower Standard Regime State",
            "Lower Bias": "Lower Regime Bias",
        }
    )
    # Use the canonical RAS/strategy rules so Higher's Open and Close views do
    # not silently disagree with the Middle table.
    table = _add_strategy_decision_column(table)

    ordered = [
        HIGHER_AGE_RANK_COLUMN,
        SL_DECISION_COLUMN,
        "Symbol",
        *MONTHLY_METADATA,
        *STRATEGY_EXPORT_COLUMNS,
        *STRATEGY_SCORE_COLUMNS.values(),
        STRATEGY_DECISION_COLUMN,
        WEIGHTED_RISK_DECISION_COLUMN,
        "Lower Regime Bias",
        "Middle Regime Bias",
        "Higher Standard Regime Bias",
        HIGHER_AGE_DISPLAY_COLUMN,
        RAS_DECISION_COLUMN,
        "Higher Standard Regime State",
        "Middle Standard Regime State",
        "Lower Standard Regime State",
        REGIME_START_STANDARD_COLUMN,
        "Completed Candle",
        "Timeframe",
        AGE_ONLY_RANK_COLUMN,
    ]
    table = table[[column for column in ordered if column in table.columns]]
    return table.sort_values(
        [HIGHER_AGE_RANK_COLUMN, "Symbol"], kind="mergesort"
    ).reset_index(drop=True)


def _publish_higher_ranking_to_field_sections(
    state: MutableMapping[str, Any],
    higher_ranking: pd.DataFrame,
) -> None:
    """
    Publish Higher Standard Regime ranking to both Field Close and
    Field Open state locations.

    Field Close is explicitly designated as the first section.

    The actual Field Open / Field Close renderer in your application
    can consume these state objects without recomputing the ranking.
    """

    if not isinstance(
        higher_ranking,
        pd.DataFrame,
    ):
        higher_ranking = pd.DataFrame()

    ranking_copy = (
        higher_ranking.copy()
    )

    state[
        FIELD_CLOSE_HIGHER_RANKING_KEY
    ] = ranking_copy.copy()

    state[
        FIELD_OPEN_HIGHER_RANKING_KEY
    ] = ranking_copy.copy()

    state[
        FIELD_CLOSE_HIGHER_MOBILE_KEY
    ] = ranking_copy.copy()
    state[
        FIELD_OPEN_HIGHER_MOBILE_KEY
    ] = ranking_copy.copy()

    # Mobile cards use the same canonical dataframe.

    # Keep a single, auditable publication bundle.  Field Open/Close and the
    # standalone Field 3 renderer can therefore read the exact same Higher
    # frame instead of rebuilding a second version on demand.
    canonical = state.get(FIELD3_CANONICAL_TABLES_KEY)
    if not isinstance(canonical, MutableMapping):
        canonical = {}
    canonical["higher"] = ranking_copy.copy()
    state[FIELD3_CANONICAL_TABLES_KEY] = canonical

    # Explicit ordering.
    state[
        FIELD_SECTION_ORDER_KEY
    ] = (
        "FIELD_CLOSE",
        "FIELD_OPEN",
    )








# ============================================================================
# Middle regime ranking
# ============================================================================

def _middle_age_ranking(
    ranking: pd.DataFrame,
) -> pd.DataFrame:

    if (
        not isinstance(
            ranking,
            pd.DataFrame,
        )
        or ranking.empty
    ):
        return pd.DataFrame()

    middle_age_column = (
        STANDARD_AGE_COLUMNS[
            "MIDDLE"
        ]
    )

    columns = [
        c
        for c in (
            "Symbol",
            middle_age_column,

            MIDDLE_AVG_SOURCE_COLUMN,
            MIDDLE_COMPLETED_SAMPLE_COLUMN,

            "Lower Regime",
            "Lower Bias",
            "Middle Regime",
            "Middle Bias",
            "Higher Regime",
            "Higher Bias",

            "Completed Candle",
            "Timeframe",
        )
        if c in ranking.columns
    ]

    if (
        "Symbol" not in columns
        or middle_age_column not in columns
    ):
        return pd.DataFrame()

    table = ranking[
        columns
    ].copy()

    # Normalize all calculation lanes and older saved generations to one
    # stable display column. Older rows remain visible with a blank value.
    starting_price_source = _first_existing_column(
        ranking,
        (
            STARTING_PRICE_COLUMN,
            "Middle Regime Starting Price",
            "Middle Starting Price",
            "Regime Start Price",
        ),
    )
    if starting_price_source is not None:
        table[STARTING_PRICE_COLUMN] = pd.to_numeric(
            ranking[starting_price_source],
            errors="coerce",
        ).round(5)
    else:
        table[STARTING_PRICE_COLUMN] = pd.Series(
            pd.NA,
            index=table.index,
            dtype="Float64",
        )

    # ----------------------------------------------------------------------
    # Starting age
    # ----------------------------------------------------------------------

    table[
        CANDLE_AGE_COLUMN
    ] = pd.to_numeric(
        table[
            middle_age_column
        ],
        errors="coerce",
    )

    # ----------------------------------------------------------------------
    # Average regime count
    # ----------------------------------------------------------------------

    if (
        MIDDLE_AVG_SOURCE_COLUMN
        in table.columns
    ):

        table[
            AVG_REGIME_CANDLE_COLUMN
        ] = pd.to_numeric(
            table[
                MIDDLE_AVG_SOURCE_COLUMN
            ],
            errors="coerce",
        ).round(2)

    if (
        MIDDLE_COMPLETED_SAMPLE_COLUMN
        in table.columns
    ):

        table[
            COMPLETED_SAMPLE_DISPLAY_COLUMN
        ] = pd.to_numeric(
            table[
                MIDDLE_COMPLETED_SAMPLE_COLUMN
            ],
            errors="coerce",
        ).astype("Int64")

    # ----------------------------------------------------------------------
    # Regime maturity
    # ----------------------------------------------------------------------

    if (
        AVG_REGIME_CANDLE_COLUMN
        in table.columns
        and
        COMPLETED_SAMPLE_DISPLAY_COLUMN
        in table.columns
    ):

        avg_candles = pd.to_numeric(
            table[
                AVG_REGIME_CANDLE_COLUMN
            ],
            errors="coerce",
        )

        sample_count = pd.to_numeric(
            table[
                COMPLETED_SAMPLE_DISPLAY_COLUMN
            ],
            errors="coerce",
        )

        table[
            CANDLE_STATISTICS_COLUMN
        ] = (
            table[
                CANDLE_AGE_COLUMN
            ]
            .div(
                avg_candles
            )
            .mul(
                np.log1p(
                    sample_count
                )
            )
            .where(
                (avg_candles > 0)
                & (sample_count > 0)
            )
            .round(2)
        )

    table = (
        table
        .dropna(
            subset=[
                CANDLE_AGE_COLUMN
            ]
        )
        .drop_duplicates(
            subset=[
                "Symbol"
            ],
            keep="first",
        )
    )

    if table.empty:
        return table

    # Establish the requested youngest-SA-first order before assigning a
    # strict rank; symbol is the deterministic tie-breaker for equal ages.
    table = table.sort_values(
        [CANDLE_AGE_COLUMN, "Symbol"],
        ascending=[True, True],
        kind="mergesort",
    ).reset_index(drop=True)

    table[
        MIDDLE_AGE_RANK_COLUMN
    ] = (
        table[
            CANDLE_AGE_COLUMN
        ]
        .rank(
            # A strict first-to-last priority is easier to read than tied
            # ranks: rank 1 is always the youngest SA in this snapshot.
            method="first",
            ascending=True,
        )
        .astype("Int64")
    )

    ordered = [
        MIDDLE_AGE_RANK_COLUMN,
        "Symbol",
        "Lower Bias",
        "Middle Bias",
        "Higher Bias",
        CANDLE_AGE_COLUMN,
        STARTING_PRICE_COLUMN,
        CANDLE_STATISTICS_COLUMN,
        AVG_REGIME_CANDLE_COLUMN,
        COMPLETED_SAMPLE_DISPLAY_COLUMN,
        "Middle Regime",
        "Lower Regime",
        "Higher Regime",
        "Completed Candle",
        "Timeframe",
    ]

    table = table[
        [
            c
            for c in ordered
            if c in table.columns
        ]
    ]

    table = table.rename(
        columns={
            "Middle Regime":
                "Middle Standard Regime State",
            "Middle Bias":
                "Middle Regime Bias",
            "Lower Regime":
                "Lower Standard Regime State",
            "Lower Bias":
                "Lower Regime Bias",
            "Higher Regime":
                "Higher Standard Regime State",
            "Higher Bias":
                "Higher Standard Regime Bias",
        }
    )

    # ----------------------------------------------------------------------
    # RAS
    # ----------------------------------------------------------------------

    table = _add_ras_decision_column(
        table
    )

    # ----------------------------------------------------------------------
    # Strategy Decision
    # ----------------------------------------------------------------------

    table = _add_strategy_decision_column(
        table
    )
    table = _ensure_required_audit_columns(table)

    # ----------------------------------------------------------------------
    # FINAL COLUMN ORDER
    #
    # Symbol
    # Strategy Decision
    # Lower Bias
    # Middle Bias
    # Higher Bias
    # Starting Age
    # RAS
    #
    # RAS is immediately beside Starting Age.
    # ----------------------------------------------------------------------

    preferred_order = [
        STRATEGY_DECISION_COLUMN,
        MIDDLE_AGE_RANK_COLUMN,
        "Symbol",
        "Lower Regime Bias",
        "Middle Regime Bias",
        "Higher Standard Regime Bias",
        CANDLE_AGE_COLUMN,
        STARTING_PRICE_COLUMN,
        "Hour",
        RAS_DECISION_COLUMN,
        CANDLE_STATISTICS_COLUMN,
        AVG_REGIME_CANDLE_COLUMN,
        COMPLETED_SAMPLE_DISPLAY_COLUMN,
        "Middle Standard Regime State",
        *MONTHLY_METADATA,
        *STRATEGY_EXPORT_COLUMNS,
        *STRATEGY_SCORE_COLUMNS.values(),
        *AUDIT_OHLC_COLUMNS,
        "Lower Standard Regime State",
        "Higher Standard Regime State",
        "Completed Candle",
        "Timeframe",
    ]

    table = table[[c for c in preferred_order if c in table.columns] + [c for c in table.columns if c not in preferred_order]]

    return (
        table
        .sort_values(
            [
                CANDLE_AGE_COLUMN,
                "Symbol",
            ],
            ascending=[
                True,
                True,
            ],
            kind="mergesort",
        )
        .reset_index(
            drop=True
        )
    )


# ============================================================================
# Datetime helpers
# ============================================================================

def _normalize_datetime_value(
    value: Any,
) -> pd.Timestamp | None:

    if value is None:
        return None

    try:
        parsed = pd.to_datetime(
            value,
            errors="coerce",
        )
    except Exception:
        return None

    if pd.isna(parsed):
        return None

    try:
        timestamp = pd.Timestamp(
            parsed
        )
    except Exception:
        return None

    try:

        if timestamp.tz is not None:
            timestamp = (
                timestamp.tz_localize(
                    None
                )
            )

    except Exception:

        try:
            timestamp = (
                timestamp.tz_convert(
                    None
                )
            )

        except Exception:
            pass

    return timestamp


def _normalize_datetime_series(
    values: Any,
) -> pd.Series:

    try:

        parsed = pd.to_datetime(
            values,
            errors="coerce",
        )

    except Exception:

        return pd.Series(
            index=getattr(
                values,
                "index",
                None,
            ),
            dtype="datetime64[ns]",
        )

    if isinstance(
        parsed,
        pd.DatetimeIndex,
    ):

        try:

            if parsed.tz is not None:
                parsed = parsed.tz_localize(
                    None
                )

        except Exception:
            pass

    elif isinstance(
        parsed,
        pd.Series,
    ):

        try:

            if (
                getattr(
                    parsed.dt,
                    "tz",
                    None,
                )
                is not None
            ):

                parsed = (
                    parsed.dt.tz_localize(
                        None
                    )
                )

        except Exception:

            parsed = parsed.apply(
                _normalize_datetime_value
            )

    return parsed


def _find_datetime_column(
    frame: pd.DataFrame,
) -> str | None:

    if (
        not isinstance(
            frame,
            pd.DataFrame,
        )
        or frame.empty
    ):
        return None

    candidates = (
        "Datetime",
        "DateTime",
        "datetime",
        "Timestamp",
        "timestamp",
        "Snapshot Datetime",
        "Snapshot DateTime",
        "Current Candle Datetime",
        "Current Candle DateTime",
        "Current Candle Timestamp",
        "Completed Candle Datetime",
        "Completed Candle DateTime",
        "Completed Candle Time",
        "Completed Candle",
        "Candle Datetime",
        "Candle DateTime",
        "Candle Time",
        "Time",
        "time",
        "Date",
        "date",
    )

    for column in candidates:

        if column not in frame.columns:
            continue

        values = frame[
            column
        ]

        if pd.api.types.is_bool_dtype(
            values
        ):
            continue

        parsed = (
            _normalize_datetime_series(
                values
            )
        )

        if (
            isinstance(
                parsed,
                pd.Series,
            )
            and parsed.notna().any()
        ):
            return column

    for column in frame.columns:

        name = str(
            column
        ).lower()

        if (
            "datetime" in name
            or "timestamp" in name
            or "candle time" in name
            or name == "date"
            or name == "time"
        ):

            values = frame[
                column
            ]

            if pd.api.types.is_bool_dtype(
                values
            ):
                continue

            parsed = (
                _normalize_datetime_series(
                    values
                )
            )

            if (
                isinstance(
                    parsed,
                    pd.Series,
                )
                and parsed.notna().any()
            ):
                return column

    return None


def _resolve_datetime_from_frame(
    frame: pd.DataFrame,
    candidates: tuple[str, ...],
) -> pd.Timestamp | None:

    if (
        not isinstance(
            frame,
            pd.DataFrame,
        )
        or frame.empty
    ):
        return None

    for column in candidates:

        if column not in frame.columns:
            continue

        values = frame[
            column
        ]

        if pd.api.types.is_bool_dtype(
            values
        ):
            continue

        parsed = (
            _normalize_datetime_series(
                values
            )
        )

        if (
            isinstance(
                parsed,
                pd.Series,
            )
            and parsed.notna().any()
        ):

            try:

                return pd.Timestamp(
                    parsed
                    .dropna()
                    .max()
                )

            except Exception:
                continue

    return None


def _resolve_current_candle_datetime(
    ranking: pd.DataFrame,
    state: MutableMapping[str, Any],
) -> pd.Timestamp | None:

    candidates = (
        "Snapshot Datetime",
        "Snapshot DateTime",
        "Snapshot Timestamp",
        "Current Candle Datetime",
        "Current Candle DateTime",
        "Current Candle Timestamp",
        "Candle Datetime",
        "Candle DateTime",
        "Candle Time",
        "Completed Candle Datetime",
        "Completed Candle DateTime",
        "Completed Candle Time",
        "Datetime",
        "DateTime",
        "datetime",
        "Timestamp",
        "timestamp",
        "Completed Candle",
    )

    resolved = (
        _resolve_datetime_from_frame(
            ranking,
            candidates,
        )
    )

    if resolved is not None:
        return resolved

    evidence = state.get(
        "field3_regime_evidence_v2"
    )

    resolved = (
        _resolve_datetime_from_frame(
            evidence,
            candidates,
        )
    )

    if resolved is not None:
        return resolved

    state_keys = (
        "field3_current_candle_datetime",
        "field3_current_candle_datetime_20260722",
        "field3_current_candle_timestamp",
        "current_candle_datetime",
        "current_candle_time",
        "current_candle_timestamp",
        "field3_candle_datetime",
        "field3_candle_time",
        "field3_candle_timestamp",
        "completed_candle_datetime",
        "completed_candle_time",
        "completed_candle_timestamp",
        "last_candle_datetime",
        "last_candle_time",
        "last_candle_timestamp",
        "last_completed_candle_datetime",
        "last_completed_candle_time",
        "current_datetime",
        "current_timestamp",
    )

    for key in state_keys:

        parsed = (
            _normalize_datetime_value(
                state.get(key)
            )
        )

        if parsed is not None:
            return parsed

    return None


# ============================================================================
# Historical storage
# ============================================================================


def _hourly_entry_export(frame):
    # Export every raw row and all 240 columns; portfolio admission is separate.
    return frame.copy() if isinstance(frame,pd.DataFrame) else pd.DataFrame()



# ============================================================================
# Excel styling
# ============================================================================

def _style_excel_sheet(
    worksheet: Any,
    dataframe: pd.DataFrame,
) -> None:

    if (
        dataframe.empty
        or PatternFill is None
    ):
        return

    fill_header = PatternFill(
        fill_type="solid",
        fgColor="D9EAF7",
    )

    fill_min = PatternFill(
        fill_type="solid",
        fgColor="C6EFCE",
    )

    fill_max = PatternFill(
        fill_type="solid",
        fgColor="FFC7CE",
    )

    fill_match = PatternFill(
        fill_type="solid",
        fgColor="DDEBF7",
    )

    fill_top = PatternFill(
        fill_type="solid",
        fgColor="E2F0D9",
    )

    fill_bottom = PatternFill(
        fill_type="solid",
        fgColor="FCE4D6",
    )

    fill_allow = PatternFill(
        fill_type="solid",
        fgColor="C6EFCE",
    )

    fill_disallow = PatternFill(
        fill_type="solid",
        fgColor="FFC7CE",
    )

    fill_s1 = PatternFill(
        fill_type="solid",
        fgColor="FFF2CC",
    )

    fill_s2 = PatternFill(
        fill_type="solid",
        fgColor="FCE4D6",
    )

    fill_s3 = PatternFill(
        fill_type="solid",
        fgColor="E4DFEC",
    )

    fill_none = PatternFill(
        fill_type="solid",
        fgColor="F2F2F2",
    )

    for cell in worksheet[1]:

        cell.fill = fill_header

        if Font is not None:
            cell.font = Font(
                bold=True
            )

        if Alignment is not None:
            cell.alignment = Alignment(
                horizontal="center",
                vertical="center",
            )

    # ----------------------------------------------------------------------
    # Numeric extremes
    # ----------------------------------------------------------------------

    extremes: dict[
        str,
        tuple[Any, Any],
    ] = {}

    for column in (
        MIDDLE_NUMERIC_HIGHLIGHT_COLUMNS
    ):

        if column not in dataframe.columns:
            continue

        values = pd.to_numeric(
            dataframe[column],
            errors="coerce",
        ).dropna()

        if values.empty:
            continue

        extremes[column] = (
            values.min(),
            values.max(),
        )

    # ----------------------------------------------------------------------
    # Matching bias rows
    # ----------------------------------------------------------------------

    matching_indexes: set[Any] = set()

    if (
        "Middle Regime Bias"
        in dataframe.columns
        and
        "Higher Standard Regime Bias"
        in dataframe.columns
    ):

        middle_bias = (
            dataframe[
                "Middle Regime Bias"
            ]
            .astype(str)
            .str.strip()
            .str.upper()
        )

        higher_bias = (
            dataframe[
                "Higher Standard Regime Bias"
            ]
            .astype(str)
            .str.strip()
            .str.upper()
        )

        matching_indexes = set(
            dataframe.index[
                middle_bias.eq(
                    higher_bias
                )
            ]
        )

    # ----------------------------------------------------------------------
    # Top / bottom
    # ----------------------------------------------------------------------

    top_indexes: set[Any] = set()
    bottom_indexes: set[Any] = set()

    if (
        MIDDLE_AGE_RANK_COLUMN
        in dataframe.columns
    ):

        ranks = pd.to_numeric(
            dataframe[
                MIDDLE_AGE_RANK_COLUMN
            ],
            errors="coerce",
        ).dropna()

        if not ranks.empty:

            ordered = (
                ranks
                .sort_values()
                .index
                .tolist()
            )

            top_indexes = set(
                ordered[:5]
            )

            bottom_indexes = set(
                ordered[-5:]
            )

    # ----------------------------------------------------------------------
    # Rows
    # ----------------------------------------------------------------------

    for excel_row, df_index in enumerate(
        dataframe.index,
        start=2,
    ):

        if (
            df_index
            in matching_indexes
        ):
            row_fill = fill_match

        elif (
            df_index
            in top_indexes
        ):
            row_fill = fill_top

        elif (
            df_index
            in bottom_indexes
        ):
            row_fill = fill_bottom

        else:
            row_fill = None

        if row_fill is not None:

            for cell in worksheet[
                excel_row
            ]:

                cell.fill = row_fill

        # --------------------------------------------------------------
        # Numeric min/max
        # --------------------------------------------------------------

        for column, (
            minimum,
            maximum,
        ) in extremes.items():

            column_index = (
                dataframe.columns.get_loc(
                    column
                )
                + 1
            )

            value = pd.to_numeric(
                dataframe.loc[
                    df_index,
                    column,
                ],
                errors="coerce",
            )

            if pd.isna(value):
                continue

            cell = worksheet.cell(
                row=excel_row,
                column=column_index,
            )

            if (
                value == minimum
                and value == maximum
            ):
                cell.fill = fill_min

            elif value == minimum:
                cell.fill = fill_min

            elif value == maximum:
                cell.fill = fill_max

        # --------------------------------------------------------------
        # RAS
        # --------------------------------------------------------------

        if (
            RAS_DECISION_COLUMN
            in dataframe.columns
        ):

            ras_index = (
                dataframe.columns.get_loc(
                    RAS_DECISION_COLUMN
                )
                + 1
            )

            ras_cell = worksheet.cell(
                row=excel_row,
                column=ras_index,
            )

            ras_value = str(
                dataframe.loc[
                    df_index,
                    RAS_DECISION_COLUMN,
                ]
            ).upper()

            if ras_value == "ALLOW":
                ras_cell.fill = fill_allow

            else:
                ras_cell.fill = fill_disallow

        # --------------------------------------------------------------
        # Weighted risk decision
        # --------------------------------------------------------------

        if WEIGHTED_RISK_DECISION_COLUMN in dataframe.columns:
            weighted_index = dataframe.columns.get_loc(WEIGHTED_RISK_DECISION_COLUMN) + 1
            weighted_cell = worksheet.cell(row=excel_row, column=weighted_index)
            weighted_value = str(dataframe.loc[df_index, WEIGHTED_RISK_DECISION_COLUMN]).upper()
            weighted_cell.fill = fill_disallow if weighted_value == "BLOCK" else fill_allow

        if FINAL_ACTION_COLUMN in dataframe.columns:
            action_index = dataframe.columns.get_loc(FINAL_ACTION_COLUMN) + 1
            action_cell = worksheet.cell(row=excel_row, column=action_index)
            action_value = str(dataframe.loc[df_index, FINAL_ACTION_COLUMN]).upper()
            action_cell.fill = fill_disallow if action_value == "BLOCK" else fill_allow

        # --------------------------------------------------------------
        # Strategy
        # --------------------------------------------------------------

        if (
            STRATEGY_DECISION_COLUMN
            in dataframe.columns
        ):

            strategy_index = (
                dataframe.columns.get_loc(
                    STRATEGY_DECISION_COLUMN
                )
                + 1
            )

            strategy_cell = worksheet.cell(
                row=excel_row,
                column=strategy_index,
            )

            strategy = str(
                dataframe.loc[
                    df_index,
                    STRATEGY_DECISION_COLUMN,
                ]
            ).upper()

            if strategy.startswith("S1"):
                strategy_cell.fill = fill_s1

            elif strategy.startswith("S2"):
                strategy_cell.fill = fill_s2

            elif strategy.startswith("S3"):
                strategy_cell.fill = fill_s3

            elif strategy.startswith("S4"):
                strategy_cell.fill = fill_disallow

            else:
                strategy_cell.fill = fill_none

    # ----------------------------------------------------------------------
    # Width
    # ----------------------------------------------------------------------

    if (
        get_column_letter is not None
    ):

        for column_index, column_name in enumerate(
            dataframe.columns,
            start=1,
        ):

            maximum = len(
                str(column_name)
            )

            for cell in worksheet[
                get_column_letter(
                    column_index
                )
            ]:

                if cell.value is not None:

                    maximum = max(
                        maximum,
                        len(
                            str(
                                cell.value
                            )
                        ),
                    )

            worksheet.column_dimensions[
                get_column_letter(
                    column_index
                )
            ].width = min(
                max(
                    maximum + 2,
                    12,
                ),
                42,
            )

    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = (
        worksheet.dimensions
    )


def _dataframe_to_excel(
    dataframe: pd.DataFrame,
    sheet_name: str,
) -> bytes | None:

    if (
        Workbook is None
        or not isinstance(
            dataframe,
            pd.DataFrame,
        )
    ):
        return None

    workbook = Workbook()

    worksheet = workbook.active

    worksheet.title = (
        sheet_name[:31]
    )

    # Header
    for column_index, column_name in enumerate(
        dataframe.columns,
        start=1,
    ):

        worksheet.cell(
            row=1,
            column=column_index,
            value=str(
                column_name
            ),
        )

    # Data.  Excel/openpyxl does not accept timezone-aware datetime objects;
    # normalize every datetime-like value to a timezone-naive Python value (or
    # a formatted string) before assigning cells.
    for row_index, (_, row) in enumerate(
        dataframe.iterrows(),
        start=2,
    ):

        for column_index, value in enumerate(
            row,
            start=1,
        ):

            if isinstance(value, (pd.Timestamp,)):
                value = _normalize_datetime_value(value)
                if value is not None:
                    value = value.to_pydatetime().replace(tzinfo=None)
            elif isinstance(value, (np.datetime64,)):
                parsed = _normalize_datetime_value(value)
                value = parsed.to_pydatetime().replace(tzinfo=None) if parsed is not None else None
            elif getattr(value, "tzinfo", None) is not None:
                value = value.replace(tzinfo=None)
            try:
                if pd.isna(value):
                    value = None
            except Exception:
                pass

            if isinstance(value, (list, tuple, dict, set)):
                value = str(value)

            worksheet.cell(
                row=row_index,
                column=column_index,
                value=value,
            )

    _style_excel_sheet(
        worksheet,
        dataframe,
    )

    output = BytesIO()

    workbook.save(
        output
    )

    output.seek(0)

    return output.getvalue()


def _canonical_middle_export_frame(
    dataframe: pd.DataFrame,
    state: Mapping[str, Any] | None = None,
    *,
    datetime_first: bool = False,
) -> pd.DataFrame:
    """Return the exact Field 3 Middle layout used by the visible table.

    Risk/SL columns are added after the ranking builder, so relying on the
    dataframe's insertion order used to append SL near the end of CSV/XLSX
    exports.  Keep one explicit order for the UI and both download formats;
    unknown diagnostic columns are retained after the canonical columns.
    """
    if not isinstance(dataframe, pd.DataFrame):
        return pd.DataFrame()
    result = _sanitize_index_column_collision(dataframe.copy())
    result = _ensure_required_audit_columns(result)
    result = result.drop(columns=list(REMOVED_MIDDLE_COLUMNS), errors="ignore")
    preferred = [
        "Symbol",
        STRATEGY_DECISION_COLUMN,
        "Hourly 4 Entry",
        "Hourly Selection Rank",
        "Hourly Entry Origin",
        "Hourly Selected Count",
        "Strategy Hit Count",
        "Best Strategy Score",
        "Near Entry Score",
        "Hourly Selection Score",
        "Suggested TP",
        "Suggested SL",
        "Suggested TP Price",
        "Suggested SL Price",
        "24H Historical Range",
        "24H Range P85",
        "24H Volatility Move",
        "24H TP Distance",
        "24H SL Distance",
        "TP Target Horizon Hours",
        "24H TP Confidence",
        "Suggested TP Pips",
        "Suggested SL Pips", "24H Estimated Net Pip Potential", "24H ROMAD Proxy",
        "Preferred TP Horizon", "Expected TP Hours", "TP Median Reach Hours", "TP P75 Reach Hours",
        "TP First Rate", "SL First Rate", "SL Rebound To TP Rate", "SL Rebound Sample Count",
        "Required Structural SL", "Allowed Maximum SL", "SL Risk Cap Passed", "SL Reject Reason",
        "SL Structural Quality Score", "SL Liquidity Safety Score", "Suggested SL Quality Score",
        "Nearest TP Barrier Price", "TP Barrier Distance", "TP Barrier Strength", "TP Beyond Barrier",
        "TP Barrier Quality Passed", "TP Quality Score", "SL Quality Score", "TP/SL Pair Quality Score",
        "TP/SL Quality Level", "TP/SL Quality Reason", "TP/SL Sample Count", "TP/SL Engine",
        "Max Hold Hours",
        "Time Exit Hours",
        "Exit Scenario",
        MIDDLE_AGE_RANK_COLUMN,
        *MONTHLY_METADATA,
        *STRATEGY_EXPORT_COLUMNS,
        *STRATEGY_SCORE_COLUMNS.values(),
        "Lower Regime Bias",
        "Middle Regime Bias",
        "Higher Standard Regime Bias",
        CANDLE_AGE_COLUMN,
        STARTING_PRICE_COLUMN,
        "Hour",
        RAS_DECISION_COLUMN,
        CANDLE_STATISTICS_COLUMN,
        AVG_REGIME_CANDLE_COLUMN,
        COMPLETED_SAMPLE_DISPLAY_COLUMN,
        "Middle Standard Regime State",
        "Lower Standard Regime State",
        "Higher Standard Regime State",
        "Completed Candle",
        "Timeframe",
        *AUDIT_OHLC_COLUMNS,
    ]
    if datetime_first and "Datetime" in result.columns:
        preferred = ["Symbol"] + (["Datetime"] if "Datetime" in result.columns else []) + [c for c in preferred if c != "Symbol"]
    ordered = [column for column in preferred if column in result.columns]
    remaining = [column for column in result.columns if column not in ordered]
    return result[ordered + remaining].copy()


# ============================================================================
# Current Middle download
# ============================================================================

def render_middle_regime_download_button(
    st: Any,
    middle_age: pd.DataFrame,
) -> None:

    if (
        not isinstance(
            middle_age,
            pd.DataFrame,
        )
        or middle_age.empty
    ):
        return

    middle_age = _canonical_middle_export_frame(_hourly_entry_export(middle_age))

    # ----------------------------------------------------------------------
    # CSV — always render this independently of optional Excel support.
    # ----------------------------------------------------------------------

    try:
        csv = middle_age.to_csv(
            index=False,
            encoding="utf-8",
        )
    except Exception as exc:
        st.error(f"Middle Standard CSV could not be prepared: {type(exc).__name__}: {exc}")
        csv = None

    if csv is not None:

        st.download_button(
            label=(
                "📥 Download Middle Standard Regime Ranking CSV"
            ),
            data=csv,
            file_name=(
                "middle_standard_regime_ranking.csv"
            ),
            mime="text/csv",
            key=(
                "download_middle_standard_regime_csv"
            ),
            use_container_width=True,
        )

    # ----------------------------------------------------------------------
    # Colored Excel
    # ----------------------------------------------------------------------

    try:
        xlsx = _dataframe_to_excel(
            middle_age,
            "Middle Regime Ranking",
        )
    except Exception as exc:
        state_error = f"{type(exc).__name__}: {exc}"
        xlsx = None
        st.warning(f"Colored Excel is unavailable for this render: {state_error}")

    if xlsx is not None:

        st.download_button(
            label=(
                "🎨 Download Middle Standard Regime Colored Excel"
            ),
            data=xlsx,
            file_name=(
                "middle_standard_regime_ranking.xlsx"
            ),
            mime=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),
            key=(
                "download_middle_standard_regime_xlsx"
            ),
            use_container_width=True,
        )


# ============================================================================
# Main render
# ============================================================================


# ============================================================================
# Cycle 12 -- entry-check banner + time columns (above Middle ranking table).
# ONE condition: core.cycle12_best.is_entry_check_time / check_time_status.
# The banner never breaks the page: any failure degrades to a small caption.
# ============================================================================

def _best_n_label(system_id):
    """Verified position-sizing Best N for a system id, as display text.

    Source of truth: core.signal_mode.best_n_for_system (the winners'
    sizing values from Report Book V3). Systems without a verified
    value show an em dash rather than an unverified number.
    """
    try:
        from core.signal_mode import best_n_for_system
        n = best_n_for_system(system_id)
    except Exception:
        n = None
    if not n:
        return "\u2014"
    try:
        # 2026-10-26: Best N is now a float (full N divided by 3) --
        # display with 2 decimals instead of the raw long float.
        return f"{float(n):.2f}"
    except Exception:
        return str(n)


def _age_text(mins):
    """Human age for a minute count: '45 min ago', '3h 05m ago', '2d 4h ago'."""
    try:
        m = max(0, int(mins))
    except Exception:
        return "\u2014"
    if m < 60:
        return f"{m} min ago"
    if m < 1440:
        return f"{m // 60}h {m % 60:02d}m ago"
    return f"{m // 1440}d {(m % 1440) // 60}h ago"


def _window_header_html(payload, win_ts, age_min, mins_ago, system_id, live_tag):
    """Header line above a cycle signals table.

    Shows the LATEST CHECK time of the stored window (MMT) with NO time
    limit -- the 2-hour expiry was removed on the user's order
    (2026-10-21) -- plus the window's age, when it was evaluated, the
    symbol count and the system's verified Best N.
    """
    try:
        mmt_ts = win_ts + pd.Timedelta(hours=6, minutes=30)
        check_txt = mmt_ts.strftime("%Y-%m-%d %H:%M")
    except Exception:
        check_txt = str(payload.get("window_mmt", "\u2014"))
    return (
        "<div style='font-size:13px;color:#334155;margin:-6px 0 8px 0;'>"
        f"Latest check <b>{check_txt} MMT</b> \u00b7 {_age_text(age_min)} \u00b7 "
        f"evaluated {_age_text(mins_ago)} \u00b7 "
        f"{payload.get('n_symbols', '\u2014')} symbols \u00b7 "
        f"Best N <b>{_best_n_label(system_id)}</b>{live_tag}</div>"
    )


def _cycle12_latest_candle(middle_age):
    """Newest completed-candle timestamp found in the ranking frame, or None."""
    try:
        for col in ("signal_available_at", "signal_at", "Datetime", "check_at"):
            if col in middle_age.columns:
                s = pd.to_datetime(middle_age[col], utc=True, errors="coerce").dropna()
                if len(s):
                    return s.max()
    except Exception:
        return None
    return None


def _cycle12_next_check(now_utc):
    """Next entry-window time (H:00 UTC) at/after now, over the ACTIVE system's hours."""
    try:
        from core.signal_mode import next_entry_time
        return next_entry_time(now_utc)
    except Exception:
        pass
    try:
        from core.signal_mode import active_check_hours
        ALL_CHECK_HOURS = active_check_hours()
    except Exception:
        # No honest hardcoded fallback exists (hours differ per month);
        # signal_mode is the only source. Empty -> caller gets None.
        ALL_CHECK_HOURS = ()
    if not ALL_CHECK_HOURS:
        return None
    cand = []
    base = now_utc.replace(second=0, microsecond=0)
    for day_off in (0, 1, 2, 3):
        day = (base + pd.Timedelta(days=day_off)).normalize()
        if day.weekday() >= 5:
            continue
        for h in ALL_CHECK_HOURS:
            ts = day + pd.Timedelta(hours=h)
            if ts >= base:
                cand.append(ts)
    return min(cand) if cand else None


def _render_cycle12_check_banner(st, candle_age_txt=None):
    """Light entry-window banner above the signals table.

    Entry windows are H:00:00-H:04:59 UTC on the ACTIVE system's check
    hours (core.signal_mode.active_check_hours -- the current registry
    cycle of the month; e.g. November cycle93aj: 13/15/17 UTC ->
    19:30/21:30/23:30 MMT). The backtest
    enters at the H:00 candle open, so the banner, clocks and countdown
    all follow H:00 -- never H:30.

    candle_age_txt: optional precomputed "X old" string; when None the
    box shows a neutral placeholder instead of rendering empty.
    """
    try:
        import datetime as _dt
        import pandas as _pd
        from core.signal_mode import (
            active_system, is_active_check_time, next_entry_time,
            entry_windows_mmt, ENTRY_WINDOW_MINUTES,
        )
        now = _dt.datetime.now(_dt.timezone.utc)
        now_pd = _pd.Timestamp(now)
        in_window = bool(is_active_check_time(now_pd))
        sys_name = {
            "cycle60k": "January \u00b7 Cycle 60K (JSTACK-WPC-B0W40-{NDC,BMRNB,NF}-NR-MRP15-3TF-ECE-F30)",
            "cycle85s": "February \u00b7 Cycle 85S (FSTACK-BMRNB0.00-3TF-NF15-ECE-F30)",
            "cycle86o": "March \u00b7 Cycle 86O (CELLEXC-F30)",
            "cycle87p": "April \u00b7 Cycle 87P (ASTACK-F18)",
            "cycle88t": "May \u00b7 Cycle 88T (MSTACK-F10)",
            "cycle89x": "June \u00b7 Cycle 89X (JuneStack-DPF20C25-F20)",
            "cycle89y": "June \u00b7 Cycle 89Y (Jun100B Round 16, 07:30/21:30/00:30, TP99/SL33 RR 1:3)",
            "cycle78m": "July \u00b7 Cycle 78M (JSTACK-F10)",
            "cycle67w": "August \u00b7 Cycle 67W (WSTACK-D15-F40)",
            "cycle67y": "August \u00b7 Cycle 67Y (Aug50B Round 50, 07:30/22:30/23:30, TP99/SL33 RR 1:3)",
            "cycle91z": "September \u00b7 Cycle 91Z (SSTACK-F10)",
            "cycle92l": "October \u00b7 Cycle 92L (OSTACK-N5-F10)",
            "cycle92y": "October \u00b7 Cycle 92Y (Oct50B Round 38, 21:30/23:30/00:30, TP99/SL33 RR 1:3)",
            "cycle93aj": "November \u00b7 Cycle 93AJ (NovStack-DFC-PARB-3TF-F30)",
            "cycle93y": "November \u00b7 Cycle 93Y (Nov50B Round 17, 19:30/21:30/23:30, TP99/SL33 RR 1:3)",
            "cycle94t": "December \u00b7 Cycle 94T (DSTACK-BMR0-NFC-DENS0-MNF35.00-3TF-F30)",
            "cycle94u": "December \u00b7 Cycle 94U (bj3 precheck score system, TP90/SL30)",
            "cycle94v": "December \u00b7 Cycle 94V (combined: 94U 17:30 + 94W 19:30 + 94X 20:30, RR 1:3)",
            "cycle94y": "December \u00b7 Cycle 94Y (Dec50B Round 4, 17:30/19:30/20:30, TP99/SL33 RR 1:3)",
        }.get(active_system(), active_system())

        def _mmt(ts):
            t = _pd.Timestamp(ts)
            if t.tzinfo is None:
                t = t.tz_localize("UTC")
            return (t.tz_convert("UTC") + _pd.Timedelta(hours=6, minutes=30)).tz_localize(None)

        # Clock boxes removed (user order 2026-11-16): the header strip
        # carries only the NEXT ENTRY countdown, the candle-age state
        # and Best N -- no MMT/UTC wall clocks.

        # Candle-age box: driven by the caller (Cycle 22 H1 fetch); never
        # renders empty -- falls back to a neutral placeholder.
        age_txt = str(candle_age_txt) if candle_age_txt else "—"
        try:
            stale = bool(age_txt.endswith("old") and float(age_txt.split("m")[0]) > 90)
        except Exception:
            stale = False

        if in_window:
            t = now_pd.tz_localize(None) if now_pd.tzinfo is not None else now_pd
            window_end = t.replace(second=0, microsecond=0) + _pd.Timedelta(minutes=ENTRY_WINDOW_MINUTES)
            left = window_end - t.replace(tzinfo=None)
            left_s = max(0, int(left.total_seconds()))
            title, title_bg, title_bd = ("🟢 ENTER NOW", "#dcfce7", "#16a34a")
            status_box = (f"<b>🟢 ENTER NOW</b><br><span style='font-size:11px;'>"
                          f"window ends in {left_s // 60:02d}:{left_s % 60:02d}</span>")
        else:
            nxt = next_entry_time(now_pd)
            if nxt is not None:
                nxt_mmt = _mmt(nxt.tz_localize("UTC")).strftime("%H:%M")
                delta = nxt.tz_localize("UTC") - now_pd
                s = max(0, int(delta.total_seconds()))
                cd = f"{s // 3600:02d}:{(s % 3600) // 60:02d}:{s % 60:02d}"
                status_box = (f"<b>⚪ NEXT ENTRY</b><br><span style='font-size:11px;'>"
                              f"{nxt_mmt} MMT · in {cd}</span>")
            else:
                status_box = "<b>⚪ NEXT ENTRY</b><br><span style='font-size:11px;'>—</span>"
            title, title_bg, title_bd = ("⚪ WAITING FOR ENTRY WINDOW", "#f1f5f9", "#64748b")

        age_box = (f"📊 <b>{age_txt}</b>" if not stale
                   else f"⚠️ <b>{age_txt}</b><br><span style='font-size:11px;'>stale — refresh</span>")
        try:
            from core.signal_mode import best_n_for_system as _best_n_fn
            _bn_val = _best_n_fn(active_system())
        except Exception:
            _bn_val = None
        # 2026-10-26: Best N is a float (N divided by 3) -- 2 decimals.
        try:
            _bn_txt = f"{float(_bn_val):.2f}" if _bn_val else "\u2014"
        except Exception:
            _bn_txt = str(_bn_val) if _bn_val else "\u2014"
        bestn_box = (f"\U0001f3af <b>Best N {_bn_txt}</b><br>"
                     f"<span style='font-size:11px;'>position sizing</span>")
        # Glass styling (UI overhaul, user order 2026-11-16): frosted
        # translucent boxes over the page gradient instead of flat
        # white cards.
        box = ("<div style='background:rgba(255,255,255,.55);"
               "border:1px solid rgba(255,255,255,.65);border-radius:12px;"
               "box-shadow:0 4px 14px rgba(15,23,42,.06);"
               "backdrop-filter:blur(10px) saturate(150%);"
               "-webkit-backdrop-filter:blur(10px) saturate(150%);"
               "padding:6px 10px;text-align:center;min-width:86px;flex:1 1 0;'>"
               "<span style='font-size:13px;color:#0f172a;'>{}</span></div>")
        _title_rgba = ("rgba(220,252,231,.55)" if title_bg == "#dcfce7"
                       else "rgba(241,245,249,.55)")
        st.markdown(
            f"<div style='background:{_title_rgba};"
            f"border:1px solid {title_bd};border-radius:14px;"
            f"box-shadow:0 8px 24px rgba(15,23,42,.07);"
            f"backdrop-filter:blur(14px) saturate(160%);"
            f"-webkit-backdrop-filter:blur(14px) saturate(160%);"
            f"padding:10px 12px;margin:6px 0 8px 0;'>"
            f"<div style='font-size:16px;font-weight:800;color:#0f172a;margin-bottom:8px;'>{title}"
            f"<span style='font-weight:400;font-size:12px;color:#475569;'> · {sys_name}</span></div>"
            f"<div style='display:flex;flex-wrap:wrap;gap:6px;'>"
            + box.format(status_box)
            + box.format(age_box)
            + box.format(bestn_box)
            + f"</div></div>",
            unsafe_allow_html=True,
        )
        st.caption("Entry windows (MMT): " + " · ".join(entry_windows_mmt())
                   + " — entries at the candle open, backtest-matched.")
    except Exception:
        st.caption("Entry-window banner unavailable (time helpers failed to load).")


def _cycle12_add_time_columns(frame):
    """Add Myanmar Time / MetaTrader Time / Entry Check Time (Yes/No)
    columns to a ranking-table copy. Per-row time comes from the row's
    own check/signal timestamp when present, else now (UTC)."""
    out = frame.copy()
    try:
        from core.cycle12_best import is_entry_check_time, to_myanmar, to_metatrader
        import datetime as _dt
        now = _dt.datetime.now(_dt.timezone.utc)
        stamps = None
        for col in ("check_at", "signal_available_at", "signal_at", "Datetime"):
            if col in out.columns:
                stamps = pd.to_datetime(out[col], utc=True, errors="coerce")
                break
        if stamps is None or stamps.isna().all():
            stamps = pd.Series([pd.Timestamp(now)] * len(out), index=out.index)
        stamps = stamps.fillna(pd.Timestamp(now))
        out["Myanmar Time"] = [to_myanmar(s).strftime("%Y-%m-%d %H:%M") for s in stamps]
        out["MetaTrader Time"] = [to_metatrader(s).strftime("%Y-%m-%d %H:%M") for s in stamps]
        try:
            from core.signal_mode import is_active_check_time as _win_check
            out["Entry Check Time (Yes/No)"] = [
                "Yes" if _win_check(s) else "No" for s in stamps
            ]
        except Exception:
            out["Entry Check Time (Yes/No)"] = [
                "Yes" if is_entry_check_time(s) else "No" for s in stamps
            ]
    except Exception:
        out["Myanmar Time"] = "n.a."
        out["MetaTrader Time"] = "n.a."
        out["Entry Check Time (Yes/No)"] = "n.a."
    return out


_CYCLE22_PANEL_SYMBOLS = (
    "AUDCAD", "AUDCHF", "AUDJPY", "AUDNZD", "AUDUSD", "CHFJPY", "EURAUD",
    "EURCAD", "EURCHF", "EURGBP", "EURJPY", "EURNZD", "EURUSD", "GBPJPY",
    "GBPUSD", "NZDCAD", "NZDUSD", "USDCAD", "USDCHF", "USDJPY",
    # 2026-10-27 (29-symbol build, user order): the 8 NEW8 FX crosses
    # the installed layers trade. 2026-10-27 (two-phase update,
    # Phase 2, user order): DXY removed -- panels read exactly the
    # 28 FX symbols.
    "CADCHF", "CADJPY", "GBPAUD", "GBPCAD", "GBPCHF",
    "GBPNZD", "NZDCHF", "NZDJPY",
)

# The 28 FX symbols a panel needs for a complete evaluation --
# the full panel set (Phase 2, 2026-10-27: completeness is
# judged on exactly these 28).
_CYCLE22_REQUIRED_SYMBOLS = tuple(_CYCLE22_PANEL_SYMBOLS)
_C22_N_FETCH = len(_CYCLE22_PANEL_SYMBOLS)
_C22_N_REQ = len(_CYCLE22_REQUIRED_SYMBOLS)

# Readiness floor for the COMBINED panels (2026-11-16 fix, user
# order): a check window evaluates when at least this many of the
# 28 required symbols carry the check candles; a symbol without
# them simply cannot fire and shows as "No data" in the check
# ranking. 20 is the line the app already uses elsewhere for an
# incomplete calculation (the eval-history table calls a window
# with < 20 evaluable symbols "Calculation incomplete"). Below
# the floor the window is still voided as a data failure, exactly
# as before: a broadly failed fetch leaves far fewer than 20
# symbols with the exact check candles, so broken data can never
# fire a window. (Before this fix the combined gate demanded all
# 28, and one symbol's missing candle -- GBPNZD on 2016-12-26 --
# voided whole windows the module itself would fill.)
_C22_MIN_EVALUABLE = 20


def _normalize_c22_frame(df):
    from core.check_candle_runtime import normalize_ohlc
    return normalize_ohlc(df, min_bars=50)


def _render_symbols_loaded_box(st, context, state=None):
    """Small clean box: how many symbols were successfully loaded.

    Count fix (user order 2026-11-16): the chip used to read
    ``completed_symbols or loaded_symbols`` from the DB universe --
    the completed *calculation* generation covers only the
    20-symbol sidebar universe, so the chip stuck at "20/28" even
    when all 28 panel symbols had loaded history. The display now
    counts every required symbol that ANY truthful source reports
    as holding loaded history: the DB universe's loaded and
    completed sets, the canonical loader's loaded set in session
    state, and the check runtime's own per-symbol load record
    (written from the actual frames used). Display only -- the
    20/28 readiness floor and all evaluation logic are untouched.
    """
    try:
        required = [str(s).upper() for s in _CYCLE22_REQUIRED_SYMBOLS]
        req_set = set(required)
        have = set()
        for src in (getattr(context, "loaded_symbols", None),
                    getattr(context, "completed_symbols", None)):
            for sym in (src or ()):
                s = str(sym).upper()
                if s in req_set:
                    have.add(s)
        if state is None:
            try:
                state = st.session_state
            except Exception:
                state = None
        if isinstance(state, Mapping):
            for sym in (state.get("canonical_loaded_symbols") or ()):
                s = str(sym).upper()
                if s in req_set:
                    have.add(s)
            book = state.get("check_data_load_status")
            if isinstance(book, dict):
                for _tf, per_sym in book.items():
                    if not isinstance(per_sym, dict):
                        continue
                    for sym, entry in per_sym.items():
                        s = str(sym).upper()
                        if (s in req_set and isinstance(entry, dict)
                                and entry.get("candles") == "loaded"):
                            have.add(s)
        failed = context.failed_symbols if isinstance(
            getattr(context, "failed_symbols", None), dict) else {}
        n_fail = sum(1 for s in failed if str(s).upper() in req_set
                     and str(s).upper() not in have)
        # Ground-truth source (fix 2026-11-26): the records/context
        # above are per-timeframe load paperwork and can lag or lose
        # a publish, which is how this chip could show 20/28 while
        # the candle store already held all 28 symbols' history
        # (verified against the boot snapshot: 28/28 x H1/M15/M5).
        # A required symbol with a valid H1 frame in the store HAS
        # loaded history by definition -- count it.
        try:
            from core.data.candle_repository import CandleRepository
            from core.data.deployment_migrations_20260705 import (
                DEFAULT_DB_PATH as _DB_PATH,
            )
            from core.multi_symbol_load_manager_20260707 import (
                is_valid_candle_df as _is_valid_frame,
            )
            # Light construction (speed fix 2026-11-28): this display
            # chip counts what is already in the store; it must never
            # trigger the cache restore or the deployment migration
            # on the paint path. The background restore kicked off at
            # app start fills the store in when ready.
            _repo = CandleRepository(_DB_PATH, ensure_cache=False,
                                     migrate=False)
            for _sym in required:
                if _sym in have:
                    continue
                _frame = _repo.load(_sym, "H1", limit=600,
                                    completed_only=False)
                if _is_valid_frame(_frame, min_rows=50):
                    have.add(_sym)
        except Exception:
            pass
        n_ok, n_cfg = len(have), len(required)
        txt = f"📊 <b>{n_ok}/{n_cfg}</b> symbols with loaded history"
        if n_fail:
            txt += f" <span style='color:#b91c1c;'>({n_fail} failed)</span>"
        # No silent shortfall (fix 2026-11-26): name the symbols
        # that have no loaded history yet.
        missing = [s for s in required if s not in have]
        if missing:
            txt += (f" <span style='color:#b91c1c;'>missing: "
                    f"{', '.join(missing)}</span>")
        st.markdown(
            "<div style='background:rgba(255,255,255,.55);"
            "border:1px solid rgba(255,255,255,.65);border-radius:10px;"
            "box-shadow:0 4px 14px rgba(15,23,42,.06);"
            "backdrop-filter:blur(10px) saturate(150%);"
            "-webkit-backdrop-filter:blur(10px) saturate(150%);"
            "padding:5px 12px;margin:0 0 6px 0;display:inline-block;'>"
            f"<span style='font-size:13px;color:#0f172a;'>{txt}</span></div>",
            unsafe_allow_html=True,
        )
    except Exception:
        return


# Cycle 24 (R4A01) parallel state -- own keys so the Cycle 22 path is untouched.
try:
    # Single source of truth: core/cycle24_best.py (R4A01: hours 15/17/18 UTC).
    from core.cycle24_best import CYCLE24_CHECK_HOURS as _C24_CHECK_HOURS
except Exception:
    _C24_CHECK_HOURS = (15, 17, 18)


def _c22_window_mmt_label(hour_utc):
    """MMT 'HH:MM' label for an entry-window UTC hour (UTC+6:30)."""
    m = (int(hour_utc) * 60 + 390) % 1440
    return f"{m // 60:02d}:{m % 60:02d}"


def _fetch_c22_frames(state, need_candles=None):
    from core.check_candle_runtime import fetch_check_frames
    _cb = None
    try:
        _cb = state.get("_check_async_progress_cb_20261201")
    except Exception:
        _cb = None
    frames, latest, diag = fetch_check_frames(
        state, _CYCLE22_PANEL_SYMBOLS, need_candles, progress_cb=_cb)
    # FIX Dec 1 (freeze): the fetch is done — the evaluation that
    # follows runs on the same background thread; report the phase
    # so the progress line keeps moving instead of freezing on
    # the last fetch count.
    if _cb is not None:
        try:
            _cb("evaluating", 0, 0, "")
        except Exception:
            pass
    # 2026-11-16 repair (app migration): the ported cycle modules
    # convert the H1 frames through _bars_from_frame, which reads the
    # time from a "Datetime" COLUMN; the runtime's normalized frames
    # carry the time only in the index, so every module silently
    # received zero H1 bars and no panel could ever fire. Hand the
    # evaluation copies that carry the time as a column as well
    # (index kept -- readiness, candle-age and display code all read
    # the index exactly as before). Same repair on the M15 route:
    # see fetch_m15_frames in core/check_candle_runtime.py.
    out = {}
    for _sym, _f in (frames or {}).items():
        try:
            out[_sym] = _f.assign(Datetime=_f.index)
        except Exception:
            out[_sym] = _f
    return out, latest, diag


def _require_check_frames(frames, need):
    needed = set(pd.Timestamp(t) for t in need)
    if any(sym not in frames or not needed.issubset(frames[sym].index)
           for sym in _CYCLE22_REQUIRED_SYMBOLS):
        raise ValueError("check_candles_incomplete")


def _require_evaluator_status(frame):
    if isinstance(frame, pd.DataFrame) and frame.attrs.get("status"):
        raise ValueError("feature_data_incomplete")


def _c22_signals_to_display(entries):
    """Add human TP/SL price columns to an evaluated signals frame."""
    import pandas as _pd
    from core.cycle12_best import pip_size as _pip_size
    if entries is None or not isinstance(entries, _pd.DataFrame) or entries.empty:
        return _pd.DataFrame(columns=["Quick look", "Symbol", "Direction", "Strategy", "Entry", "TP", "SL", "Score"])
    rows = []
    for _, r in entries.iterrows():
        try:
            sym = str(r["symbol"]).upper()
            d = str(r["direction"]).upper()
            entry = float(r["entry_px"])
            tp_p = float(r["tp_pips"])
            sl_p = float(r["sl_pips"])
            score = float(r.get("score", 0.0))
            pip = _pip_size(sym)
            if d == "BUY":
                tp_x, sl_x = entry + tp_p * pip, entry - sl_p * pip
            else:
                tp_x, sl_x = entry - tp_p * pip, entry + sl_p * pip
            dec = 3 if pip >= 0.01 else 5
            strat = "\u2014"
            for _col in ("equation", "strategy", "Equation ID", "strategy_id"):
                try:
                    _v = r.get(_col)
                except Exception:
                    _v = None
                if _v is not None and str(_v).strip() not in ("", "nan", "None"):
                    strat = str(_v)
                    break
            _tp_disp = round(tp_x, dec)
            _sl_disp = round(sl_x, dec)
            rows.append({
                # Front quick-look column (user format, 2026-10-22):
                # EURUSD-B-T<tp>,S<sl> -- symbol, bias B/S, TP after T, SL after S.
                "Quick look": (f"{sym}-{'B' if d == 'BUY' else 'S'}-"
                               f"T{_tp_disp:.{dec}f},S{_sl_disp:.{dec}f}"),
                "Symbol": sym,
                "Direction": d,
                "Strategy": strat,
                "Entry": round(entry, dec),
                "TP": _tp_disp,
                "SL": _sl_disp,
                "Score": round(score, 1),
            })
        except Exception:
            continue
    return _pd.DataFrame(rows, columns=["Quick look", "Symbol", "Direction", "Strategy", "Entry", "TP", "SL", "Score"])


def _tpsl_prices(symbol, direction, entry, tp=None, sl=None,
                 tp_pips=None, sl_pips=None):
    """(tp_price, sl_price, decimals) for a displayed pick
    (user order 2026-11-28: TP and SL beside every entry).
    The record's own TP/SL values win; otherwise the system's
    standing rule — TP = entry ± 90 pips, SL = entry ∓ 30
    pips, or the record's own tp_pips/sl_pips when it carries
    them (pip = 0.01 for JPY pairs, 0.0001 otherwise, via the
    app's own pip_size). Returns None when no price can be
    derived. Never raises."""
    try:
        from core.cycle12_best import pip_size as _pip_size
        e = float(entry)
        pip = _pip_size(str(symbol).upper())
        dec = 3 if pip >= 0.01 else 5
        buy = str(direction).upper() == "BUY"

        def _num(v):
            try:
                f = float(v)
                return f if f == f else None
            except Exception:
                return None

        tpv, slv = _num(tp), _num(sl)
        if tpv is None:
            p = _num(tp_pips)
            tpv = e + (p if p is not None else 90.0) * pip \
                * (1 if buy else -1)
        if slv is None:
            p = _num(sl_pips)
            slv = e - (p if p is not None else 30.0) * pip \
                * (1 if buy else -1)
        return round(tpv, dec), round(slv, dec), dec
    except Exception:
        return None


def _tpsl_text(symbol, direction, entry, tp=None, sl=None,
               tp_pips=None, sl_pips=None):
    """"TP <price> · SL <price>" for a pick, or "" when no
    prices can be derived."""
    r = _tpsl_prices(symbol, direction, entry, tp, sl,
                     tp_pips, sl_pips)
    if not r:
        return ""
    tpv, slv, dec = r
    return f"TP {tpv:.{dec}f} · SL {slv:.{dec}f}"


def _moved_text_safe(symbol, direction, entry):
    """Moved-since-entry text for a displayed pick (user
    order 2026-11-28): "moved: +X.X pips" against the latest
    price in the app's local candle store, or "moved: —"
    when no later price exists. Local read only (the shared
    core.data.moved_pips helper) — no provider call is ever
    made for this figure. Never raises."""
    try:
        from core.data.moved_pips import moved_text as _mt
        return _mt(symbol, direction, entry)
    except Exception:
        return "moved: —"


def _floating_net_text_safe(symbol, direction, entry):
    """Floating net for a displayed pick (Dec 1, Liam):
    "floating net: +X.X pips (after 2.5 cost)" — the moved
    pips net of the 2.5-pip trade cost, at the latest locally
    stored price. "" when no later price exists. Local read
    only — no provider call is ever made for this figure.
    Never raises."""
    try:
        from core.replay_section import (
            floating_net_text as _fnt)
        return _fnt(symbol, direction, entry)
    except Exception:
        return ""


def _net_line_safe(pick):
    """One-line net for a displayed manual-calculation pick:
    the attached settled/floating net when the calculation
    attached one, else the local floating net. "" when
    neither exists. Never raises."""
    try:
        net = (pick or {}).get("net") or {}
        if net.get("text"):
            return str(net["text"])
        return _floating_net_text_safe(
            pick.get("symbol"), pick.get("direction"),
            pick.get("entry_px"))
    except Exception:
        return ""


def _eval_test_status(res):
    """Full-way test verdict for a calculated result dict
    (user order 2026-11-28): PASS when the evaluation
    completed (its 28/28 gate was reached — the calculators
    only return a non-DATA-ERROR status after the full
    chain ran), FAIL with the reason kept when it did not.
    A result with no status yields no verdict — a PASS is
    never fabricated for an unevaluated window."""
    try:
        status = str((res or {}).get("status") or "")
        if status == "DATA ERROR":
            return "FAIL", str(
                (res or {}).get("missing")
                or "DATA ERROR — evaluation incomplete")
        if status:
            return "PASS", ""
    except Exception:
        pass
    return "", ""


def _fullway_test_verdict(payload):
    """Full-way test verdict for a LIVE window payload (user
    order 2026-11-28): the window's own evaluation status
    serves as its test status — PASS when the evaluation
    completed at the payload's own readiness floor, FAIL
    (reason kept) when the payload is a data failure. A
    payload that was never evaluated yields no verdict."""
    try:
        if not isinstance(payload, dict):
            return "", ""
        if payload.get("evaluated_at_utc") is None \
                and "n_evaluable" not in payload:
            return "", ""
        if _payload_data_failed(payload):
            err = str(((payload.get("diag") or {}).get(
                "evaluation_error") or ""))
            if err:
                return "FAIL", err
            return "FAIL", (
                f"price data incomplete — only "
                f"{payload.get('n_evaluable', 0)}/{_C22_N_REQ} "
                f"symbols ready (DATA ERROR)")
        return "PASS", ""
    except Exception:
        return "", ""


def _entry_row_colors(df):
    """Styler that colors a WHOLE entry row: light blue for BUY, light
    red for SELL (user order 2026-10-26). A row counts as an entry row
    when it carries an Entry price and a Buy/Sell direction; other rows
    stay uncolored. Used with st.table so the text renders as real HTML
    (the canvas grid smeared/overlapped text on the user's screen)."""
    def _row_style(row):
        try:
            d = str(row.get("Direction", "")).strip().lower()
            e = str(row.get("Entry", "")).strip()
            if e not in ("", "\u2014", "-", "None", "nan") and d == "buy":
                return ["background-color: #cfe8ff"] * len(row)
            if e not in ("", "\u2014", "-", "None", "nan") and d == "sell":
                return ["background-color: #ffd6d6"] * len(row)
        except Exception:
            pass
        return [""] * len(row)
    return df.style.apply(_row_style, axis=1)




_RANKING_COLUMNS = ["Quick look", "Rank", "Symbol", "Status", "Direction",
                    "Entry", "Signal close", "TP", "SL", "Score", "Equation"]


def _c22_build_check_ranking(sig, entries, frames, need):
    """Full per-symbol ranking for one evaluated check window.

    One row per evaluated symbol (every symbol in ``frames``), ordered the
    way the engine already orders candidates: the selected entry first,
    then the other firing candidates by score, then symbols whose entry
    condition was NOT met, then symbols whose candles were missing. Fired
    rows carry entry/TP/SL plus the Quick-look string; unmet rows stay
    present and explicitly marked, so the panel NEVER collapses to a bare
    text line (user order 2026-10-22, round 2). Pure display computation
    on already-fetched frames -- no provider calls, no re-evaluation.
    """
    import pandas as _pd
    cols = _RANKING_COLUMNS
    try:
        frames = frames or {}
        need_set = set()
        for c in (need or []):
            try:
                need_set.add(_pd.Timestamp(c).tz_localize(None))
            except Exception:
                pass
        evaluable, no_data = [], []
        for sym in _CYCLE22_REQUIRED_SYMBOLS:
            f = frames.get(sym)
            ok = False
            try:
                ok = f is not None and need_set.issubset(
                    set(_pd.Timestamp(t).tz_localize(None) for t in f.index))
            except Exception:
                ok = False
            (evaluable if ok else no_data).append(str(sym).upper())
        # Best firing candidate per symbol (highest score, engine order).
        best = {}
        if isinstance(sig, _pd.DataFrame) and not sig.empty \
                and "symbol" in sig.columns:
            _s = sig
            try:
                _s = sig.sort_values("score", ascending=False,
                                     kind="mergesort")
            except Exception:
                pass
            for _, r in _s.iterrows():
                s = str(r.get("symbol", "")).upper()
                if s and s not in best:
                    best[s] = r
        selected = []
        if isinstance(entries, _pd.DataFrame) and not entries.empty:
            for _, r in entries.iterrows():
                s = str(r.get("symbol", "")).upper()
                if s:
                    selected.append(s)
        selected_set = set(selected)
        # Display values (entry/TP/SL/Quick look) via the same formatter
        # as the signals table, for consistent prices everywhere.
        cand_rows = {}
        if best:
            _disp = _c22_signals_to_display(_pd.DataFrame(list(best.values())))
            if isinstance(_disp, _pd.DataFrame):
                for _, dr in _disp.iterrows():
                    cand_rows[str(dr.get("Symbol", "")).upper()] = dr
        rows = []
        rank = [0]

        def _push(sym, status):
            rank[0] += 1
            dr = cand_rows.get(sym)
            r = best.get(sym)
            f = frames.get(sym)
            entry_price = signal_close = "—"
            if f is not None and need_set and need_set.issubset(f.index):
                entry_price = float(f.loc[max(need_set), "Open"])
                signal_close = float(f.loc[min(need_set), "Close"])
            rows.append({
                "Rank": rank[0],
                "Symbol": sym,
                "Status": status,
                "Quick look": (str(dr.get("Quick look")) if dr is not None else "\u2014"),
                "Direction": (str(dr.get("Direction")) if dr is not None else "\u2014"),
                "Entry": (dr.get("Entry") if dr is not None else entry_price),
                "Signal close": signal_close,
                "TP": (dr.get("TP") if dr is not None else "\u2014"),
                "SL": (dr.get("SL") if dr is not None else "\u2014"),
                "Score": (dr.get("Score") if dr is not None else (0.0 if isinstance(entry_price, float) else "—")),
                "Equation": (str(r.get("equation")) if r is not None else "\u2014"),
            })

        for s in selected:
            _push(s, "\u2705 ENTRY")
        for s in sorted((s for s in best if s not in selected_set),
                        key=lambda s: -float(best[s].get("score", 0.0) or 0.0)):
            _push(s, "Fired \u2014 not selected")
        for s in evaluable:
            if s not in best:
                _push(s, "\u2014 No entry")
        for s in no_data:
            if s not in best:
                _push(s, "\u26a0 No data")
        return _pd.DataFrame(rows, columns=cols)
    except Exception:
        return _pd.DataFrame(columns=cols)


def _eval_history_db_path():
    """Persistent store for signal evaluation history (last 24h tables).

    Lives in the app's data area next to the candle repository DB, so the
    history survives app restarts. FOREX_EVAL_HISTORY_DB overrides the
    location (used by tests)."""
    import os as _os
    from pathlib import Path as _Path
    _env = _os.environ.get("FOREX_EVAL_HISTORY_DB")
    if _env:
        return _Path(_env)
    return (_Path(__file__).resolve().parents[1] / "data"
            / "signal_eval_history.sqlite3")


def _record_eval_history(sysname, payload, replace=True):
    """Persist one evaluation result (cycle, check window, x/28 evaluated,
    fired entries with Quick-look strings) into the local history store.
    Local sqlite only -- no provider calls. Never raises."""
    try:
        import json as _json
        import sqlite3 as _sq
        import pandas as _pd
        if not isinstance(payload, dict) or payload.get("window_utc") is None:
            return
        win_iso = _pd.Timestamp(payload["window_utc"]).tz_localize(None).isoformat()
        try:
            ev_iso = _pd.Timestamp(
                payload.get("evaluated_at_utc")).tz_localize(None).isoformat()
        except Exception:
            ev_iso = ""

        def _num(v):
            try:
                return float(v)
            except Exception:
                return v

        entries = []
        # (A stray st.caption(...) line copied from the panel
        # renderers used to sit here; `st` does not exist in
        # this scope, so it raised NameError on every call and
        # the function's own except swallowed it — the eval
        # history was never written. Removed 2026-11-27 as
        # part of the history save-back work: this function is
        # local sqlite only and renders nothing.)
        disp = payload.get("signals")
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            for _, r in disp.iterrows():
                try:
                    entries.append({
                        "symbol": str(r.get("Symbol", "")),
                        "direction": str(r.get("Direction", "")),
                        "entry": _num(r.get("Entry")),
                        "tp": _num(r.get("TP")),
                        "sl": _num(r.get("SL")),
                        "quick": str(r.get("Quick look", "")),
                    })
                except Exception:
                    continue
        # APP FILL (user order 2026-11-17): a filled entry is
        # recorded WITH its window, flagged "filled", so the
        # 24-hour day view shows it as the window's entry --
        # with its FILLED quick-look string, never as a fired
        # pick -- and later windows today can see the symbol
        # was already entered.
        _fe = payload.get("filled_entry")
        if isinstance(_fe, dict) and _fe.get("symbol"):
            try:
                entries.append({
                    "symbol": str(_fe.get("symbol", "")),
                    "direction": str(_fe.get("direction", "")),
                    "entry": _num(_fe.get("entry")),
                    "tp": _num(_fe.get("tp")),
                    "sl": _num(_fe.get("sl")),
                    "quick": str(_fe.get("quick", "")),
                    "filled": True})
            except Exception:
                pass

        def _int_or_none(v):
            try:
                return int(v)
            except Exception:
                return None

        # Full-way test verdict stored with the evaluation
        # (user order 2026-11-28): an explicit payload value
        # wins; otherwise it is derived from the evaluation's
        # OWN recorded facts — PASS only when the recorded
        # readiness reached the window's own gate (its
        # min_evaluable floor when it carries one, else the
        # symbol count, else 28/28) with no evaluation error;
        # FAIL (reason kept) when it fell short or errored.
        # No readiness recorded -> no verdict stored: a PASS
        # is never fabricated for an unevaluated window.
        _tst = str(payload.get("test_status") or "").strip().upper()
        _tsr = str(payload.get("test_reason") or "")
        if _tst not in ("PASS", "FAIL"):
            _nev_i = _int_or_none(payload.get("n_evaluable"))
            _floor_i = _int_or_none(payload.get("min_evaluable"))
            if _floor_i is None:
                _floor_i = _int_or_none(payload.get("n_symbols"))
            if _floor_i is None:
                _floor_i = _C22_N_REQ
            _derr = ""
            if isinstance(payload.get("diag"), dict):
                _derr = str(payload["diag"].get(
                    "evaluation_error") or "")
            if _derr:
                _tst, _tsr = "FAIL", _derr
            elif _nev_i is not None and _nev_i >= 0 \
                    and _nev_i >= _floor_i:
                _tst = "PASS"
            elif _nev_i is not None and _nev_i >= 0:
                _tst = "FAIL"
                if not _tsr:
                    _tsr = (f"evaluation incomplete \u2014 "
                            f"{_nev_i}/{_floor_i} symbols ready "
                            f"(DATA ERROR)")
            # A negative readiness (the backfill's "unknown"
            # marker for seeded last-entry rows) stores no
            # verdict at all.

        path = _eval_history_db_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        conn = _sq.connect(str(path), timeout=10)
        try:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS signal_eval_history ("
                "cycle TEXT NOT NULL, window_utc TEXT NOT NULL, "
                "window_mmt TEXT, evaluated_at_utc TEXT, n_symbols INTEGER, "
                "n_evaluable INTEGER, entries_json TEXT, "
                "PRIMARY KEY (cycle, window_utc))")
            for _col in ("test_status TEXT", "test_reason TEXT"):
                try:
                    conn.execute(
                        "ALTER TABLE signal_eval_history "
                        "ADD COLUMN " + _col)
                except Exception:
                    pass
            _verb = "INSERT OR REPLACE" if replace else "INSERT OR IGNORE"
            conn.execute(
                _verb + " INTO signal_eval_history"
                " (cycle, window_utc, window_mmt, evaluated_at_utc,"
                "  n_symbols, n_evaluable, entries_json,"
                "  test_status, test_reason)"
                " VALUES (?,?,?,?,?,?,?,?,?)",
                (str(sysname), win_iso, str(payload.get("window_mmt", "")),
                 ev_iso, _int_or_none(payload.get("n_symbols")),
                 _int_or_none(payload.get("n_evaluable")),
                 _json.dumps(entries), _tst, _tsr))
            import datetime as _dt
            _cut = (_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
                    - _dt.timedelta(hours=48)).isoformat()
            # Replay records (cycle "<sysid>:replay", user
            # order 2026-11-28) are exempt from the 48h
            # prune: they are the persistent memory's
            # accumulated replay archive — one small row per
            # calculated slot — and a replay of an old slot
            # must stay recorded, not be pruned by its own
            # insert. Live window rows still prune as before.
            conn.execute(
                "DELETE FROM signal_eval_history WHERE window_utc < ?"
                " AND cycle NOT LIKE '%:replay'", (_cut,))
            conn.commit()
        finally:
            conn.close()
        # History save-back (user order 2026-11-27): persist
        # the eval-history DB to GitHub like the walk ledgers,
        # so the last-24-hours history survives redeploys.
        try:
            from core.data import github_saveback as _gsb
            _gsb.saveback_history_files()
        except Exception:
            pass
    except Exception:
        pass


def _load_eval_history(sysname, hours=24):
    """History rows for one system from the persistent store, newest
    check first. Local read only -- no provider calls."""
    try:
        import datetime as _dt
        import json as _json
        import sqlite3 as _sq
        path = _eval_history_db_path()
        if not path.exists():
            return []
        _cut = (_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
                - _dt.timedelta(hours=hours)).isoformat()
        conn = _sq.connect(str(path), timeout=10)
        try:
            try:
                _raw = conn.execute(
                    "SELECT window_utc, n_symbols, n_evaluable,"
                    " entries_json, test_status, test_reason "
                    "FROM signal_eval_history WHERE cycle = ? "
                    "AND window_utc >= ? "
                    "ORDER BY window_utc DESC",
                    (str(sysname), _cut)).fetchall()
            except Exception:
                # A store written before the test_status
                # columns existed (2026-11-28): read the old
                # shape, verdicts unknown.
                _raw = [tuple(r) + (None, None) for r in
                        conn.execute(
                            "SELECT window_utc, n_symbols,"
                            " n_evaluable, entries_json "
                            "FROM signal_eval_history "
                            "WHERE cycle = ? AND window_utc >= ? "
                            "ORDER BY window_utc DESC",
                            (str(sysname), _cut)).fetchall()]
            out = []
            for win_iso, n_sym, n_ev, ej, tst, tsr in _raw:
                try:
                    entries = _json.loads(ej or "[]")
                except Exception:
                    entries = []
                out.append({"window_utc": win_iso,
                            "n_symbols": n_sym,
                            "n_evaluable": n_ev,
                            "entries": entries,
                            "test_status": tst or "",
                            "test_reason": tsr or ""})
            return out
        finally:
            conn.close()
    except Exception:
        return []


def _record_replay_history_from_state(state):
    """Record the latest Replay calculation (section 3) into
    the synced eval-history store under the month's combined
    sysid + ":replay", so Replay records accumulate in the
    persistent memory (GitHub-synced, restored on boot) and
    show in the last-24-hours history labelled as Replay
    records (user order 2026-11-28). Runs once per
    calculation, keyed by the result's recorded_at_utc
    stamp; the separate ":replay" key means a Replay record
    never overwrites the live window record for the same
    slot. Never raises."""
    try:
        res = state.get("replay_result")
        if not isinstance(res, dict):
            return
        stamp = res.get("recorded_at_utc")
        if not stamp \
                or state.get("_replay_hist_last") == stamp:
            return
        import datetime as _dt_rp
        import pandas as _pd_rp
        month = res.get("month")
        if not month:
            try:
                month = int(str(res.get("date"))[5:7])
            except Exception:
                return
        sysid = (_COMBINED_CFG.get(int(month))
                 or {}).get("sysid")
        if not sysid:
            return
        chk = res.get("check") or {}
        status = str(chk.get("status", ""))
        _rows = [{"Symbol": "", "Direction": "", "Entry": "",
                  "TP": "", "SL": "",
                  "Quick look": "\U0001F7E3 Replay"}]
        for _p in chk.get("picks") or []:
            _rows.append({
                "Symbol": _p.get("symbol", ""),
                "Direction": _p.get("direction", ""),
                "Entry": _p.get("entry_px"),
                "TP": _p.get("tp_px"),
                "SL": _p.get("sl_px"),
                "Quick look": str(_p.get("entry_line") or "")})
        if not chk.get("picks"):
            _rows.append({
                "Symbol": "", "Direction": "", "Entry": "",
                "TP": "", "SL": "",
                "Quick look": f"\U0001F7E3 Replay \u00b7 "
                              f"{status}"})
        if res.get("compare"):
            _rows.append({
                "Symbol": "", "Direction": "", "Entry": "",
                "TP": "", "SL": "",
                "Quick look": str(res["compare"])})
        slot = res.get("slot")
        _tst_rp, _tsr_rp = _eval_test_status(chk)
        _record_eval_history(str(sysid) + ":replay", {
            "window_utc": slot,
            "window_mmt": _c22_window_mmt_label(
                int(_pd_rp.Timestamp(slot).hour)),
            "evaluated_at_utc": _dt_rp.datetime.now(
                _dt_rp.timezone.utc).replace(tzinfo=None),
            "n_symbols": _C22_N_REQ,
            "n_evaluable": (0 if status == "DATA ERROR"
                            else _C22_N_REQ),
            "test_status": _tst_rp,
            "test_reason": _tsr_rp,
            "signals": _pd_rp.DataFrame(_rows)})
        state["_replay_hist_last"] = stamp
    except Exception:
        pass


def _backfill_eval_history_from_state(state):
    """Seed the persistent history from payloads already held in session
    state (each system's stored window + last-entry companion) when the
    store has no row for them yet."""
    try:
        for _sysname, _panel in _SIGNAL_PANELS.items():
            _p = state.get(_panel["state_key"])
            if isinstance(_p, dict):
                _record_eval_history(_sysname, _p, replace=False)
            _le = state.get(_panel["state_key"] + ":last_entry")
            if isinstance(_le, dict) and _le.get("window_utc") is not None:
                _record_eval_history(_sysname, {
                    "window_utc": _le.get("window_utc"),
                    "window_mmt": _le.get("window_mmt"),
                    "signals": _le.get("signals"),
                    "n_evaluable": -1,
                }, replace=False)
    except Exception:
        pass


def _hist_entry_text(e, moved=None):
    """One history entry's display text: its Quick look, with
    TP/SL PRICES appended when the entry is a pick whose line
    does not already carry them (user order 2026-11-28: TP
    and SL beside every entry, history rows included). An
    OPEN pick also carries its moved-since-entry figure
    (same user order) when the caller supplies it."""
    try:
        e = e or {}
        quick = str(e.get("quick", "") or "")
        sym = str(e.get("symbol") or "")
        if not sym:
            return quick
        tpsl = _tpsl_text(sym, e.get("direction"),
                          e.get("entry"), e.get("tp"),
                          e.get("sl"))
        if tpsl and tpsl.split(" \u00b7 ")[0] not in quick:
            quick = (quick + " \u00b7 " + tpsl) if quick \
                else tpsl
        if moved:
            quick = (quick + " \u00b7 " + str(moved)) if quick \
                else str(moved)
        return quick
    except Exception:
        return str((e or {}).get("quick", "") or "")


def _hist_test_text(r):
    """A history row's stored full-way test verdict, for
    display: PASS, FAIL with its reason, or "" when the
    record carries no verdict (never invented)."""
    tst = str((r or {}).get("test_status") or "")
    if tst == "FAIL":
        reason = str((r or {}).get("test_reason") or "")
        return f"FAIL \u2014 {reason}" if reason else "FAIL"
    return tst


def _render_readiness_grid(st, payload):
    """28-symbol readiness grid for the current check window
    (user order 2026-11-28): one coloured cell per symbol from
    the window's own ranking — green = the entry, amber =
    fired but not selected, grey = evaluated with no entry,
    red = no data. Pure display of the stored payload; no
    fetch, no re-evaluation. Never raises."""
    try:
        import html as _html
        ranking = (payload or {}).get("ranking")
        nev = (payload or {}).get("n_evaluable")
        if ranking is None or not hasattr(ranking, "iterrows") \
                or ranking.empty \
                or "Symbol" not in ranking.columns:
            if isinstance(nev, int) and nev >= 0:
                st.caption(
                    f"Symbol readiness: {nev}/{_C22_N_REQ} ready")
            return
        _colors = {"✅ ENTRY": "#16a34a",
                   "Fired — not selected": "#d97706",
                   "— No entry": "#64748b",
                   "⚠ No data": "#dc2626"}
        cells = []
        ready = 0
        total = 0
        for _, r in ranking.iterrows():
            sym = str(r.get("Symbol", "") or "")
            status = str(r.get("Status", "") or "")
            if not sym:
                continue
            total += 1
            if status != "⚠ No data":
                ready += 1
            bg = _colors.get(status, "#64748b")
            cells.append(
                f"<span title='{_html.escape(status)}' "
                f"style='display:inline-block;min-width:62px;"
                f"text-align:center;padding:3px 4px;"
                f"border-radius:6px;background:{bg};color:#fff;"
                f"font-size:10px;font-weight:700;'>"
                f"{_html.escape(sym)}</span>")
        if not cells:
            return
        st.markdown(
            f"**Symbol readiness — {ready}/{total} ready** "
            f"<span style='font-size:11px;color:#64748b;'>"
            f"🟩 entry · 🟧 fired, not selected · ⬜ no entry · "
            f"🟥 no data</span>",
            unsafe_allow_html=True)
        st.markdown(
            "<div style='display:flex;flex-wrap:wrap;gap:4px;"
            "margin:2px 0 8px 0;'>" + "".join(cells) + "</div>",
            unsafe_allow_html=True)
    except Exception:
        pass


def _render_history_visuals(st, sysname):
    """History charts (user order 2026-11-28): net moved pips
    per day + a win/loss summary visual, computed from the
    persistent eval-history store's recorded picks (live +
    Replay records), each marked to the latest price in the
    local candle store — the same moved-pips figure shown
    beside every pick. Stored data only, no fetches; these
    are marked-to-market figures, not settled results.
    Never raises."""
    try:
        from core.data.moved_pips import moved_pips as _mp
        rows = []
        for _name in (str(sysname), str(sysname) + ":replay"):
            try:
                rows.extend(_load_eval_history(_name,
                                               hours=24 * 30))
            except Exception:
                pass
        daily = {}
        wins = losses = flat = priced = 0
        for r in rows:
            day = str(r.get("window_utc") or "")[:10]
            if not day:
                continue
            for e in (r.get("entries") or []):
                sym = str(e.get("symbol") or "")
                if not sym:
                    continue
                v = _mp(sym, e.get("direction"), e.get("entry"))
                if v is None:
                    continue
                priced += 1
                daily[day] = daily.get(day, 0.0) + v
                if v > 0:
                    wins += 1
                elif v < 0:
                    losses += 1
                else:
                    flat += 1
        if not priced:
            return
        days = sorted(daily)[-14:]
        st.markdown(
            "#### 📊 History charts — net moved pips per day")
        st.caption(
            "Recorded picks in the history store, each marked "
            "to the latest stored price (moved pips). "
            "Marked-to-market — not settled results.")
        _charted = False
        try:
            import plotly.graph_objects as _go
            _fig = _go.Figure(_go.Bar(
                x=days,
                y=[round(daily[d], 1) for d in days],
                marker_color=[
                    "#16a34a" if daily[d] >= 0 else "#dc2626"
                    for d in days]))
            _fig.update_layout(
                height=220,
                margin=dict(l=6, r=6, t=6, b=6),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                xaxis_title="Day (UTC)",
                yaxis_title="Net moved pips")
            st.plotly_chart(_fig, use_container_width=True)
            _charted = True
        except Exception:
            _charted = False
        if not _charted:
            _mx = max((abs(daily[d]) for d in days),
                      default=1.0) or 1.0
            _bars = []
            for d in days:
                v = daily[d]
                w = max(2.0, 100.0 * abs(v) / _mx)
                c = "#16a34a" if v >= 0 else "#dc2626"
                _bars.append(
                    f"<div style='display:flex;align-items:"
                    f"center;gap:6px;margin:2px 0;'>"
                    f"<span style='min-width:82px;font-size:"
                    f"11px;'>{d}</span>"
                    f"<span style='display:inline-block;"
                    f"height:12px;width:{w:.0f}%;background:"
                    f"{c};border-radius:4px;'></span>"
                    f"<b style='font-size:12px;'>{v:+.1f}</b>"
                    f"</div>")
            st.markdown("".join(_bars), unsafe_allow_html=True)
        _tot = wins + losses + flat
        if _tot:
            _wp = 100.0 * wins / _tot
            _lp = 100.0 * losses / _tot
            _fp = 100.0 - _wp - _lp
            st.markdown(
                f"**Win / loss (marked)** — 🟩 winning {wins} "
                f"· 🟥 losing {losses} · ⬜ flat {flat} "
                f"(of {priced} priced picks)")
            st.markdown(
                "<div style='display:flex;height:14px;"
                "border-radius:7px;overflow:hidden;"
                "margin:2px 0 8px 0;'>"
                f"<div style='width:{_wp:.1f}%;background:"
                f"#16a34a;'></div>"
                f"<div style='width:{_lp:.1f}%;background:"
                f"#dc2626;'></div>"
                f"<div style='width:{_fp:.1f}%;background:"
                f"#94a3b8;'></div></div>",
                unsafe_allow_html=True)
    except Exception:
        pass


def _render_eval_history(st, state, sysname):
    """Last-24-hour history table for one system panel: every check
    window in the last 24 hours, how many symbols evaluated (x/28), and
    the fired entries as Quick-look strings -- or an explicit 'no entry'.
    Reads ONLY the persistent local store, so it survives app restarts
    and costs no provider calls."""
    import pandas as _pd
    try:
        _backfill_eval_history_from_state(state)
        rows = _load_eval_history(sysname, hours=24)
        # Replay records (user order 2026-11-28): section 3's
        # calculations are recorded under "<sysid>:replay"
        # and merged into this table, labelled as Replay
        # records, newest first alongside the live rows.
        _replay_rows = []
        try:
            _replay_rows = _load_eval_history(
                str(sysname) + ":replay", hours=24)
        except Exception:
            _replay_rows = []
        st.markdown("### \U0001F559 Last 24 hours \u2014 every check")
        if not rows and not _replay_rows:
            st.caption("No checks recorded yet in the last 24 hours \u2014 "
                       "history builds as each window evaluates and is "
                       "kept across app restarts.")
            _render_history_visuals(st, sysname)
            return
        import datetime as _dt_hv
        _now_hv = _dt_hv.datetime.now(
            _dt_hv.timezone.utc).replace(tzinfo=None)

        def _entry_text_open(win_iso, e):
            """Entry text for one history row; an OPEN pick
            (its window + 48h — the system's exit horizon —
            still ahead) also carries its moved-since-entry
            figure (user order 2026-11-28)."""
            try:
                _win = _pd.Timestamp(win_iso).tz_localize(None)
                if _win + _pd.Timedelta(hours=48) > _now_hv:
                    return _hist_entry_text(
                        e, moved=_moved_text_safe(
                            e.get("symbol"), e.get("direction"),
                            e.get("entry")))
            except Exception:
                pass
            return _hist_entry_text(e)

        _disp_pairs = []
        for r in rows:
            try:
                _mmt = (_pd.Timestamp(r["window_utc"])
                        + _pd.Timedelta(hours=6, minutes=30))
                _check = _mmt.strftime("%b %d \u00b7 %H:%M")
            except Exception:
                _check = str(r["window_utc"])
            _nev = r.get("n_evaluable")
            _syms = (f"{int(_nev)}/{_C22_N_REQ}"
                     if isinstance(_nev, int) and _nev >= 0 else f"\u2014/{_C22_N_REQ}")
            _ent = r.get("entries") or []
            _res = (" \u00b7 ".join(
                        _entry_text_open(r.get("window_utc"), e)
                        for e in _ent)
                    if _ent else ("Calculation incomplete" if isinstance(_nev, int) and 0 <= _nev < 20 else "\u2014 no entry"))
            _disp_pairs.append((str(r["window_utc"]),
                                {"Check (MMT)": _check,
                                 "Symbols": _syms,
                                 "Result": _res,
                                 "Full-way test":
                                     _hist_test_text(r)}))
        for r in _replay_rows:
            try:
                _mmt = (_pd.Timestamp(r["window_utc"])
                        + _pd.Timedelta(hours=6, minutes=30))
                _check = (_mmt.strftime("%b %d \u00b7 %H:%M")
                          + " \u00b7 \U0001F7E3 Replay")
            except Exception:
                _check = (str(r["window_utc"])
                          + " \u00b7 \U0001F7E3 Replay")
            _nev = r.get("n_evaluable")
            _syms = (f"{int(_nev)}/{_C22_N_REQ}"
                     if isinstance(_nev, int) and _nev >= 0 else f"\u2014/{_C22_N_REQ}")
            _ent = r.get("entries") or []
            _quicks = [_entry_text_open(r.get("window_utc"), e)
                       for e in _ent
                       if str(e.get("quick", ""))]
            _res = (" \u00b7 ".join(_quicks) if _quicks
                    else "\U0001F7E3 Replay")
            _disp_pairs.append((str(r["window_utc"]),
                                {"Check (MMT)": _check,
                                 "Symbols": _syms,
                                 "Result": _res,
                                 "Full-way test":
                                     _hist_test_text(r)}))
        _disp_pairs.sort(key=lambda _kv: _kv[0], reverse=True)
        _disp = [_d for _w, _d in _disp_pairs]
        st.dataframe(_pd.DataFrame(_disp),
                     use_container_width=True, hide_index=True)
        _render_history_visuals(st, sysname)
    except Exception:
        pass


def _latest_entry_window_utc(now_utc, hours=None):
    """Latest H:00 UTC entry window at/before now (weekdays only).

    Rolls back across weekends: e.g. Monday 00:05 MMT (= Sunday 17:35 UTC)
    returns Friday 18:00 UTC. Returns a naive UTC Timestamp, or None.
    ``hours`` overrides the active system's check hours (Cycle 24 passes
    its own (15, 17, 18)).
    """
    import pandas as _pd
    from core.signal_mode import active_check_hours
    now = _pd.Timestamp(now_utc)
    if now.tzinfo is not None:
        now = now.tz_convert("UTC").tz_localize(None)
    hours = sorted(hours if hours is not None else active_check_hours())
    for day_off in range(0, 8):
        day = (now - _pd.Timedelta(days=day_off)).normalize()
        if day.weekday() >= 5:
            continue
        for h in sorted(hours, reverse=True):
            ts = day + _pd.Timedelta(hours=h)
            if ts <= now:
                return ts
    return None


def _month_check_hours_utc(month):
    """The month's panel check hours (UTC), from the same source the
    panels themselves use: _combined_check_hours over _COMBINED_CFG,
    whose hours modules are the CURRENT registry cycle of every month
    (all twelve months are cfg months since the 2026-11-16 migration;
    February and July read cycle85r / cycle78m like the rest)."""
    month = int(month)
    if month in _COMBINED_CFG:
        return tuple(_combined_check_hours(month))
    return ()


def in_check_window(month, now=None):
    """Live-evaluation window gate (user order 2026-10-29): True only
    when `now` is within [check - 15 min, check + 30 min] of one of
    the month's check times. Outside these windows the month panels
    must not fetch live data or retry evaluations (the automatic
    retry was burning Twelve Data credits at non-check hours);
    inside them the panels behave exactly as before. `now` may be
    aware, naive (read as UTC), a pandas Timestamp, or None (=
    current time). Check instants are the panels' UTC check hours on
    weekdays (the same weekday rule as _latest_entry_window_utc),
    compared in Asia/Yangon."""
    import datetime as _dt
    try:
        from zoneinfo import ZoneInfo
        _mmt = ZoneInfo("Asia/Yangon")
    except Exception:
        _mmt = _dt.timezone(_dt.timedelta(hours=6, minutes=30))
    try:
        hours = _month_check_hours_utc(month)
    except Exception:
        return False
    if not hours:
        return False
    if now is None:
        now_mmt = _dt.datetime.now(_mmt)
    else:
        ts = now
        try:
            import pandas as _pd
            if isinstance(ts, _pd.Timestamp):
                ts = ts.to_pydatetime()
        except Exception:
            pass
        if getattr(ts, "tzinfo", None) is None:
            ts = ts.replace(tzinfo=_dt.timezone.utc)
        now_mmt = ts.astimezone(_mmt)
    now_utc = now_mmt.astimezone(_dt.timezone.utc)
    for day_off in (-1, 0, 1):
        day = (now_utc + _dt.timedelta(days=day_off)).date()
        if day.weekday() >= 5:
            continue
        for h in hours:
            check = _dt.datetime(day.year, day.month, day.day,
                                 int(h), tzinfo=_dt.timezone.utc)
            if (check - _dt.timedelta(minutes=15) <= now_utc
                    <= check + _dt.timedelta(minutes=30)):
                return True
    return False


# Precheck cadence (user order 2026-11-16, updated 23:11 MMT the
# same day -- supersedes the 5-minute cadence set ~20:57 MMT): the
# in-app precheck starts 30 minutes before each check and refreshes
# EVERY 1 MINUTE inside that window -- scheduled reads at check-25,
# check-24, ..., check-3, then the check itself. It does NOT stop
# after the first read: every refresh recalculates on fresh data
# until the check arrives. The window opens at check-30 (the
# precheck shows on any page load inside the window); the first
# SCHEDULED read lands ~check-25 and the last at check-3 -- those
# are the times the expected-times line advertises (user order
# 2026-11-16 23:08 MMT). Outside the precheck and check windows the
# page does not auto-refresh at all (Twelve Data API tokens are not
# spent on an idle open page).
_PRECHECK_LEAD_MINUTES = 30
_PRECHECK_REFRESH_MINUTES = 1
# First / last scheduled precheck read, in minutes before the check.
_PRECHECK_FIRST_READ_MINUTES = 25
_PRECHECK_LAST_READ_MINUTES = 3


def _as_utc_dt(now):
    """Coerce None / naive / pandas Timestamp to an aware UTC datetime."""
    import datetime as _dt
    if now is None:
        return _dt.datetime.now(_dt.timezone.utc)
    ts = now
    try:
        import pandas as _pd
        if isinstance(ts, _pd.Timestamp):
            ts = ts.to_pydatetime()
    except Exception:
        pass
    if getattr(ts, "tzinfo", None) is None:
        ts = ts.replace(tzinfo=_dt.timezone.utc)
    return ts.astimezone(_dt.timezone.utc)


def _month_check_instants(month, now_utc, days_back=1, days_ahead=8):
    """The month's check instants (aware UTC) around `now_utc`,
    weekday-only -- the same rule as in_check_window."""
    import datetime as _dt
    try:
        hours = _month_check_hours_utc(month)
    except Exception:
        return []
    out = []
    for day_off in range(-int(days_back), int(days_ahead) + 1):
        day = (now_utc + _dt.timedelta(days=day_off)).date()
        if day.weekday() >= 5:
            continue
        for h in hours:
            out.append(_dt.datetime(day.year, day.month, day.day, int(h),
                                    tzinfo=_dt.timezone.utc))
    return sorted(out)


def in_precheck_window(month, now=None):
    """True when `now` is inside [check - 30 min, check) for one of
    the month's checks -- the window in which the precheck runs and
    the page may auto-refresh on the 1-minute cadence."""
    import datetime as _dt
    now_utc = _as_utc_dt(now)
    lead = _dt.timedelta(minutes=_PRECHECK_LEAD_MINUTES)
    for check in _month_check_instants(month, now_utc):
        if check - lead <= now_utc < check:
            return True
    return False


def _precheck_schedule(month, now=None):
    """Timing picture for the month's relevant check, or None.

    Returns a dict: next_check (aware UTC instant of the check the
    precheck targets -- the live one while its window is open),
    precheck_start (next_check - 30 min), phase ('before' |
    'precheck' | 'live'), next_refresh (the next 1-minute cadence
    point, or the check itself; None outside the precheck window),
    and second counts to the check / precheck start / next refresh.
    """
    import datetime as _dt
    now_utc = _as_utc_dt(now)
    lead = _dt.timedelta(minutes=_PRECHECK_LEAD_MINUTES)
    target = None
    for check in _month_check_instants(month, now_utc):
        if now_utc <= check + _dt.timedelta(minutes=30):
            target = check
            break
    if target is None:
        return None
    start = target - lead
    if now_utc < start:
        phase, next_refresh = "before", None
    elif now_utc < target:
        phase = "precheck"
        # 1-minute cadence (user order 2026-11-16 23:11 MMT):
        # scheduled reads every minute from check-25 to check-3,
        # then the check itself.
        points = [target - _dt.timedelta(minutes=m)
                  for m in range(_PRECHECK_FIRST_READ_MINUTES,
                                 _PRECHECK_LAST_READ_MINUTES - 1, -1)]
        upcoming = [p for p in points if now_utc < p < target]
        next_refresh = upcoming[0] if upcoming else target
    else:
        phase, next_refresh = "live", None
    return {
        "next_check": target,
        "precheck_start": start,
        "phase": phase,
        "next_refresh": next_refresh,
        "to_check_s": max(0, int((target - now_utc).total_seconds())),
        "to_start_s": max(0, int((start - now_utc).total_seconds())),
        "to_refresh_s": (max(0, int((next_refresh - now_utc).total_seconds()))
                         if next_refresh is not None else None),
    }


def _next_check_window_start_mmt(month, now=None):
    """MMT label ('Fri 21:15') of the next live-evaluation window
    start (check - 15 min) strictly after `now`, or '' if none is
    found within a week."""
    import datetime as _dt
    try:
        from zoneinfo import ZoneInfo
        _mmt = ZoneInfo("Asia/Yangon")
    except Exception:
        _mmt = _dt.timezone(_dt.timedelta(hours=6, minutes=30))
    try:
        hours = _month_check_hours_utc(month)
    except Exception:
        return ""
    if not hours:
        return ""
    if now is None:
        now_utc = _dt.datetime.now(_dt.timezone.utc)
    else:
        ts = now
        try:
            import pandas as _pd
            if isinstance(ts, _pd.Timestamp):
                ts = ts.to_pydatetime()
        except Exception:
            pass
        if getattr(ts, "tzinfo", None) is None:
            ts = ts.replace(tzinfo=_dt.timezone.utc)
        now_utc = ts.astimezone(_dt.timezone.utc)
    best = None
    for day_off in range(0, 9):
        day = (now_utc + _dt.timedelta(days=day_off)).date()
        if day.weekday() >= 5:
            continue
        for h in hours:
            start = (_dt.datetime(day.year, day.month, day.day, int(h),
                                  tzinfo=_dt.timezone.utc)
                     - _dt.timedelta(minutes=15))
            if start > now_utc and (best is None or start < best):
                best = start
    if best is None:
        return ""
    return best.astimezone(_mmt).strftime("%a %H:%M")


def _check_window_note(month, now=None):
    """Small plain note shown on a month panel outside its check
    window: no live fetch runs, the last stored result (if any) is
    served, and live evaluation resumes at the next window."""
    try:
        labels = sorted({_c22_window_mmt_label(h)
                         for h in _month_check_hours_utc(month)})
    except Exception:
        labels = []
    nxt = _next_check_window_start_mmt(month, now)
    resume = (f" Live evaluation resumes at the next check window "
              f"({nxt} MMT).") if nxt else ""
    times = f" Check times (MMT): {', '.join(labels)}." if labels else ""
    return ("Outside check window \u2014 this is the last check, "
            "calculated when you opened the app."
            + resume + times)


def _fmt_check_mmt(check_utc, now_utc=None):
    """'19:30' (MMT) for an aware UTC check instant; the weekday is
    prefixed ('Mon 19:30') when the check's MMT date is not today's
    MMT date, so a next-day check is never mistaken for today's."""
    import datetime as _dt
    try:
        from zoneinfo import ZoneInfo
        _mmt = ZoneInfo("Asia/Yangon")
    except Exception:
        _mmt = _dt.timezone(_dt.timedelta(hours=6, minutes=30))
    _c = check_utc.astimezone(_mmt)
    _txt = _c.strftime("%H:%M")
    try:
        _now = (_as_utc_dt(now_utc).astimezone(_mmt)
                if now_utc is not None else _dt.datetime.now(_mmt))
        if _c.date() != _now.date():
            _txt = _c.strftime("%a ") + _txt
    except Exception:
        pass
    return _txt


def _check_expected_line(month, now=None):
    """Expected-finish line for the CHECK section (user order
    2026-11-16 23:08 MMT): while a check window is being evaluated,
    'Evaluating now -- final expected ~<check time> MMT'; otherwise
    the next check's time. The times come from the SELECTED month's
    own check hours (the same source the check-time reminders use),
    in MMT. Returns '' when no check is found within a week."""
    import datetime as _dt
    now_utc = _as_utc_dt(now)
    for check in _month_check_instants(month, now_utc):
        if (check - _dt.timedelta(minutes=15) <= now_utc
                <= check + _dt.timedelta(minutes=30)):
            return (f"Evaluating now \u2014 final expected "
                    f"~{_fmt_check_mmt(check, now_utc)} MMT")
    for check in _month_check_instants(month, now_utc):
        if check > now_utc:
            return (f"Final signal expected "
                    f"~{_fmt_check_mmt(check, now_utc)} MMT")
    return ""


def _expected_precheck_line(month, now=None):
    """Expected-times line for the PRECHECK section (user order
    2026-11-16 23:08 MMT): for the NEXT upcoming check -- precheck
    opens (check - 30 min), first read (~check - 25 min), updates
    every 1 min, last precheck read (check - 3 min). The times come
    from the SELECTED month's own check hours, in MMT. Returns ''
    when no future check is found within a week."""
    import datetime as _dt
    now_utc = _as_utc_dt(now)
    target = None
    for check in _month_check_instants(month, now_utc):
        if check > now_utc:
            target = check
            break
    if target is None:
        return ""
    _t = lambda ts: _fmt_check_mmt(ts, now_utc)
    _opens = target - _dt.timedelta(minutes=_PRECHECK_LEAD_MINUTES)
    _first = target - _dt.timedelta(
        minutes=_PRECHECK_FIRST_READ_MINUTES)
    _last = target - _dt.timedelta(minutes=_PRECHECK_LAST_READ_MINUTES)
    return (f"Expected: opens {_t(_opens)} \u00b7 first read "
            f"~{_t(_first)} \u00b7 updates every 1 min \u00b7 "
            f"last read {_t(_last)} MMT")


def _render_clock_box(st, now=None):
    """Current Myanmar time (user order 2026-11-16 23:11 MMT): a
    glass box on the main dashboard -- WEEKDAY + 12-hour time with
    AM/PM, e.g. 'Monday \u00b7 11:11 PM MMT'. It moves on every page
    rerun / refresh (rendered from the current time). This is a NEW
    box in the form asked for now; it does NOT restore the old
    deleted MMT/UTC header boxes. `now` is a test hook (a fixed
    datetime renders its own weekday/time). Never raises."""
    try:
        import datetime as _dt
        try:
            from zoneinfo import ZoneInfo
            _mmt = ZoneInfo("Asia/Yangon")
        except Exception:
            _mmt = _dt.timezone(_dt.timedelta(hours=6, minutes=30))
        if now is None:
            _now = _dt.datetime.now(_mmt)
        else:
            _ts = now
            try:
                import pandas as _pd
                if isinstance(_ts, _pd.Timestamp):
                    _ts = _ts.to_pydatetime()
            except Exception:
                pass
            if getattr(_ts, "tzinfo", None) is None:
                _ts = _ts.replace(tzinfo=_dt.timezone.utc)
            _now = _ts.astimezone(_mmt)
        _txt = _now.strftime("%A \u00b7 %I:%M %p MMT")
        try:
            from core.app_build import BUILD_LABEL as _BUILD_LABEL
        except Exception:
            _BUILD_LABEL = ""
        _build_line = (
            f"<div style='font-size:11px;color:#64748b;margin-top:2px;'>"
            f"app build: {_BUILD_LABEL}</div>"
            if _BUILD_LABEL else "")
        st.markdown(
            "<div style='background:rgba(255,255,255,.55);"
            "border:1px solid rgba(255,255,255,.65);border-radius:12px;"
            "box-shadow:0 4px 14px rgba(15,23,42,.06);"
            "backdrop-filter:blur(10px) saturate(150%);"
            "-webkit-backdrop-filter:blur(10px) saturate(150%);"
            "padding:8px 12px;margin:8px 0;text-align:center;'>"
            f"<span style='font-size:16px;font-weight:800;color:#0f172a;'>"
            f"{_txt}</span>{_build_line}</div>",
            unsafe_allow_html=True)
    except Exception:
        return


_EVAL_ERROR_TEXT = {
    "check_candles_incomplete": (
        "DATA ERROR \u2014 the needed check candles are incomplete: "
        "not all 28 symbols have the signal and entry candles "
        "for this window"),
    "feature_data_incomplete": (
        "DATA ERROR \u2014 feature data incomplete for this window"),
    "evaluation_incomplete": (
        "DATA ERROR \u2014 evaluation incomplete for this window"),
}


def _eval_error_text(exc):
    """Readable evaluation-failure reason (fix 2026-11-27).

    The panels used to store only type(exc).__name__ in
    diag["evaluation_error"], so a plain data gap surfaced to
    the user as a bare "Calculation error: ValueError" with no
    reason. Map the known sentinel messages to the real reason;
    anything else keeps its type AND its message."""
    msg = str(exc or "").strip()
    if msg in _EVAL_ERROR_TEXT:
        return _EVAL_ERROR_TEXT[msg]
    name = type(exc).__name__ if exc is not None else "Error"
    return f"{name}: {msg}" if msg else f"{name} (no detail)"


def _basis_caption(payload):
    """Data-basis label for a window read (fix 2026-11-27): when
    the check route had to fill gaps from the Twelve Data
    fallback (or M5 assembly), the read is labelled so a result
    computed on it is never mistaken for a pure Twelve read.
    Mirrors the Replay section's basis labels."""
    try:
        basis = str(((payload or {}).get("diag") or {}).get(
            "data_basis") or "")
    except Exception:
        basis = ""
    out = ""
    if basis == "fallback":
        out = " \u00b7 Data basis: fallback data (Twelve Data)"
    elif basis == "assembled":
        out = " \u00b7 Data basis: assembled-from-M5 data"
    # Full-way test verdict beside every live signal (user
    # order 2026-11-28): the window's own evaluation status
    # serves as its test status; nothing is shown for a
    # window that was not evaluated.
    try:
        _tst, _tsr = _fullway_test_verdict(payload)
    except Exception:
        _tst, _tsr = "", ""
    if _tst == "PASS":
        out += " \u00b7 Full-way test: PASS"
    elif _tst == "FAIL":
        out += f" \u00b7 Full-way test: FAIL \u2014 {_tsr}"
    return out


def _diag_notes(payload):
    """Provider notes from a window evaluation's fetch diagnostics,
    for the data-failure message (fix 2026-10-26): the fetch already
    records WHY each live refresh failed (rate limit, key pool, empty
    response) -- surfacing it turns an invisible failure into a
    readable one instead of a bare 0/28."""
    try:
        diag = (payload or {}).get("diag") or {}
        if diag.get("evaluation_error"):
            err = str(diag["evaluation_error"])
            out = (err if err.startswith("DATA ERROR")
                   else "Calculation error: " + err)
            errs = diag.get("live_errors") or []
            if errs:
                out += (" Provider notes: "
                        + "; ".join(str(e) for e in errs[:3]))
            return out + ". Retrying automatically."
        errs = diag.get("live_errors") or []
        if errs:
            return "Provider notes: " + "; ".join(str(e) for e in errs[:4])
        return (f"Fetch sources: cache {diag.get('cache', 0)}/{_C22_N_FETCH}, "
                f"live {diag.get('live', 0)}/{_C22_N_FETCH}.")
    except Exception:
        return ""


def _c22_data_loaded(state):
    """True when an evaluation may run.

    FIX 2026-11-25: the signal path has fetched keylessly
    (keyless) since 2026-11-16, but this gate still demanded a
    Twelve Data key or a pre-loaded symbol set. On a fresh app
    open neither is present yet, so the gate blocked EVERY
    evaluation, the page stayed at 0/28, and auto-load /
    auto-calculate on open never worked. The fetch itself is
    the real check now: it records per-symbol failures and the
    payload is marked DATA INCOMPLETE when too few load.
    Always returns True; a failed fetch fails honestly in the
    payload, it is no longer blocked before it even tries.
    """
    return True


def _payload_data_failed(payload):
    """True when a stored payload is a DATA failure (too few symbols had the
    needed candles), as opposed to a genuine no-signal window. Such payloads
    must not block re-evaluation of the same window once data recovers --
    before this check, a 0/28 payload was stored and the panel never retried
    that window (the 2026-10-22 00:30 MMT incident).

    The "too few" line is the payload's own readiness floor when it
    carries one: combined-panel payloads stamp "min_evaluable"
    (_C22_MIN_EVALUABLE, 2026-11-16 fix) because their windows may
    legitimately evaluate with a few symbols missing; every other
    payload keeps the strict all-28 line it has always used."""
    try:
        if not isinstance(payload, dict):
            return False
        floor = int(payload.get("min_evaluable",
                                len(_CYCLE22_REQUIRED_SYMBOLS)))
        return (int(payload.get("n_evaluable", 0)) < floor
            or bool((payload.get("diag") or {}).get("evaluation_error")))
    except Exception:
        return False


def _load_status_summary(state):
    """Structured summary of what the data layer could NOT load
    (user order 2026-11-16): the runtime records per-field load
    status in state["check_data_load_status"] (see
    core.check_candle_runtime._record_load_status) -- e.g. VOLUME,
    which Twelve Data does not provide for FX (the connector fills
    a missing volume column with 0, so an all-zero column means
    volume did not load). The check and precheck views render this
    WITH the signal, so a load failure is shown plainly instead of
    a signal silently standing next to substituted data. Candle
    failures are listed per timeframe too (a symbol without candles
    already cannot fire and shows "No data" in the ranking; this
    names it up front). Never raises."""
    out = {"volume_cannot_load": {}, "candles_cannot_load": {},
           "fetch_errors": []}
    try:
        book = (state or {}).get("check_data_load_status") or {}
        for tf in sorted(book):
            syms = book.get(tf) or {}
            for sym in sorted(syms):
                fields = syms.get(sym) or {}
                if fields.get("volume") == "cannot_load":
                    out["volume_cannot_load"].setdefault(tf, []).append(sym)
                if fields.get("candles") == "cannot_load":
                    out["candles_cannot_load"].setdefault(tf, []).append(sym)
        errs = []
        for _k in ("check_m15_last_errors", "check_m5_last_errors"):
            errs += [str(e) for e in ((state or {}).get(_k) or [])]
        out["fetch_errors"] = errs[:8]
    except Exception:
        pass
    return out


def _sym_list_text(syms, cap=6):
    syms = list(syms or [])
    if len(syms) <= cap:
        return ", ".join(syms)
    return ", ".join(syms[:cap]) + f", \u2026 (+{len(syms) - cap} more)"


def _data_load_status_lines(summary):
    """Plain-language lines naming what could not be loaded."""
    lines = []
    try:
        summary = summary or {}
        # FIX Dec 2: volume is not applicable to FX (Twelve Data
        # returns no usable volume; nothing in the app uses it) —
        # never warn about it, even if an old state record still
        # says cannot_load. Only candle failures are shown.
        for tf, syms in sorted((summary.get("candles_cannot_load")
                                or {}).items()):
            if syms:
                lines.append(
                    f"Candles ({tf}) could not be loaded for "
                    f"{len(syms)} symbol(s): {_sym_list_text(syms)}. "
                    f"Those symbols cannot give a signal at this check.")
        errs = summary.get("fetch_errors") or []
        if errs:
            lines.append("Data fetch notes: "
                         + "; ".join(str(e) for e in errs[:4]))
    except Exception:
        pass
    return lines


def _render_data_load_status(st, summary):
    """Render the load-failure warning (nothing when all loaded)."""
    try:
        lines = _data_load_status_lines(summary)
        if lines:
            st.warning("\u26a0\ufe0f **Data that could not be loaded** "
                       "\u2014 " + " ".join(lines))
    except Exception:
        pass


def _force_dashboard_refresh(st, state):
    """'Refresh the dashboard' button action: drop every stored panel
    payload + fail mark (all 12 systems), clear the M15 fetch memos, set the
    force flag the H1 fetch path consumes (provider refresh for all 29
    symbols), and rerun so the visible panel re-evaluates on fresh data."""
    import importlib as _il
    for _sysname, _panel in _SIGNAL_PANELS.items():
        for _key in (_panel["state_key"], _panel["diag_key"], _panel["fail_key"],
                     _panel["state_key"] + ":last_entry"):
            try:
                state.pop(_key, None)
            except Exception:
                pass
    for _modname in ("core.cycle78_best", "core.cycle86_best", "core.cycle87_best",
                     "core.cycle89_best", "core.cycle91_best", "core.cycle93_best",
                     "core.cycle94_best"):
        try:
            _memo = getattr(_il.import_module(_modname), "_M15_FETCH_MEMO", None)
            if isinstance(_memo, dict):
                _memo["ts"] = None
                _memo["frames"] = None
        except Exception:
            pass
    from core.check_candle_runtime import H1_MEMO_KEY, M15_MEMO_KEY
    state.pop(H1_MEMO_KEY, None)
    state.pop(M15_MEMO_KEY, None)
    try:
        from core.cycle78_best import _M15_FETCH_MEMO_BY_SET
        _M15_FETCH_MEMO_BY_SET.clear()
    except Exception:
        pass
    try:
        state["force_signal_refresh"] = True
    except Exception:
        pass
    try:
        st.rerun()
    except Exception:
        pass


def _render_check_time_reminders(st, state):
    """Check-time reminders: CURRENT month only (Myanmar time).

    Times come from each cycle module's own CHECK_HOURS (the entry windows),
    shown in Myanmar time (UTC+6:30) as 'HH:MM-HH:MM'. Every month/time row
    carries a checkbox whose key lives in Streamlit session state -- the
    app's state mechanism -- so ticks survive reruns and page reloads of
    the session."""
    import importlib as _il
    st.markdown("### \u23f0 Check-time reminders")
    st.caption("Tick a time to remind yourself. Ticks stay saved.")
    # User order 2026-10-22 (round 2): show ONLY the current calendar
    # month (Myanmar time) -- other months' ticks stay stored in state,
    # just not displayed. The month follows the actual current date.
    try:
        import datetime as _dtr
        _mmt_month = (_dtr.datetime.now(_dtr.timezone.utc)
                      + _dtr.timedelta(hours=6, minutes=30)).month
        _panel_order = [_MONTH_PANEL_ORDER[_mmt_month - 1]]
    except Exception:
        _panel_order = _MONTH_PANEL_ORDER
    for _month_name, _sysname, _nn, _code in _panel_order:
        try:
            _mod = _il.import_module(f"core.cycle{_nn}_best")
            # BUG FIX (2026-11-16): the lookup used the module code
            # as-is ("CYCLE93ai_CHECK_HOURS"), but the modules name
            # the constant in full upper case ("CYCLE93AI_CHECK_
            # HOURS", "CYCLE60J_CHECK_HOURS") -- getattr raised for
            # every current cycle and the silent `continue` below
            # ate the whole section, so the heading rendered but
            # the tick boxes never showed. Try the upper-case name
            # first, then the plain CHECK_HOURS alias.
            _hours = None
            for _attr in (f"CYCLE{str(_nn).upper()}_CHECK_HOURS",
                          "CHECK_HOURS"):
                _hours = getattr(_mod, _attr, None)
                if _hours:
                    break
            if not _hours:
                continue
        except Exception:
            continue
        st.markdown(f"**{_month_name} \u2014 Cycle {_nn} ({_code})**")
        for _h in _hours:
            _start = _c22_window_mmt_label(_h)
            _end_min = (int(_h) * 60 + 390 + 4) % 1440
            _label = (f"{_month_name} \u00b7 {_start}-{_end_min // 60:02d}:"
                      f"{_end_min % 60:02d} MMT")
            try:
                st.checkbox(_label, key=f"reminder::{_sysname}::{int(_h):02d}")
            except Exception:
                pass


_FLOAT_BAR_CSS = (
    "<style>"
    "div[data-testid='stVerticalBlock']:has(>"
    "div[data-testid='stElementContainer'] .fx-float-anchor){"
    # Floating bar (user orders 2026-11-25 + 2026-11-28 round 2):
    # WATERY GLASS — strong backdrop blur + high transparency,
    # the dashboard faintly visible through it; compact top-right.
    "position:fixed;right:10px;top:10px;z-index:999990;"
    "width:308px;max-width:86vw;max-height:56vh;overflow-y:auto;"
    "background:rgba(255,255,255,.42);"
    "backdrop-filter:blur(16px) saturate(1.5);"
    "-webkit-backdrop-filter:blur(16px) saturate(1.5);"
    "border:1px solid rgba(255,255,255,.55);border-radius:14px;"
    "box-shadow:0 10px 28px rgba(15,23,42,.22);"
    "padding:8px 10px;}"
    "div[data-testid='stVerticalBlock']:has(>"
    "div[data-testid='stElementContainer'] .fx-float-anchor) button{"
    "min-height:38px!important;font-size:.92rem!important;"
    "padding:.25rem .4rem!important;border-radius:10px!important;"
    "transition:transform .12s ease,box-shadow .12s ease;}"
    "div[data-testid='stVerticalBlock']:has(>"
    "div[data-testid='stElementContainer'] .fx-float-anchor)"
    " button:hover{transform:translateY(-1px);"
    "box-shadow:0 4px 12px rgba(15,23,42,.18);}"
    "div[data-testid='stVerticalBlock']:has(>"
    "div[data-testid='stElementContainer'] .fx-float-anchor)"
    " button:active{transform:translateY(1px) scale(.98);}"
    # The open/close toggle is a single checkbox styled as a
    # pill (freeze fix 2026-11-28: one widget, one rerun — the
    # old button + flag + st.rerun() ran the app twice per tap).
    "div[data-testid='stVerticalBlock']:has(>"
    "div[data-testid='stElementContainer'] .fx-float-anchor)"
    " div[data-testid='stCheckbox'] label{"
    "background:rgba(14,165,233,.16);border:1px solid "
    "rgba(14,165,233,.45);border-radius:999px;"
    "padding:.3rem .7rem;font-weight:700;font-size:.95rem;}"
    "@media (max-width:760px){"
    "div[data-testid='stVerticalBlock']:has(>"
    "div[data-testid='stElementContainer'] .fx-float-anchor){"
    "top:64px;width:280px;}}"
    "</style>")


def _render_signal_system_selectbox(st):
    """The Signal-system (month/cycle) selector widget —
    rendered INSIDE the floating control box (user order
    2026-11-28: the main controls live in the floating glass
    panel). Same widget key, options and formatter as the
    old top-of-page selectbox, so the session value and the
    resolution logic downstream are unchanged; the main
    flow reads st.session_state["signal_system"] exactly as
    before. Never raises."""
    try:
        _valid_sysids = [_row[1] for _row in _MONTH_PANEL_ORDER]
        if st.session_state.get("signal_system") not in _valid_sysids:
            import datetime as _dtf
            _mnow = _dtf.datetime.now(_dtf.timezone.utc).month
            st.session_state["signal_system"] = (
                _MONTH_PANEL_ORDER[_mnow - 1][1]
                if 1 <= _mnow <= 12 else _valid_sysids[0])
        st.selectbox(
            "Signal system",
            options=[_sys for _m, _sys, _nn, _code
                     in _MONTH_PANEL_ORDER],
            format_func=lambda v: _SIGNAL_PANELS[v]["label"],
            key="signal_system",
        )
    except Exception:
        pass


def _render_display_mode_marker(st):
    """Tiny dependency-free JS (user order 2026-11-28 round 2):
    mirrors the session's display mode + widen choice onto
    classes on the app document, where the glass theme's CSS
    reads them (fx-mode-phone / fx-mode-laptop / fx-wide-on).
    Auto mode sets neither mode class — the CSS media queries
    then decide by viewport width. Runs every render, costs
    nothing, fetches nothing. Never raises."""
    try:
        import streamlit.components.v1 as _comp
        _mode = str(st.session_state.get(
            "fx_display_mode", "auto")).lower()
        _wide = bool(st.session_state.get("fx_wide_layout",
                                          False))
        _comp.html(
            "<script>(function(){"
            "var r=window.parent.document.documentElement;"
            f"r.classList.toggle('fx-mode-phone',"
            f"{str(_mode == 'phone').lower()});"
            f"r.classList.toggle('fx-mode-laptop',"
            f"{str(_mode == 'laptop').lower()});"
            f"r.classList.toggle('fx-wide-on',"
            f"{str(_wide).lower()});"
            "})();</script>", height=0)
    except Exception:
        pass


def _render_sidebar_buttons(st):
    """Sidebar open/close buttons inside the floating box
    (user order 2026-11-28 round 2): a dependency-free JS
    snippet that clicks Streamlit's own native sidebar
    collapse/expand control in the parent document. If the
    native control is not found (layout changed), the buttons
    simply do nothing — graceful degradation. Never raises."""
    try:
        import streamlit.components.v1 as _comp
        _comp.html(
            "<div style='display:flex;gap:6px;"
            "font-family:sans-serif;'>"
            "<button onclick='fxSidebar()' style='flex:1;"
            "padding:7px 4px;border-radius:9px;border:1px "
            "solid rgba(100,116,139,.5);background:rgba(255,"
            "255,255,.55);font-size:13px;cursor:pointer;'>"
            "◀ Hide sidebar</button>"
            "<button onclick='fxSidebar()' style='flex:1;"
            "padding:7px 4px;border-radius:9px;border:1px "
            "solid rgba(100,116,139,.5);background:rgba(255,"
            "255,255,.55);font-size:13px;cursor:pointer;'>"
            "Show sidebar ▶</button></div>"
            "<script>function fxSidebar(){"
            "var d=window.parent.document;"
            "var sels=['[data-testid=\"stSidebarCollapse"
            "Button\"] button','[data-testid=\"stSidebar"
            "CollapseButton\"]','[data-testid=\"stSidebar"
            "CollapsedControl\"] button','[data-testid="
            "\"stSidebarCollapsedControl\"]','[data-testid="
            "\"collapsedControl\"]'];"
            "for(var i=0;i<sels.length;i++){"
            "var el=d.querySelector(sels[i]);"
            "if(el){el.click();return;}}}</script>",
            height=44)
    except Exception:
        pass


def _render_floating_controls(st, state):
    """Floating control bar (user order 2026-11-16 ~20:56 MMT,
    moved to the upper right 23:10 MMT the same day):
    Refresh, the TEST preview toggle, the PRECHECK TEST toggle and
    the check-time reminders in ONE floating glass bar pinned to
    the TOP-RIGHT of the page. The reminders were migrated here
    from the page bottom so they sit beside the refresh button,
    as ordered; their tick boxes render inside the bar's panel
    while it is open and persist in session state exactly as
    before. If the CSS positioning ever fails, the bar simply
    appears in the page flow at the same place -- the controls
    work either way.
    (User order 2026-11-28: the bar is COLLAPSED by default —
    one small "Controls" button — and the Signal-system
    (month/cycle) selector moved into it, beside Refresh.)
    Never raises."""
    try:
        st.markdown(_FLOAT_BAR_CSS, unsafe_allow_html=True)
        with st.container():
            st.markdown("<span class='fx-float-anchor'></span>",
                        unsafe_allow_html=True)
            # OPEN / CLOSE for the whole floating bar — FREEZE
            # FIX (user complaint 2026-11-28: opening/closing
            # froze 5-10 s): the old button set a flag and then
            # called st.rerun() ON TOP of the click's own rerun,
            # so the whole app executed TWICE per tap. The
            # toggle is now ONE checkbox widget: its value is
            # read in the same single run, no explicit rerun,
            # and toggling flips session state only — no data
            # load, restore, migration or calculation is gated
            # on it. Collapsed by default (user order
            # 2026-11-28). Untick the pill to close the box.
            _open = st.checkbox("⚙ Controls", key="fx_float_open")
            _render_display_mode_marker(st)
            if not _open:
                return
            # Signal-system (month/cycle) selector — in the
            # floating box beside Refresh (user order
            # 2026-11-28).
            _render_signal_system_selectbox(st)
            st.markdown("---")
            # Display controls (user order 2026-11-28 round 2):
            # phone/laptop mode override + widen toggle +
            # sidebar open/close — all session-state / CSS
            # only, zero data work.
            st.caption("📐 Display")
            st.radio("Mode", ["auto", "phone", "laptop"],
                     format_func=lambda v: {
                         "auto": "🖥 Auto (by screen width)",
                         "phone": "📱 Phone",
                         "laptop": "💻 Laptop"}[v],
                     key="fx_display_mode", horizontal=True)
            st.checkbox("↔ Widen layout (wider page)",
                        key="fx_wide_layout")
            _render_sidebar_buttons(st)
            st.markdown("---")
            _c1, _c2 = st.columns(2)
            with _c1:
                if st.button("\U0001f504 Refresh",
                             key="refresh_dashboard_btn",
                             use_container_width=True):
                    _force_dashboard_refresh(st, state)
            with _c2:
                if st.button("\u23f0 Reminders",
                             key="fx_reminders_btn",
                             use_container_width=True):
                    st.session_state["fx_show_reminders"] = (
                        not bool(st.session_state.get(
                            "fx_show_reminders", False)))
            st.markdown("---")
            st.caption("🟧 TEST only — NOT real signals:")
            _t1, _t2 = st.columns(2)
            with _t1:
                if st.button("\U0001f9ea Test",
                             key="fx_test_preview_btn",
                             use_container_width=True):
                    st.session_state["fx_show_test_preview"] = (
                        not bool(st.session_state.get(
                            "fx_show_test_preview")))
            with _t2:
                if st.button("\U0001f50e Precheck Test",
                             key="fx_precheck_test_btn",
                             use_container_width=True):
                    st.session_state["fx_show_precheck_test"] = (
                        not bool(st.session_state.get(
                            "fx_show_precheck_test")))
            # Reminders OFF by default (fix 2026-11-25: open by
            # default made the floating bar huge).
            if st.session_state.get("fx_show_reminders", False):
                _render_check_time_reminders(st, state)
    except Exception:
        pass


def _sample_check_label(month):
    """Sample check label for the TEST previews: the month's next
    check instant (its MMT grid label), falling back to '19:30'
    when no schedule is available. Samples only -- never a live
    check."""
    try:
        import pandas as _pd
        sched = _precheck_schedule(month) if month else None
        if sched is not None:
            _chk = _pd.Timestamp(sched["next_check"])
            return _chk, _c22_window_mmt_label(int(_chk.hour))
    except Exception:
        pass
    # Fallback: the next 13:00 UTC (19:30 MMT) -- always a real
    # timestamp, so the sample renderer never silently renders
    # nothing.
    import pandas as _pd
    _now = _pd.Timestamp.now(tz="UTC")
    _chk = _now.normalize() + _pd.Timedelta(hours=13)
    if _chk <= _now:
        _chk = _chk + _pd.Timedelta(days=1)
    return _chk, _c22_window_mmt_label(int(_chk.hour))


def _render_test_preview(st, month_name, best_label, month=None):
    """TEST preview (user order 2026-11-16 ~20:56 MMT): shows
    EXACTLY how a check result and a precheck result are displayed
    -- one fired-signal sample and one second-best no-fire sample
    for each -- rendered with the same calls the live blocks use,
    so he can see the display forms any time without waiting for
    a window. Samples only; nothing here is a live signal.
    The CHECK fired sample renders as the same glass box card the
    live check section uses (user order 2026-11-16 23:26 MMT).
    Never raises."""
    try:
        import pandas as _pd
        _sb = {"symbol": "AUDCHF", "direction": "BUY",
               "entry": 0.56693, "sl": 0.56343, "tp": 0.57743,
               "dec": 5, "near_pct": 100.0,
               "near_text": ("Sample: the entry bar's close sits "
                             "inside its 0.40-0.60 band"),
               "fallback": False, "bar_utc": ""}
        _chk_label, _chk_mmt = _sample_check_label(month)
        with st.container(border=True):
            st.markdown("### \U0001f9ea TEST preview \u2014 how results "
                        "are shown (samples only, NOT live)")
            st.markdown(f"**\u2705 CHECK \u2014 fired signal sample "
                        f"({month_name})**")
            st.success(f"\U0001f7e2 BEST pick -- shown from the Best "
                       f"system ({best_label}).")
            _disp = _pd.DataFrame([{
                "Quick look": "BEST \u00b7 EURUSD-B-T1.08890,S1.08130",
                "Source": "BEST", "Symbol": "EURUSD",
                "Direction": "BUY", "Strategy": str(best_label),
                "Entry": "1.08320", "TP": "1.08890", "SL": "1.08130",
                "Score": "0.92"}])
            # CHECK SIGNAL IN BOXES (user order 2026-11-16 23:26
            # MMT): the sample uses the same box card as the live
            # check section -- no table anymore.
            _render_check_signal_boxes(st, _disp, _chk_mmt, best_label)
            st.markdown("**\u2705 CHECK \u2014 no-fire sample "
                        "(second-best shown)**")
            st.info(f"No entry at this check -- the Best system "
                    f"({best_label}) fired nothing.")
            _render_check_empty_box(
                st, _chk_mmt, best_label,
                "NOSIGNAL \u2014 no entry at this check",
                "No entry at this check \u2014 the Best system "
                "fired nothing.")
            _render_second_best(st, _sb)
            st.markdown("**\u2705 CHECK \u2014 filled entry sample "
                        "(second-best taken)**")
            _sb_filled = dict(_sb)
            _sb_filled["filled"] = True
            _sb_filled["quick"] = _filled_quick(_sb_filled)
            _render_check_filled_box(st, _sb_filled, _chk_mmt,
                                     best_label)
            st.caption("Filled entry sample: when no equation "
                       "fires, the second-best is taken as a real "
                       "entry (fill rule, user order 2026-11-17). "
                       "Samples only, NOT live.")
            st.markdown("**\U0001f50e PRECHECK \u2014 fired sample**")
            _render_precheck_result(st, {
                "status": "pick", "check_label": _chk_label,
                "symbol": "EURUSD", "direction": "BUY",
                "entry": 1.08320, "tp": 1.08890, "sl": 1.08130,
                "dec": 5, "pct": 85, "grade": "high", "second": ""})
            st.markdown("**\U0001f50e PRECHECK \u2014 no-fire sample "
                        "(second-best shown)**")
            _render_precheck_result(st, {
                "status": "none", "check_label": _chk_label,
                "second_best": _sb})
    except Exception:
        pass


def _render_precheck_test_preview(st, month, month_name, best_label):
    """PRECHECK TEST preview (user order 2026-11-16 23:10 MMT):
    renders ONLY the precheck samples -- one fired (POSSIBLE line
    with chance %) and one no-fire (headline with second-best +
    nearly-met %, full force-show line underneath) -- using the
    SAME renderer calls the live precheck block uses
    (_render_precheck_result). Headed clearly 'samples only, NOT
    live', exactly like the TEST preview. Samples only; nothing
    here is a live signal. Never raises."""
    try:
        _sb = {"symbol": "AUDCHF", "direction": "BUY",
               "entry": 0.56693, "sl": 0.56343, "tp": 0.57743,
               "dec": 5, "near_pct": 100.0,
               "near_text": ("Sample: the entry bar's close sits "
                             "inside its 0.40-0.60 band"),
               "fallback": False, "bar_utc": ""}
        _chk_label, _chk_mmt = _sample_check_label(month)
        with st.container(border=True):
            st.markdown("### \U0001f50e PRECHECK TEST \u2014 how "
                        "precheck results are shown "
                        "(samples only, NOT live)")
            st.markdown("**\U0001f50e PRECHECK \u2014 fired sample**")
            _render_precheck_result(st, {
                "status": "pick", "check_label": _chk_label,
                "symbol": "EURUSD", "direction": "BUY",
                "entry": 1.08320, "tp": 1.08890, "sl": 1.08130,
                "dec": 5, "pct": 85, "grade": "high", "second": ""})
            st.markdown("**\U0001f50e PRECHECK \u2014 no-fire sample "
                        "(second-best shown)**")
            _render_precheck_result(st, {
                "status": "none", "check_label": _chk_label,
                "second_best": _sb})
    except Exception:
        pass




# ============================================================================
# Cycle 24 (R4A01) signals table -- parallel to the Cycle 22 path above.
# Own session-state keys; the working Cycle 22 code is NOT refactored.


# ============================================================================
# Cycle 26 (C26-33, November-only) signals table.
# Mirrors the Cycle 24 renderer: own session-state keys; the working
# Cycle 24 / Cycle 22 code is NOT refactored.
# ============================================================================


# ============================================================================
# Cycle 27 (C27-01, December-only) signals table.
# Mirrors the Cycle 26 renderer: own session-state keys; the working
# Cycle 26 / Cycle 24 / Cycle 22 code is NOT refactored.
# ============================================================================



# ============================================================================
# Cycle 28 (C28-30, January-only) signals table.
# Mirrors the Cycle 27 renderer: own session-state keys; the working
# Cycle 27 / Cycle 26 / Cycle 24 / Cycle 22 code is NOT refactored.
# ============================================================================




# ============================================================================
# Cycle 29 (C29-31, February-only) signals table.
# Mirrors the Cycle 29 renderer: own session-state keys; the working
# Cycle 27 / Cycle 26 / Cycle 24 / Cycle 22 code is NOT refactored.
# ============================================================================




# ============================================================================
# Cycle 30 (C30-31, March-only) signals table.
# Mirrors the Cycle 30 renderer: own session-state keys; the working
# Cycle 27 / Cycle 26 / Cycle 24 / Cycle 22 code is NOT refactored.
# ============================================================================




# ============================================================================
# Cycle 31 (C31-29, April-only) signals table.
# Mirrors the Cycle 31 renderer: own session-state keys; the working
# Cycle 27 / Cycle 26 / Cycle 24 / Cycle 22 code is NOT refactored.
# ============================================================================




# ============================================================================
# Cycle 32 (C32-20, May-only) signals table.
# Mirrors the Cycle 32 renderer: own session-state keys; the working
# Cycle 27 / Cycle 26 / Cycle 24 / Cycle 22 code is NOT refactored.
# ============================================================================




# ============================================================================
# Cycle 33 (C33-18, June-only) signals table.
# Mirrors the Cycle 33 renderer: own session-state keys; the working
# Cycle 27 / Cycle 26 / Cycle 24 / Cycle 22 code is NOT refactored.
# ============================================================================




# ============================================================================
# Cycle 34 (C34-17, July-only) signals table.
# Mirrors the Cycle 34 renderer: own session-state keys; the working
# Cycle 27 / Cycle 26 / Cycle 24 / Cycle 22 code is NOT refactored.
# ============================================================================




# ============================================================================
# Cycle 35 (C35-31, August-only) signals table.
# Mirrors the Cycle 35 renderer: own session-state keys; the working
# Cycle 27 / Cycle 26 / Cycle 24 / Cycle 22 code is NOT refactored.
# ============================================================================




# ============================================================================
# Cycle 36 (C36-40, September-only) signals table.
# Mirrors the Cycle 36 renderer: own session-state keys; the working
# Cycle 27 / Cycle 26 / Cycle 24 / Cycle 22 code is NOT refactored.
# ============================================================================


# ============================================================================
# Cycle 48 (C48-02, December-only) signals table.
# Mirrors the Cycle 27 renderer: own session-state keys; the working
# Cycle 27 / Cycle 26 / Cycle 24 / Cycle 22 code is NOT refactored.
# C48-02 replaced C27-01 as December's system (improvement program).
# ============================================================================





# ============================================================================
# Cycle 42 (C42-18, June-only) signals table.
# C42-18 replaced C33-18 as June's system (improvement program,
# user override promotion).# Mirrors the Cycle 42 renderer: own session-state keys; the working
# Cycle 27 / Cycle 26 / Cycle 24 / Cycle 22 code is NOT refactored.
# ============================================================================






# ============================================================================
# Cycle 44 (C44-15, August-only) signals table.
# C44-15 replaced C35-31 as August's system (improvement program,
# user override promotion).# Mirrors the Cycle 44 renderer: own session-state keys; the working
# Cycle 27 / Cycle 26 / Cycle 24 / Cycle 22 code is NOT refactored.
# ============================================================================






# ============================================================================
# Cycle 52 (C52-04, January-only) signals table.
# Mirrors the Cycle 48 renderer: own session-state keys; the working
# earlier cycle code is NOT refactored.
# C52-04 replaced C28-30 as January's system (improvement program 2).
# ============================================================================







# ============================================================================
# Cycle 51 (C51-20, November-only) signals table.
# Mirrors the Cycle 48 renderer: own session-state keys; the working
# earlier cycle code is NOT refactored.
# C51-20 replaced C26-33 as November's system (improvement program 2).
# ============================================================================







# ============================================================================
# Cycle 53 (C53-07, March-only) signals table.
# Mirrors the Cycle 48 renderer: own session-state keys; the working
# earlier cycle code is NOT refactored.
# C53-07 replaced C30-31 as March's system (improvement program 2).
# ============================================================================







# ============================================================================
# Cycle 55 (C55-15, August-only) signals table.
# C55-15 replaced C55-15 as August's system (improvement program 2
# near-miss, promoted by user override after passing the LCT at the
# middle and strict levels). Mirrors the Cycle 44 renderer: own
# session-state keys; the working earlier cycle code is NOT refactored.
# ============================================================================




# ============================================================================
# Cycle 56 (C56-15, February-only) signals table.
# C56-15 replaced C29-31 as February's system (follow-up
# round winner: weak 7 vs 11 at 2.5-pip, unseen net@2.5
# +124.8, LCT middle PASS). Mirrors the Cycle 55 renderer:
# own session-state keys; the working earlier cycle code
# is NOT refactored.
# ============================================================================



# ============================================================================
# Cycle 57 (C57-16, April-only) signals table.
# C57-16 replaced C31-29 as April's system (follow-up
# round winner: incumbent 24 equations verbatim + 12
# fresh competitor legs; weak 4 vs 6 at 2.5-pip, LCT
# middle PASS). Mirrors the Cycle 55 renderer: own
# session-state keys; the working earlier cycle code
# is NOT refactored.
# ============================================================================




# ============================================================================
# Cycle 56 (C56-15, February-only) signals table.
# C56-15 replaced C29-31 as February's system (follow-up
# round winner: weak 7 vs 11 at 2.5-pip, unseen net@2.5
# +124.8, LCT middle PASS). Mirrors the Cycle 57 renderer:
# own session-state keys; the working earlier cycle code
# is NOT refactored.
# ============================================================================



# ============================================================================
# Cycle 59 (C59-18, September-only) signals table.
# C59-18 replaced C36-40 as September's system (follow-up
# round winner: incumbent 24 equations verbatim +
# Alligator-ordering rerank overlay; weak 1 vs 8 at
# 2.5-pip). Mirrors the Cycle 55 renderer: own
# session-state keys; the working earlier cycle code
# is NOT refactored.
# ============================================================================




# ============================================================================
# Cycle 56 (C56-15, February-only) signals table.
# C56-15 replaced C29-31 as February's system (follow-up
# round winner: weak 7 vs 11 at 2.5-pip, unseen net@2.5
# +124.8, LCT middle PASS). Mirrors the Cycle 59 renderer:
# own session-state keys; the working earlier cycle code
# is NOT refactored.
# ============================================================================



# ============================================================================
# Cycle 57 (C57-16, April-only) signals table.
# C57-16 replaced C31-29 as April's system (follow-up
# round winner: incumbent 24 equations verbatim + 12
# fresh competitor legs; weak 4 vs 6 at 2.5-pip, LCT
# middle PASS). Mirrors the Cycle 59 renderer: own
# session-state keys; the working earlier cycle code
# is NOT refactored.
# ============================================================================




# ============================================================================
# Cycle 56 (C56-15, February-only) signals table.
# C56-15 replaced C29-31 as February's system (follow-up
# round winner: weak 7 vs 11 at 2.5-pip, unseen net@2.5
# +124.8, LCT middle PASS). Mirrors the Cycle 57 renderer:
# own session-state keys; the working earlier cycle code
# is NOT refactored.
# ============================================================================



# ============================================================================
# Cycle 65 (C65-01, June-only) signals table.
# C65-01 replaced C42-18 as June's system (LCT-fix
# round: C42-18's 24 equations verbatim + 6 fresh
# ASI/Laguerre legs that only preempt TREND
# fallbacks; LCT strict pass vs C42-18, promoted by
# user override). Mirrors the Cycle 59 renderer: own
# session-state keys; the working earlier cycle code
# is NOT refactored.
# ============================================================================



# ============================================================================
# Cycle 71 (C71-04, December-only) signals table.
# C71-04 replaced C48-02 as December's system
# (LCT-fix round: C48-02's 30 equations verbatim +
# 4 fresh GMMA/Chaikin/Stochastic-RSI/shadow legs;
# LCT middle pass P 99.98%, clean promotion).
# Mirrors the Cycle 59 renderer: own session-state
# keys; the working earlier cycle code is NOT
# refactored.
# ============================================================================



# ============================================================================
# Cycle 70 (C70-07, November-only) signals table.
# C70-07 replaced C51-20 as November's system
# (LCT-fix round: 24 fresh Ehlers Cyber Cycle /
# Bandpass + TSI + Random Walk Index equations +
# 9 TREND fallbacks; LCT pass at BOTH levels,
# promoted by user override). Mirrors the Cycle 59
# renderer: own session-state keys; the working
# earlier cycle code is NOT refactored.
# ============================================================================



# ============================================================================
# Cycle 64 (C64-09, May-only) signals table.
# C64-09 replaced C32-20 as May's system
# (LCT-fix round: C32-20's 24 equations verbatim +
# 6 fresh AO/CMO/Alligator/Qstick/Yang-Zhang legs;
# LCT pass at BOTH levels, promoted by user
# override). Mirrors the Cycle 59 renderer: own
# session-state keys; the working earlier cycle
# code is NOT refactored.
# ============================================================================



# ============================================================================
# Cycle 69 (C69-07, October-only) signals table.
# C69-07 replaced R4A01 (cycle24) as October's APP
# default (live signal crons keep R4A01 unchanged).
# LCT-fix round: R4A01's 24 equations verbatim + 9
# fresh tail-penalised legs; paired LCT P 100.00%,
# promoted by Muse's decision under the user's
# standing rule. Mirrors the Cycle 59 renderer: own
# session-state keys; earlier code NOT refactored.
# ============================================================================



# ============================================================================
# Cycle 63 (C63-04, April-only) signals table.
# C63-04 replaced C57-16 as April's system
# (LCT-fix round: C57-16's 36 equations verbatim +
# 6 fresh ZigZag swing-structure legs; weak 4 -> 0,
# LCT PASS at middle AND strict -- clean promotion).
# Mirrors the Cycle 59 renderer: own session-state
# keys; the working earlier cycle code is NOT
# refactored.
# ============================================================================



# ============================================================================
# Cycle 66 (C66-08, July-only) signals table.
# C66-08 replaced C34-17 as July's system
# (LCT-fix round: C34-17's equations with a Guppy-
# ribbon gate on the TREND fallbacks + 3 fresh
# EURNZD legs; LCT middle PASS -- clean promotion).
# Mirrors the Cycle 59 renderer: own session-state
# keys; the working earlier cycle code is NOT
# refactored.
# ============================================================================



# ============================================================================
# Cycle 62 (C62-10, March-only) signals table.
# C62-10 replaced C53-07 as March's system
# (LCT-fix round: C30-31's 24 equations walked
# PLAIN -- no G013 rerank -- + 5 fresh skew /
# Laguerre / Mass Index / kurtosis / Elder legs;
# LCT middle PASS -- clean promotion). Mirrors the
# Cycle 59 renderer: own session-state keys; the
# working earlier cycle code is NOT refactored.
# ============================================================================



# ============================================================================
# Cycle 60 (C60-03, January-only) signals table.
# C60-03 replaced C52-04 as January's system
# (LCT-fix round: incumbent 24 equations walked
# PLAIN -- no H012 rerank -- + 8 fresh GMMA / TSF /
# Tillson-T3 compete legs; paired LCT P 98.15%,
# promoted by Muse's decision). Mirrors the Cycle
# 59 renderer: own session-state keys; the working
# earlier cycle code is NOT refactored.
# ============================================================================
_C60_SIG_STATE_KEY = "cycle60_signals_latest_v1"
_C60_SIG_AGE_KEY = "cycle60_candle_age_txt"
_C60_SIG_DIAG_KEY = "cycle60_signals_diag_v1"
_C60_SIG_FAIL_KEY = "cycle60_signals_fail_v1"


def _evaluate_c60_window(state, hour_utc, day=None):
    """Evaluate the 32 Cycle 60 (C60-03) equations for one entry window.

    Calls core.cycle60_best directly (not the signal router) so the result
    is always the C60 system regardless of the active mode. Exactly 1
    entry per check (top-1 by score). Stores the result in session state
    keyed by window; returns the payload dict or None.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle60_best import evaluate_cycle60_signals, select_cycle60_entries
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        day = (_pd.Timestamp(day).normalize() if day is not None
               else _pd.Timestamp(now_utc).normalize())
        check_label = day + _pd.Timedelta(hours=int(hour_utc), minutes=30)
        need = [check_label - _pd.Timedelta(hours=1, minutes=30),
                check_label - _pd.Timedelta(minutes=30)]
        frames, latest_ts, diag = _fetch_c22_frames(state, need_candles=need)
        if latest_ts is not None:
            try:
                age_min = (now_utc - latest_ts.to_pydatetime()
                           if hasattr(latest_ts, "to_pydatetime") else now_utc - latest_ts
                           ).total_seconds() / 60.0
                if age_min >= 0:
                    state[_C60_SIG_AGE_KEY] = f"{age_min:.0f}m old"
            except Exception:
                pass
        if not frames:
            try:
                state[_C60_SIG_DIAG_KEY] = dict(diag or {})
            except Exception:
                pass
            return None
        try:
            _require_check_frames(frames, need)
            sig = evaluate_cycle60_signals(frames, check_label)
            _require_evaluator_status(sig)
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            sig = _pd.DataFrame()
        try:
            if diag.get("evaluation_error"):
                raise ValueError("evaluation_incomplete")
            entries = select_cycle60_entries(sig, open_symbols=())
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            entries = _pd.DataFrame()
        if not isinstance(entries, _pd.DataFrame):
            entries = _pd.DataFrame()
        try:
            _need_set = set(_pd.Timestamp(c).tz_localize(None) for c in need)
            n_evaluable = sum(1 for f in frames.values()
                              if f is not None and _need_set.issubset(set(f.index)))
        except Exception:
            n_evaluable = 0
        if n_evaluable < len(_CYCLE22_REQUIRED_SYMBOLS) or diag.get("evaluation_error"):
            entries = _pd.DataFrame()
            if "disp" in locals():
                disp = _pd.DataFrame()
        payload = {
            "window_utc": day + _pd.Timedelta(hours=int(hour_utc)),
            "window_mmt": _c22_window_mmt_label(hour_utc),
            "evaluated_at_utc": now_utc,
            "n_symbols": len(frames),
            "n_evaluable": n_evaluable,
            "diag": diag,
            "signals": _c22_signals_to_display(entries),
        }
        try:
            payload["ranking"] = _c22_build_check_ranking(sig, entries, frames, need)
        except Exception:
            pass
        _record_eval_history("cycle60", payload)
        try:
            state[_C60_SIG_STATE_KEY] = payload
        except Exception:
            pass
        return payload
    except Exception:
        return None


def _c60_recent_fail(window_utc, state, cool_minutes=0.25):
    """True if this C60 window's evaluation failed within the cooldown."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C60_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            return False
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        ts = fails.get(key)
        if ts is None:
            return False
        failed_at = _pd.Timestamp(ts)
        now = _pd.Timestamp(_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None))
        return (now - failed_at).total_seconds() < cool_minutes * 60
    except Exception:
        return False


def _c60_mark_fail(window_utc, state):
    """Record a failed C60 evaluation for this window (starts the cooldown)."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C60_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            fails = {}
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        fails[key] = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None).isoformat()
        state[_C60_SIG_FAIL_KEY] = fails
    except Exception:
        pass


def _render_cycle60_signals_table(st, state):
    """Cycle 60 signals table: backfilled + persisted, exactly 1 entry/check.

    Mirrors the C27 renderer: on EVERY render, computes the
    latest C60 entry window <= now (hours 11/13/17 UTC); if no signals
    are stored for it and H1 data is loaded, the window is evaluated
    IMMEDIATELY (backtest-identical), stored, displayed. The most recent
    stored window stays visible for NO TIME LIMIT after the window time,
    or until a newer window arrives -- whichever is first.
    Returns the payload dict (or None) for the download buttons.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle60_best import CYCLE60_CHECK_HOURS as _C60_CHECK_HOURS
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        payload = state.get(_C60_SIG_STATE_KEY)
        if not isinstance(payload, dict):
            payload = None

        stored_win = None
        if payload is not None:
            try:
                stored_win = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                stored_win = None

        latest_win = _latest_entry_window_utc(now_utc, hours=_C60_CHECK_HOURS)
        fresh_this_window = False
        if (latest_win is not None
                and (stored_win is None or stored_win != latest_win
                or _payload_data_failed(payload))
                and not _c60_recent_fail(latest_win, state)
                and _c22_data_loaded(state)):
            with st.spinner("Evaluating Cycle 60 signals..."):
                new_payload = _evaluate_c60_window(
                    state, int(latest_win.hour), day=latest_win.normalize())
            if new_payload is not None:
                payload = new_payload
                fresh_this_window = True
                if _payload_data_failed(new_payload):
                    _c60_mark_fail(latest_win, state)
            else:
                _c60_mark_fail(latest_win, state)

        st.markdown("### \U0001F3AF Cycle 60 signals")
        win_ts = None
        if payload is not None:
            try:
                win_ts = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                win_ts = None
        if payload is None or win_ts is None:
            st.info("Waiting for the first Cycle 60 entry window -- signals will "
                    "appear here and stay visible until a newer window arrives.")
            try:
                diag = state.get(_C60_SIG_DIAG_KEY)
            except Exception:
                diag = None
            if isinstance(diag, dict) and diag.get("frames", 0) == 0 and \
                    (diag.get("cache", 0) or diag.get("live", 0) or diag.get("live_errors")):
                errs = diag.get("live_errors") or []
                detail = (f" Provider notes: {'; '.join(errs)}" if errs else "")
                st.warning(
                    f"\u26a0\ufe0f Last Cycle 60 evaluation built 0 price frames "
                    f"(local cache {diag.get('cache', 0)}/{_C22_N_FETCH}, live {diag.get('live', 0)}/{_C22_N_FETCH})."
                    f"{detail} Retrying automatically.")
            return None
        age_min = int((now_utc - win_ts).total_seconds() // 60)
        # UNLIMITED VISIBILITY (user order 2026-10-21): the former
        # 2-hour expiry is removed -- the latest stored window (its
        # check time + entries) stays visible until a newer window
        # replaces it. age_min now only feeds the header age text.
        try:
            mins_ago = max(0, int((now_utc - payload["evaluated_at_utc"]).total_seconds() // 60))
        except Exception:
            mins_ago = 0
        live_tag = " \u00b7 <b style='color:#16a34a;'>LIVE</b>" if fresh_this_window else ""
        st.markdown(
            _window_header_html(payload, win_ts, age_min, mins_ago,
                                "cycle60", live_tag),
            unsafe_allow_html=True,
        )
        st.caption(f"Check candles ready: {payload.get('n_evaluable', 0)}/{_C22_N_REQ}" + _basis_caption(payload))
        disp = payload.get("signals")
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                _ql_items = [str(_v) for _v in disp["Quick look"].tolist()
                             if str(_v).strip()]
                if _ql_items:
                    st.markdown("### \U0001F4CC ENTRY: "
                                + " \u00b7 ".join(_ql_items))
                    st.write("")
                    st.write("")
            except Exception:
                pass
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                state[_C60_SIG_STATE_KEY + ":last_entry"] = {
                    "window_mmt": payload.get("window_mmt"),
                    "window_utc": payload.get("window_utc"),
                    "signals": disp,
                }
            except Exception:
                pass
        _ranking = payload.get("ranking")
        _has_ranking = isinstance(_ranking, _pd.DataFrame) and not _ranking.empty
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            n_eval = payload.get("n_evaluable", 20)
            if _payload_data_failed(payload):
                st.error(f"\u26a0\ufe0f Price data incomplete for this window -- only {n_eval}/{_C22_N_REQ} symbols "
                         f"are ready. Check calculation is incomplete. "
                         f"Refreshing automatically; if it persists, check the data connection. {_diag_notes(payload)}")
            elif _has_ranking:
                # User order 2026-10-22 (round 2): bare text must NEVER
                # replace the table -- one status line, then the full
                # ranking of every evaluated symbol below.
                st.info("No Cycle 60 equations fired in this window \u2014 "
                        "every evaluated symbol is ranked in the table below.")
            else:
                _last_entry = state.get(_C60_SIG_STATE_KEY + ":last_entry")
                if (isinstance(_last_entry, dict)
                        and isinstance(_last_entry.get("signals"), _pd.DataFrame)
                        and not _last_entry["signals"].empty):
                    st.info("No Cycle 60 equations fired in this window \u2014 "
                            "showing the last entry (Window "
                            f"{_last_entry.get('window_mmt', '\u2014')} MMT):")
                    st.dataframe(_last_entry["signals"],
                                 use_container_width=True, hide_index=True)
                else:
                    st.info("No Cycle 60 equations fired in this window.")
        else:
            st.table(_entry_row_colors(disp))
        if _has_ranking:
            st.markdown("**All evaluated symbols \u2014 latest check ranking**")
            st.table(_entry_row_colors(_ranking))
        return payload
    except Exception:
        return state.get(_C60_SIG_STATE_KEY) if isinstance(state.get(_C60_SIG_STATE_KEY), dict) else None


def render_cycle60_download_buttons(st, payload):
    """CSV + Excel downloads for the displayed Cycle 60 signals."""
    try:
        import pandas as _pd
        if not isinstance(payload, dict):
            return
        disp = payload.get("signals")
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            return
        export = disp.copy()
        export["Window MMT"] = payload.get("window_mmt", "")
        try:
            export["Evaluated (UTC)"] = _pd.Timestamp(
                payload.get("evaluated_at_utc")).strftime("%Y-%m-%d %H:%M")
        except Exception:
            export["Evaluated (UTC)"] = ""
        fname_base = f"cycle60_signals_{payload.get('window_mmt', 'na').replace(':', '')}MMT"
        try:
            csv = export.to_csv(index=False, encoding="utf-8")
        except Exception as exc:
            st.error(f"Cycle 60 CSV could not be prepared: {type(exc).__name__}: {exc}")
            csv = None
        if csv is not None:
            st.download_button(
                label="\U0001F4E5 Download Cycle 60 signals CSV",
                data=csv,
                file_name=f"{fname_base}.csv",
                mime="text/csv",
                key="dl_cycle60_csv_v1",
            )
        try:
            from io import BytesIO as _Bio
            bio = _Bio()
            with _pd.ExcelWriter(bio, engine="openpyxl") as _xw:
                export.to_excel(_xw, index=False, sheet_name="Cycle60")
            st.download_button(
                label="\U0001F4E5 Download Cycle 60 signals Excel",
                data=bio.getvalue(),
                file_name=f"{fname_base}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="dl_cycle60_xlsx_v1",
            )
        except Exception:
            pass
    except Exception:
        return


# Cycle 60B (BRIEF23 C20_STACK IMPROVED, January BEST) signals table.
# Priority: 1st = this system (C60-03 + C10 FB breadth veto + FB
# SL x0.60 + 24h stall cut + C17 score-gated dual-pick); 2nd (only
# when 1st is silent at a check) = old Cycle 60 (C60-03) via the
# COMBINED panel. Validated BRIEF23: DISC n355 net +1984.54 win
# 95.21% leftover 64.23; AUDIT n101 net +550.18 leftover 67.50;
# app replay EXACT 2026-10-26 (FIX_NOTES_20261026_BRIEF21_APP_INTEGRATION.md).
# ============================================================================
_C60B_SIG_STATE_KEY = "cycle60b_signals_latest_v1"
_C60B_SIG_AGE_KEY = "cycle60b_candle_age_txt"
_C60B_SIG_DIAG_KEY = "cycle60b_signals_diag_v1"
_C60B_SIG_FAIL_KEY = "cycle60b_signals_fail_v1"


def _evaluate_c60b_window(state, hour_utc, day=None):
    """Evaluate the 32 Cycle 60B (C20_STACK) equations for one entry window.

    Calls core.cycle60b_best directly (not the signal router) so the result
    is always the C60B system regardless of the active mode. Exactly 1
    entry per check (top-1 by score). Stores the result in session state
    keyed by window; returns the payload dict or None.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle60b_best import evaluate_cycle60b_signals, select_cycle60b_entries
    from core.cycle60b_best import fetch_cycle60b_m15_frames
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        day = (_pd.Timestamp(day).normalize() if day is not None
               else _pd.Timestamp(now_utc).normalize())
        check_label = day + _pd.Timedelta(hours=int(hour_utc), minutes=30)
        need = [check_label - _pd.Timedelta(hours=1, minutes=30),
                check_label - _pd.Timedelta(minutes=30)]
        frames, latest_ts, diag = _fetch_c22_frames(state, need_candles=need)
        if latest_ts is not None:
            try:
                age_min = (now_utc - latest_ts.to_pydatetime()
                           if hasattr(latest_ts, "to_pydatetime") else now_utc - latest_ts
                           ).total_seconds() / 60.0
                if age_min >= 0:
                    state[_C60B_SIG_AGE_KEY] = f"{age_min:.0f}m old"
            except Exception:
                pass
        if not frames:
            try:
                state[_C60B_SIG_DIAG_KEY] = dict(diag or {})
            except Exception:
                pass
            return None
        try:
            _require_check_frames(frames, need)
            sig = evaluate_cycle60b_signals(
                frames, check_label,
                m15_frames=fetch_cycle60b_m15_frames())
            _require_evaluator_status(sig)
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            sig = _pd.DataFrame()
        try:
            if diag.get("evaluation_error"):
                raise ValueError("evaluation_incomplete")
            entries = select_cycle60b_entries(sig, open_symbols=())
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            entries = _pd.DataFrame()
        if not isinstance(entries, _pd.DataFrame):
            entries = _pd.DataFrame()
        try:
            _need_set = set(_pd.Timestamp(c).tz_localize(None) for c in need)
            n_evaluable = sum(1 for f in frames.values()
                              if f is not None and _need_set.issubset(set(f.index)))
        except Exception:
            n_evaluable = 0
        if n_evaluable < len(_CYCLE22_REQUIRED_SYMBOLS) or diag.get("evaluation_error"):
            entries = _pd.DataFrame()
            if "disp" in locals():
                disp = _pd.DataFrame()
        payload = {
            "window_utc": day + _pd.Timedelta(hours=int(hour_utc)),
            "window_mmt": _c22_window_mmt_label(hour_utc),
            "evaluated_at_utc": now_utc,
            "n_symbols": len(frames),
            "n_evaluable": n_evaluable,
            "diag": diag,
            "signals": _c22_signals_to_display(entries),
        }
        try:
            payload["ranking"] = _c22_build_check_ranking(sig, entries, frames, need)
        except Exception:
            pass
        _record_eval_history("cycle60b", payload)
        try:
            state[_C60B_SIG_STATE_KEY] = payload
        except Exception:
            pass
        return payload
    except Exception:
        return None


def _c60b_recent_fail(window_utc, state, cool_minutes=0.25):
    """True if this C60B window's evaluation failed within the cooldown."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C60B_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            return False
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        ts = fails.get(key)
        if ts is None:
            return False
        failed_at = _pd.Timestamp(ts)
        now = _pd.Timestamp(_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None))
        return (now - failed_at).total_seconds() < cool_minutes * 60
    except Exception:
        return False


def _c60b_mark_fail(window_utc, state):
    """Record a failed C60B evaluation for this window (starts the cooldown)."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C60B_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            fails = {}
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        fails[key] = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None).isoformat()
        state[_C60B_SIG_FAIL_KEY] = fails
    except Exception:
        pass


def _render_cycle60b_signals_table(st, state):
    """Cycle 60B signals table: backfilled + persisted, exactly 1 entry/check.

    Mirrors the C27 renderer: on EVERY render, computes the
    latest C60B entry window <= now (hours 11/13/17 UTC); if no signals
    are stored for it and H1 data is loaded, the window is evaluated
    IMMEDIATELY (backtest-identical), stored, displayed. The most recent
    stored window stays visible for NO TIME LIMIT after the window time,
    or until a newer window arrives -- whichever is first.
    Returns the payload dict (or None) for the download buttons.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle60b_best import CYCLE60B_CHECK_HOURS as _C60B_CHECK_HOURS
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        payload = state.get(_C60B_SIG_STATE_KEY)
        if not isinstance(payload, dict):
            payload = None

        stored_win = None
        if payload is not None:
            try:
                stored_win = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                stored_win = None

        latest_win = _latest_entry_window_utc(now_utc, hours=_C60B_CHECK_HOURS)
        fresh_this_window = False
        if (latest_win is not None
                and (stored_win is None or stored_win != latest_win
                or _payload_data_failed(payload))
                and not _c60b_recent_fail(latest_win, state)
                and _c22_data_loaded(state)):
            with st.spinner("Evaluating Cycle 60B signals..."):
                new_payload = _evaluate_c60b_window(
                    state, int(latest_win.hour), day=latest_win.normalize())
            if new_payload is not None:
                payload = new_payload
                fresh_this_window = True
                if _payload_data_failed(new_payload):
                    _c60b_mark_fail(latest_win, state)
            else:
                _c60b_mark_fail(latest_win, state)

        st.markdown("### \U0001F3AF Cycle 60B signals \u2014 January IMPROVED system (BRIEF23 C20_STACK)")
        win_ts = None
        if payload is not None:
            try:
                win_ts = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                win_ts = None
        if payload is None or win_ts is None:
            st.info("Waiting for the first Cycle 60B entry window -- signals will "
                    "appear here and stay visible until a newer window arrives.")
            try:
                diag = state.get(_C60B_SIG_DIAG_KEY)
            except Exception:
                diag = None
            if isinstance(diag, dict) and diag.get("frames", 0) == 0 and \
                    (diag.get("cache", 0) or diag.get("live", 0) or diag.get("live_errors")):
                errs = diag.get("live_errors") or []
                detail = (f" Provider notes: {'; '.join(errs)}" if errs else "")
                st.warning(
                    f"\u26a0\ufe0f Last Cycle 60B evaluation built 0 price frames "
                    f"(local cache {diag.get('cache', 0)}/{_C22_N_FETCH}, live {diag.get('live', 0)}/{_C22_N_FETCH})."
                    f"{detail} Retrying automatically.")
            return None
        age_min = int((now_utc - win_ts).total_seconds() // 60)
        # UNLIMITED VISIBILITY (user order 2026-10-21): the former
        # 2-hour expiry is removed -- the latest stored window (its
        # check time + entries) stays visible until a newer window
        # replaces it. age_min now only feeds the header age text.
        try:
            mins_ago = max(0, int((now_utc - payload["evaluated_at_utc"]).total_seconds() // 60))
        except Exception:
            mins_ago = 0
        live_tag = " \u00b7 <b style='color:#16a34a;'>LIVE</b>" if fresh_this_window else ""
        st.markdown(
            _window_header_html(payload, win_ts, age_min, mins_ago,
                                "cycle60b", live_tag),
            unsafe_allow_html=True,
        )
        st.caption(f"Check candles ready: {payload.get('n_evaluable', 0)}/{_C22_N_REQ}" + _basis_caption(payload))
        disp = payload.get("signals")
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                _ql_items = [str(_v) for _v in disp["Quick look"].tolist()
                             if str(_v).strip()]
                if _ql_items:
                    st.markdown("### \U0001F4CC ENTRY: "
                                + " \u00b7 ".join(_ql_items))
                    st.write("")
                    st.write("")
            except Exception:
                pass
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                state[_C60B_SIG_STATE_KEY + ":last_entry"] = {
                    "window_mmt": payload.get("window_mmt"),
                    "window_utc": payload.get("window_utc"),
                    "signals": disp,
                }
            except Exception:
                pass
        _ranking = payload.get("ranking")
        _has_ranking = isinstance(_ranking, _pd.DataFrame) and not _ranking.empty
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            n_eval = payload.get("n_evaluable", 20)
            if _payload_data_failed(payload):
                st.error(f"\u26a0\ufe0f Price data incomplete for this window -- only {n_eval}/{_C22_N_REQ} symbols "
                         f"are ready. Check calculation is incomplete. "
                         f"Refreshing automatically; if it persists, check the data connection. {_diag_notes(payload)}")
            elif _has_ranking:
                # User order 2026-10-22 (round 2): bare text must NEVER
                # replace the table -- one status line, then the full
                # ranking of every evaluated symbol below.
                st.info("No Cycle 60B equations fired in this window \u2014 "
                        "every evaluated symbol is ranked in the table below.")
            else:
                _last_entry = state.get(_C60B_SIG_STATE_KEY + ":last_entry")
                if (isinstance(_last_entry, dict)
                        and isinstance(_last_entry.get("signals"), _pd.DataFrame)
                        and not _last_entry["signals"].empty):
                    st.info("No Cycle 60B equations fired in this window \u2014 "
                            "showing the last entry (Window "
                            f"{_last_entry.get('window_mmt', '\u2014')} MMT):")
                    st.dataframe(_last_entry["signals"],
                                 use_container_width=True, hide_index=True)
                else:
                    st.info("No Cycle 60B equations fired in this window.")
        else:
            st.table(_entry_row_colors(disp))
        if _has_ranking:
            st.markdown("**All evaluated symbols \u2014 latest check ranking**")
            st.table(_entry_row_colors(_ranking))
        return payload
    except Exception:
        return state.get(_C60B_SIG_STATE_KEY) if isinstance(state.get(_C60B_SIG_STATE_KEY), dict) else None


def render_cycle60b_download_buttons(st, payload):
    """CSV + Excel downloads for the displayed Cycle 60B signals."""
    try:
        import pandas as _pd
        if not isinstance(payload, dict):
            return
        disp = payload.get("signals")
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            return
        export = disp.copy()
        export["Window MMT"] = payload.get("window_mmt", "")
        try:
            export["Evaluated (UTC)"] = _pd.Timestamp(
                payload.get("evaluated_at_utc")).strftime("%Y-%m-%d %H:%M")
        except Exception:
            export["Evaluated (UTC)"] = ""
        fname_base = f"cycle60b_signals_{payload.get('window_mmt', 'na').replace(':', '')}MMT"
        try:
            csv = export.to_csv(index=False, encoding="utf-8")
        except Exception as exc:
            st.error(f"Cycle 60B CSV could not be prepared: {type(exc).__name__}: {exc}")
            csv = None
        if csv is not None:
            st.download_button(
                label="\U0001F4E5 Download Cycle 60B signals CSV",
                data=csv,
                file_name=f"{fname_base}.csv",
                mime="text/csv",
                key="dl_cycle60b_csv_v1",
            )
        try:
            from io import BytesIO as _Bio
            bio = _Bio()
            with _pd.ExcelWriter(bio, engine="openpyxl") as _xw:
                export.to_excel(_xw, index=False, sheet_name="Cycle60B")
            st.download_button(
                label="\U0001F4E5 Download Cycle 60B signals Excel",
                data=bio.getvalue(),
                file_name=f"{fname_base}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="dl_cycle60b_xlsx_v1",
            )
        except Exception:
            pass
    except Exception:
        return


# ============================================================================
# Cycle 67 (C67-04, August-only) signals table.
# C67-04 replaced C55-15 as August's default
# (LCT-fix round: C55-15 core FROZEN -- core hours
# delegate to cycle55 -- + 8 fresh supplement legs
# at NEW hours 1 and 18 UTC; up to 2 entries/check;
# paired LCT structurally capped, promoted by
# Muse's decision). Mirrors the Cycle 59 renderer:
# own session-state keys; earlier code NOT refactored.
# ============================================================================
_C67_SIG_STATE_KEY = "cycle67_signals_latest_v1"
_C67_SIG_AGE_KEY = "cycle67_candle_age_txt"
_C67_SIG_DIAG_KEY = "cycle67_signals_diag_v1"
_C67_SIG_FAIL_KEY = "cycle67_signals_fail_v1"


def _evaluate_c67_window(state, hour_utc, day=None):
    """Evaluate the 32 Cycle 67 (C67-04) equations for one entry window.

    Calls core.cycle67_best directly (not the signal router) so the result
    is always the C67 system regardless of the active mode. Exactly 1
    entry per check (top-1 by score). Stores the result in session state
    keyed by window; returns the payload dict or None.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle67_best import evaluate_cycle67_signals, select_cycle67_entries
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        day = (_pd.Timestamp(day).normalize() if day is not None
               else _pd.Timestamp(now_utc).normalize())
        check_label = day + _pd.Timedelta(hours=int(hour_utc), minutes=30)
        need = [check_label - _pd.Timedelta(hours=1, minutes=30),
                check_label - _pd.Timedelta(minutes=30)]
        frames, latest_ts, diag = _fetch_c22_frames(state, need_candles=need)
        if latest_ts is not None:
            try:
                age_min = (now_utc - latest_ts.to_pydatetime()
                           if hasattr(latest_ts, "to_pydatetime") else now_utc - latest_ts
                           ).total_seconds() / 60.0
                if age_min >= 0:
                    state[_C67_SIG_AGE_KEY] = f"{age_min:.0f}m old"
            except Exception:
                pass
        if not frames:
            try:
                state[_C67_SIG_DIAG_KEY] = dict(diag or {})
            except Exception:
                pass
            return None
        try:
            _require_check_frames(frames, need)
            sig = evaluate_cycle67_signals(frames, check_label)
            _require_evaluator_status(sig)
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            sig = _pd.DataFrame()
        try:
            if diag.get("evaluation_error"):
                raise ValueError("evaluation_incomplete")
            entries = select_cycle67_entries(sig, open_symbols=())
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            entries = _pd.DataFrame()
        if not isinstance(entries, _pd.DataFrame):
            entries = _pd.DataFrame()
        try:
            _need_set = set(_pd.Timestamp(c).tz_localize(None) for c in need)
            n_evaluable = sum(1 for f in frames.values()
                              if f is not None and _need_set.issubset(set(f.index)))
        except Exception:
            n_evaluable = 0
        if n_evaluable < len(_CYCLE22_REQUIRED_SYMBOLS) or diag.get("evaluation_error"):
            entries = _pd.DataFrame()
            if "disp" in locals():
                disp = _pd.DataFrame()
        payload = {
            "window_utc": day + _pd.Timedelta(hours=int(hour_utc)),
            "window_mmt": _c22_window_mmt_label(hour_utc),
            "evaluated_at_utc": now_utc,
            "n_symbols": len(frames),
            "n_evaluable": n_evaluable,
            "diag": diag,
            "signals": _c22_signals_to_display(entries),
        }
        try:
            payload["ranking"] = _c22_build_check_ranking(sig, entries, frames, need)
        except Exception:
            pass
        _record_eval_history("cycle67", payload)
        try:
            state[_C67_SIG_STATE_KEY] = payload
        except Exception:
            pass
        return payload
    except Exception:
        return None


def _c67_recent_fail(window_utc, state, cool_minutes=0.25):
    """True if this C67 window's evaluation failed within the cooldown."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C67_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            return False
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        ts = fails.get(key)
        if ts is None:
            return False
        failed_at = _pd.Timestamp(ts)
        now = _pd.Timestamp(_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None))
        return (now - failed_at).total_seconds() < cool_minutes * 60
    except Exception:
        return False


def _c67_mark_fail(window_utc, state):
    """Record a failed C67 evaluation for this window (starts the cooldown)."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C67_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            fails = {}
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        fails[key] = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None).isoformat()
        state[_C67_SIG_FAIL_KEY] = fails
    except Exception:
        pass


def _render_cycle67_signals_table(st, state):
    """Cycle 67 signals table: backfilled + persisted, exactly 1 entry/check.

    Mirrors the C27 renderer: on EVERY render, computes the
    latest C67 entry window <= now (hours 1/6/16/17/18 UTC); if no signals
    are stored for it and H1 data is loaded, the window is evaluated
    IMMEDIATELY (backtest-identical), stored, displayed. The most recent
    stored window stays visible for NO TIME LIMIT after the window time,
    or until a newer window arrives -- whichever is first.
    Returns the payload dict (or None) for the download buttons.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle67_best import CYCLE67_CHECK_HOURS as _C67_CHECK_HOURS
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        payload = state.get(_C67_SIG_STATE_KEY)
        if not isinstance(payload, dict):
            payload = None

        stored_win = None
        if payload is not None:
            try:
                stored_win = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                stored_win = None

        latest_win = _latest_entry_window_utc(now_utc, hours=_C67_CHECK_HOURS)
        fresh_this_window = False
        if (latest_win is not None
                and (stored_win is None or stored_win != latest_win
                or _payload_data_failed(payload))
                and not _c67_recent_fail(latest_win, state)
                and _c22_data_loaded(state)):
            with st.spinner("Evaluating Cycle 67 signals..."):
                new_payload = _evaluate_c67_window(
                    state, int(latest_win.hour), day=latest_win.normalize())
            if new_payload is not None:
                payload = new_payload
                fresh_this_window = True
                if _payload_data_failed(new_payload):
                    _c67_mark_fail(latest_win, state)
            else:
                _c67_mark_fail(latest_win, state)

        st.markdown("### \U0001F3AF Cycle 67 signals")
        win_ts = None
        if payload is not None:
            try:
                win_ts = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                win_ts = None
        if payload is None or win_ts is None:
            st.info("Waiting for the first Cycle 67 entry window -- signals will "
                    "appear here and stay visible until a newer window arrives.")
            try:
                diag = state.get(_C67_SIG_DIAG_KEY)
            except Exception:
                diag = None
            if isinstance(diag, dict) and diag.get("frames", 0) == 0 and \
                    (diag.get("cache", 0) or diag.get("live", 0) or diag.get("live_errors")):
                errs = diag.get("live_errors") or []
                detail = (f" Provider notes: {'; '.join(errs)}" if errs else "")
                st.warning(
                    f"\u26a0\ufe0f Last Cycle 67 evaluation built 0 price frames "
                    f"(local cache {diag.get('cache', 0)}/{_C22_N_FETCH}, live {diag.get('live', 0)}/{_C22_N_FETCH})."
                    f"{detail} Retrying automatically.")
            return None
        age_min = int((now_utc - win_ts).total_seconds() // 60)
        # UNLIMITED VISIBILITY (user order 2026-10-21): the former
        # 2-hour expiry is removed -- the latest stored window (its
        # check time + entries) stays visible until a newer window
        # replaces it. age_min now only feeds the header age text.
        try:
            mins_ago = max(0, int((now_utc - payload["evaluated_at_utc"]).total_seconds() // 60))
        except Exception:
            mins_ago = 0
        live_tag = " \u00b7 <b style='color:#16a34a;'>LIVE</b>" if fresh_this_window else ""
        st.markdown(
            _window_header_html(payload, win_ts, age_min, mins_ago,
                                "cycle67", live_tag),
            unsafe_allow_html=True,
        )
        st.caption(f"Check candles ready: {payload.get('n_evaluable', 0)}/{_C22_N_REQ}" + _basis_caption(payload))
        disp = payload.get("signals")
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                _ql_items = [str(_v) for _v in disp["Quick look"].tolist()
                             if str(_v).strip()]
                if _ql_items:
                    st.markdown("### \U0001F4CC ENTRY: "
                                + " \u00b7 ".join(_ql_items))
                    st.write("")
                    st.write("")
            except Exception:
                pass
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                state[_C67_SIG_STATE_KEY + ":last_entry"] = {
                    "window_mmt": payload.get("window_mmt"),
                    "window_utc": payload.get("window_utc"),
                    "signals": disp,
                }
            except Exception:
                pass
        _ranking = payload.get("ranking")
        _has_ranking = isinstance(_ranking, _pd.DataFrame) and not _ranking.empty
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            n_eval = payload.get("n_evaluable", 20)
            if _payload_data_failed(payload):
                st.error(f"\u26a0\ufe0f Price data incomplete for this window -- only {n_eval}/{_C22_N_REQ} symbols "
                         f"are ready. Check calculation is incomplete. "
                         f"Refreshing automatically; if it persists, check the data connection. {_diag_notes(payload)}")
            elif _has_ranking:
                # User order 2026-10-22 (round 2): bare text must NEVER
                # replace the table -- one status line, then the full
                # ranking of every evaluated symbol below.
                st.info("No Cycle 67 equations fired in this window \u2014 "
                        "every evaluated symbol is ranked in the table below.")
            else:
                _last_entry = state.get(_C67_SIG_STATE_KEY + ":last_entry")
                if (isinstance(_last_entry, dict)
                        and isinstance(_last_entry.get("signals"), _pd.DataFrame)
                        and not _last_entry["signals"].empty):
                    st.info("No Cycle 67 equations fired in this window \u2014 "
                            "showing the last entry (Window "
                            f"{_last_entry.get('window_mmt', '\u2014')} MMT):")
                    st.dataframe(_last_entry["signals"],
                                 use_container_width=True, hide_index=True)
                else:
                    st.info("No Cycle 67 equations fired in this window.")
        else:
            st.table(_entry_row_colors(disp))
        if _has_ranking:
            st.markdown("**All evaluated symbols \u2014 latest check ranking**")
            st.table(_entry_row_colors(_ranking))
        return payload
    except Exception:
        return state.get(_C67_SIG_STATE_KEY) if isinstance(state.get(_C67_SIG_STATE_KEY), dict) else None


def render_cycle67_download_buttons(st, payload):
    """CSV + Excel downloads for the displayed Cycle 67 signals."""
    try:
        import pandas as _pd
        if not isinstance(payload, dict):
            return
        disp = payload.get("signals")
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            return
        export = disp.copy()
        export["Window MMT"] = payload.get("window_mmt", "")
        try:
            export["Evaluated (UTC)"] = _pd.Timestamp(
                payload.get("evaluated_at_utc")).strftime("%Y-%m-%d %H:%M")
        except Exception:
            export["Evaluated (UTC)"] = ""
        fname_base = f"cycle67_signals_{payload.get('window_mmt', 'na').replace(':', '')}MMT"
        try:
            csv = export.to_csv(index=False, encoding="utf-8")
        except Exception as exc:
            st.error(f"Cycle 67 CSV could not be prepared: {type(exc).__name__}: {exc}")
            csv = None
        if csv is not None:
            st.download_button(
                label="\U0001F4E5 Download Cycle 67 signals CSV",
                data=csv,
                file_name=f"{fname_base}.csv",
                mime="text/csv",
                key="dl_cycle67_csv_v1",
            )
        try:
            from io import BytesIO as _Bio
            bio = _Bio()
            with _pd.ExcelWriter(bio, engine="openpyxl") as _xw:
                export.to_excel(_xw, index=False, sheet_name="Cycle67")
            st.download_button(
                label="\U0001F4E5 Download Cycle 67 signals Excel",
                data=bio.getvalue(),
                file_name=f"{fname_base}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="dl_cycle67_xlsx_v1",
            )
        except Exception:
            pass
    except Exception:
        return



# ============================================================================
# Cycle 78 (C78-34, July-only) signals table.
# C78-34 = the C66-08 entry engine FROZEN plus the
# Program-3 X30 at-entry stop-tightening layer
# (ER15(16) <= 0.20 & r1(1) >= 0 -> SL x0.90).
# Promoted by Muse's decision 2026-10-21 (15/16,
# fails only check 8, which C66-08 itself fails;
# LCT middle PASS). Mirrors the Cycle 66 renderer:
# own session-state keys; the working earlier cycle
# code is NOT refactored.
# ============================================================================
_C78_SIG_STATE_KEY = "cycle78_signals_latest_v1"
_C78_SIG_AGE_KEY = "cycle78_candle_age_txt"
_C78_SIG_DIAG_KEY = "cycle78_signals_diag_v1"
_C78_SIG_FAIL_KEY = "cycle78_signals_fail_v1"


def _evaluate_c78_window(state, hour_utc, day=None):
    """Evaluate the 27 Cycle 78 (C78-34) equations for one entry window.

    Calls core.cycle78_best directly (not the signal router) so the result
    is always the C78 system regardless of the active mode. Exactly 1
    entry per check (top-1 by score). Stores the result in session state
    keyed by window; returns the payload dict or None.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle78e_best import evaluate_cycle78e_signals as evaluate_cycle78_signals, select_cycle78e_entries as select_cycle78_entries
    from core.cycle78e_best import fetch_cycle78e_m15_frames as _fetch_c78_m15
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        day = (_pd.Timestamp(day).normalize() if day is not None
               else _pd.Timestamp(now_utc).normalize())
        check_label = day + _pd.Timedelta(hours=int(hour_utc), minutes=30)
        need = [check_label - _pd.Timedelta(hours=1, minutes=30),
                check_label - _pd.Timedelta(minutes=30)]
        frames, latest_ts, diag = _fetch_c22_frames(state, need_candles=need)
        if latest_ts is not None:
            try:
                age_min = (now_utc - latest_ts.to_pydatetime()
                           if hasattr(latest_ts, "to_pydatetime") else now_utc - latest_ts
                           ).total_seconds() / 60.0
                if age_min >= 0:
                    state[_C78_SIG_AGE_KEY] = f"{age_min:.0f}m old"
            except Exception:
                pass
        if not frames:
            try:
                state[_C78_SIG_DIAG_KEY] = dict(diag or {})
            except Exception:
                pass
            return None
        try:
            _require_check_frames(frames, need)
            sig = evaluate_cycle78_signals(frames, check_label,
                                           m15_frames=_fetch_c78_m15(state))
            _require_evaluator_status(sig)
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            sig = _pd.DataFrame()
        try:
            if diag.get("evaluation_error"):
                raise ValueError("evaluation_incomplete")
            entries = select_cycle78_entries(sig, open_symbols=())
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            entries = _pd.DataFrame()
        if not isinstance(entries, _pd.DataFrame):
            entries = _pd.DataFrame()
        try:
            _need_set = set(_pd.Timestamp(c).tz_localize(None) for c in need)
            n_evaluable = sum(1 for f in frames.values()
                              if f is not None and _need_set.issubset(set(f.index)))
        except Exception:
            n_evaluable = 0
        if n_evaluable < len(_CYCLE22_REQUIRED_SYMBOLS) or diag.get("evaluation_error"):
            entries = _pd.DataFrame()
            if "disp" in locals():
                disp = _pd.DataFrame()
        payload = {
            "window_utc": day + _pd.Timedelta(hours=int(hour_utc)),
            "window_mmt": _c22_window_mmt_label(hour_utc),
            "evaluated_at_utc": now_utc,
            "n_symbols": len(frames),
            "n_evaluable": n_evaluable,
            "diag": diag,
            "signals": _c22_signals_to_display(entries),
        }
        try:
            payload["ranking"] = _c22_build_check_ranking(sig, entries, frames, need)
        except Exception:
            pass
        _record_eval_history("cycle78", payload)
        try:
            state[_C78_SIG_STATE_KEY] = payload
        except Exception:
            pass
        return payload
    except Exception:
        return None


def _c78_recent_fail(window_utc, state, cool_minutes=0.25):
    """True if this C78 window's evaluation failed within the cooldown."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C78_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            return False
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        ts = fails.get(key)
        if ts is None:
            return False
        failed_at = _pd.Timestamp(ts)
        now = _pd.Timestamp(_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None))
        return (now - failed_at).total_seconds() < cool_minutes * 60
    except Exception:
        return False


def _c78_mark_fail(window_utc, state):
    """Record a failed C78 evaluation for this window (starts the cooldown)."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C78_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            fails = {}
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        fails[key] = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None).isoformat()
        state[_C78_SIG_FAIL_KEY] = fails
    except Exception:
        pass


def _render_cycle78_signals_table(st, state):
    """Cycle 78 signals table: backfilled + persisted, exactly 1 entry/check.

    Mirrors the C27 renderer: on EVERY render, computes the
    latest C78 entry window <= now (hours 15/17/18 UTC); if no signals
    are stored for it and H1 data is loaded, the window is evaluated
    IMMEDIATELY (backtest-identical), stored, displayed. The most recent
    stored window stays visible for NO TIME LIMIT after the window time,
    or until a newer window arrives -- whichever is first.
    Returns the payload dict (or None) for the download buttons.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle78_best import CYCLE78_CHECK_HOURS as _C78_CHECK_HOURS
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        payload = state.get(_C78_SIG_STATE_KEY)
        if not isinstance(payload, dict):
            payload = None

        stored_win = None
        if payload is not None:
            try:
                stored_win = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                stored_win = None

        latest_win = _latest_entry_window_utc(now_utc, hours=_C78_CHECK_HOURS)
        live_ok = in_check_window(7, now_utc)
        fresh_this_window = False
        if (live_ok
                and latest_win is not None
                and (stored_win is None or stored_win != latest_win
                or _payload_data_failed(payload))
                and not _c78_recent_fail(latest_win, state)
                and _c22_data_loaded(state)):
            with st.spinner("Evaluating Cycle 78 signals..."):
                new_payload = _evaluate_c78_window(
                    state, int(latest_win.hour), day=latest_win.normalize())
            if new_payload is not None:
                payload = new_payload
                fresh_this_window = True
                if _payload_data_failed(new_payload):
                    _c78_mark_fail(latest_win, state)
            else:
                _c78_mark_fail(latest_win, state)

        st.markdown("### \U0001F3AF Cycle 78 signals")
        if not live_ok:
            st.caption(_check_window_note(7, now_utc))
        win_ts = None
        if payload is not None:
            try:
                win_ts = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                win_ts = None
        if payload is None or win_ts is None:
            st.info("Waiting for the first Cycle 78 entry window -- signals will "
                    "appear here and stay visible until a newer window arrives.")
            try:
                diag = state.get(_C78_SIG_DIAG_KEY)
            except Exception:
                diag = None
            if isinstance(diag, dict) and diag.get("frames", 0) == 0 and \
                    (diag.get("cache", 0) or diag.get("live", 0) or diag.get("live_errors")):
                errs = diag.get("live_errors") or []
                detail = (f" Provider notes: {'; '.join(errs)}" if errs else "")
                st.warning(
                    f"\u26a0\ufe0f Last Cycle 78 evaluation built 0 price frames "
                    f"(local cache {diag.get('cache', 0)}/{_C22_N_FETCH}, live {diag.get('live', 0)}/{_C22_N_FETCH})."
                    f"{detail} Retrying automatically.")
            return None
        age_min = int((now_utc - win_ts).total_seconds() // 60)
        # UNLIMITED VISIBILITY (user order 2026-10-21): the former
        # 2-hour expiry is removed -- the latest stored window (its
        # check time + entries) stays visible until a newer window
        # replaces it. age_min now only feeds the header age text.
        try:
            mins_ago = max(0, int((now_utc - payload["evaluated_at_utc"]).total_seconds() // 60))
        except Exception:
            mins_ago = 0
        live_tag = " \u00b7 <b style='color:#16a34a;'>LIVE</b>" if fresh_this_window else ""
        st.markdown(
            _window_header_html(payload, win_ts, age_min, mins_ago,
                                "cycle78", live_tag),
            unsafe_allow_html=True,
        )
        st.caption(f"Check candles ready: {payload.get('n_evaluable', 0)}/{_C22_N_REQ}" + _basis_caption(payload))
        disp = payload.get("signals")
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                _ql_items = [str(_v) for _v in disp["Quick look"].tolist()
                             if str(_v).strip()]
                if _ql_items:
                    st.markdown("### \U0001F4CC ENTRY: "
                                + " \u00b7 ".join(_ql_items))
                    st.write("")
                    st.write("")
            except Exception:
                pass
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                state[_C78_SIG_STATE_KEY + ":last_entry"] = {
                    "window_mmt": payload.get("window_mmt"),
                    "window_utc": payload.get("window_utc"),
                    "signals": disp,
                }
            except Exception:
                pass
        _ranking = payload.get("ranking")
        _has_ranking = isinstance(_ranking, _pd.DataFrame) and not _ranking.empty
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            n_eval = payload.get("n_evaluable", 20)
            if _payload_data_failed(payload):
                st.error(f"\u26a0\ufe0f Price data incomplete for this window -- only {n_eval}/{_C22_N_REQ} symbols "
                         f"are ready. Check calculation is incomplete. "
                         f"Refreshing automatically; if it persists, check the data connection. {_diag_notes(payload)}")
            elif _has_ranking:
                # User order 2026-10-22 (round 2): bare text must NEVER
                # replace the table -- one status line, then the full
                # ranking of every evaluated symbol below.
                st.info("No Cycle 78 equations fired in this window \u2014 "
                        "every evaluated symbol is ranked in the table below.")
            else:
                _last_entry = state.get(_C78_SIG_STATE_KEY + ":last_entry")
                if (isinstance(_last_entry, dict)
                        and isinstance(_last_entry.get("signals"), _pd.DataFrame)
                        and not _last_entry["signals"].empty):
                    st.info("No Cycle 78 equations fired in this window \u2014 "
                            "showing the last entry (Window "
                            f"{_last_entry.get('window_mmt', '\u2014')} MMT):")
                    st.dataframe(_last_entry["signals"],
                                 use_container_width=True, hide_index=True)
                else:
                    st.info("No Cycle 78 equations fired in this window.")
        else:
            st.table(_entry_row_colors(disp))
        if _has_ranking:
            st.markdown("**All evaluated symbols \u2014 latest check ranking**")
            st.table(_entry_row_colors(_ranking))
        return payload
    except Exception:
        return state.get(_C78_SIG_STATE_KEY) if isinstance(state.get(_C78_SIG_STATE_KEY), dict) else None


def render_cycle78_download_buttons(st, payload):
    """CSV + Excel downloads for the displayed Cycle 78 signals."""
    try:
        import pandas as _pd
        if not isinstance(payload, dict):
            return
        disp = payload.get("signals")
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            return
        export = disp.copy()
        export["Window MMT"] = payload.get("window_mmt", "")
        try:
            export["Evaluated (UTC)"] = _pd.Timestamp(
                payload.get("evaluated_at_utc")).strftime("%Y-%m-%d %H:%M")
        except Exception:
            export["Evaluated (UTC)"] = ""
        fname_base = f"cycle78_signals_{payload.get('window_mmt', 'na').replace(':', '')}MMT"
        try:
            csv = export.to_csv(index=False, encoding="utf-8")
        except Exception as exc:
            st.error(f"Cycle 78 CSV could not be prepared: {type(exc).__name__}: {exc}")
            csv = None
        if csv is not None:
            st.download_button(
                label="\U0001F4E5 Download Cycle 78 signals CSV",
                data=csv,
                file_name=f"{fname_base}.csv",
                mime="text/csv",
                key="dl_cycle78_csv_v1",
            )
        try:
            from io import BytesIO as _Bio
            bio = _Bio()
            with _pd.ExcelWriter(bio, engine="openpyxl") as _xw:
                export.to_excel(_xw, index=False, sheet_name="Cycle78")
            st.download_button(
                label="\U0001F4E5 Download Cycle 78 signals Excel",
                data=bio.getvalue(),
                file_name=f"{fname_base}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="dl_cycle78_xlsx_v1",
            )
        except Exception:
            pass
    except Exception:
        return


# Cycle 85 (C85-23, February-only) signals table.
# C85-23 = the C56-15 entry engine FROZEN minus
# 4 FB legs, plus TP x1.75 on surviving FB trades.
# Promoted by Muse's decision 2026-10-21 (Program 4;
# LCT middle PASS P 90.42% / p5 40.14%). Mirrors the Cycle 85 renderer:
# own session-state keys; the working earlier cycle
# code is NOT refactored.
# ============================================================================
_C85_SIG_STATE_KEY = "cycle85_signals_latest_v1"
_C85_SIG_AGE_KEY = "cycle85_candle_age_txt"
_C85_SIG_DIAG_KEY = "cycle85_signals_diag_v1"
_C85_SIG_FAIL_KEY = "cycle85_signals_fail_v1"


def _evaluate_c85_window(state, hour_utc, day=None):
    """Evaluate the 18 Cycle 85 (C85-23) equations for one entry window.

    Calls core.cycle85_best directly (not the signal router) so the result
    is always the C85 system regardless of the active mode. Exactly 1
    entry per check (top-1 by score). Stores the result in session state
    keyed by window; returns the payload dict or None.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle85d_best import evaluate_cycle85d_signals as evaluate_cycle85_signals, select_cycle85d_entries as select_cycle85_entries
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        day = (_pd.Timestamp(day).normalize() if day is not None
               else _pd.Timestamp(now_utc).normalize())
        check_label = day + _pd.Timedelta(hours=int(hour_utc), minutes=30)
        need = [check_label - _pd.Timedelta(hours=1, minutes=30),
                check_label - _pd.Timedelta(minutes=30)]
        frames, latest_ts, diag = _fetch_c22_frames(state, need_candles=need)
        if latest_ts is not None:
            try:
                age_min = (now_utc - latest_ts.to_pydatetime()
                           if hasattr(latest_ts, "to_pydatetime") else now_utc - latest_ts
                           ).total_seconds() / 60.0
                if age_min >= 0:
                    state[_C85_SIG_AGE_KEY] = f"{age_min:.0f}m old"
            except Exception:
                pass
        if not frames:
            try:
                state[_C85_SIG_DIAG_KEY] = dict(diag or {})
            except Exception:
                pass
            return None
        try:
            _require_check_frames(frames, need)
            sig = evaluate_cycle85_signals(frames, check_label)
            _require_evaluator_status(sig)
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            sig = _pd.DataFrame()
        try:
            if diag.get("evaluation_error"):
                raise ValueError("evaluation_incomplete")
            entries = select_cycle85_entries(sig, open_symbols=(),
                                             live_count=0,
                                             check_time_utc=check_label)
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            entries = _pd.DataFrame()
        if not isinstance(entries, _pd.DataFrame):
            entries = _pd.DataFrame()
        try:
            _need_set = set(_pd.Timestamp(c).tz_localize(None) for c in need)
            n_evaluable = sum(1 for f in frames.values()
                              if f is not None and _need_set.issubset(set(f.index)))
        except Exception:
            n_evaluable = 0
        if n_evaluable < len(_CYCLE22_REQUIRED_SYMBOLS) or diag.get("evaluation_error"):
            entries = _pd.DataFrame()
            if "disp" in locals():
                disp = _pd.DataFrame()
        payload = {
            "window_utc": day + _pd.Timedelta(hours=int(hour_utc)),
            "window_mmt": _c22_window_mmt_label(hour_utc),
            "evaluated_at_utc": now_utc,
            "n_symbols": len(frames),
            "n_evaluable": n_evaluable,
            "diag": diag,
            "signals": _c22_signals_to_display(entries),
        }
        try:
            payload["ranking"] = _c22_build_check_ranking(sig, entries, frames, need)
        except Exception:
            pass
        _record_eval_history("cycle85", payload)
        try:
            state[_C85_SIG_STATE_KEY] = payload
        except Exception:
            pass
        return payload
    except Exception:
        return None


def _c85_recent_fail(window_utc, state, cool_minutes=0.25):
    """True if this C85 window's evaluation failed within the cooldown."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C85_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            return False
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        ts = fails.get(key)
        if ts is None:
            return False
        failed_at = _pd.Timestamp(ts)
        now = _pd.Timestamp(_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None))
        return (now - failed_at).total_seconds() < cool_minutes * 60
    except Exception:
        return False


def _c85_mark_fail(window_utc, state):
    """Record a failed C85 evaluation for this window (starts the cooldown)."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C85_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            fails = {}
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        fails[key] = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None).isoformat()
        state[_C85_SIG_FAIL_KEY] = fails
    except Exception:
        pass


def _render_cycle85_signals_table(st, state):
    """Cycle 85 signals table: backfilled + persisted, exactly 1 entry/check.

    Mirrors the C27 renderer: on EVERY render, computes the
    latest C85 entry window <= now (hours 15/17/18 UTC); if no signals
    are stored for it and H1 data is loaded, the window is evaluated
    IMMEDIATELY (backtest-identical), stored, displayed. The most recent
    stored window stays visible for NO TIME LIMIT after the window time,
    or until a newer window arrives -- whichever is first.
    Returns the payload dict (or None) for the download buttons.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle85d_best import CYCLE85D_CHECK_HOURS as _C85_CHECK_HOURS
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        payload = state.get(_C85_SIG_STATE_KEY)
        if not isinstance(payload, dict):
            payload = None

        stored_win = None
        if payload is not None:
            try:
                stored_win = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                stored_win = None

        latest_win = _latest_entry_window_utc(now_utc, hours=_C85_CHECK_HOURS)
        live_ok = in_check_window(2, now_utc)
        fresh_this_window = False
        if (live_ok
                and latest_win is not None
                and (stored_win is None or stored_win != latest_win
                or _payload_data_failed(payload))
                and not _c85_recent_fail(latest_win, state)
                and _c22_data_loaded(state)):
            with st.spinner("Evaluating Cycle 85 signals..."):
                new_payload = _evaluate_c85_window(
                    state, int(latest_win.hour), day=latest_win.normalize())
            if new_payload is not None:
                payload = new_payload
                fresh_this_window = True
                if _payload_data_failed(new_payload):
                    _c85_mark_fail(latest_win, state)
            else:
                _c85_mark_fail(latest_win, state)

        st.markdown("### \U0001F3AF Cycle 85 signals")
        if not live_ok:
            st.caption(_check_window_note(2, now_utc))
        win_ts = None
        if payload is not None:
            try:
                win_ts = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                win_ts = None
        if payload is None or win_ts is None:
            st.info("Waiting for the first Cycle 85 entry window -- signals will "
                    "appear here and stay visible until a newer window arrives.")
            try:
                diag = state.get(_C85_SIG_DIAG_KEY)
            except Exception:
                diag = None
            if isinstance(diag, dict) and diag.get("frames", 0) == 0 and \
                    (diag.get("cache", 0) or diag.get("live", 0) or diag.get("live_errors")):
                errs = diag.get("live_errors") or []
                detail = (f" Provider notes: {'; '.join(errs)}" if errs else "")
                st.warning(
                    f"\u26a0\ufe0f Last Cycle 85 evaluation built 0 price frames "
                    f"(local cache {diag.get('cache', 0)}/{_C22_N_FETCH}, live {diag.get('live', 0)}/{_C22_N_FETCH})."
                    f"{detail} Retrying automatically.")
            return None
        age_min = int((now_utc - win_ts).total_seconds() // 60)
        # UNLIMITED VISIBILITY (user order 2026-10-21): the former
        # 2-hour expiry is removed -- the latest stored window (its
        # check time + entries) stays visible until a newer window
        # replaces it. age_min now only feeds the header age text.
        try:
            mins_ago = max(0, int((now_utc - payload["evaluated_at_utc"]).total_seconds() // 60))
        except Exception:
            mins_ago = 0
        live_tag = " \u00b7 <b style='color:#16a34a;'>LIVE</b>" if fresh_this_window else ""
        st.markdown(
            _window_header_html(payload, win_ts, age_min, mins_ago,
                                "cycle85", live_tag),
            unsafe_allow_html=True,
        )
        st.caption(f"Check candles ready: {payload.get('n_evaluable', 0)}/{_C22_N_REQ}" + _basis_caption(payload))
        disp = payload.get("signals")
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                _ql_items = [str(_v) for _v in disp["Quick look"].tolist()
                             if str(_v).strip()]
                if _ql_items:
                    st.markdown("### \U0001F4CC ENTRY: "
                                + " \u00b7 ".join(_ql_items))
                    st.write("")
                    st.write("")
            except Exception:
                pass
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                state[_C85_SIG_STATE_KEY + ":last_entry"] = {
                    "window_mmt": payload.get("window_mmt"),
                    "window_utc": payload.get("window_utc"),
                    "signals": disp,
                }
            except Exception:
                pass
        _ranking = payload.get("ranking")
        _has_ranking = isinstance(_ranking, _pd.DataFrame) and not _ranking.empty
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            n_eval = payload.get("n_evaluable", 20)
            if _payload_data_failed(payload):
                st.error(f"\u26a0\ufe0f Price data incomplete for this window -- only {n_eval}/{_C22_N_REQ} symbols "
                         f"are ready. Check calculation is incomplete. "
                         f"Refreshing automatically; if it persists, check the data connection. {_diag_notes(payload)}")
            elif _has_ranking:
                # User order 2026-10-22 (round 2): bare text must NEVER
                # replace the table -- one status line, then the full
                # ranking of every evaluated symbol below.
                st.info("No Cycle 85 equations fired in this window \u2014 "
                        "every evaluated symbol is ranked in the table below.")
            else:
                _last_entry = state.get(_C85_SIG_STATE_KEY + ":last_entry")
                if (isinstance(_last_entry, dict)
                        and isinstance(_last_entry.get("signals"), _pd.DataFrame)
                        and not _last_entry["signals"].empty):
                    st.info("No Cycle 85 equations fired in this window \u2014 "
                            "showing the last entry (Window "
                            f"{_last_entry.get('window_mmt', '\u2014')} MMT):")
                    st.dataframe(_last_entry["signals"],
                                 use_container_width=True, hide_index=True)
                else:
                    st.info("No Cycle 85 equations fired in this window.")
        else:
            st.table(_entry_row_colors(disp))
        if _has_ranking:
            st.markdown("**All evaluated symbols \u2014 latest check ranking**")
            st.table(_entry_row_colors(_ranking))
        return payload
    except Exception:
        return state.get(_C85_SIG_STATE_KEY) if isinstance(state.get(_C85_SIG_STATE_KEY), dict) else None


def render_cycle85_download_buttons(st, payload):
    """CSV + Excel downloads for the displayed Cycle 85 signals."""
    try:
        import pandas as _pd
        if not isinstance(payload, dict):
            return
        disp = payload.get("signals")
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            return
        export = disp.copy()
        export["Window MMT"] = payload.get("window_mmt", "")
        try:
            export["Evaluated (UTC)"] = _pd.Timestamp(
                payload.get("evaluated_at_utc")).strftime("%Y-%m-%d %H:%M")
        except Exception:
            export["Evaluated (UTC)"] = ""
        fname_base = f"cycle85_signals_{payload.get('window_mmt', 'na').replace(':', '')}MMT"
        try:
            csv = export.to_csv(index=False, encoding="utf-8")
        except Exception as exc:
            st.error(f"Cycle 85 CSV could not be prepared: {type(exc).__name__}: {exc}")
            csv = None
        if csv is not None:
            st.download_button(
                label="\U0001F4E5 Download Cycle 85 signals CSV",
                data=csv,
                file_name=f"{fname_base}.csv",
                mime="text/csv",
                key="dl_cycle85_csv_v1",
            )
        try:
            from io import BytesIO as _Bio
            bio = _Bio()
            with _pd.ExcelWriter(bio, engine="openpyxl") as _xw:
                export.to_excel(_xw, index=False, sheet_name="Cycle85")
            st.download_button(
                label="\U0001F4E5 Download Cycle 85 signals Excel",
                data=bio.getvalue(),
                file_name=f"{fname_base}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="dl_cycle85_xlsx_v1",
            )
        except Exception:
            pass
    except Exception:
        return


# Cycle 86 (C86-24, March-only) signals table.
# C86-24 = the C62-10 entry engine FROZEN minus
# FB_USDCAD_h16_1, plus the M08 Reject15 rerank
# in top-3 and TP x0.95 on FB trades.
# Promoted by Muse's decision 2026-10-21 (Program 4;
# LCT middle PASS P 87.34% / p5 35.38%). Mirrors the Cycle 86 renderer:
# own session-state keys; the working earlier cycle
# code is NOT refactored.
# ============================================================================
_C86_SIG_STATE_KEY = "cycle86_signals_latest_v1"
_C86_SIG_AGE_KEY = "cycle86_candle_age_txt"
_C86_SIG_DIAG_KEY = "cycle86_signals_diag_v1"
_C86_SIG_FAIL_KEY = "cycle86_signals_fail_v1"


def _evaluate_c86_window(state, hour_utc, day=None):
    """Evaluate the 28 Cycle 86 (C86-24) equations for one entry window.

    Calls core.cycle86_best directly (not the signal router) so the result
    is always the C86 system regardless of the active mode. Exactly 1
    entry per check (top-1 by score). Stores the result in session state
    keyed by window; returns the payload dict or None.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle86d_best import evaluate_cycle86d_signals as evaluate_cycle86_signals, select_cycle86d_entries as select_cycle86_entries
    from core.cycle86_best import fetch_cycle86_m15_frames as _fetch_c86_m15
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        day = (_pd.Timestamp(day).normalize() if day is not None
               else _pd.Timestamp(now_utc).normalize())
        check_label = day + _pd.Timedelta(hours=int(hour_utc), minutes=30)
        need = [check_label - _pd.Timedelta(hours=1, minutes=30),
                check_label - _pd.Timedelta(minutes=30)]
        frames, latest_ts, diag = _fetch_c22_frames(state, need_candles=need)
        if latest_ts is not None:
            try:
                age_min = (now_utc - latest_ts.to_pydatetime()
                           if hasattr(latest_ts, "to_pydatetime") else now_utc - latest_ts
                           ).total_seconds() / 60.0
                if age_min >= 0:
                    state[_C86_SIG_AGE_KEY] = f"{age_min:.0f}m old"
            except Exception:
                pass
        if not frames:
            try:
                state[_C86_SIG_DIAG_KEY] = dict(diag or {})
            except Exception:
                pass
            return None
        try:
            _require_check_frames(frames, need)
            sig = evaluate_cycle86_signals(frames, check_label,
                                           m15_frames=_fetch_c86_m15(state))
            _require_evaluator_status(sig)
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            sig = _pd.DataFrame()
        try:
            if diag.get("evaluation_error"):
                raise ValueError("evaluation_incomplete")
            entries = select_cycle86_entries(sig, open_symbols=())
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            entries = _pd.DataFrame()
        if not isinstance(entries, _pd.DataFrame):
            entries = _pd.DataFrame()
        try:
            _need_set = set(_pd.Timestamp(c).tz_localize(None) for c in need)
            n_evaluable = sum(1 for f in frames.values()
                              if f is not None and _need_set.issubset(set(f.index)))
        except Exception:
            n_evaluable = 0
        if n_evaluable < len(_CYCLE22_REQUIRED_SYMBOLS) or diag.get("evaluation_error"):
            entries = _pd.DataFrame()
            if "disp" in locals():
                disp = _pd.DataFrame()
        payload = {
            "window_utc": day + _pd.Timedelta(hours=int(hour_utc)),
            "window_mmt": _c22_window_mmt_label(hour_utc),
            "evaluated_at_utc": now_utc,
            "n_symbols": len(frames),
            "n_evaluable": n_evaluable,
            "diag": diag,
            "signals": _c22_signals_to_display(entries),
        }
        try:
            payload["ranking"] = _c22_build_check_ranking(sig, entries, frames, need)
        except Exception:
            pass
        _record_eval_history("cycle86", payload)
        try:
            state[_C86_SIG_STATE_KEY] = payload
        except Exception:
            pass
        return payload
    except Exception:
        return None


def _c86_recent_fail(window_utc, state, cool_minutes=0.25):
    """True if this C86 window's evaluation failed within the cooldown."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C86_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            return False
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        ts = fails.get(key)
        if ts is None:
            return False
        failed_at = _pd.Timestamp(ts)
        now = _pd.Timestamp(_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None))
        return (now - failed_at).total_seconds() < cool_minutes * 60
    except Exception:
        return False


def _c86_mark_fail(window_utc, state):
    """Record a failed C86 evaluation for this window (starts the cooldown)."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C86_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            fails = {}
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        fails[key] = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None).isoformat()
        state[_C86_SIG_FAIL_KEY] = fails
    except Exception:
        pass


def _render_cycle86_signals_table(st, state):
    """Cycle 86 signals table: backfilled + persisted, exactly 1 entry/check.

    Mirrors the C27 renderer: on EVERY render, computes the
    latest C86 entry window <= now (hours 15/17/18 UTC); if no signals
    are stored for it and H1 data is loaded, the window is evaluated
    IMMEDIATELY (backtest-identical), stored, displayed. The most recent
    stored window stays visible for NO TIME LIMIT after the window time,
    or until a newer window arrives -- whichever is first.
    Returns the payload dict (or None) for the download buttons.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle86d_best import CYCLE86D_CHECK_HOURS as _C86_CHECK_HOURS
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        payload = state.get(_C86_SIG_STATE_KEY)
        if not isinstance(payload, dict):
            payload = None

        stored_win = None
        if payload is not None:
            try:
                stored_win = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                stored_win = None

        latest_win = _latest_entry_window_utc(now_utc, hours=_C86_CHECK_HOURS)
        fresh_this_window = False
        if (latest_win is not None
                and (stored_win is None or stored_win != latest_win
                or _payload_data_failed(payload))
                and not _c86_recent_fail(latest_win, state)
                and _c22_data_loaded(state)):
            with st.spinner("Evaluating Cycle 86 signals..."):
                new_payload = _evaluate_c86_window(
                    state, int(latest_win.hour), day=latest_win.normalize())
            if new_payload is not None:
                payload = new_payload
                fresh_this_window = True
                if _payload_data_failed(new_payload):
                    _c86_mark_fail(latest_win, state)
            else:
                _c86_mark_fail(latest_win, state)

        st.markdown("### \U0001F3AF Cycle 86 signals")
        win_ts = None
        if payload is not None:
            try:
                win_ts = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                win_ts = None
        if payload is None or win_ts is None:
            st.info("Waiting for the first Cycle 86 entry window -- signals will "
                    "appear here and stay visible until a newer window arrives.")
            try:
                diag = state.get(_C86_SIG_DIAG_KEY)
            except Exception:
                diag = None
            if isinstance(diag, dict) and diag.get("frames", 0) == 0 and \
                    (diag.get("cache", 0) or diag.get("live", 0) or diag.get("live_errors")):
                errs = diag.get("live_errors") or []
                detail = (f" Provider notes: {'; '.join(errs)}" if errs else "")
                st.warning(
                    f"\u26a0\ufe0f Last Cycle 86 evaluation built 0 price frames "
                    f"(local cache {diag.get('cache', 0)}/{_C22_N_FETCH}, live {diag.get('live', 0)}/{_C22_N_FETCH})."
                    f"{detail} Retrying automatically.")
            return None
        age_min = int((now_utc - win_ts).total_seconds() // 60)
        # UNLIMITED VISIBILITY (user order 2026-10-21): the former
        # 2-hour expiry is removed -- the latest stored window (its
        # check time + entries) stays visible until a newer window
        # replaces it. age_min now only feeds the header age text.
        try:
            mins_ago = max(0, int((now_utc - payload["evaluated_at_utc"]).total_seconds() // 60))
        except Exception:
            mins_ago = 0
        live_tag = " \u00b7 <b style='color:#16a34a;'>LIVE</b>" if fresh_this_window else ""
        st.markdown(
            _window_header_html(payload, win_ts, age_min, mins_ago,
                                "cycle86", live_tag),
            unsafe_allow_html=True,
        )
        st.caption(f"Check candles ready: {payload.get('n_evaluable', 0)}/{_C22_N_REQ}" + _basis_caption(payload))
        disp = payload.get("signals")
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                _ql_items = [str(_v) for _v in disp["Quick look"].tolist()
                             if str(_v).strip()]
                if _ql_items:
                    st.markdown("### \U0001F4CC ENTRY: "
                                + " \u00b7 ".join(_ql_items))
                    st.write("")
                    st.write("")
            except Exception:
                pass
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                state[_C86_SIG_STATE_KEY + ":last_entry"] = {
                    "window_mmt": payload.get("window_mmt"),
                    "window_utc": payload.get("window_utc"),
                    "signals": disp,
                }
            except Exception:
                pass
        _ranking = payload.get("ranking")
        _has_ranking = isinstance(_ranking, _pd.DataFrame) and not _ranking.empty
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            n_eval = payload.get("n_evaluable", 20)
            if _payload_data_failed(payload):
                st.error(f"\u26a0\ufe0f Price data incomplete for this window -- only {n_eval}/{_C22_N_REQ} symbols "
                         f"are ready. Check calculation is incomplete. "
                         f"Refreshing automatically; if it persists, check the data connection. {_diag_notes(payload)}")
            elif _has_ranking:
                # User order 2026-10-22 (round 2): bare text must NEVER
                # replace the table -- one status line, then the full
                # ranking of every evaluated symbol below.
                st.info("No Cycle 86 equations fired in this window \u2014 "
                        "every evaluated symbol is ranked in the table below.")
            else:
                _last_entry = state.get(_C86_SIG_STATE_KEY + ":last_entry")
                if (isinstance(_last_entry, dict)
                        and isinstance(_last_entry.get("signals"), _pd.DataFrame)
                        and not _last_entry["signals"].empty):
                    st.info("No Cycle 86 equations fired in this window \u2014 "
                            "showing the last entry (Window "
                            f"{_last_entry.get('window_mmt', '\u2014')} MMT):")
                    st.dataframe(_last_entry["signals"],
                                 use_container_width=True, hide_index=True)
                else:
                    st.info("No Cycle 86 equations fired in this window.")
        else:
            st.table(_entry_row_colors(disp))
        if _has_ranking:
            st.markdown("**All evaluated symbols \u2014 latest check ranking**")
            st.table(_entry_row_colors(_ranking))
        return payload
    except Exception:
        return state.get(_C86_SIG_STATE_KEY) if isinstance(state.get(_C86_SIG_STATE_KEY), dict) else None


def render_cycle86_download_buttons(st, payload):
    """CSV + Excel downloads for the displayed Cycle 86 signals."""
    try:
        import pandas as _pd
        if not isinstance(payload, dict):
            return
        disp = payload.get("signals")
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            return
        export = disp.copy()
        export["Window MMT"] = payload.get("window_mmt", "")
        try:
            export["Evaluated (UTC)"] = _pd.Timestamp(
                payload.get("evaluated_at_utc")).strftime("%Y-%m-%d %H:%M")
        except Exception:
            export["Evaluated (UTC)"] = ""
        fname_base = f"cycle86_signals_{payload.get('window_mmt', 'na').replace(':', '')}MMT"
        try:
            csv = export.to_csv(index=False, encoding="utf-8")
        except Exception as exc:
            st.error(f"Cycle 86 CSV could not be prepared: {type(exc).__name__}: {exc}")
            csv = None
        if csv is not None:
            st.download_button(
                label="\U0001F4E5 Download Cycle 86 signals CSV",
                data=csv,
                file_name=f"{fname_base}.csv",
                mime="text/csv",
                key="dl_cycle86_csv_v1",
            )
        try:
            from io import BytesIO as _Bio
            bio = _Bio()
            with _pd.ExcelWriter(bio, engine="openpyxl") as _xw:
                export.to_excel(_xw, index=False, sheet_name="Cycle86")
            st.download_button(
                label="\U0001F4E5 Download Cycle 86 signals Excel",
                data=bio.getvalue(),
                file_name=f"{fname_base}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="dl_cycle86_xlsx_v1",
            )
        except Exception:
            pass
    except Exception:
        return


# Cycle 87 (C87-24, April-only) signals table.
# C87-24 = the C63-04 entry engine FROZEN with 3
# FB legs banned, plus the M18 common-range
# rerank in top-3.
# Promoted by Muse's decision 2026-10-21 (Program 4;
# LCT middle PASS P 92.44% / p5 65.55%). Mirrors the Cycle 87 renderer:
# own session-state keys; the working earlier cycle
# code is NOT refactored.
# ============================================================================
_C87_SIG_STATE_KEY = "cycle87_signals_latest_v1"
_C87_SIG_AGE_KEY = "cycle87_candle_age_txt"
_C87_SIG_DIAG_KEY = "cycle87_signals_diag_v1"
_C87_SIG_FAIL_KEY = "cycle87_signals_fail_v1"


def _evaluate_c87_window(state, hour_utc, day=None):
    """Evaluate the 39 Cycle 87 (C87-24) equations for one entry window.

    Calls core.cycle87_best directly (not the signal router) so the result
    is always the C87 system regardless of the active mode. Exactly 1
    entry per check (top-1 by score). Stores the result in session state
    keyed by window; returns the payload dict or None.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle87_best import evaluate_cycle87_signals, select_cycle87_entries
    from core.cycle87_best import fetch_cycle87_m15_frames as _fetch_c87_m15
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        day = (_pd.Timestamp(day).normalize() if day is not None
               else _pd.Timestamp(now_utc).normalize())
        check_label = day + _pd.Timedelta(hours=int(hour_utc), minutes=30)
        need = [check_label - _pd.Timedelta(hours=1, minutes=30),
                check_label - _pd.Timedelta(minutes=30)]
        frames, latest_ts, diag = _fetch_c22_frames(state, need_candles=need)
        if latest_ts is not None:
            try:
                age_min = (now_utc - latest_ts.to_pydatetime()
                           if hasattr(latest_ts, "to_pydatetime") else now_utc - latest_ts
                           ).total_seconds() / 60.0
                if age_min >= 0:
                    state[_C87_SIG_AGE_KEY] = f"{age_min:.0f}m old"
            except Exception:
                pass
        if not frames:
            try:
                state[_C87_SIG_DIAG_KEY] = dict(diag or {})
            except Exception:
                pass
            return None
        try:
            _require_check_frames(frames, need)
            sig = evaluate_cycle87_signals(frames, check_label,
                                           m15_frames=_fetch_c87_m15(state))
            _require_evaluator_status(sig)
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            sig = _pd.DataFrame()
        try:
            if diag.get("evaluation_error"):
                raise ValueError("evaluation_incomplete")
            entries = select_cycle87_entries(sig, open_symbols=())
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            entries = _pd.DataFrame()
        if not isinstance(entries, _pd.DataFrame):
            entries = _pd.DataFrame()
        try:
            _need_set = set(_pd.Timestamp(c).tz_localize(None) for c in need)
            n_evaluable = sum(1 for f in frames.values()
                              if f is not None and _need_set.issubset(set(f.index)))
        except Exception:
            n_evaluable = 0
        if n_evaluable < len(_CYCLE22_REQUIRED_SYMBOLS) or diag.get("evaluation_error"):
            entries = _pd.DataFrame()
            if "disp" in locals():
                disp = _pd.DataFrame()
        payload = {
            "window_utc": day + _pd.Timedelta(hours=int(hour_utc)),
            "window_mmt": _c22_window_mmt_label(hour_utc),
            "evaluated_at_utc": now_utc,
            "n_symbols": len(frames),
            "n_evaluable": n_evaluable,
            "diag": diag,
            "signals": _c22_signals_to_display(entries),
        }
        try:
            payload["ranking"] = _c22_build_check_ranking(sig, entries, frames, need)
        except Exception:
            pass
        _record_eval_history("cycle87", payload)
        try:
            state[_C87_SIG_STATE_KEY] = payload
        except Exception:
            pass
        return payload
    except Exception:
        return None


def _c87_recent_fail(window_utc, state, cool_minutes=0.25):
    """True if this C87 window's evaluation failed within the cooldown."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C87_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            return False
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        ts = fails.get(key)
        if ts is None:
            return False
        failed_at = _pd.Timestamp(ts)
        now = _pd.Timestamp(_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None))
        return (now - failed_at).total_seconds() < cool_minutes * 60
    except Exception:
        return False


def _c87_mark_fail(window_utc, state):
    """Record a failed C87 evaluation for this window (starts the cooldown)."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C87_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            fails = {}
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        fails[key] = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None).isoformat()
        state[_C87_SIG_FAIL_KEY] = fails
    except Exception:
        pass


def _render_cycle87_signals_table(st, state):
    """Cycle 87 signals table: backfilled + persisted, exactly 1 entry/check.

    Mirrors the C27 renderer: on EVERY render, computes the
    latest C87 entry window <= now (hours 15/17/18 UTC); if no signals
    are stored for it and H1 data is loaded, the window is evaluated
    IMMEDIATELY (backtest-identical), stored, displayed. The most recent
    stored window stays visible for NO TIME LIMIT after the window time,
    or until a newer window arrives -- whichever is first.
    Returns the payload dict (or None) for the download buttons.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle87_best import CYCLE87_CHECK_HOURS as _C87_CHECK_HOURS
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        payload = state.get(_C87_SIG_STATE_KEY)
        if not isinstance(payload, dict):
            payload = None

        stored_win = None
        if payload is not None:
            try:
                stored_win = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                stored_win = None

        latest_win = _latest_entry_window_utc(now_utc, hours=_C87_CHECK_HOURS)
        fresh_this_window = False
        if (latest_win is not None
                and (stored_win is None or stored_win != latest_win
                or _payload_data_failed(payload))
                and not _c87_recent_fail(latest_win, state)
                and _c22_data_loaded(state)):
            with st.spinner("Evaluating Cycle 87 signals..."):
                new_payload = _evaluate_c87_window(
                    state, int(latest_win.hour), day=latest_win.normalize())
            if new_payload is not None:
                payload = new_payload
                fresh_this_window = True
                if _payload_data_failed(new_payload):
                    _c87_mark_fail(latest_win, state)
            else:
                _c87_mark_fail(latest_win, state)

        st.markdown("### \U0001F3AF Cycle 87 signals")
        win_ts = None
        if payload is not None:
            try:
                win_ts = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                win_ts = None
        if payload is None or win_ts is None:
            st.info("Waiting for the first Cycle 87 entry window -- signals will "
                    "appear here and stay visible until a newer window arrives.")
            try:
                diag = state.get(_C87_SIG_DIAG_KEY)
            except Exception:
                diag = None
            if isinstance(diag, dict) and diag.get("frames", 0) == 0 and \
                    (diag.get("cache", 0) or diag.get("live", 0) or diag.get("live_errors")):
                errs = diag.get("live_errors") or []
                detail = (f" Provider notes: {'; '.join(errs)}" if errs else "")
                st.warning(
                    f"\u26a0\ufe0f Last Cycle 87 evaluation built 0 price frames "
                    f"(local cache {diag.get('cache', 0)}/{_C22_N_FETCH}, live {diag.get('live', 0)}/{_C22_N_FETCH})."
                    f"{detail} Retrying automatically.")
            return None
        age_min = int((now_utc - win_ts).total_seconds() // 60)
        # UNLIMITED VISIBILITY (user order 2026-10-21): the former
        # 2-hour expiry is removed -- the latest stored window (its
        # check time + entries) stays visible until a newer window
        # replaces it. age_min now only feeds the header age text.
        try:
            mins_ago = max(0, int((now_utc - payload["evaluated_at_utc"]).total_seconds() // 60))
        except Exception:
            mins_ago = 0
        live_tag = " \u00b7 <b style='color:#16a34a;'>LIVE</b>" if fresh_this_window else ""
        st.markdown(
            _window_header_html(payload, win_ts, age_min, mins_ago,
                                "cycle87", live_tag),
            unsafe_allow_html=True,
        )
        st.caption(f"Check candles ready: {payload.get('n_evaluable', 0)}/{_C22_N_REQ}" + _basis_caption(payload))
        disp = payload.get("signals")
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                _ql_items = [str(_v) for _v in disp["Quick look"].tolist()
                             if str(_v).strip()]
                if _ql_items:
                    st.markdown("### \U0001F4CC ENTRY: "
                                + " \u00b7 ".join(_ql_items))
                    st.write("")
                    st.write("")
            except Exception:
                pass
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                state[_C87_SIG_STATE_KEY + ":last_entry"] = {
                    "window_mmt": payload.get("window_mmt"),
                    "window_utc": payload.get("window_utc"),
                    "signals": disp,
                }
            except Exception:
                pass
        _ranking = payload.get("ranking")
        _has_ranking = isinstance(_ranking, _pd.DataFrame) and not _ranking.empty
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            n_eval = payload.get("n_evaluable", 20)
            if _payload_data_failed(payload):
                st.error(f"\u26a0\ufe0f Price data incomplete for this window -- only {n_eval}/{_C22_N_REQ} symbols "
                         f"are ready. Check calculation is incomplete. "
                         f"Refreshing automatically; if it persists, check the data connection. {_diag_notes(payload)}")
            elif _has_ranking:
                # User order 2026-10-22 (round 2): bare text must NEVER
                # replace the table -- one status line, then the full
                # ranking of every evaluated symbol below.
                st.info("No Cycle 87 equations fired in this window \u2014 "
                        "every evaluated symbol is ranked in the table below.")
            else:
                _last_entry = state.get(_C87_SIG_STATE_KEY + ":last_entry")
                if (isinstance(_last_entry, dict)
                        and isinstance(_last_entry.get("signals"), _pd.DataFrame)
                        and not _last_entry["signals"].empty):
                    st.info("No Cycle 87 equations fired in this window \u2014 "
                            "showing the last entry (Window "
                            f"{_last_entry.get('window_mmt', '\u2014')} MMT):")
                    st.dataframe(_last_entry["signals"],
                                 use_container_width=True, hide_index=True)
                else:
                    st.info("No Cycle 87 equations fired in this window.")
        else:
            st.table(_entry_row_colors(disp))
        if _has_ranking:
            st.markdown("**All evaluated symbols \u2014 latest check ranking**")
            st.table(_entry_row_colors(_ranking))
        return payload
    except Exception:
        return state.get(_C87_SIG_STATE_KEY) if isinstance(state.get(_C87_SIG_STATE_KEY), dict) else None


def render_cycle87_download_buttons(st, payload):
    """CSV + Excel downloads for the displayed Cycle 87 signals."""
    try:
        import pandas as _pd
        if not isinstance(payload, dict):
            return
        disp = payload.get("signals")
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            return
        export = disp.copy()
        export["Window MMT"] = payload.get("window_mmt", "")
        try:
            export["Evaluated (UTC)"] = _pd.Timestamp(
                payload.get("evaluated_at_utc")).strftime("%Y-%m-%d %H:%M")
        except Exception:
            export["Evaluated (UTC)"] = ""
        fname_base = f"cycle87_signals_{payload.get('window_mmt', 'na').replace(':', '')}MMT"
        try:
            csv = export.to_csv(index=False, encoding="utf-8")
        except Exception as exc:
            st.error(f"Cycle 87 CSV could not be prepared: {type(exc).__name__}: {exc}")
            csv = None
        if csv is not None:
            st.download_button(
                label="\U0001F4E5 Download Cycle 87 signals CSV",
                data=csv,
                file_name=f"{fname_base}.csv",
                mime="text/csv",
                key="dl_cycle87_csv_v1",
            )
        try:
            from io import BytesIO as _Bio
            bio = _Bio()
            with _pd.ExcelWriter(bio, engine="openpyxl") as _xw:
                export.to_excel(_xw, index=False, sheet_name="Cycle87")
            st.download_button(
                label="\U0001F4E5 Download Cycle 87 signals Excel",
                data=bio.getvalue(),
                file_name=f"{fname_base}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="dl_cycle87_xlsx_v1",
            )
        except Exception:
            pass
    except Exception:
        return


# Cycle 87B (BRIEF21 C20a IMPROVED, April BEST) signals table.
# Priority: 1st = this system (C87-24 + C12 score-gated dual-pick
# + C16 re-entry via the walk ledger); 2nd (only when 1st is
# silent at a check) = old Cycle 87 (C87-24) via the COMBINED
# panel. Validated BRIEF21: DISC n710 net +6033.02 leftover
# 84.47; AUDIT n187 net +1971.36 leftover 79.06; app replay
# EXACT 2026-10-26 (FIX_NOTES_20261026_BRIEF21_APP_INTEGRATION.md).
# ============================================================================
_C87B_SIG_STATE_KEY = "cycle87b_signals_latest_v1"
_C87B_SIG_AGE_KEY = "cycle87b_candle_age_txt"
_C87B_SIG_DIAG_KEY = "cycle87b_signals_diag_v1"
_C87B_SIG_FAIL_KEY = "cycle87b_signals_fail_v1"


def _evaluate_c87b_window(state, hour_utc, day=None):
    """Evaluate the 39 Cycle 87B (C20a) equations for one entry window.

    Calls core.cycle87b_best directly (not the signal router) so the result
    is always the C87B system regardless of the active mode. Exactly 1
    entry per check (top-1 by score). Stores the result in session state
    keyed by window; returns the payload dict or None.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle87b_best import evaluate_cycle87b_signals, select_cycle87b_entries
    from core.cycle87b_best import panel_entries
    from core.cycle87b_best import fetch_cycle87b_m15_frames as _fetch_c87b_m15
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        day = (_pd.Timestamp(day).normalize() if day is not None
               else _pd.Timestamp(now_utc).normalize())
        check_label = day + _pd.Timedelta(hours=int(hour_utc), minutes=30)
        need = [check_label - _pd.Timedelta(hours=1, minutes=30),
                check_label - _pd.Timedelta(minutes=30)]
        frames, latest_ts, diag = _fetch_c22_frames(state, need_candles=need)
        if latest_ts is not None:
            try:
                age_min = (now_utc - latest_ts.to_pydatetime()
                           if hasattr(latest_ts, "to_pydatetime") else now_utc - latest_ts
                           ).total_seconds() / 60.0
                if age_min >= 0:
                    state[_C87B_SIG_AGE_KEY] = f"{age_min:.0f}m old"
            except Exception:
                pass
        if not frames:
            try:
                state[_C87B_SIG_DIAG_KEY] = dict(diag or {})
            except Exception:
                pass
            return None
        try:
            _require_check_frames(frames, need)
            sig = evaluate_cycle87b_signals(frames, check_label,
                                           m15_frames=_fetch_c87b_m15(state))
            _require_evaluator_status(sig)
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            sig = _pd.DataFrame()
        try:
            if diag.get("evaluation_error"):
                raise ValueError("evaluation_incomplete")
            entries = panel_entries(frames, check_label,
                                    m15_frames=_fetch_c87b_m15(state),
                                    open_symbols=())
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            entries = _pd.DataFrame()
        if not isinstance(entries, _pd.DataFrame):
            entries = _pd.DataFrame()
        try:
            _need_set = set(_pd.Timestamp(c).tz_localize(None) for c in need)
            n_evaluable = sum(1 for f in frames.values()
                              if f is not None and _need_set.issubset(set(f.index)))
        except Exception:
            n_evaluable = 0
        if n_evaluable < len(_CYCLE22_REQUIRED_SYMBOLS) or diag.get("evaluation_error"):
            entries = _pd.DataFrame()
            if "disp" in locals():
                disp = _pd.DataFrame()
        payload = {
            "window_utc": day + _pd.Timedelta(hours=int(hour_utc)),
            "window_mmt": _c22_window_mmt_label(hour_utc),
            "evaluated_at_utc": now_utc,
            "n_symbols": len(frames),
            "n_evaluable": n_evaluable,
            "diag": diag,
            "signals": _c22_signals_to_display(entries),
        }
        try:
            payload["ranking"] = _c22_build_check_ranking(sig, entries, frames, need)
        except Exception:
            pass
        _record_eval_history("cycle87b", payload)
        try:
            state[_C87B_SIG_STATE_KEY] = payload
        except Exception:
            pass
        return payload
    except Exception:
        return None


def _c87b_recent_fail(window_utc, state, cool_minutes=0.25):
    """True if this C87B window's evaluation failed within the cooldown."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C87B_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            return False
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        ts = fails.get(key)
        if ts is None:
            return False
        failed_at = _pd.Timestamp(ts)
        now = _pd.Timestamp(_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None))
        return (now - failed_at).total_seconds() < cool_minutes * 60
    except Exception:
        return False


def _c87b_mark_fail(window_utc, state):
    """Record a failed C87B evaluation for this window (starts the cooldown)."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C87B_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            fails = {}
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        fails[key] = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None).isoformat()
        state[_C87B_SIG_FAIL_KEY] = fails
    except Exception:
        pass


def _render_cycle87b_signals_table(st, state):
    """Cycle 87B signals table: backfilled + persisted, exactly 1 entry/check.

    Mirrors the C27 renderer: on EVERY render, computes the
    latest C87B entry window <= now (hours 15/17/18 UTC); if no signals
    are stored for it and H1 data is loaded, the window is evaluated
    IMMEDIATELY (backtest-identical), stored, displayed. The most recent
    stored window stays visible for NO TIME LIMIT after the window time,
    or until a newer window arrives -- whichever is first.
    Returns the payload dict (or None) for the download buttons.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle87b_best import CYCLE87B_CHECK_HOURS as _C87B_CHECK_HOURS
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        payload = state.get(_C87B_SIG_STATE_KEY)
        if not isinstance(payload, dict):
            payload = None

        stored_win = None
        if payload is not None:
            try:
                stored_win = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                stored_win = None

        latest_win = _latest_entry_window_utc(now_utc, hours=_C87B_CHECK_HOURS)
        fresh_this_window = False
        if (latest_win is not None
                and (stored_win is None or stored_win != latest_win
                or _payload_data_failed(payload))
                and not _c87b_recent_fail(latest_win, state)
                and _c22_data_loaded(state)):
            with st.spinner("Evaluating Cycle 87B signals..."):
                new_payload = _evaluate_c87b_window(
                    state, int(latest_win.hour), day=latest_win.normalize())
            if new_payload is not None:
                payload = new_payload
                fresh_this_window = True
                if _payload_data_failed(new_payload):
                    _c87b_mark_fail(latest_win, state)
            else:
                _c87b_mark_fail(latest_win, state)

        st.markdown("### \U0001F3AF Cycle 87B signals \u2014 April IMPROVED system (BRIEF21 C20a)")
        win_ts = None
        if payload is not None:
            try:
                win_ts = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                win_ts = None
        if payload is None or win_ts is None:
            st.info("Waiting for the first Cycle 87B entry window -- signals will "
                    "appear here and stay visible until a newer window arrives.")
            try:
                diag = state.get(_C87B_SIG_DIAG_KEY)
            except Exception:
                diag = None
            if isinstance(diag, dict) and diag.get("frames", 0) == 0 and \
                    (diag.get("cache", 0) or diag.get("live", 0) or diag.get("live_errors")):
                errs = diag.get("live_errors") or []
                detail = (f" Provider notes: {'; '.join(errs)}" if errs else "")
                st.warning(
                    f"\u26a0\ufe0f Last Cycle 87B evaluation built 0 price frames "
                    f"(local cache {diag.get('cache', 0)}/{_C22_N_FETCH}, live {diag.get('live', 0)}/{_C22_N_FETCH})."
                    f"{detail} Retrying automatically.")
            return None
        age_min = int((now_utc - win_ts).total_seconds() // 60)
        # UNLIMITED VISIBILITY (user order 2026-10-21): the former
        # 2-hour expiry is removed -- the latest stored window (its
        # check time + entries) stays visible until a newer window
        # replaces it. age_min now only feeds the header age text.
        try:
            mins_ago = max(0, int((now_utc - payload["evaluated_at_utc"]).total_seconds() // 60))
        except Exception:
            mins_ago = 0
        live_tag = " \u00b7 <b style='color:#16a34a;'>LIVE</b>" if fresh_this_window else ""
        st.markdown(
            _window_header_html(payload, win_ts, age_min, mins_ago,
                                "cycle87b", live_tag),
            unsafe_allow_html=True,
        )
        st.caption(f"Check candles ready: {payload.get('n_evaluable', 0)}/{_C22_N_REQ}" + _basis_caption(payload))
        disp = payload.get("signals")
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                _ql_items = [str(_v) for _v in disp["Quick look"].tolist()
                             if str(_v).strip()]
                if _ql_items:
                    st.markdown("### \U0001F4CC ENTRY: "
                                + " \u00b7 ".join(_ql_items))
                    st.write("")
                    st.write("")
            except Exception:
                pass
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                state[_C87B_SIG_STATE_KEY + ":last_entry"] = {
                    "window_mmt": payload.get("window_mmt"),
                    "window_utc": payload.get("window_utc"),
                    "signals": disp,
                }
            except Exception:
                pass
        _ranking = payload.get("ranking")
        _has_ranking = isinstance(_ranking, _pd.DataFrame) and not _ranking.empty
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            n_eval = payload.get("n_evaluable", 20)
            if _payload_data_failed(payload):
                st.error(f"\u26a0\ufe0f Price data incomplete for this window -- only {n_eval}/{_C22_N_REQ} symbols "
                         f"are ready. Check calculation is incomplete. "
                         f"Refreshing automatically; if it persists, check the data connection. {_diag_notes(payload)}")
            elif _has_ranking:
                # User order 2026-10-22 (round 2): bare text must NEVER
                # replace the table -- one status line, then the full
                # ranking of every evaluated symbol below.
                st.info("No Cycle 87B equations fired in this window \u2014 "
                        "every evaluated symbol is ranked in the table below.")
            else:
                _last_entry = state.get(_C87B_SIG_STATE_KEY + ":last_entry")
                if (isinstance(_last_entry, dict)
                        and isinstance(_last_entry.get("signals"), _pd.DataFrame)
                        and not _last_entry["signals"].empty):
                    st.info("No Cycle 87B equations fired in this window \u2014 "
                            "showing the last entry (Window "
                            f"{_last_entry.get('window_mmt', '\u2014')} MMT):")
                    st.dataframe(_last_entry["signals"],
                                 use_container_width=True, hide_index=True)
                else:
                    st.info("No Cycle 87B equations fired in this window.")
        else:
            st.table(_entry_row_colors(disp))
        if _has_ranking:
            st.markdown("**All evaluated symbols \u2014 latest check ranking**")
            st.table(_entry_row_colors(_ranking))
        return payload
    except Exception:
        return state.get(_C87B_SIG_STATE_KEY) if isinstance(state.get(_C87B_SIG_STATE_KEY), dict) else None


def render_cycle87b_download_buttons(st, payload):
    """CSV + Excel downloads for the displayed Cycle 87B signals."""
    try:
        import pandas as _pd
        if not isinstance(payload, dict):
            return
        disp = payload.get("signals")
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            return
        export = disp.copy()
        export["Window MMT"] = payload.get("window_mmt", "")
        try:
            export["Evaluated (UTC)"] = _pd.Timestamp(
                payload.get("evaluated_at_utc")).strftime("%Y-%m-%d %H:%M")
        except Exception:
            export["Evaluated (UTC)"] = ""
        fname_base = f"cycle87b_signals_{payload.get('window_mmt', 'na').replace(':', '')}MMT"
        try:
            csv = export.to_csv(index=False, encoding="utf-8")
        except Exception as exc:
            st.error(f"Cycle 87B CSV could not be prepared: {type(exc).__name__}: {exc}")
            csv = None
        if csv is not None:
            st.download_button(
                label="\U0001F4E5 Download Cycle 87B signals CSV",
                data=csv,
                file_name=f"{fname_base}.csv",
                mime="text/csv",
                key="dl_cycle87b_csv_v1",
            )
        try:
            from io import BytesIO as _Bio
            bio = _Bio()
            with _pd.ExcelWriter(bio, engine="openpyxl") as _xw:
                export.to_excel(_xw, index=False, sheet_name="Cycle87B")
            st.download_button(
                label="\U0001F4E5 Download Cycle 87B signals Excel",
                data=bio.getvalue(),
                file_name=f"{fname_base}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="dl_cycle87b_xlsx_v1",
            )
        except Exception:
            pass
    except Exception:
        return


# Cycle 88 (C88-03, May-only) signals table.
# C88-03 = the C64-09 entry engine FROZEN minus
# the entire FB layer (all 9 FB legs).
# Promoted by Muse's decision 2026-10-21 (Program 4;
# LCT middle+strict PASS P 100.00% / p5 84.43%). Mirrors the Cycle 88 renderer:
# own session-state keys; the working earlier cycle
# code is NOT refactored.
# ============================================================================
_C88_SIG_STATE_KEY = "cycle88_signals_latest_v1"
_C88_SIG_AGE_KEY = "cycle88_candle_age_txt"
_C88_SIG_DIAG_KEY = "cycle88_signals_diag_v1"
_C88_SIG_FAIL_KEY = "cycle88_signals_fail_v1"


def _evaluate_c88_window(state, hour_utc, day=None):
    """Evaluate the 21 Cycle 88 (C88-03) equations for one entry window.

    Calls core.cycle88_best directly (not the signal router) so the result
    is always the C88 system regardless of the active mode. Exactly 1
    entry per check (top-1 by score). Stores the result in session state
    keyed by window; returns the payload dict or None.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle88_best import evaluate_cycle88_signals, select_cycle88_entries
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        day = (_pd.Timestamp(day).normalize() if day is not None
               else _pd.Timestamp(now_utc).normalize())
        check_label = day + _pd.Timedelta(hours=int(hour_utc), minutes=30)
        need = [check_label - _pd.Timedelta(hours=1, minutes=30),
                check_label - _pd.Timedelta(minutes=30)]
        frames, latest_ts, diag = _fetch_c22_frames(state, need_candles=need)
        if latest_ts is not None:
            try:
                age_min = (now_utc - latest_ts.to_pydatetime()
                           if hasattr(latest_ts, "to_pydatetime") else now_utc - latest_ts
                           ).total_seconds() / 60.0
                if age_min >= 0:
                    state[_C88_SIG_AGE_KEY] = f"{age_min:.0f}m old"
            except Exception:
                pass
        if not frames:
            try:
                state[_C88_SIG_DIAG_KEY] = dict(diag or {})
            except Exception:
                pass
            return None
        try:
            _require_check_frames(frames, need)
            sig = evaluate_cycle88_signals(frames, check_label)
            _require_evaluator_status(sig)
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            sig = _pd.DataFrame()
        try:
            if diag.get("evaluation_error"):
                raise ValueError("evaluation_incomplete")
            entries = select_cycle88_entries(sig, open_symbols=())
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            entries = _pd.DataFrame()
        if not isinstance(entries, _pd.DataFrame):
            entries = _pd.DataFrame()
        try:
            _need_set = set(_pd.Timestamp(c).tz_localize(None) for c in need)
            n_evaluable = sum(1 for f in frames.values()
                              if f is not None and _need_set.issubset(set(f.index)))
        except Exception:
            n_evaluable = 0
        if n_evaluable < len(_CYCLE22_REQUIRED_SYMBOLS) or diag.get("evaluation_error"):
            entries = _pd.DataFrame()
            if "disp" in locals():
                disp = _pd.DataFrame()
        payload = {
            "window_utc": day + _pd.Timedelta(hours=int(hour_utc)),
            "window_mmt": _c22_window_mmt_label(hour_utc),
            "evaluated_at_utc": now_utc,
            "n_symbols": len(frames),
            "n_evaluable": n_evaluable,
            "diag": diag,
            "signals": _c22_signals_to_display(entries),
        }
        try:
            payload["ranking"] = _c22_build_check_ranking(sig, entries, frames, need)
        except Exception:
            pass
        _record_eval_history("cycle88", payload)
        try:
            state[_C88_SIG_STATE_KEY] = payload
        except Exception:
            pass
        return payload
    except Exception:
        return None


def _c88_recent_fail(window_utc, state, cool_minutes=0.25):
    """True if this C88 window's evaluation failed within the cooldown."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C88_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            return False
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        ts = fails.get(key)
        if ts is None:
            return False
        failed_at = _pd.Timestamp(ts)
        now = _pd.Timestamp(_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None))
        return (now - failed_at).total_seconds() < cool_minutes * 60
    except Exception:
        return False


def _c88_mark_fail(window_utc, state):
    """Record a failed C88 evaluation for this window (starts the cooldown)."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C88_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            fails = {}
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        fails[key] = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None).isoformat()
        state[_C88_SIG_FAIL_KEY] = fails
    except Exception:
        pass


def _render_cycle88_signals_table(st, state):
    """Cycle 88 signals table: backfilled + persisted, exactly 1 entry/check.

    Mirrors the C27 renderer: on EVERY render, computes the
    latest C88 entry window <= now (hours 15/17/18 UTC); if no signals
    are stored for it and H1 data is loaded, the window is evaluated
    IMMEDIATELY (backtest-identical), stored, displayed. The most recent
    stored window stays visible for NO TIME LIMIT after the window time,
    or until a newer window arrives -- whichever is first.
    Returns the payload dict (or None) for the download buttons.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle88_best import CYCLE88_CHECK_HOURS as _C88_CHECK_HOURS
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        payload = state.get(_C88_SIG_STATE_KEY)
        if not isinstance(payload, dict):
            payload = None

        stored_win = None
        if payload is not None:
            try:
                stored_win = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                stored_win = None

        latest_win = _latest_entry_window_utc(now_utc, hours=_C88_CHECK_HOURS)
        fresh_this_window = False
        if (latest_win is not None
                and (stored_win is None or stored_win != latest_win
                or _payload_data_failed(payload))
                and not _c88_recent_fail(latest_win, state)
                and _c22_data_loaded(state)):
            with st.spinner("Evaluating Cycle 88 signals..."):
                new_payload = _evaluate_c88_window(
                    state, int(latest_win.hour), day=latest_win.normalize())
            if new_payload is not None:
                payload = new_payload
                fresh_this_window = True
                if _payload_data_failed(new_payload):
                    _c88_mark_fail(latest_win, state)
            else:
                _c88_mark_fail(latest_win, state)

        st.markdown("### \U0001F3AF Cycle 88 signals")
        win_ts = None
        if payload is not None:
            try:
                win_ts = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                win_ts = None
        if payload is None or win_ts is None:
            st.info("Waiting for the first Cycle 88 entry window -- signals will "
                    "appear here and stay visible until a newer window arrives.")
            try:
                diag = state.get(_C88_SIG_DIAG_KEY)
            except Exception:
                diag = None
            if isinstance(diag, dict) and diag.get("frames", 0) == 0 and \
                    (diag.get("cache", 0) or diag.get("live", 0) or diag.get("live_errors")):
                errs = diag.get("live_errors") or []
                detail = (f" Provider notes: {'; '.join(errs)}" if errs else "")
                st.warning(
                    f"\u26a0\ufe0f Last Cycle 88 evaluation built 0 price frames "
                    f"(local cache {diag.get('cache', 0)}/{_C22_N_FETCH}, live {diag.get('live', 0)}/{_C22_N_FETCH})."
                    f"{detail} Retrying automatically.")
            return None
        age_min = int((now_utc - win_ts).total_seconds() // 60)
        # UNLIMITED VISIBILITY (user order 2026-10-21): the former
        # 2-hour expiry is removed -- the latest stored window (its
        # check time + entries) stays visible until a newer window
        # replaces it. age_min now only feeds the header age text.
        try:
            mins_ago = max(0, int((now_utc - payload["evaluated_at_utc"]).total_seconds() // 60))
        except Exception:
            mins_ago = 0
        live_tag = " \u00b7 <b style='color:#16a34a;'>LIVE</b>" if fresh_this_window else ""
        st.markdown(
            _window_header_html(payload, win_ts, age_min, mins_ago,
                                "cycle88", live_tag),
            unsafe_allow_html=True,
        )
        st.caption(f"Check candles ready: {payload.get('n_evaluable', 0)}/{_C22_N_REQ}" + _basis_caption(payload))
        disp = payload.get("signals")
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                _ql_items = [str(_v) for _v in disp["Quick look"].tolist()
                             if str(_v).strip()]
                if _ql_items:
                    st.markdown("### \U0001F4CC ENTRY: "
                                + " \u00b7 ".join(_ql_items))
                    st.write("")
                    st.write("")
            except Exception:
                pass
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                state[_C88_SIG_STATE_KEY + ":last_entry"] = {
                    "window_mmt": payload.get("window_mmt"),
                    "window_utc": payload.get("window_utc"),
                    "signals": disp,
                }
            except Exception:
                pass
        _ranking = payload.get("ranking")
        _has_ranking = isinstance(_ranking, _pd.DataFrame) and not _ranking.empty
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            n_eval = payload.get("n_evaluable", 20)
            if _payload_data_failed(payload):
                st.error(f"\u26a0\ufe0f Price data incomplete for this window -- only {n_eval}/{_C22_N_REQ} symbols "
                         f"are ready. Check calculation is incomplete. "
                         f"Refreshing automatically; if it persists, check the data connection. {_diag_notes(payload)}")
            elif _has_ranking:
                # User order 2026-10-22 (round 2): bare text must NEVER
                # replace the table -- one status line, then the full
                # ranking of every evaluated symbol below.
                st.info("No Cycle 88 equations fired in this window \u2014 "
                        "every evaluated symbol is ranked in the table below.")
            else:
                _last_entry = state.get(_C88_SIG_STATE_KEY + ":last_entry")
                if (isinstance(_last_entry, dict)
                        and isinstance(_last_entry.get("signals"), _pd.DataFrame)
                        and not _last_entry["signals"].empty):
                    st.info("No Cycle 88 equations fired in this window \u2014 "
                            "showing the last entry (Window "
                            f"{_last_entry.get('window_mmt', '\u2014')} MMT):")
                    st.dataframe(_last_entry["signals"],
                                 use_container_width=True, hide_index=True)
                else:
                    st.info("No Cycle 88 equations fired in this window.")
        else:
            st.table(_entry_row_colors(disp))
        if _has_ranking:
            st.markdown("**All evaluated symbols \u2014 latest check ranking**")
            st.table(_entry_row_colors(_ranking))
        return payload
    except Exception:
        return state.get(_C88_SIG_STATE_KEY) if isinstance(state.get(_C88_SIG_STATE_KEY), dict) else None


def render_cycle88_download_buttons(st, payload):
    """CSV + Excel downloads for the displayed Cycle 88 signals."""
    try:
        import pandas as _pd
        if not isinstance(payload, dict):
            return
        disp = payload.get("signals")
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            return
        export = disp.copy()
        export["Window MMT"] = payload.get("window_mmt", "")
        try:
            export["Evaluated (UTC)"] = _pd.Timestamp(
                payload.get("evaluated_at_utc")).strftime("%Y-%m-%d %H:%M")
        except Exception:
            export["Evaluated (UTC)"] = ""
        fname_base = f"cycle88_signals_{payload.get('window_mmt', 'na').replace(':', '')}MMT"
        try:
            csv = export.to_csv(index=False, encoding="utf-8")
        except Exception as exc:
            st.error(f"Cycle 88 CSV could not be prepared: {type(exc).__name__}: {exc}")
            csv = None
        if csv is not None:
            st.download_button(
                label="\U0001F4E5 Download Cycle 88 signals CSV",
                data=csv,
                file_name=f"{fname_base}.csv",
                mime="text/csv",
                key="dl_cycle88_csv_v1",
            )
        try:
            from io import BytesIO as _Bio
            bio = _Bio()
            with _pd.ExcelWriter(bio, engine="openpyxl") as _xw:
                export.to_excel(_xw, index=False, sheet_name="Cycle88")
            st.download_button(
                label="\U0001F4E5 Download Cycle 88 signals Excel",
                data=bio.getvalue(),
                file_name=f"{fname_base}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="dl_cycle88_xlsx_v1",
            )
        except Exception:
            pass
    except Exception:
        return


# Cycle 89 (C89-21, June-only) signals table.
# C89-21 = the C65-01 entry engine FROZEN minus
# FB_AUDJPY_h18_0, plus the FBGATE veto on h18
# bench picks and TP x1.25 on the REV_lr2 legs.
# Promoted by Muse's decision 2026-10-21 (Program 4;
# LCT middle+strict PASS P 99.91% / p5 52.13%). Mirrors the Cycle 89 renderer:
# own session-state keys; the working earlier cycle
# code is NOT refactored.
# ============================================================================
_C89_SIG_STATE_KEY = "cycle89_signals_latest_v1"
_C89_SIG_AGE_KEY = "cycle89_candle_age_txt"
_C89_SIG_DIAG_KEY = "cycle89_signals_diag_v1"
_C89_SIG_FAIL_KEY = "cycle89_signals_fail_v1"


def _evaluate_c89_window(state, hour_utc, day=None):
    """Evaluate the 29 Cycle 89 (C89-21) equations for one entry window.

    Calls core.cycle89_best directly (not the signal router) so the result
    is always the C89 system regardless of the active mode. Exactly 1
    entry per check (top-1 by score). Stores the result in session state
    keyed by window; returns the payload dict or None.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle89_best import evaluate_cycle89_signals, select_cycle89_entries
    from core.cycle89_best import fetch_cycle89_m15_frames as _fetch_c89_m15
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        day = (_pd.Timestamp(day).normalize() if day is not None
               else _pd.Timestamp(now_utc).normalize())
        check_label = day + _pd.Timedelta(hours=int(hour_utc), minutes=30)
        need = [check_label - _pd.Timedelta(hours=1, minutes=30),
                check_label - _pd.Timedelta(minutes=30)]
        frames, latest_ts, diag = _fetch_c22_frames(state, need_candles=need)
        if latest_ts is not None:
            try:
                age_min = (now_utc - latest_ts.to_pydatetime()
                           if hasattr(latest_ts, "to_pydatetime") else now_utc - latest_ts
                           ).total_seconds() / 60.0
                if age_min >= 0:
                    state[_C89_SIG_AGE_KEY] = f"{age_min:.0f}m old"
            except Exception:
                pass
        if not frames:
            try:
                state[_C89_SIG_DIAG_KEY] = dict(diag or {})
            except Exception:
                pass
            return None
        try:
            _require_check_frames(frames, need)
            sig = evaluate_cycle89_signals(frames, check_label,
                                           m15_frames=_fetch_c89_m15(state))
            _require_evaluator_status(sig)
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            sig = _pd.DataFrame()
        try:
            if diag.get("evaluation_error"):
                raise ValueError("evaluation_incomplete")
            entries = select_cycle89_entries(sig, open_symbols=())
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            entries = _pd.DataFrame()
        if not isinstance(entries, _pd.DataFrame):
            entries = _pd.DataFrame()
        try:
            _need_set = set(_pd.Timestamp(c).tz_localize(None) for c in need)
            n_evaluable = sum(1 for f in frames.values()
                              if f is not None and _need_set.issubset(set(f.index)))
        except Exception:
            n_evaluable = 0
        if n_evaluable < len(_CYCLE22_REQUIRED_SYMBOLS) or diag.get("evaluation_error"):
            entries = _pd.DataFrame()
            if "disp" in locals():
                disp = _pd.DataFrame()
        payload = {
            "window_utc": day + _pd.Timedelta(hours=int(hour_utc)),
            "window_mmt": _c22_window_mmt_label(hour_utc),
            "evaluated_at_utc": now_utc,
            "n_symbols": len(frames),
            "n_evaluable": n_evaluable,
            "diag": diag,
            "signals": _c22_signals_to_display(entries),
        }
        try:
            payload["ranking"] = _c22_build_check_ranking(sig, entries, frames, need)
        except Exception:
            pass
        _record_eval_history("cycle89", payload)
        try:
            state[_C89_SIG_STATE_KEY] = payload
        except Exception:
            pass
        return payload
    except Exception:
        return None


def _c89_recent_fail(window_utc, state, cool_minutes=0.25):
    """True if this C89 window's evaluation failed within the cooldown."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C89_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            return False
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        ts = fails.get(key)
        if ts is None:
            return False
        failed_at = _pd.Timestamp(ts)
        now = _pd.Timestamp(_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None))
        return (now - failed_at).total_seconds() < cool_minutes * 60
    except Exception:
        return False


def _c89_mark_fail(window_utc, state):
    """Record a failed C89 evaluation for this window (starts the cooldown)."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C89_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            fails = {}
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        fails[key] = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None).isoformat()
        state[_C89_SIG_FAIL_KEY] = fails
    except Exception:
        pass


def _render_cycle89_signals_table(st, state):
    """Cycle 89 signals table: backfilled + persisted, exactly 1 entry/check.

    Mirrors the C27 renderer: on EVERY render, computes the
    latest C89 entry window <= now (hours 15/17/18 UTC); if no signals
    are stored for it and H1 data is loaded, the window is evaluated
    IMMEDIATELY (backtest-identical), stored, displayed. The most recent
    stored window stays visible for NO TIME LIMIT after the window time,
    or until a newer window arrives -- whichever is first.
    Returns the payload dict (or None) for the download buttons.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle89_best import CYCLE89_CHECK_HOURS as _C89_CHECK_HOURS
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        payload = state.get(_C89_SIG_STATE_KEY)
        if not isinstance(payload, dict):
            payload = None

        stored_win = None
        if payload is not None:
            try:
                stored_win = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                stored_win = None

        latest_win = _latest_entry_window_utc(now_utc, hours=_C89_CHECK_HOURS)
        fresh_this_window = False
        if (latest_win is not None
                and (stored_win is None or stored_win != latest_win
                or _payload_data_failed(payload))
                and not _c89_recent_fail(latest_win, state)
                and _c22_data_loaded(state)):
            with st.spinner("Evaluating Cycle 89 signals..."):
                new_payload = _evaluate_c89_window(
                    state, int(latest_win.hour), day=latest_win.normalize())
            if new_payload is not None:
                payload = new_payload
                fresh_this_window = True
                if _payload_data_failed(new_payload):
                    _c89_mark_fail(latest_win, state)
            else:
                _c89_mark_fail(latest_win, state)

        st.markdown("### \U0001F3AF Cycle 89 signals")
        win_ts = None
        if payload is not None:
            try:
                win_ts = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                win_ts = None
        if payload is None or win_ts is None:
            st.info("Waiting for the first Cycle 89 entry window -- signals will "
                    "appear here and stay visible until a newer window arrives.")
            try:
                diag = state.get(_C89_SIG_DIAG_KEY)
            except Exception:
                diag = None
            if isinstance(diag, dict) and diag.get("frames", 0) == 0 and \
                    (diag.get("cache", 0) or diag.get("live", 0) or diag.get("live_errors")):
                errs = diag.get("live_errors") or []
                detail = (f" Provider notes: {'; '.join(errs)}" if errs else "")
                st.warning(
                    f"\u26a0\ufe0f Last Cycle 89 evaluation built 0 price frames "
                    f"(local cache {diag.get('cache', 0)}/{_C22_N_FETCH}, live {diag.get('live', 0)}/{_C22_N_FETCH})."
                    f"{detail} Retrying automatically.")
            return None
        age_min = int((now_utc - win_ts).total_seconds() // 60)
        # UNLIMITED VISIBILITY (user order 2026-10-21): the former
        # 2-hour expiry is removed -- the latest stored window (its
        # check time + entries) stays visible until a newer window
        # replaces it. age_min now only feeds the header age text.
        try:
            mins_ago = max(0, int((now_utc - payload["evaluated_at_utc"]).total_seconds() // 60))
        except Exception:
            mins_ago = 0
        live_tag = " \u00b7 <b style='color:#16a34a;'>LIVE</b>" if fresh_this_window else ""
        st.markdown(
            _window_header_html(payload, win_ts, age_min, mins_ago,
                                "cycle89", live_tag),
            unsafe_allow_html=True,
        )
        st.caption(f"Check candles ready: {payload.get('n_evaluable', 0)}/{_C22_N_REQ}" + _basis_caption(payload))
        disp = payload.get("signals")
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                _ql_items = [str(_v) for _v in disp["Quick look"].tolist()
                             if str(_v).strip()]
                if _ql_items:
                    st.markdown("### \U0001F4CC ENTRY: "
                                + " \u00b7 ".join(_ql_items))
                    st.write("")
                    st.write("")
            except Exception:
                pass
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                state[_C89_SIG_STATE_KEY + ":last_entry"] = {
                    "window_mmt": payload.get("window_mmt"),
                    "window_utc": payload.get("window_utc"),
                    "signals": disp,
                }
            except Exception:
                pass
        _ranking = payload.get("ranking")
        _has_ranking = isinstance(_ranking, _pd.DataFrame) and not _ranking.empty
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            n_eval = payload.get("n_evaluable", 20)
            if _payload_data_failed(payload):
                st.error(f"\u26a0\ufe0f Price data incomplete for this window -- only {n_eval}/{_C22_N_REQ} symbols "
                         f"are ready. Check calculation is incomplete. "
                         f"Refreshing automatically; if it persists, check the data connection. {_diag_notes(payload)}")
            elif _has_ranking:
                # User order 2026-10-22 (round 2): bare text must NEVER
                # replace the table -- one status line, then the full
                # ranking of every evaluated symbol below.
                st.info("No Cycle 89 equations fired in this window \u2014 "
                        "every evaluated symbol is ranked in the table below.")
            else:
                _last_entry = state.get(_C89_SIG_STATE_KEY + ":last_entry")
                if (isinstance(_last_entry, dict)
                        and isinstance(_last_entry.get("signals"), _pd.DataFrame)
                        and not _last_entry["signals"].empty):
                    st.info("No Cycle 89 equations fired in this window \u2014 "
                            "showing the last entry (Window "
                            f"{_last_entry.get('window_mmt', '\u2014')} MMT):")
                    st.dataframe(_last_entry["signals"],
                                 use_container_width=True, hide_index=True)
                else:
                    st.info("No Cycle 89 equations fired in this window.")
        else:
            st.table(_entry_row_colors(disp))
        if _has_ranking:
            st.markdown("**All evaluated symbols \u2014 latest check ranking**")
            st.table(_entry_row_colors(_ranking))
        return payload
    except Exception:
        return state.get(_C89_SIG_STATE_KEY) if isinstance(state.get(_C89_SIG_STATE_KEY), dict) else None


def render_cycle89_download_buttons(st, payload):
    """CSV + Excel downloads for the displayed Cycle 89 signals."""
    try:
        import pandas as _pd
        if not isinstance(payload, dict):
            return
        disp = payload.get("signals")
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            return
        export = disp.copy()
        export["Window MMT"] = payload.get("window_mmt", "")
        try:
            export["Evaluated (UTC)"] = _pd.Timestamp(
                payload.get("evaluated_at_utc")).strftime("%Y-%m-%d %H:%M")
        except Exception:
            export["Evaluated (UTC)"] = ""
        fname_base = f"cycle89_signals_{payload.get('window_mmt', 'na').replace(':', '')}MMT"
        try:
            csv = export.to_csv(index=False, encoding="utf-8")
        except Exception as exc:
            st.error(f"Cycle 89 CSV could not be prepared: {type(exc).__name__}: {exc}")
            csv = None
        if csv is not None:
            st.download_button(
                label="\U0001F4E5 Download Cycle 89 signals CSV",
                data=csv,
                file_name=f"{fname_base}.csv",
                mime="text/csv",
                key="dl_cycle89_csv_v1",
            )
        try:
            from io import BytesIO as _Bio
            bio = _Bio()
            with _pd.ExcelWriter(bio, engine="openpyxl") as _xw:
                export.to_excel(_xw, index=False, sheet_name="Cycle89")
            st.download_button(
                label="\U0001F4E5 Download Cycle 89 signals Excel",
                data=bio.getvalue(),
                file_name=f"{fname_base}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="dl_cycle89_xlsx_v1",
            )
        except Exception:
            pass
    except Exception:
        return


# Cycle 91 (C91-15, September-only) signals table.
# C91-15 = the C59-18 entry engine FROZEN minus
# 3 hour-1 FB legs, plus the X30B at-entry
# overlay (ER15(16) <= 0.25 & r1(1) >= 0 ->
# SL x0.85).
# Promoted by Muse's decision 2026-10-21 (Program 4;
# LCT middle PASS P 80.28% / p5 24.63%). Mirrors the Cycle 91 renderer:
# own session-state keys; the working earlier cycle
# code is NOT refactored.
# ============================================================================
_C91_SIG_STATE_KEY = "cycle91_signals_latest_v1"
_C91_SIG_AGE_KEY = "cycle91_candle_age_txt"
_C91_SIG_DIAG_KEY = "cycle91_signals_diag_v1"
_C91_SIG_FAIL_KEY = "cycle91_signals_fail_v1"


def _evaluate_c91_window(state, hour_utc, day=None):
    """Evaluate the 21 Cycle 91 (C91-15) equations for one entry window.

    Calls core.cycle91_best directly (not the signal router) so the result
    is always the C91 system regardless of the active mode. Exactly 1
    entry per check (top-1 by score). Stores the result in session state
    keyed by window; returns the payload dict or None.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle91_best import evaluate_cycle91_signals, select_cycle91_entries
    from core.cycle91_best import fetch_cycle91_m15_frames as _fetch_c91_m15
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        day = (_pd.Timestamp(day).normalize() if day is not None
               else _pd.Timestamp(now_utc).normalize())
        check_label = day + _pd.Timedelta(hours=int(hour_utc), minutes=30)
        need = [check_label - _pd.Timedelta(hours=1, minutes=30),
                check_label - _pd.Timedelta(minutes=30)]
        frames, latest_ts, diag = _fetch_c22_frames(state, need_candles=need)
        if latest_ts is not None:
            try:
                age_min = (now_utc - latest_ts.to_pydatetime()
                           if hasattr(latest_ts, "to_pydatetime") else now_utc - latest_ts
                           ).total_seconds() / 60.0
                if age_min >= 0:
                    state[_C91_SIG_AGE_KEY] = f"{age_min:.0f}m old"
            except Exception:
                pass
        if not frames:
            try:
                state[_C91_SIG_DIAG_KEY] = dict(diag or {})
            except Exception:
                pass
            return None
        try:
            _require_check_frames(frames, need)
            sig = evaluate_cycle91_signals(frames, check_label,
                                           m15_frames=_fetch_c91_m15(state))
            _require_evaluator_status(sig)
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            sig = _pd.DataFrame()
        try:
            if diag.get("evaluation_error"):
                raise ValueError("evaluation_incomplete")
            entries = select_cycle91_entries(sig, open_symbols=())
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            entries = _pd.DataFrame()
        if not isinstance(entries, _pd.DataFrame):
            entries = _pd.DataFrame()
        try:
            _need_set = set(_pd.Timestamp(c).tz_localize(None) for c in need)
            n_evaluable = sum(1 for f in frames.values()
                              if f is not None and _need_set.issubset(set(f.index)))
        except Exception:
            n_evaluable = 0
        if n_evaluable < len(_CYCLE22_REQUIRED_SYMBOLS) or diag.get("evaluation_error"):
            entries = _pd.DataFrame()
            if "disp" in locals():
                disp = _pd.DataFrame()
        payload = {
            "window_utc": day + _pd.Timedelta(hours=int(hour_utc)),
            "window_mmt": _c22_window_mmt_label(hour_utc),
            "evaluated_at_utc": now_utc,
            "n_symbols": len(frames),
            "n_evaluable": n_evaluable,
            "diag": diag,
            "signals": _c22_signals_to_display(entries),
        }
        try:
            payload["ranking"] = _c22_build_check_ranking(sig, entries, frames, need)
        except Exception:
            pass
        _record_eval_history("cycle91", payload)
        try:
            state[_C91_SIG_STATE_KEY] = payload
        except Exception:
            pass
        return payload
    except Exception:
        return None


def _c91_recent_fail(window_utc, state, cool_minutes=0.25):
    """True if this C91 window's evaluation failed within the cooldown."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C91_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            return False
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        ts = fails.get(key)
        if ts is None:
            return False
        failed_at = _pd.Timestamp(ts)
        now = _pd.Timestamp(_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None))
        return (now - failed_at).total_seconds() < cool_minutes * 60
    except Exception:
        return False


def _c91_mark_fail(window_utc, state):
    """Record a failed C91 evaluation for this window (starts the cooldown)."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C91_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            fails = {}
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        fails[key] = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None).isoformat()
        state[_C91_SIG_FAIL_KEY] = fails
    except Exception:
        pass


def _render_cycle91_signals_table(st, state):
    """Cycle 91 signals table: backfilled + persisted, exactly 1 entry/check.

    Mirrors the C27 renderer: on EVERY render, computes the
    latest C91 entry window <= now (hours 15/17/18 UTC); if no signals
    are stored for it and H1 data is loaded, the window is evaluated
    IMMEDIATELY (backtest-identical), stored, displayed. The most recent
    stored window stays visible for NO TIME LIMIT after the window time,
    or until a newer window arrives -- whichever is first.
    Returns the payload dict (or None) for the download buttons.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle91_best import CYCLE91_CHECK_HOURS as _C91_CHECK_HOURS
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        payload = state.get(_C91_SIG_STATE_KEY)
        if not isinstance(payload, dict):
            payload = None

        stored_win = None
        if payload is not None:
            try:
                stored_win = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                stored_win = None

        latest_win = _latest_entry_window_utc(now_utc, hours=_C91_CHECK_HOURS)
        fresh_this_window = False
        if (latest_win is not None
                and (stored_win is None or stored_win != latest_win
                or _payload_data_failed(payload))
                and not _c91_recent_fail(latest_win, state)
                and _c22_data_loaded(state)):
            with st.spinner("Evaluating Cycle 91 signals..."):
                new_payload = _evaluate_c91_window(
                    state, int(latest_win.hour), day=latest_win.normalize())
            if new_payload is not None:
                payload = new_payload
                fresh_this_window = True
                if _payload_data_failed(new_payload):
                    _c91_mark_fail(latest_win, state)
            else:
                _c91_mark_fail(latest_win, state)

        st.markdown("### \U0001F3AF Cycle 91 signals")
        win_ts = None
        if payload is not None:
            try:
                win_ts = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                win_ts = None
        if payload is None or win_ts is None:
            st.info("Waiting for the first Cycle 91 entry window -- signals will "
                    "appear here and stay visible until a newer window arrives.")
            try:
                diag = state.get(_C91_SIG_DIAG_KEY)
            except Exception:
                diag = None
            if isinstance(diag, dict) and diag.get("frames", 0) == 0 and \
                    (diag.get("cache", 0) or diag.get("live", 0) or diag.get("live_errors")):
                errs = diag.get("live_errors") or []
                detail = (f" Provider notes: {'; '.join(errs)}" if errs else "")
                st.warning(
                    f"\u26a0\ufe0f Last Cycle 91 evaluation built 0 price frames "
                    f"(local cache {diag.get('cache', 0)}/{_C22_N_FETCH}, live {diag.get('live', 0)}/{_C22_N_FETCH})."
                    f"{detail} Retrying automatically.")
            return None
        age_min = int((now_utc - win_ts).total_seconds() // 60)
        # UNLIMITED VISIBILITY (user order 2026-10-21): the former
        # 2-hour expiry is removed -- the latest stored window (its
        # check time + entries) stays visible until a newer window
        # replaces it. age_min now only feeds the header age text.
        try:
            mins_ago = max(0, int((now_utc - payload["evaluated_at_utc"]).total_seconds() // 60))
        except Exception:
            mins_ago = 0
        live_tag = " \u00b7 <b style='color:#16a34a;'>LIVE</b>" if fresh_this_window else ""
        st.markdown(
            _window_header_html(payload, win_ts, age_min, mins_ago,
                                "cycle91", live_tag),
            unsafe_allow_html=True,
        )
        st.caption(f"Check candles ready: {payload.get('n_evaluable', 0)}/{_C22_N_REQ}" + _basis_caption(payload))
        disp = payload.get("signals")
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                _ql_items = [str(_v) for _v in disp["Quick look"].tolist()
                             if str(_v).strip()]
                if _ql_items:
                    st.markdown("### \U0001F4CC ENTRY: "
                                + " \u00b7 ".join(_ql_items))
                    st.write("")
                    st.write("")
            except Exception:
                pass
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                state[_C91_SIG_STATE_KEY + ":last_entry"] = {
                    "window_mmt": payload.get("window_mmt"),
                    "window_utc": payload.get("window_utc"),
                    "signals": disp,
                }
            except Exception:
                pass
        _ranking = payload.get("ranking")
        _has_ranking = isinstance(_ranking, _pd.DataFrame) and not _ranking.empty
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            n_eval = payload.get("n_evaluable", 20)
            if _payload_data_failed(payload):
                st.error(f"\u26a0\ufe0f Price data incomplete for this window -- only {n_eval}/{_C22_N_REQ} symbols "
                         f"are ready. Check calculation is incomplete. "
                         f"Refreshing automatically; if it persists, check the data connection. {_diag_notes(payload)}")
            elif _has_ranking:
                # User order 2026-10-22 (round 2): bare text must NEVER
                # replace the table -- one status line, then the full
                # ranking of every evaluated symbol below.
                st.info("No Cycle 91 equations fired in this window \u2014 "
                        "every evaluated symbol is ranked in the table below.")
            else:
                _last_entry = state.get(_C91_SIG_STATE_KEY + ":last_entry")
                if (isinstance(_last_entry, dict)
                        and isinstance(_last_entry.get("signals"), _pd.DataFrame)
                        and not _last_entry["signals"].empty):
                    st.info("No Cycle 91 equations fired in this window \u2014 "
                            "showing the last entry (Window "
                            f"{_last_entry.get('window_mmt', '\u2014')} MMT):")
                    st.dataframe(_last_entry["signals"],
                                 use_container_width=True, hide_index=True)
                else:
                    st.info("No Cycle 91 equations fired in this window.")
        else:
            st.table(_entry_row_colors(disp))
        if _has_ranking:
            st.markdown("**All evaluated symbols \u2014 latest check ranking**")
            st.table(_entry_row_colors(_ranking))
        return payload
    except Exception:
        return state.get(_C91_SIG_STATE_KEY) if isinstance(state.get(_C91_SIG_STATE_KEY), dict) else None


def render_cycle91_download_buttons(st, payload):
    """CSV + Excel downloads for the displayed Cycle 91 signals."""
    try:
        import pandas as _pd
        if not isinstance(payload, dict):
            return
        disp = payload.get("signals")
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            return
        export = disp.copy()
        export["Window MMT"] = payload.get("window_mmt", "")
        try:
            export["Evaluated (UTC)"] = _pd.Timestamp(
                payload.get("evaluated_at_utc")).strftime("%Y-%m-%d %H:%M")
        except Exception:
            export["Evaluated (UTC)"] = ""
        fname_base = f"cycle91_signals_{payload.get('window_mmt', 'na').replace(':', '')}MMT"
        try:
            csv = export.to_csv(index=False, encoding="utf-8")
        except Exception as exc:
            st.error(f"Cycle 91 CSV could not be prepared: {type(exc).__name__}: {exc}")
            csv = None
        if csv is not None:
            st.download_button(
                label="\U0001F4E5 Download Cycle 91 signals CSV",
                data=csv,
                file_name=f"{fname_base}.csv",
                mime="text/csv",
                key="dl_cycle91_csv_v1",
            )
        try:
            from io import BytesIO as _Bio
            bio = _Bio()
            with _pd.ExcelWriter(bio, engine="openpyxl") as _xw:
                export.to_excel(_xw, index=False, sheet_name="Cycle91")
            st.download_button(
                label="\U0001F4E5 Download Cycle 91 signals Excel",
                data=bio.getvalue(),
                file_name=f"{fname_base}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="dl_cycle91_xlsx_v1",
            )
        except Exception:
            pass
    except Exception:
        return


# Cycle 287 (C287, September SECOND-BEST) signals table.
# C287 = the C91-15 walk VERBATIM, kept only where the
# BRIEF18 depth-3 confirmation stack passes (M15 hammer
# aligned BUY & M15 pin-bar aligned BUY & RSI-reversal).
# Discovery n12 / leftover 100.00; audit n2 / 100.00 --
# very thin samples. Integrated 2026-10-25 under the
# user's waiver of the chain-floor and DSR terms.
# September's best/default system remains Cycle 91
# (C91-15); this panel is the selectable second-best
# alternative only.
# ============================================================================
_C287_SIG_STATE_KEY = "cycle287_signals_latest_v1"
_C287_SIG_AGE_KEY = "cycle287_candle_age_txt"
_C287_SIG_DIAG_KEY = "cycle287_signals_diag_v1"
_C287_SIG_FAIL_KEY = "cycle287_signals_fail_v1"


def _evaluate_c287_window(state, hour_utc, day=None):
    """Evaluate the 21 Cycle 287 (C287) equations for one entry window.

    Calls core.cycle287_best directly (not the signal router) so the result
    is always the C287 system regardless of the active mode. Exactly 1
    entry per check (top-1 by score). Stores the result in session state
    keyed by window; returns the payload dict or None.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle287_best import evaluate_cycle287_signals, select_cycle287_entries
    from core.cycle287_best import fetch_cycle287_m15_frames as _fetch_c287_m15
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        day = (_pd.Timestamp(day).normalize() if day is not None
               else _pd.Timestamp(now_utc).normalize())
        check_label = day + _pd.Timedelta(hours=int(hour_utc), minutes=30)
        need = [check_label - _pd.Timedelta(hours=1, minutes=30),
                check_label - _pd.Timedelta(minutes=30)]
        frames, latest_ts, diag = _fetch_c22_frames(state, need_candles=need)
        if latest_ts is not None:
            try:
                age_min = (now_utc - latest_ts.to_pydatetime()
                           if hasattr(latest_ts, "to_pydatetime") else now_utc - latest_ts
                           ).total_seconds() / 60.0
                if age_min >= 0:
                    state[_C287_SIG_AGE_KEY] = f"{age_min:.0f}m old"
            except Exception:
                pass
        if not frames:
            try:
                state[_C287_SIG_DIAG_KEY] = dict(diag or {})
            except Exception:
                pass
            return None
        try:
            _require_check_frames(frames, need)
            sig = evaluate_cycle287_signals(frames, check_label,
                                           m15_frames=_fetch_c287_m15(state))
            _require_evaluator_status(sig)
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            sig = _pd.DataFrame()
        try:
            if diag.get("evaluation_error"):
                raise ValueError("evaluation_incomplete")
            entries = select_cycle287_entries(sig, open_symbols=())
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            entries = _pd.DataFrame()
        if not isinstance(entries, _pd.DataFrame):
            entries = _pd.DataFrame()
        try:
            _need_set = set(_pd.Timestamp(c).tz_localize(None) for c in need)
            n_evaluable = sum(1 for f in frames.values()
                              if f is not None and _need_set.issubset(set(f.index)))
        except Exception:
            n_evaluable = 0
        if n_evaluable < len(_CYCLE22_REQUIRED_SYMBOLS) or diag.get("evaluation_error"):
            entries = _pd.DataFrame()
            if "disp" in locals():
                disp = _pd.DataFrame()
        payload = {
            "window_utc": day + _pd.Timedelta(hours=int(hour_utc)),
            "window_mmt": _c22_window_mmt_label(hour_utc),
            "evaluated_at_utc": now_utc,
            "n_symbols": len(frames),
            "n_evaluable": n_evaluable,
            "diag": diag,
            "signals": _c22_signals_to_display(entries),
        }
        try:
            payload["ranking"] = _c22_build_check_ranking(sig, entries, frames, need)
        except Exception:
            pass
        _record_eval_history("cycle287", payload)
        try:
            state[_C287_SIG_STATE_KEY] = payload
        except Exception:
            pass
        return payload
    except Exception:
        return None


def _c287_recent_fail(window_utc, state, cool_minutes=0.25):
    """True if this C287 window's evaluation failed within the cooldown."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C287_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            return False
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        ts = fails.get(key)
        if ts is None:
            return False
        failed_at = _pd.Timestamp(ts)
        now = _pd.Timestamp(_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None))
        return (now - failed_at).total_seconds() < cool_minutes * 60
    except Exception:
        return False


def _c287_mark_fail(window_utc, state):
    """Record a failed C287 evaluation for this window (starts the cooldown)."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C287_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            fails = {}
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        fails[key] = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None).isoformat()
        state[_C287_SIG_FAIL_KEY] = fails
    except Exception:
        pass


def _render_cycle287_signals_table(st, state):
    """Cycle 287 signals table: backfilled + persisted, exactly 1 entry/check.

    Mirrors the C27 renderer: on EVERY render, computes the
    latest C287 entry window <= now (hours 15/17/18 UTC); if no signals
    are stored for it and H1 data is loaded, the window is evaluated
    IMMEDIATELY (backtest-identical), stored, displayed. The most recent
    stored window stays visible for NO TIME LIMIT after the window time,
    or until a newer window arrives -- whichever is first.
    Returns the payload dict (or None) for the download buttons.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle287_best import CYCLE287_CHECK_HOURS as _C287_CHECK_HOURS
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        payload = state.get(_C287_SIG_STATE_KEY)
        if not isinstance(payload, dict):
            payload = None

        stored_win = None
        if payload is not None:
            try:
                stored_win = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                stored_win = None

        latest_win = _latest_entry_window_utc(now_utc, hours=_C287_CHECK_HOURS)
        fresh_this_window = False
        if (latest_win is not None
                and (stored_win is None or stored_win != latest_win
                or _payload_data_failed(payload))
                and not _c287_recent_fail(latest_win, state)
                and _c22_data_loaded(state)):
            with st.spinner("Evaluating Cycle 287 signals..."):
                new_payload = _evaluate_c287_window(
                    state, int(latest_win.hour), day=latest_win.normalize())
            if new_payload is not None:
                payload = new_payload
                fresh_this_window = True
                if _payload_data_failed(new_payload):
                    _c287_mark_fail(latest_win, state)
            else:
                _c287_mark_fail(latest_win, state)

        st.markdown("### \U0001F3AF Cycle 287 signals \u2014 September SECOND-BEST system")
        win_ts = None
        if payload is not None:
            try:
                win_ts = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                win_ts = None
        if payload is None or win_ts is None:
            st.info("Waiting for the first Cycle 287 entry window -- signals will "
                    "appear here and stay visible until a newer window arrives.")
            try:
                diag = state.get(_C287_SIG_DIAG_KEY)
            except Exception:
                diag = None
            if isinstance(diag, dict) and diag.get("frames", 0) == 0 and \
                    (diag.get("cache", 0) or diag.get("live", 0) or diag.get("live_errors")):
                errs = diag.get("live_errors") or []
                detail = (f" Provider notes: {'; '.join(errs)}" if errs else "")
                st.warning(
                    f"\u26a0\ufe0f Last Cycle 287 evaluation built 0 price frames "
                    f"(local cache {diag.get('cache', 0)}/{_C22_N_FETCH}, live {diag.get('live', 0)}/{_C22_N_FETCH})."
                    f"{detail} Retrying automatically.")
            return None
        age_min = int((now_utc - win_ts).total_seconds() // 60)
        # UNLIMITED VISIBILITY (user order 2026-10-21): the former
        # 2-hour expiry is removed -- the latest stored window (its
        # check time + entries) stays visible until a newer window
        # replaces it. age_min now only feeds the header age text.
        try:
            mins_ago = max(0, int((now_utc - payload["evaluated_at_utc"]).total_seconds() // 60))
        except Exception:
            mins_ago = 0
        live_tag = " \u00b7 <b style='color:#16a34a;'>LIVE</b>" if fresh_this_window else ""
        st.markdown(
            _window_header_html(payload, win_ts, age_min, mins_ago,
                                "cycle287", live_tag),
            unsafe_allow_html=True,
        )
        st.caption(f"Check candles ready: {payload.get('n_evaluable', 0)}/{_C22_N_REQ}" + _basis_caption(payload))
        disp = payload.get("signals")
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                _ql_items = [str(_v) for _v in disp["Quick look"].tolist()
                             if str(_v).strip()]
                if _ql_items:
                    st.markdown("### \U0001F4CC ENTRY: "
                                + " \u00b7 ".join(_ql_items))
                    st.write("")
                    st.write("")
            except Exception:
                pass
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                state[_C287_SIG_STATE_KEY + ":last_entry"] = {
                    "window_mmt": payload.get("window_mmt"),
                    "window_utc": payload.get("window_utc"),
                    "signals": disp,
                }
            except Exception:
                pass
        _ranking = payload.get("ranking")
        _has_ranking = isinstance(_ranking, _pd.DataFrame) and not _ranking.empty
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            n_eval = payload.get("n_evaluable", 20)
            if _payload_data_failed(payload):
                st.error(f"\u26a0\ufe0f Price data incomplete for this window -- only {n_eval}/{_C22_N_REQ} symbols "
                         f"are ready. Check calculation is incomplete. "
                         f"Refreshing automatically; if it persists, check the data connection. {_diag_notes(payload)}")
            elif _has_ranking:
                # User order 2026-10-22 (round 2): bare text must NEVER
                # replace the table -- one status line, then the full
                # ranking of every evaluated symbol below.
                st.info("No Cycle 287 equations fired in this window \u2014 "
                        "every evaluated symbol is ranked in the table below.")
            else:
                _last_entry = state.get(_C287_SIG_STATE_KEY + ":last_entry")
                if (isinstance(_last_entry, dict)
                        and isinstance(_last_entry.get("signals"), _pd.DataFrame)
                        and not _last_entry["signals"].empty):
                    st.info("No Cycle 287 equations fired in this window \u2014 "
                            "showing the last entry (Window "
                            f"{_last_entry.get('window_mmt', '\u2014')} MMT):")
                    st.dataframe(_last_entry["signals"],
                                 use_container_width=True, hide_index=True)
                else:
                    st.info("No Cycle 287 equations fired in this window.")
        else:
            st.table(_entry_row_colors(disp))
        if _has_ranking:
            st.markdown("**All evaluated symbols \u2014 latest check ranking**")
            st.table(_entry_row_colors(_ranking))
        return payload
    except Exception:
        return state.get(_C287_SIG_STATE_KEY) if isinstance(state.get(_C287_SIG_STATE_KEY), dict) else None


def render_cycle287_download_buttons(st, payload):
    """CSV + Excel downloads for the displayed Cycle 287 signals."""
    try:
        import pandas as _pd
        if not isinstance(payload, dict):
            return
        disp = payload.get("signals")
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            return
        export = disp.copy()
        export["Window MMT"] = payload.get("window_mmt", "")
        try:
            export["Evaluated (UTC)"] = _pd.Timestamp(
                payload.get("evaluated_at_utc")).strftime("%Y-%m-%d %H:%M")
        except Exception:
            export["Evaluated (UTC)"] = ""
        fname_base = f"cycle287_signals_{payload.get('window_mmt', 'na').replace(':', '')}MMT"
        try:
            csv = export.to_csv(index=False, encoding="utf-8")
        except Exception as exc:
            st.error(f"Cycle 287 CSV could not be prepared: {type(exc).__name__}: {exc}")
            csv = None
        if csv is not None:
            st.download_button(
                label="\U0001F4E5 Download Cycle 287 signals CSV",
                data=csv,
                file_name=f"{fname_base}.csv",
                mime="text/csv",
                key="dl_cycle287_csv_v1",
            )
        try:
            from io import BytesIO as _Bio
            bio = _Bio()
            with _pd.ExcelWriter(bio, engine="openpyxl") as _xw:
                export.to_excel(_xw, index=False, sheet_name="Cycle287")
            st.download_button(
                label="\U0001F4E5 Download Cycle 287 signals Excel",
                data=bio.getvalue(),
                file_name=f"{fname_base}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="dl_cycle287_xlsx_v1",
            )
        except Exception:
            pass
    except Exception:
        return


# Cycle 92 (C92-24, October-only) signals table.
# C92-24 = the C69-07 entry engine FROZEN minus
# 4 FB legs, plus 7 screened fresh legs at
# fallback-tier scores 512-506.
# Promoted by Muse's decision 2026-10-21 (Program 4;
# LCT middle+strict PASS P 100.00% / p5 70.20%). Mirrors the Cycle 92 renderer:
# own session-state keys; the working earlier cycle
# code is NOT refactored.
# Cycle 155 (2026-10-23): the October selection also returns
# the VALIDATED dual-pick second entry (non-FB, fewer than 3
# open) when it fires -- see core/cycle92_best.py and
# FIX_NOTES_20261023_CYCLE155_OCTOBER_DUALPICK.md.
# ============================================================================
_C92_SIG_STATE_KEY = "cycle92_signals_latest_v1"
_C92_SIG_AGE_KEY = "cycle92_candle_age_txt"
_C92_SIG_DIAG_KEY = "cycle92_signals_diag_v1"
_C92_SIG_FAIL_KEY = "cycle92_signals_fail_v1"


def _evaluate_c92_window(state, hour_utc, day=None):
    """Evaluate the 36 Cycle 92 (C92-24) equations for one entry window.

    Calls core.cycle92_best directly (not the signal router) so the result
    is always the C92 system regardless of the active mode. Primary entry
    per check (top-1 by score) plus the Cycle 155 dual-pick second entry
    when it fires. Stores the result in session state
    keyed by window; returns the payload dict or None.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle92_best import evaluate_cycle92_signals, select_cycle92_entries
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        day = (_pd.Timestamp(day).normalize() if day is not None
               else _pd.Timestamp(now_utc).normalize())
        check_label = day + _pd.Timedelta(hours=int(hour_utc), minutes=30)
        need = [check_label - _pd.Timedelta(hours=1, minutes=30),
                check_label - _pd.Timedelta(minutes=30)]
        frames, latest_ts, diag = _fetch_c22_frames(state, need_candles=need)
        if latest_ts is not None:
            try:
                age_min = (now_utc - latest_ts.to_pydatetime()
                           if hasattr(latest_ts, "to_pydatetime") else now_utc - latest_ts
                           ).total_seconds() / 60.0
                if age_min >= 0:
                    state[_C92_SIG_AGE_KEY] = f"{age_min:.0f}m old"
            except Exception:
                pass
        if not frames:
            try:
                state[_C92_SIG_DIAG_KEY] = dict(diag or {})
            except Exception:
                pass
            return None
        try:
            _require_check_frames(frames, need)
            sig = evaluate_cycle92_signals(frames, check_label)
            _require_evaluator_status(sig)
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            sig = _pd.DataFrame()
        try:
            if diag.get("evaluation_error"):
                raise ValueError("evaluation_incomplete")
            entries = select_cycle92_entries(sig, open_symbols=())
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            entries = _pd.DataFrame()
        if not isinstance(entries, _pd.DataFrame):
            entries = _pd.DataFrame()
        try:
            _need_set = set(_pd.Timestamp(c).tz_localize(None) for c in need)
            n_evaluable = sum(1 for f in frames.values()
                              if f is not None and _need_set.issubset(set(f.index)))
        except Exception:
            n_evaluable = 0
        if n_evaluable < len(_CYCLE22_REQUIRED_SYMBOLS) or diag.get("evaluation_error"):
            entries = _pd.DataFrame()
            if "disp" in locals():
                disp = _pd.DataFrame()
        payload = {
            "window_utc": day + _pd.Timedelta(hours=int(hour_utc)),
            "window_mmt": _c22_window_mmt_label(hour_utc),
            "evaluated_at_utc": now_utc,
            "n_symbols": len(frames),
            "n_evaluable": n_evaluable,
            "diag": diag,
            "signals": _c22_signals_to_display(entries),
        }
        try:
            payload["ranking"] = _c22_build_check_ranking(sig, entries, frames, need)
        except Exception:
            pass
        _record_eval_history("cycle92", payload)
        try:
            state[_C92_SIG_STATE_KEY] = payload
        except Exception:
            pass
        return payload
    except Exception:
        return None


def _c92_recent_fail(window_utc, state, cool_minutes=0.25):
    """True if this C92 window's evaluation failed within the cooldown."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C92_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            return False
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        ts = fails.get(key)
        if ts is None:
            return False
        failed_at = _pd.Timestamp(ts)
        now = _pd.Timestamp(_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None))
        return (now - failed_at).total_seconds() < cool_minutes * 60
    except Exception:
        return False


def _c92_mark_fail(window_utc, state):
    """Record a failed C92 evaluation for this window (starts the cooldown)."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C92_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            fails = {}
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        fails[key] = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None).isoformat()
        state[_C92_SIG_FAIL_KEY] = fails
    except Exception:
        pass


def _render_cycle92_signals_table(st, state):
    """Cycle 92 signals table: backfilled + persisted, primary entry/check
    plus the Cycle 155 dual-pick second entry when it fires.

    Mirrors the C27 renderer: on EVERY render, computes the
    latest C92 entry window <= now (hours 15/17/18 UTC); if no signals
    are stored for it and H1 data is loaded, the window is evaluated
    IMMEDIATELY (backtest-identical), stored, displayed. The most recent
    stored window stays visible for NO TIME LIMIT after the window time,
    or until a newer window arrives -- whichever is first.
    Returns the payload dict (or None) for the download buttons.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle92_best import CYCLE92_CHECK_HOURS as _C92_CHECK_HOURS
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        payload = state.get(_C92_SIG_STATE_KEY)
        if not isinstance(payload, dict):
            payload = None

        stored_win = None
        if payload is not None:
            try:
                stored_win = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                stored_win = None

        latest_win = _latest_entry_window_utc(now_utc, hours=_C92_CHECK_HOURS)
        fresh_this_window = False
        if (latest_win is not None
                and (stored_win is None or stored_win != latest_win
                or _payload_data_failed(payload))
                and not _c92_recent_fail(latest_win, state)
                and _c22_data_loaded(state)):
            with st.spinner("Evaluating Cycle 155 dual-pick signals..."):
                new_payload = _evaluate_c92_window(
                    state, int(latest_win.hour), day=latest_win.normalize())
            if new_payload is not None:
                payload = new_payload
                fresh_this_window = True
                if _payload_data_failed(new_payload):
                    _c92_mark_fail(latest_win, state)
            else:
                _c92_mark_fail(latest_win, state)

        st.markdown("### \U0001F3AF Cycle 155 dual-pick signals (October BEST, C92-24 base)")
        win_ts = None
        if payload is not None:
            try:
                win_ts = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                win_ts = None
        if payload is None or win_ts is None:
            st.info("Waiting for the first Cycle 155 dual-pick entry window -- signals will "
                    "appear here and stay visible until a newer window arrives.")
            try:
                diag = state.get(_C92_SIG_DIAG_KEY)
            except Exception:
                diag = None
            if isinstance(diag, dict) and diag.get("frames", 0) == 0 and \
                    (diag.get("cache", 0) or diag.get("live", 0) or diag.get("live_errors")):
                errs = diag.get("live_errors") or []
                detail = (f" Provider notes: {'; '.join(errs)}" if errs else "")
                st.warning(
                    f"\u26a0\ufe0f Last Cycle 155 dual-pick evaluation built 0 price frames "
                    f"(local cache {diag.get('cache', 0)}/{_C22_N_FETCH}, live {diag.get('live', 0)}/{_C22_N_FETCH})."
                    f"{detail} Retrying automatically.")
            return None
        age_min = int((now_utc - win_ts).total_seconds() // 60)
        # UNLIMITED VISIBILITY (user order 2026-10-21): the former
        # 2-hour expiry is removed -- the latest stored window (its
        # check time + entries) stays visible until a newer window
        # replaces it. age_min now only feeds the header age text.
        try:
            mins_ago = max(0, int((now_utc - payload["evaluated_at_utc"]).total_seconds() // 60))
        except Exception:
            mins_ago = 0
        live_tag = " \u00b7 <b style='color:#16a34a;'>LIVE</b>" if fresh_this_window else ""
        st.markdown(
            _window_header_html(payload, win_ts, age_min, mins_ago,
                                "cycle92", live_tag),
            unsafe_allow_html=True,
        )
        st.caption(f"Check candles ready: {payload.get('n_evaluable', 0)}/{_C22_N_REQ}" + _basis_caption(payload))
        disp = payload.get("signals")
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                _ql_items = [str(_v) for _v in disp["Quick look"].tolist()
                             if str(_v).strip()]
                if _ql_items:
                    st.markdown("### \U0001F4CC ENTRY: "
                                + " \u00b7 ".join(_ql_items))
                    st.write("")
                    st.write("")
            except Exception:
                pass
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                state[_C92_SIG_STATE_KEY + ":last_entry"] = {
                    "window_mmt": payload.get("window_mmt"),
                    "window_utc": payload.get("window_utc"),
                    "signals": disp,
                }
            except Exception:
                pass
        _ranking = payload.get("ranking")
        _has_ranking = isinstance(_ranking, _pd.DataFrame) and not _ranking.empty
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            n_eval = payload.get("n_evaluable", 20)
            if _payload_data_failed(payload):
                st.error(f"\u26a0\ufe0f Price data incomplete for this window -- only {n_eval}/{_C22_N_REQ} symbols "
                         f"are ready. Check calculation is incomplete. "
                         f"Refreshing automatically; if it persists, check the data connection. {_diag_notes(payload)}")
            elif _has_ranking:
                # User order 2026-10-22 (round 2): bare text must NEVER
                # replace the table -- one status line, then the full
                # ranking of every evaluated symbol below.
                st.info("No Cycle 155/C92-24 equations fired in this window \u2014 "
                        "every evaluated symbol is ranked in the table below.")
            else:
                _last_entry = state.get(_C92_SIG_STATE_KEY + ":last_entry")
                if (isinstance(_last_entry, dict)
                        and isinstance(_last_entry.get("signals"), _pd.DataFrame)
                        and not _last_entry["signals"].empty):
                    st.info("No Cycle 155/C92-24 equations fired in this window \u2014 "
                            "showing the last entry (Window "
                            f"{_last_entry.get('window_mmt', '\u2014')} MMT):")
                    st.dataframe(_last_entry["signals"],
                                 use_container_width=True, hide_index=True)
                else:
                    st.info("No Cycle 155/C92-24 equations fired in this window.")
        else:
            st.table(_entry_row_colors(disp))
        if _has_ranking:
            st.markdown("**All evaluated symbols \u2014 latest check ranking**")
            st.table(_entry_row_colors(_ranking))
        return payload
    except Exception:
        return state.get(_C92_SIG_STATE_KEY) if isinstance(state.get(_C92_SIG_STATE_KEY), dict) else None


def render_cycle92_download_buttons(st, payload):
    """CSV + Excel downloads for the displayed Cycle 92 signals."""
    try:
        import pandas as _pd
        if not isinstance(payload, dict):
            return
        disp = payload.get("signals")
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            return
        export = disp.copy()
        export["Window MMT"] = payload.get("window_mmt", "")
        try:
            export["Evaluated (UTC)"] = _pd.Timestamp(
                payload.get("evaluated_at_utc")).strftime("%Y-%m-%d %H:%M")
        except Exception:
            export["Evaluated (UTC)"] = ""
        fname_base = f"cycle92_signals_{payload.get('window_mmt', 'na').replace(':', '')}MMT"
        try:
            csv = export.to_csv(index=False, encoding="utf-8")
        except Exception as exc:
            st.error(f"Cycle 92 CSV could not be prepared: {type(exc).__name__}: {exc}")
            csv = None
        if csv is not None:
            st.download_button(
                label="\U0001F4E5 Download Cycle 92 signals CSV",
                data=csv,
                file_name=f"{fname_base}.csv",
                mime="text/csv",
                key="dl_cycle92_csv_v1",
            )
        try:
            from io import BytesIO as _Bio
            bio = _Bio()
            with _pd.ExcelWriter(bio, engine="openpyxl") as _xw:
                export.to_excel(_xw, index=False, sheet_name="Cycle92")
            st.download_button(
                label="\U0001F4E5 Download Cycle 92 signals Excel",
                data=bio.getvalue(),
                file_name=f"{fname_base}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="dl_cycle92_xlsx_v1",
            )
        except Exception:
            pass
    except Exception:
        return


# Cycle 93 (C93-24, November-only) signals table.
# C93-24 = the C70-07 entry engine FROZEN minus
# 8 FB legs and the CYB EURNZD h9 leg, plus the
# FBGATE veto on the surviving FB leg.
# Promoted by Muse's decision 2026-10-21 (Program 4;
# LCT middle PASS P 83.42% / p5 46.18%). Mirrors the Cycle 93 renderer:
# own session-state keys; the working earlier cycle
# code is NOT refactored.
# ============================================================================
_C93_SIG_STATE_KEY = "cycle93_signals_latest_v1"
_C93_SIG_AGE_KEY = "cycle93_candle_age_txt"
_C93_SIG_DIAG_KEY = "cycle93_signals_diag_v1"
_C93_SIG_FAIL_KEY = "cycle93_signals_fail_v1"


def _evaluate_c93_window(state, hour_utc, day=None):
    """Evaluate the 15 Cycle 93 (C93-24) equations for one entry window.

    Calls core.cycle93_best directly (not the signal router) so the result
    is always the C93 system regardless of the active mode. Exactly 1
    entry per check (top-1 by score). Stores the result in session state
    keyed by window; returns the payload dict or None.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle93_best import evaluate_cycle93_signals, select_cycle93_entries
    from core.cycle93_best import fetch_cycle93_m15_frames as _fetch_c93_m15
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        day = (_pd.Timestamp(day).normalize() if day is not None
               else _pd.Timestamp(now_utc).normalize())
        check_label = day + _pd.Timedelta(hours=int(hour_utc), minutes=30)
        need = [check_label - _pd.Timedelta(hours=1, minutes=30),
                check_label - _pd.Timedelta(minutes=30)]
        frames, latest_ts, diag = _fetch_c22_frames(state, need_candles=need)
        if latest_ts is not None:
            try:
                age_min = (now_utc - latest_ts.to_pydatetime()
                           if hasattr(latest_ts, "to_pydatetime") else now_utc - latest_ts
                           ).total_seconds() / 60.0
                if age_min >= 0:
                    state[_C93_SIG_AGE_KEY] = f"{age_min:.0f}m old"
            except Exception:
                pass
        if not frames:
            try:
                state[_C93_SIG_DIAG_KEY] = dict(diag or {})
            except Exception:
                pass
            return None
        try:
            _require_check_frames(frames, need)
            sig = evaluate_cycle93_signals(frames, check_label,
                                           m15_frames=_fetch_c93_m15(state))
            _require_evaluator_status(sig)
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            sig = _pd.DataFrame()
        try:
            if diag.get("evaluation_error"):
                raise ValueError("evaluation_incomplete")
            entries = select_cycle93_entries(sig, open_symbols=())
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            entries = _pd.DataFrame()
        if not isinstance(entries, _pd.DataFrame):
            entries = _pd.DataFrame()
        try:
            _need_set = set(_pd.Timestamp(c).tz_localize(None) for c in need)
            n_evaluable = sum(1 for f in frames.values()
                              if f is not None and _need_set.issubset(set(f.index)))
        except Exception:
            n_evaluable = 0
        if n_evaluable < len(_CYCLE22_REQUIRED_SYMBOLS) or diag.get("evaluation_error"):
            entries = _pd.DataFrame()
            if "disp" in locals():
                disp = _pd.DataFrame()
        payload = {
            "window_utc": day + _pd.Timedelta(hours=int(hour_utc)),
            "window_mmt": _c22_window_mmt_label(hour_utc),
            "evaluated_at_utc": now_utc,
            "n_symbols": len(frames),
            "n_evaluable": n_evaluable,
            "diag": diag,
            "signals": _c22_signals_to_display(entries),
        }
        try:
            payload["ranking"] = _c22_build_check_ranking(sig, entries, frames, need)
        except Exception:
            pass
        _record_eval_history("cycle93", payload)
        try:
            state[_C93_SIG_STATE_KEY] = payload
        except Exception:
            pass
        return payload
    except Exception:
        return None


def _c93_recent_fail(window_utc, state, cool_minutes=0.25):
    """True if this C93 window's evaluation failed within the cooldown."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C93_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            return False
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        ts = fails.get(key)
        if ts is None:
            return False
        failed_at = _pd.Timestamp(ts)
        now = _pd.Timestamp(_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None))
        return (now - failed_at).total_seconds() < cool_minutes * 60
    except Exception:
        return False


def _c93_mark_fail(window_utc, state):
    """Record a failed C93 evaluation for this window (starts the cooldown)."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C93_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            fails = {}
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        fails[key] = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None).isoformat()
        state[_C93_SIG_FAIL_KEY] = fails
    except Exception:
        pass


def _render_cycle93_signals_table(st, state):
    """Cycle 93 signals table: backfilled + persisted, exactly 1 entry/check.

    Mirrors the C27 renderer: on EVERY render, computes the
    latest C93 entry window <= now (hours 15/17/18 UTC); if no signals
    are stored for it and H1 data is loaded, the window is evaluated
    IMMEDIATELY (backtest-identical), stored, displayed. The most recent
    stored window stays visible for NO TIME LIMIT after the window time,
    or until a newer window arrives -- whichever is first.
    Returns the payload dict (or None) for the download buttons.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle93_best import CYCLE93_CHECK_HOURS as _C93_CHECK_HOURS
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        payload = state.get(_C93_SIG_STATE_KEY)
        if not isinstance(payload, dict):
            payload = None

        stored_win = None
        if payload is not None:
            try:
                stored_win = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                stored_win = None

        latest_win = _latest_entry_window_utc(now_utc, hours=_C93_CHECK_HOURS)
        fresh_this_window = False
        if (latest_win is not None
                and (stored_win is None or stored_win != latest_win
                or _payload_data_failed(payload))
                and not _c93_recent_fail(latest_win, state)
                and _c22_data_loaded(state)):
            with st.spinner("Evaluating Cycle 93 signals..."):
                new_payload = _evaluate_c93_window(
                    state, int(latest_win.hour), day=latest_win.normalize())
            if new_payload is not None:
                payload = new_payload
                fresh_this_window = True
                if _payload_data_failed(new_payload):
                    _c93_mark_fail(latest_win, state)
            else:
                _c93_mark_fail(latest_win, state)

        st.markdown("### \U0001F3AF Cycle 93 signals")
        win_ts = None
        if payload is not None:
            try:
                win_ts = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                win_ts = None
        if payload is None or win_ts is None:
            st.info("Waiting for the first Cycle 93 entry window -- signals will "
                    "appear here and stay visible until a newer window arrives.")
            try:
                diag = state.get(_C93_SIG_DIAG_KEY)
            except Exception:
                diag = None
            if isinstance(diag, dict) and diag.get("frames", 0) == 0 and \
                    (diag.get("cache", 0) or diag.get("live", 0) or diag.get("live_errors")):
                errs = diag.get("live_errors") or []
                detail = (f" Provider notes: {'; '.join(errs)}" if errs else "")
                st.warning(
                    f"\u26a0\ufe0f Last Cycle 93 evaluation built 0 price frames "
                    f"(local cache {diag.get('cache', 0)}/{_C22_N_FETCH}, live {diag.get('live', 0)}/{_C22_N_FETCH})."
                    f"{detail} Retrying automatically.")
            return None
        age_min = int((now_utc - win_ts).total_seconds() // 60)
        # UNLIMITED VISIBILITY (user order 2026-10-21): the former
        # 2-hour expiry is removed -- the latest stored window (its
        # check time + entries) stays visible until a newer window
        # replaces it. age_min now only feeds the header age text.
        try:
            mins_ago = max(0, int((now_utc - payload["evaluated_at_utc"]).total_seconds() // 60))
        except Exception:
            mins_ago = 0
        live_tag = " \u00b7 <b style='color:#16a34a;'>LIVE</b>" if fresh_this_window else ""
        st.markdown(
            _window_header_html(payload, win_ts, age_min, mins_ago,
                                "cycle93", live_tag),
            unsafe_allow_html=True,
        )
        st.caption(f"Check candles ready: {payload.get('n_evaluable', 0)}/{_C22_N_REQ}" + _basis_caption(payload))
        disp = payload.get("signals")
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                _ql_items = [str(_v) for _v in disp["Quick look"].tolist()
                             if str(_v).strip()]
                if _ql_items:
                    st.markdown("### \U0001F4CC ENTRY: "
                                + " \u00b7 ".join(_ql_items))
                    st.write("")
                    st.write("")
            except Exception:
                pass
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                state[_C93_SIG_STATE_KEY + ":last_entry"] = {
                    "window_mmt": payload.get("window_mmt"),
                    "window_utc": payload.get("window_utc"),
                    "signals": disp,
                }
            except Exception:
                pass
        _ranking = payload.get("ranking")
        _has_ranking = isinstance(_ranking, _pd.DataFrame) and not _ranking.empty
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            n_eval = payload.get("n_evaluable", 20)
            if _payload_data_failed(payload):
                st.error(f"\u26a0\ufe0f Price data incomplete for this window -- only {n_eval}/{_C22_N_REQ} symbols "
                         f"are ready. Check calculation is incomplete. "
                         f"Refreshing automatically; if it persists, check the data connection. {_diag_notes(payload)}")
            elif _has_ranking:
                # User order 2026-10-22 (round 2): bare text must NEVER
                # replace the table -- one status line, then the full
                # ranking of every evaluated symbol below.
                st.info("No Cycle 93 equations fired in this window \u2014 "
                        "every evaluated symbol is ranked in the table below.")
            else:
                _last_entry = state.get(_C93_SIG_STATE_KEY + ":last_entry")
                if (isinstance(_last_entry, dict)
                        and isinstance(_last_entry.get("signals"), _pd.DataFrame)
                        and not _last_entry["signals"].empty):
                    st.info("No Cycle 93 equations fired in this window \u2014 "
                            "showing the last entry (Window "
                            f"{_last_entry.get('window_mmt', '\u2014')} MMT):")
                    st.dataframe(_last_entry["signals"],
                                 use_container_width=True, hide_index=True)
                else:
                    st.info("No Cycle 93 equations fired in this window.")
        else:
            st.table(_entry_row_colors(disp))
        if _has_ranking:
            st.markdown("**All evaluated symbols \u2014 latest check ranking**")
            st.table(_entry_row_colors(_ranking))
        return payload
    except Exception:
        return state.get(_C93_SIG_STATE_KEY) if isinstance(state.get(_C93_SIG_STATE_KEY), dict) else None


def render_cycle93_download_buttons(st, payload):
    """CSV + Excel downloads for the displayed Cycle 93 signals."""
    try:
        import pandas as _pd
        if not isinstance(payload, dict):
            return
        disp = payload.get("signals")
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            return
        export = disp.copy()
        export["Window MMT"] = payload.get("window_mmt", "")
        try:
            export["Evaluated (UTC)"] = _pd.Timestamp(
                payload.get("evaluated_at_utc")).strftime("%Y-%m-%d %H:%M")
        except Exception:
            export["Evaluated (UTC)"] = ""
        fname_base = f"cycle93_signals_{payload.get('window_mmt', 'na').replace(':', '')}MMT"
        try:
            csv = export.to_csv(index=False, encoding="utf-8")
        except Exception as exc:
            st.error(f"Cycle 93 CSV could not be prepared: {type(exc).__name__}: {exc}")
            csv = None
        if csv is not None:
            st.download_button(
                label="\U0001F4E5 Download Cycle 93 signals CSV",
                data=csv,
                file_name=f"{fname_base}.csv",
                mime="text/csv",
                key="dl_cycle93_csv_v1",
            )
        try:
            from io import BytesIO as _Bio
            bio = _Bio()
            with _pd.ExcelWriter(bio, engine="openpyxl") as _xw:
                export.to_excel(_xw, index=False, sheet_name="Cycle93")
            st.download_button(
                label="\U0001F4E5 Download Cycle 93 signals Excel",
                data=bio.getvalue(),
                file_name=f"{fname_base}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="dl_cycle93_xlsx_v1",
            )
        except Exception:
            pass
    except Exception:
        return


# Cycle 93B (BRIEF21 C20a IMPROVED, November BEST) signals table.
# Priority: 1st = this system (C93-24 + C06 vol veto + C16
# re-entry via the walk ledger); 2nd (only when 1st is silent
# at a check) = old Cycle 93 (C93-24) via the COMBINED panel.
# Validated BRIEF21: DISC n436 net +5128.59 leftover 69.12;
# AUDIT n100 net +678.37 leftover 46.39; app replay EXACT
# 2026-10-26 (FIX_NOTES_20261026_BRIEF21_APP_INTEGRATION.md).
# ============================================================================
_C93B_SIG_STATE_KEY = "cycle93b_signals_latest_v1"
_C93B_SIG_AGE_KEY = "cycle93b_candle_age_txt"
_C93B_SIG_DIAG_KEY = "cycle93b_signals_diag_v1"
_C93B_SIG_FAIL_KEY = "cycle93b_signals_fail_v1"


def _evaluate_c93b_window(state, hour_utc, day=None):
    """Evaluate the 15 Cycle 93B (C20a) equations for one entry window.

    Calls core.cycle93b_best directly (not the signal router) so the result
    is always the C93B system regardless of the active mode. Exactly 1
    entry per check (top-1 by score). Stores the result in session state
    keyed by window; returns the payload dict or None.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle93b_best import evaluate_cycle93b_signals
    from core.cycle93b_best import panel_entries
    from core.cycle93b_best import fetch_cycle93b_m15_frames as _fetch_c93b_m15
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        day = (_pd.Timestamp(day).normalize() if day is not None
               else _pd.Timestamp(now_utc).normalize())
        check_label = day + _pd.Timedelta(hours=int(hour_utc), minutes=30)
        need = [check_label - _pd.Timedelta(hours=1, minutes=30),
                check_label - _pd.Timedelta(minutes=30)]
        frames, latest_ts, diag = _fetch_c22_frames(state, need_candles=need)
        if latest_ts is not None:
            try:
                age_min = (now_utc - latest_ts.to_pydatetime()
                           if hasattr(latest_ts, "to_pydatetime") else now_utc - latest_ts
                           ).total_seconds() / 60.0
                if age_min >= 0:
                    state[_C93B_SIG_AGE_KEY] = f"{age_min:.0f}m old"
            except Exception:
                pass
        if not frames:
            try:
                state[_C93B_SIG_DIAG_KEY] = dict(diag or {})
            except Exception:
                pass
            return None
        try:
            _require_check_frames(frames, need)
            sig = evaluate_cycle93b_signals(frames, check_label,
                                           m15_frames=_fetch_c93b_m15(state))
            _require_evaluator_status(sig)
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            sig = _pd.DataFrame()
        try:
            if diag.get("evaluation_error"):
                raise ValueError("evaluation_incomplete")
            entries = panel_entries(frames, check_label,
                                    m15_frames=_fetch_c93b_m15(state),
                                    open_symbols=())
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            entries = _pd.DataFrame()
        if not isinstance(entries, _pd.DataFrame):
            entries = _pd.DataFrame()
        try:
            _need_set = set(_pd.Timestamp(c).tz_localize(None) for c in need)
            n_evaluable = sum(1 for f in frames.values()
                              if f is not None and _need_set.issubset(set(f.index)))
        except Exception:
            n_evaluable = 0
        if n_evaluable < len(_CYCLE22_REQUIRED_SYMBOLS) or diag.get("evaluation_error"):
            entries = _pd.DataFrame()
            if "disp" in locals():
                disp = _pd.DataFrame()
        payload = {
            "window_utc": day + _pd.Timedelta(hours=int(hour_utc)),
            "window_mmt": _c22_window_mmt_label(hour_utc),
            "evaluated_at_utc": now_utc,
            "n_symbols": len(frames),
            "n_evaluable": n_evaluable,
            "diag": diag,
            "signals": _c22_signals_to_display(entries),
        }
        try:
            payload["ranking"] = _c22_build_check_ranking(sig, entries, frames, need)
        except Exception:
            pass
        _record_eval_history("cycle93b", payload)
        try:
            state[_C93B_SIG_STATE_KEY] = payload
        except Exception:
            pass
        return payload
    except Exception:
        return None


def _c93b_recent_fail(window_utc, state, cool_minutes=0.25):
    """True if this C93B window's evaluation failed within the cooldown."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C93B_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            return False
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        ts = fails.get(key)
        if ts is None:
            return False
        failed_at = _pd.Timestamp(ts)
        now = _pd.Timestamp(_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None))
        return (now - failed_at).total_seconds() < cool_minutes * 60
    except Exception:
        return False


def _c93b_mark_fail(window_utc, state):
    """Record a failed C93B evaluation for this window (starts the cooldown)."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C93B_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            fails = {}
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        fails[key] = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None).isoformat()
        state[_C93B_SIG_FAIL_KEY] = fails
    except Exception:
        pass


def _render_cycle93b_signals_table(st, state):
    """Cycle 93B signals table: backfilled + persisted, exactly 1 entry/check.

    Mirrors the C27 renderer: on EVERY render, computes the
    latest C93B entry window <= now (hours 15/17/18 UTC); if no signals
    are stored for it and H1 data is loaded, the window is evaluated
    IMMEDIATELY (backtest-identical), stored, displayed. The most recent
    stored window stays visible for NO TIME LIMIT after the window time,
    or until a newer window arrives -- whichever is first.
    Returns the payload dict (or None) for the download buttons.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle93b_best import CYCLE93B_CHECK_HOURS as _C93B_CHECK_HOURS
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        payload = state.get(_C93B_SIG_STATE_KEY)
        if not isinstance(payload, dict):
            payload = None

        stored_win = None
        if payload is not None:
            try:
                stored_win = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                stored_win = None

        latest_win = _latest_entry_window_utc(now_utc, hours=_C93B_CHECK_HOURS)
        fresh_this_window = False
        if (latest_win is not None
                and (stored_win is None or stored_win != latest_win
                or _payload_data_failed(payload))
                and not _c93b_recent_fail(latest_win, state)
                and _c22_data_loaded(state)):
            with st.spinner("Evaluating Cycle 93B signals..."):
                new_payload = _evaluate_c93b_window(
                    state, int(latest_win.hour), day=latest_win.normalize())
            if new_payload is not None:
                payload = new_payload
                fresh_this_window = True
                if _payload_data_failed(new_payload):
                    _c93b_mark_fail(latest_win, state)
            else:
                _c93b_mark_fail(latest_win, state)

        st.markdown("### \U0001F3AF Cycle 93B signals")
        win_ts = None
        if payload is not None:
            try:
                win_ts = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                win_ts = None
        if payload is None or win_ts is None:
            st.info("Waiting for the first Cycle 93B entry window -- signals will "
                    "appear here and stay visible until a newer window arrives.")
            try:
                diag = state.get(_C93B_SIG_DIAG_KEY)
            except Exception:
                diag = None
            if isinstance(diag, dict) and diag.get("frames", 0) == 0 and \
                    (diag.get("cache", 0) or diag.get("live", 0) or diag.get("live_errors")):
                errs = diag.get("live_errors") or []
                detail = (f" Provider notes: {'; '.join(errs)}" if errs else "")
                st.warning(
                    f"\u26a0\ufe0f Last Cycle 93B evaluation built 0 price frames "
                    f"(local cache {diag.get('cache', 0)}/{_C22_N_FETCH}, live {diag.get('live', 0)}/{_C22_N_FETCH})."
                    f"{detail} Retrying automatically.")
            return None
        age_min = int((now_utc - win_ts).total_seconds() // 60)
        # UNLIMITED VISIBILITY (user order 2026-10-21): the former
        # 2-hour expiry is removed -- the latest stored window (its
        # check time + entries) stays visible until a newer window
        # replaces it. age_min now only feeds the header age text.
        try:
            mins_ago = max(0, int((now_utc - payload["evaluated_at_utc"]).total_seconds() // 60))
        except Exception:
            mins_ago = 0
        live_tag = " \u00b7 <b style='color:#16a34a;'>LIVE</b>" if fresh_this_window else ""
        st.markdown(
            _window_header_html(payload, win_ts, age_min, mins_ago,
                                "cycle93b", live_tag),
            unsafe_allow_html=True,
        )
        st.caption(f"Check candles ready: {payload.get('n_evaluable', 0)}/{_C22_N_REQ}" + _basis_caption(payload))
        disp = payload.get("signals")
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                _ql_items = [str(_v) for _v in disp["Quick look"].tolist()
                             if str(_v).strip()]
                if _ql_items:
                    st.markdown("### \U0001F4CC ENTRY: "
                                + " \u00b7 ".join(_ql_items))
                    st.write("")
                    st.write("")
            except Exception:
                pass
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                state[_C93B_SIG_STATE_KEY + ":last_entry"] = {
                    "window_mmt": payload.get("window_mmt"),
                    "window_utc": payload.get("window_utc"),
                    "signals": disp,
                }
            except Exception:
                pass
        _ranking = payload.get("ranking")
        _has_ranking = isinstance(_ranking, _pd.DataFrame) and not _ranking.empty
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            n_eval = payload.get("n_evaluable", 20)
            if _payload_data_failed(payload):
                st.error(f"\u26a0\ufe0f Price data incomplete for this window -- only {n_eval}/{_C22_N_REQ} symbols "
                         f"are ready. Check calculation is incomplete. "
                         f"Refreshing automatically; if it persists, check the data connection. {_diag_notes(payload)}")
            elif _has_ranking:
                # User order 2026-10-22 (round 2): bare text must NEVER
                # replace the table -- one status line, then the full
                # ranking of every evaluated symbol below.
                st.info("No Cycle 93B equations fired in this window \u2014 "
                        "every evaluated symbol is ranked in the table below.")
            else:
                _last_entry = state.get(_C93B_SIG_STATE_KEY + ":last_entry")
                if (isinstance(_last_entry, dict)
                        and isinstance(_last_entry.get("signals"), _pd.DataFrame)
                        and not _last_entry["signals"].empty):
                    st.info("No Cycle 93B equations fired in this window \u2014 "
                            "showing the last entry (Window "
                            f"{_last_entry.get('window_mmt', '\u2014')} MMT):")
                    st.dataframe(_last_entry["signals"],
                                 use_container_width=True, hide_index=True)
                else:
                    st.info("No Cycle 93B equations fired in this window.")
        else:
            st.table(_entry_row_colors(disp))
        if _has_ranking:
            st.markdown("**All evaluated symbols \u2014 latest check ranking**")
            st.table(_entry_row_colors(_ranking))
        return payload
    except Exception:
        return state.get(_C93B_SIG_STATE_KEY) if isinstance(state.get(_C93B_SIG_STATE_KEY), dict) else None


def render_cycle93b_download_buttons(st, payload):
    """CSV + Excel downloads for the displayed Cycle 93B signals."""
    try:
        import pandas as _pd
        if not isinstance(payload, dict):
            return
        disp = payload.get("signals")
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            return
        export = disp.copy()
        export["Window MMT"] = payload.get("window_mmt", "")
        try:
            export["Evaluated (UTC)"] = _pd.Timestamp(
                payload.get("evaluated_at_utc")).strftime("%Y-%m-%d %H:%M")
        except Exception:
            export["Evaluated (UTC)"] = ""
        fname_base = f"cycle93b_signals_{payload.get('window_mmt', 'na').replace(':', '')}MMT"
        try:
            csv = export.to_csv(index=False, encoding="utf-8")
        except Exception as exc:
            st.error(f"Cycle 93B CSV could not be prepared: {type(exc).__name__}: {exc}")
            csv = None
        if csv is not None:
            st.download_button(
                label="\U0001F4E5 Download Cycle 93B signals CSV",
                data=csv,
                file_name=f"{fname_base}.csv",
                mime="text/csv",
                key="dl_cycle93b_csv_v1",
            )
        try:
            from io import BytesIO as _Bio
            bio = _Bio()
            with _pd.ExcelWriter(bio, engine="openpyxl") as _xw:
                export.to_excel(_xw, index=False, sheet_name="Cycle93B")
            st.download_button(
                label="\U0001F4E5 Download Cycle 93B signals Excel",
                data=bio.getvalue(),
                file_name=f"{fname_base}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="dl_cycle93b_xlsx_v1",
            )
        except Exception:
            pass
    except Exception:
        return


# Cycle 94 (C94-23, December-only) signals table.
# C94-23 = the C71-04 entry engine FROZEN
# verbatim, plus the FB-pick gate (ATR14
# percentile > 70 & M15 CLV < 0.45 -> veto).
# Promoted by Muse's decision 2026-10-21 (Program 4;
# LCT middle PASS P 94.14% / p5 31.54%). Mirrors the Cycle 94 renderer:
# own session-state keys; the working earlier cycle
# code is NOT refactored.
# ============================================================================
_C94_SIG_STATE_KEY = "cycle94_signals_latest_v1"
_C94_SIG_AGE_KEY = "cycle94_candle_age_txt"
_C94_SIG_DIAG_KEY = "cycle94_signals_diag_v1"
_C94_SIG_FAIL_KEY = "cycle94_signals_fail_v1"


def _evaluate_c94_window(state, hour_utc, day=None):
    """Evaluate the 34 Cycle 94 (C94-23) equations for one entry window.

    Calls core.cycle94_best directly (not the signal router) so the result
    is always the C94 system regardless of the active mode. Exactly 1
    entry per check (top-1 by score). Stores the result in session state
    keyed by window; returns the payload dict or None.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle94_best import evaluate_cycle94_signals, select_cycle94_entries
    from core.cycle94_best import fetch_cycle94_m15_frames as _fetch_c94_m15
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        day = (_pd.Timestamp(day).normalize() if day is not None
               else _pd.Timestamp(now_utc).normalize())
        check_label = day + _pd.Timedelta(hours=int(hour_utc), minutes=30)
        need = [check_label - _pd.Timedelta(hours=1, minutes=30),
                check_label - _pd.Timedelta(minutes=30)]
        frames, latest_ts, diag = _fetch_c22_frames(state, need_candles=need)
        if latest_ts is not None:
            try:
                age_min = (now_utc - latest_ts.to_pydatetime()
                           if hasattr(latest_ts, "to_pydatetime") else now_utc - latest_ts
                           ).total_seconds() / 60.0
                if age_min >= 0:
                    state[_C94_SIG_AGE_KEY] = f"{age_min:.0f}m old"
            except Exception:
                pass
        if not frames:
            try:
                state[_C94_SIG_DIAG_KEY] = dict(diag or {})
            except Exception:
                pass
            return None
        try:
            _require_check_frames(frames, need)
            sig = evaluate_cycle94_signals(frames, check_label,
                                           m15_frames=_fetch_c94_m15(state))
            _require_evaluator_status(sig)
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            sig = _pd.DataFrame()
        try:
            if diag.get("evaluation_error"):
                raise ValueError("evaluation_incomplete")
            entries = select_cycle94_entries(sig, open_symbols=())
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            entries = _pd.DataFrame()
        if not isinstance(entries, _pd.DataFrame):
            entries = _pd.DataFrame()
        try:
            _need_set = set(_pd.Timestamp(c).tz_localize(None) for c in need)
            n_evaluable = sum(1 for f in frames.values()
                              if f is not None and _need_set.issubset(set(f.index)))
        except Exception:
            n_evaluable = 0
        if n_evaluable < len(_CYCLE22_REQUIRED_SYMBOLS) or diag.get("evaluation_error"):
            entries = _pd.DataFrame()
            if "disp" in locals():
                disp = _pd.DataFrame()
        payload = {
            "window_utc": day + _pd.Timedelta(hours=int(hour_utc)),
            "window_mmt": _c22_window_mmt_label(hour_utc),
            "evaluated_at_utc": now_utc,
            "n_symbols": len(frames),
            "n_evaluable": n_evaluable,
            "diag": diag,
            "signals": _c22_signals_to_display(entries),
        }
        try:
            payload["ranking"] = _c22_build_check_ranking(sig, entries, frames, need)
        except Exception:
            pass
        _record_eval_history("cycle94", payload)
        try:
            state[_C94_SIG_STATE_KEY] = payload
        except Exception:
            pass
        return payload
    except Exception:
        return None


def _c94_recent_fail(window_utc, state, cool_minutes=0.25):
    """True if this C94 window's evaluation failed within the cooldown."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C94_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            return False
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        ts = fails.get(key)
        if ts is None:
            return False
        failed_at = _pd.Timestamp(ts)
        now = _pd.Timestamp(_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None))
        return (now - failed_at).total_seconds() < cool_minutes * 60
    except Exception:
        return False


def _c94_mark_fail(window_utc, state):
    """Record a failed C94 evaluation for this window (starts the cooldown)."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C94_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            fails = {}
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        fails[key] = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None).isoformat()
        state[_C94_SIG_FAIL_KEY] = fails
    except Exception:
        pass


def _render_cycle94_signals_table(st, state):
    """Cycle 94 signals table: backfilled + persisted, exactly 1 entry/check.

    Mirrors the C27 renderer: on EVERY render, computes the
    latest C94 entry window <= now (hours 15/17/18 UTC); if no signals
    are stored for it and H1 data is loaded, the window is evaluated
    IMMEDIATELY (backtest-identical), stored, displayed. The most recent
    stored window stays visible for NO TIME LIMIT after the window time,
    or until a newer window arrives -- whichever is first.
    Returns the payload dict (or None) for the download buttons.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle94_best import CYCLE94_CHECK_HOURS as _C94_CHECK_HOURS
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        payload = state.get(_C94_SIG_STATE_KEY)
        if not isinstance(payload, dict):
            payload = None

        stored_win = None
        if payload is not None:
            try:
                stored_win = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                stored_win = None

        latest_win = _latest_entry_window_utc(now_utc, hours=_C94_CHECK_HOURS)
        fresh_this_window = False
        if (latest_win is not None
                and (stored_win is None or stored_win != latest_win
                or _payload_data_failed(payload))
                and not _c94_recent_fail(latest_win, state)
                and _c22_data_loaded(state)):
            with st.spinner("Evaluating Cycle 94 signals..."):
                new_payload = _evaluate_c94_window(
                    state, int(latest_win.hour), day=latest_win.normalize())
            if new_payload is not None:
                payload = new_payload
                fresh_this_window = True
                if _payload_data_failed(new_payload):
                    _c94_mark_fail(latest_win, state)
            else:
                _c94_mark_fail(latest_win, state)

        st.markdown("### \U0001F3AF Cycle 94 signals")
        win_ts = None
        if payload is not None:
            try:
                win_ts = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                win_ts = None
        if payload is None or win_ts is None:
            st.info("Waiting for the first Cycle 94 entry window -- signals will "
                    "appear here and stay visible until a newer window arrives.")
            try:
                diag = state.get(_C94_SIG_DIAG_KEY)
            except Exception:
                diag = None
            if isinstance(diag, dict) and diag.get("frames", 0) == 0 and \
                    (diag.get("cache", 0) or diag.get("live", 0) or diag.get("live_errors")):
                errs = diag.get("live_errors") or []
                detail = (f" Provider notes: {'; '.join(errs)}" if errs else "")
                st.warning(
                    f"\u26a0\ufe0f Last Cycle 94 evaluation built 0 price frames "
                    f"(local cache {diag.get('cache', 0)}/{_C22_N_FETCH}, live {diag.get('live', 0)}/{_C22_N_FETCH})."
                    f"{detail} Retrying automatically.")
            return None
        age_min = int((now_utc - win_ts).total_seconds() // 60)
        # UNLIMITED VISIBILITY (user order 2026-10-21): the former
        # 2-hour expiry is removed -- the latest stored window (its
        # check time + entries) stays visible until a newer window
        # replaces it. age_min now only feeds the header age text.
        try:
            mins_ago = max(0, int((now_utc - payload["evaluated_at_utc"]).total_seconds() // 60))
        except Exception:
            mins_ago = 0
        live_tag = " \u00b7 <b style='color:#16a34a;'>LIVE</b>" if fresh_this_window else ""
        st.markdown(
            _window_header_html(payload, win_ts, age_min, mins_ago,
                                "cycle94", live_tag),
            unsafe_allow_html=True,
        )
        st.caption(f"Check candles ready: {payload.get('n_evaluable', 0)}/{_C22_N_REQ}" + _basis_caption(payload))
        disp = payload.get("signals")
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                _ql_items = [str(_v) for _v in disp["Quick look"].tolist()
                             if str(_v).strip()]
                if _ql_items:
                    st.markdown("### \U0001F4CC ENTRY: "
                                + " \u00b7 ".join(_ql_items))
                    st.write("")
                    st.write("")
            except Exception:
                pass
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                state[_C94_SIG_STATE_KEY + ":last_entry"] = {
                    "window_mmt": payload.get("window_mmt"),
                    "window_utc": payload.get("window_utc"),
                    "signals": disp,
                }
            except Exception:
                pass
        _ranking = payload.get("ranking")
        _has_ranking = isinstance(_ranking, _pd.DataFrame) and not _ranking.empty
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            n_eval = payload.get("n_evaluable", 20)
            if _payload_data_failed(payload):
                st.error(f"\u26a0\ufe0f Price data incomplete for this window -- only {n_eval}/{_C22_N_REQ} symbols "
                         f"are ready. Check calculation is incomplete. "
                         f"Refreshing automatically; if it persists, check the data connection. {_diag_notes(payload)}")
            elif _has_ranking:
                # User order 2026-10-22 (round 2): bare text must NEVER
                # replace the table -- one status line, then the full
                # ranking of every evaluated symbol below.
                st.info("No Cycle 94 equations fired in this window \u2014 "
                        "every evaluated symbol is ranked in the table below.")
            else:
                _last_entry = state.get(_C94_SIG_STATE_KEY + ":last_entry")
                if (isinstance(_last_entry, dict)
                        and isinstance(_last_entry.get("signals"), _pd.DataFrame)
                        and not _last_entry["signals"].empty):
                    st.info("No Cycle 94 equations fired in this window \u2014 "
                            "showing the last entry (Window "
                            f"{_last_entry.get('window_mmt', '\u2014')} MMT):")
                    st.dataframe(_last_entry["signals"],
                                 use_container_width=True, hide_index=True)
                else:
                    st.info("No Cycle 94 equations fired in this window.")
        else:
            st.table(_entry_row_colors(disp))
        if _has_ranking:
            st.markdown("**All evaluated symbols \u2014 latest check ranking**")
            st.table(_entry_row_colors(_ranking))
        return payload
    except Exception:
        return state.get(_C94_SIG_STATE_KEY) if isinstance(state.get(_C94_SIG_STATE_KEY), dict) else None


def render_cycle94_download_buttons(st, payload):
    """CSV + Excel downloads for the displayed Cycle 94 signals."""
    try:
        import pandas as _pd
        if not isinstance(payload, dict):
            return
        disp = payload.get("signals")
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            return
        export = disp.copy()
        export["Window MMT"] = payload.get("window_mmt", "")
        try:
            export["Evaluated (UTC)"] = _pd.Timestamp(
                payload.get("evaluated_at_utc")).strftime("%Y-%m-%d %H:%M")
        except Exception:
            export["Evaluated (UTC)"] = ""
        fname_base = f"cycle94_signals_{payload.get('window_mmt', 'na').replace(':', '')}MMT"
        try:
            csv = export.to_csv(index=False, encoding="utf-8")
        except Exception as exc:
            st.error(f"Cycle 94 CSV could not be prepared: {type(exc).__name__}: {exc}")
            csv = None
        if csv is not None:
            st.download_button(
                label="\U0001F4E5 Download Cycle 94 signals CSV",
                data=csv,
                file_name=f"{fname_base}.csv",
                mime="text/csv",
                key="dl_cycle94_csv_v1",
            )
        try:
            from io import BytesIO as _Bio
            bio = _Bio()
            with _pd.ExcelWriter(bio, engine="openpyxl") as _xw:
                export.to_excel(_xw, index=False, sheet_name="Cycle94")
            st.download_button(
                label="\U0001F4E5 Download Cycle 94 signals Excel",
                data=bio.getvalue(),
                file_name=f"{fname_base}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="dl_cycle94_xlsx_v1",
            )
        except Exception:
            pass
    except Exception:
        return


# Cycle 274 (C274, December SECOND-BEST) signals table.
# C274 = the C94-23 walk VERBATIM (FB gate included),
# kept only where the BRIEF18 depth-10 confirmation
# stack passes. Discovery n31 / leftover 100.00; audit
# n5 / 100.00. Integrated 2026-10-25 under the user's
# waiver of the chain-floor and DSR terms. December's
# best/default system remains Cycle 94 (C94-23); this
# panel is the selectable second-best alternative only.
# ============================================================================
_C274_SIG_STATE_KEY = "cycle274_signals_latest_v1"
_C274_SIG_AGE_KEY = "cycle274_candle_age_txt"
_C274_SIG_DIAG_KEY = "cycle274_signals_diag_v1"
_C274_SIG_FAIL_KEY = "cycle274_signals_fail_v1"


def _evaluate_c274_window(state, hour_utc, day=None):
    """Evaluate the 34 Cycle 274 (C274) equations for one entry window.

    Calls core.cycle274_best directly (not the signal router) so the result
    is always the C274 system regardless of the active mode. Exactly 1
    entry per check (top-1 by score). Stores the result in session state
    keyed by window; returns the payload dict or None.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle274_best import evaluate_cycle274_signals, select_cycle274_entries
    from core.cycle274_best import fetch_cycle274_m15_frames as _fetch_c274_m15
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        day = (_pd.Timestamp(day).normalize() if day is not None
               else _pd.Timestamp(now_utc).normalize())
        check_label = day + _pd.Timedelta(hours=int(hour_utc), minutes=30)
        need = [check_label - _pd.Timedelta(hours=1, minutes=30),
                check_label - _pd.Timedelta(minutes=30)]
        frames, latest_ts, diag = _fetch_c22_frames(state, need_candles=need)
        if latest_ts is not None:
            try:
                age_min = (now_utc - latest_ts.to_pydatetime()
                           if hasattr(latest_ts, "to_pydatetime") else now_utc - latest_ts
                           ).total_seconds() / 60.0
                if age_min >= 0:
                    state[_C274_SIG_AGE_KEY] = f"{age_min:.0f}m old"
            except Exception:
                pass
        if not frames:
            try:
                state[_C274_SIG_DIAG_KEY] = dict(diag or {})
            except Exception:
                pass
            return None
        try:
            _require_check_frames(frames, need)
            sig = evaluate_cycle274_signals(frames, check_label,
                                           m15_frames=_fetch_c274_m15(state))
            _require_evaluator_status(sig)
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            sig = _pd.DataFrame()
        try:
            if diag.get("evaluation_error"):
                raise ValueError("evaluation_incomplete")
            entries = select_cycle274_entries(sig, open_symbols=())
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            entries = _pd.DataFrame()
        if not isinstance(entries, _pd.DataFrame):
            entries = _pd.DataFrame()
        try:
            _need_set = set(_pd.Timestamp(c).tz_localize(None) for c in need)
            n_evaluable = sum(1 for f in frames.values()
                              if f is not None and _need_set.issubset(set(f.index)))
        except Exception:
            n_evaluable = 0
        if n_evaluable < len(_CYCLE22_REQUIRED_SYMBOLS) or diag.get("evaluation_error"):
            entries = _pd.DataFrame()
            if "disp" in locals():
                disp = _pd.DataFrame()
        payload = {
            "window_utc": day + _pd.Timedelta(hours=int(hour_utc)),
            "window_mmt": _c22_window_mmt_label(hour_utc),
            "evaluated_at_utc": now_utc,
            "n_symbols": len(frames),
            "n_evaluable": n_evaluable,
            "diag": diag,
            "signals": _c22_signals_to_display(entries),
        }
        try:
            payload["ranking"] = _c22_build_check_ranking(sig, entries, frames, need)
        except Exception:
            pass
        _record_eval_history("cycle274", payload)
        try:
            state[_C274_SIG_STATE_KEY] = payload
        except Exception:
            pass
        return payload
    except Exception:
        return None


def _c274_recent_fail(window_utc, state, cool_minutes=0.25):
    """True if this C274 window's evaluation failed within the cooldown."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C274_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            return False
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        ts = fails.get(key)
        if ts is None:
            return False
        failed_at = _pd.Timestamp(ts)
        now = _pd.Timestamp(_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None))
        return (now - failed_at).total_seconds() < cool_minutes * 60
    except Exception:
        return False


def _c274_mark_fail(window_utc, state):
    """Record a failed C274 evaluation for this window (starts the cooldown)."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C274_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            fails = {}
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        fails[key] = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None).isoformat()
        state[_C274_SIG_FAIL_KEY] = fails
    except Exception:
        pass


def _render_cycle274_signals_table(st, state):
    """Cycle 274 signals table: backfilled + persisted, exactly 1 entry/check.

    Mirrors the C27 renderer: on EVERY render, computes the
    latest C274 entry window <= now (hours 15/17/18 UTC); if no signals
    are stored for it and H1 data is loaded, the window is evaluated
    IMMEDIATELY (backtest-identical), stored, displayed. The most recent
    stored window stays visible for NO TIME LIMIT after the window time,
    or until a newer window arrives -- whichever is first.
    Returns the payload dict (or None) for the download buttons.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle274_best import CYCLE274_CHECK_HOURS as _C274_CHECK_HOURS
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        payload = state.get(_C274_SIG_STATE_KEY)
        if not isinstance(payload, dict):
            payload = None

        stored_win = None
        if payload is not None:
            try:
                stored_win = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                stored_win = None

        latest_win = _latest_entry_window_utc(now_utc, hours=_C274_CHECK_HOURS)
        fresh_this_window = False
        if (latest_win is not None
                and (stored_win is None or stored_win != latest_win
                or _payload_data_failed(payload))
                and not _c274_recent_fail(latest_win, state)
                and _c22_data_loaded(state)):
            with st.spinner("Evaluating Cycle 274 signals..."):
                new_payload = _evaluate_c274_window(
                    state, int(latest_win.hour), day=latest_win.normalize())
            if new_payload is not None:
                payload = new_payload
                fresh_this_window = True
                if _payload_data_failed(new_payload):
                    _c274_mark_fail(latest_win, state)
            else:
                _c274_mark_fail(latest_win, state)

        st.markdown("### \U0001F3AF Cycle 274 signals \u2014 December SECOND-BEST system")
        win_ts = None
        if payload is not None:
            try:
                win_ts = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                win_ts = None
        if payload is None or win_ts is None:
            st.info("Waiting for the first Cycle 274 entry window -- signals will "
                    "appear here and stay visible until a newer window arrives.")
            try:
                diag = state.get(_C274_SIG_DIAG_KEY)
            except Exception:
                diag = None
            if isinstance(diag, dict) and diag.get("frames", 0) == 0 and \
                    (diag.get("cache", 0) or diag.get("live", 0) or diag.get("live_errors")):
                errs = diag.get("live_errors") or []
                detail = (f" Provider notes: {'; '.join(errs)}" if errs else "")
                st.warning(
                    f"\u26a0\ufe0f Last Cycle 274 evaluation built 0 price frames "
                    f"(local cache {diag.get('cache', 0)}/{_C22_N_FETCH}, live {diag.get('live', 0)}/{_C22_N_FETCH})."
                    f"{detail} Retrying automatically.")
            return None
        age_min = int((now_utc - win_ts).total_seconds() // 60)
        # UNLIMITED VISIBILITY (user order 2026-10-21): the former
        # 2-hour expiry is removed -- the latest stored window (its
        # check time + entries) stays visible until a newer window
        # replaces it. age_min now only feeds the header age text.
        try:
            mins_ago = max(0, int((now_utc - payload["evaluated_at_utc"]).total_seconds() // 60))
        except Exception:
            mins_ago = 0
        live_tag = " \u00b7 <b style='color:#16a34a;'>LIVE</b>" if fresh_this_window else ""
        st.markdown(
            _window_header_html(payload, win_ts, age_min, mins_ago,
                                "cycle274", live_tag),
            unsafe_allow_html=True,
        )
        st.caption(f"Check candles ready: {payload.get('n_evaluable', 0)}/{_C22_N_REQ}" + _basis_caption(payload))
        disp = payload.get("signals")
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                _ql_items = [str(_v) for _v in disp["Quick look"].tolist()
                             if str(_v).strip()]
                if _ql_items:
                    st.markdown("### \U0001F4CC ENTRY: "
                                + " \u00b7 ".join(_ql_items))
                    st.write("")
                    st.write("")
            except Exception:
                pass
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                state[_C274_SIG_STATE_KEY + ":last_entry"] = {
                    "window_mmt": payload.get("window_mmt"),
                    "window_utc": payload.get("window_utc"),
                    "signals": disp,
                }
            except Exception:
                pass
        _ranking = payload.get("ranking")
        _has_ranking = isinstance(_ranking, _pd.DataFrame) and not _ranking.empty
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            n_eval = payload.get("n_evaluable", 20)
            if _payload_data_failed(payload):
                st.error(f"\u26a0\ufe0f Price data incomplete for this window -- only {n_eval}/{_C22_N_REQ} symbols "
                         f"are ready. Check calculation is incomplete. "
                         f"Refreshing automatically; if it persists, check the data connection. {_diag_notes(payload)}")
            elif _has_ranking:
                # User order 2026-10-22 (round 2): bare text must NEVER
                # replace the table -- one status line, then the full
                # ranking of every evaluated symbol below.
                st.info("No Cycle 274 equations fired in this window \u2014 "
                        "every evaluated symbol is ranked in the table below.")
            else:
                _last_entry = state.get(_C274_SIG_STATE_KEY + ":last_entry")
                if (isinstance(_last_entry, dict)
                        and isinstance(_last_entry.get("signals"), _pd.DataFrame)
                        and not _last_entry["signals"].empty):
                    st.info("No Cycle 274 equations fired in this window \u2014 "
                            "showing the last entry (Window "
                            f"{_last_entry.get('window_mmt', '\u2014')} MMT):")
                    st.dataframe(_last_entry["signals"],
                                 use_container_width=True, hide_index=True)
                else:
                    st.info("No Cycle 274 equations fired in this window.")
        else:
            st.table(_entry_row_colors(disp))
        if _has_ranking:
            st.markdown("**All evaluated symbols \u2014 latest check ranking**")
            st.table(_entry_row_colors(_ranking))
        return payload
    except Exception:
        return state.get(_C274_SIG_STATE_KEY) if isinstance(state.get(_C274_SIG_STATE_KEY), dict) else None


def render_cycle274_download_buttons(st, payload):
    """CSV + Excel downloads for the displayed Cycle 274 signals."""
    try:
        import pandas as _pd
        if not isinstance(payload, dict):
            return
        disp = payload.get("signals")
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            return
        export = disp.copy()
        export["Window MMT"] = payload.get("window_mmt", "")
        try:
            export["Evaluated (UTC)"] = _pd.Timestamp(
                payload.get("evaluated_at_utc")).strftime("%Y-%m-%d %H:%M")
        except Exception:
            export["Evaluated (UTC)"] = ""
        fname_base = f"cycle274_signals_{payload.get('window_mmt', 'na').replace(':', '')}MMT"
        try:
            csv = export.to_csv(index=False, encoding="utf-8")
        except Exception as exc:
            st.error(f"Cycle 274 CSV could not be prepared: {type(exc).__name__}: {exc}")
            csv = None
        if csv is not None:
            st.download_button(
                label="\U0001F4E5 Download Cycle 274 signals CSV",
                data=csv,
                file_name=f"{fname_base}.csv",
                mime="text/csv",
                key="dl_cycle274_csv_v1",
            )
        try:
            from io import BytesIO as _Bio
            bio = _Bio()
            with _pd.ExcelWriter(bio, engine="openpyxl") as _xw:
                export.to_excel(_xw, index=False, sheet_name="Cycle274")
            st.download_button(
                label="\U0001F4E5 Download Cycle 274 signals Excel",
                data=bio.getvalue(),
                file_name=f"{fname_base}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="dl_cycle274_xlsx_v1",
            )
        except Exception:
            pass
    except Exception:
        return


# Cycle 94B (BRIEF21 C20a IMPROVED, December BEST) signals table.
# Priority: 1st = this system (C94-23 + C06 vol veto + C16
# re-entry via the walk ledger); 2nd (only when 1st is silent
# at a check) = old Cycle 94 (C94-23) via the COMBINED panel.
# Cycle 274 stays selectable standalone. Validated BRIEF21:
# DISC n650 net +4479.75 leftover 66.20; AUDIT n157 net
# +1135.57 leftover 75.39; app replay EXACT 2026-10-26.
# ============================================================================
_C94B_SIG_STATE_KEY = "cycle94b_signals_latest_v1"
_C94B_SIG_AGE_KEY = "cycle94b_candle_age_txt"
_C94B_SIG_DIAG_KEY = "cycle94b_signals_diag_v1"
_C94B_SIG_FAIL_KEY = "cycle94b_signals_fail_v1"


def _evaluate_c94b_window(state, hour_utc, day=None):
    """Evaluate the 34 Cycle 94B (C20a) equations for one entry window.

    Calls core.cycle94b_best directly (not the signal router) so the result
    is always the C94B system regardless of the active mode. Exactly 1
    entry per check (top-1 by score). Stores the result in session state
    keyed by window; returns the payload dict or None.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle94d_best import evaluate_cycle94d_signals as evaluate_cycle94b_signals
    from core.cycle94d_best import panel_entries
    from core.cycle94d_best import fetch_cycle94d_m15_frames as _fetch_c94b_m15
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        day = (_pd.Timestamp(day).normalize() if day is not None
               else _pd.Timestamp(now_utc).normalize())
        check_label = day + _pd.Timedelta(hours=int(hour_utc), minutes=30)
        need = [check_label - _pd.Timedelta(hours=1, minutes=30),
                check_label - _pd.Timedelta(minutes=30)]
        frames, latest_ts, diag = _fetch_c22_frames(state, need_candles=need)
        if latest_ts is not None:
            try:
                age_min = (now_utc - latest_ts.to_pydatetime()
                           if hasattr(latest_ts, "to_pydatetime") else now_utc - latest_ts
                           ).total_seconds() / 60.0
                if age_min >= 0:
                    state[_C94B_SIG_AGE_KEY] = f"{age_min:.0f}m old"
            except Exception:
                pass
        if not frames:
            try:
                state[_C94B_SIG_DIAG_KEY] = dict(diag or {})
            except Exception:
                pass
            return None
        try:
            _require_check_frames(frames, need)
            sig = evaluate_cycle94b_signals(frames, check_label,
                                           m15_frames=_fetch_c94b_m15(state))
            _require_evaluator_status(sig)
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            sig = _pd.DataFrame()
        try:
            if diag.get("evaluation_error"):
                raise ValueError("evaluation_incomplete")
            entries = panel_entries(frames, check_label,
                                    m15_frames=_fetch_c94b_m15(state),
                                    open_symbols=())
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            entries = _pd.DataFrame()
        if not isinstance(entries, _pd.DataFrame):
            entries = _pd.DataFrame()
        try:
            _need_set = set(_pd.Timestamp(c).tz_localize(None) for c in need)
            n_evaluable = sum(1 for f in frames.values()
                              if f is not None and _need_set.issubset(set(f.index)))
        except Exception:
            n_evaluable = 0
        if n_evaluable < len(_CYCLE22_REQUIRED_SYMBOLS) or diag.get("evaluation_error"):
            entries = _pd.DataFrame()
            if "disp" in locals():
                disp = _pd.DataFrame()
        payload = {
            "window_utc": day + _pd.Timedelta(hours=int(hour_utc)),
            "window_mmt": _c22_window_mmt_label(hour_utc),
            "evaluated_at_utc": now_utc,
            "n_symbols": len(frames),
            "n_evaluable": n_evaluable,
            "diag": diag,
            "signals": _c22_signals_to_display(entries),
        }
        try:
            payload["ranking"] = _c22_build_check_ranking(sig, entries, frames, need)
        except Exception:
            pass
        _record_eval_history("cycle94b", payload)
        try:
            state[_C94B_SIG_STATE_KEY] = payload
        except Exception:
            pass
        return payload
    except Exception:
        return None


def _c94b_recent_fail(window_utc, state, cool_minutes=0.25):
    """True if this C94B window's evaluation failed within the cooldown."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C94B_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            return False
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        ts = fails.get(key)
        if ts is None:
            return False
        failed_at = _pd.Timestamp(ts)
        now = _pd.Timestamp(_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None))
        return (now - failed_at).total_seconds() < cool_minutes * 60
    except Exception:
        return False


def _c94b_mark_fail(window_utc, state):
    """Record a failed C94B evaluation for this window (starts the cooldown)."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C94B_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            fails = {}
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        fails[key] = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None).isoformat()
        state[_C94B_SIG_FAIL_KEY] = fails
    except Exception:
        pass


def _render_cycle94b_signals_table(st, state):
    """Cycle 94C signals table: backfilled + persisted, exactly 1 entry/check.

    Mirrors the C27 renderer: on EVERY render, computes the
    latest C94B entry window <= now (hours 15/17/18 UTC); if no signals
    are stored for it and H1 data is loaded, the window is evaluated
    IMMEDIATELY (backtest-identical), stored, displayed. The most recent
    stored window stays visible for NO TIME LIMIT after the window time,
    or until a newer window arrives -- whichever is first.
    Returns the payload dict (or None) for the download buttons.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle94c_best import CYCLE94C_CHECK_HOURS as _C94B_CHECK_HOURS
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        payload = state.get(_C94B_SIG_STATE_KEY)
        if not isinstance(payload, dict):
            payload = None

        stored_win = None
        if payload is not None:
            try:
                stored_win = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                stored_win = None

        latest_win = _latest_entry_window_utc(now_utc, hours=_C94B_CHECK_HOURS)
        fresh_this_window = False
        if (latest_win is not None
                and (stored_win is None or stored_win != latest_win
                or _payload_data_failed(payload))
                and not _c94b_recent_fail(latest_win, state)
                and _c22_data_loaded(state)):
            with st.spinner("Evaluating Cycle 94C signals..."):
                new_payload = _evaluate_c94b_window(
                    state, int(latest_win.hour), day=latest_win.normalize())
            if new_payload is not None:
                payload = new_payload
                fresh_this_window = True
                if _payload_data_failed(new_payload):
                    _c94b_mark_fail(latest_win, state)
            else:
                _c94b_mark_fail(latest_win, state)

        st.markdown("### \U0001F3AF Cycle 94C signals")
        win_ts = None
        if payload is not None:
            try:
                win_ts = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                win_ts = None
        if payload is None or win_ts is None:
            st.info("Waiting for the first Cycle 94B entry window -- signals will "
                    "appear here and stay visible until a newer window arrives.")
            try:
                diag = state.get(_C94B_SIG_DIAG_KEY)
            except Exception:
                diag = None
            if isinstance(diag, dict) and diag.get("frames", 0) == 0 and \
                    (diag.get("cache", 0) or diag.get("live", 0) or diag.get("live_errors")):
                errs = diag.get("live_errors") or []
                detail = (f" Provider notes: {'; '.join(errs)}" if errs else "")
                st.warning(
                    f"\u26a0\ufe0f Last Cycle 94C evaluation built 0 price frames "
                    f"(local cache {diag.get('cache', 0)}/{_C22_N_FETCH}, live {diag.get('live', 0)}/{_C22_N_FETCH})."
                    f"{detail} Retrying automatically.")
            return None
        age_min = int((now_utc - win_ts).total_seconds() // 60)
        # UNLIMITED VISIBILITY (user order 2026-10-21): the former
        # 2-hour expiry is removed -- the latest stored window (its
        # check time + entries) stays visible until a newer window
        # replaces it. age_min now only feeds the header age text.
        try:
            mins_ago = max(0, int((now_utc - payload["evaluated_at_utc"]).total_seconds() // 60))
        except Exception:
            mins_ago = 0
        live_tag = " \u00b7 <b style='color:#16a34a;'>LIVE</b>" if fresh_this_window else ""
        st.markdown(
            _window_header_html(payload, win_ts, age_min, mins_ago,
                                "cycle94b", live_tag),
            unsafe_allow_html=True,
        )
        st.caption(f"Check candles ready: {payload.get('n_evaluable', 0)}/{_C22_N_REQ}" + _basis_caption(payload))
        disp = payload.get("signals")
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                _ql_items = [str(_v) for _v in disp["Quick look"].tolist()
                             if str(_v).strip()]
                if _ql_items:
                    st.markdown("### \U0001F4CC ENTRY: "
                                + " \u00b7 ".join(_ql_items))
                    st.write("")
                    st.write("")
            except Exception:
                pass
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                state[_C94B_SIG_STATE_KEY + ":last_entry"] = {
                    "window_mmt": payload.get("window_mmt"),
                    "window_utc": payload.get("window_utc"),
                    "signals": disp,
                }
            except Exception:
                pass
        _ranking = payload.get("ranking")
        _has_ranking = isinstance(_ranking, _pd.DataFrame) and not _ranking.empty
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            n_eval = payload.get("n_evaluable", 20)
            if _payload_data_failed(payload):
                st.error(f"\u26a0\ufe0f Price data incomplete for this window -- only {n_eval}/{_C22_N_REQ} symbols "
                         f"are ready. Check calculation is incomplete. "
                         f"Refreshing automatically; if it persists, check the data connection. {_diag_notes(payload)}")
            elif _has_ranking:
                # User order 2026-10-22 (round 2): bare text must NEVER
                # replace the table -- one status line, then the full
                # ranking of every evaluated symbol below.
                st.info("No Cycle 94C equations fired in this window \u2014 "
                        "every evaluated symbol is ranked in the table below.")
            else:
                _last_entry = state.get(_C94B_SIG_STATE_KEY + ":last_entry")
                if (isinstance(_last_entry, dict)
                        and isinstance(_last_entry.get("signals"), _pd.DataFrame)
                        and not _last_entry["signals"].empty):
                    st.info("No Cycle 94C equations fired in this window \u2014 "
                            "showing the last entry (Window "
                            f"{_last_entry.get('window_mmt', '\u2014')} MMT):")
                    st.dataframe(_last_entry["signals"],
                                 use_container_width=True, hide_index=True)
                else:
                    st.info("No Cycle 94C equations fired in this window.")
        else:
            st.table(_entry_row_colors(disp))
        if _has_ranking:
            st.markdown("**All evaluated symbols \u2014 latest check ranking**")
            st.table(_entry_row_colors(_ranking))
        return payload
    except Exception:
        return state.get(_C94B_SIG_STATE_KEY) if isinstance(state.get(_C94B_SIG_STATE_KEY), dict) else None


def render_cycle94b_download_buttons(st, payload):
    """CSV + Excel downloads for the displayed Cycle 94C signals."""
    try:
        import pandas as _pd
        if not isinstance(payload, dict):
            return
        disp = payload.get("signals")
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            return
        export = disp.copy()
        export["Window MMT"] = payload.get("window_mmt", "")
        try:
            export["Evaluated (UTC)"] = _pd.Timestamp(
                payload.get("evaluated_at_utc")).strftime("%Y-%m-%d %H:%M")
        except Exception:
            export["Evaluated (UTC)"] = ""
        fname_base = f"cycle94b_signals_{payload.get('window_mmt', 'na').replace(':', '')}MMT"
        try:
            csv = export.to_csv(index=False, encoding="utf-8")
        except Exception as exc:
            st.error(f"Cycle 94C CSV could not be prepared: {type(exc).__name__}: {exc}")
            csv = None
        if csv is not None:
            st.download_button(
                label="\U0001F4E5 Download Cycle 94C signals CSV",
                data=csv,
                file_name=f"{fname_base}.csv",
                mime="text/csv",
                key="dl_cycle94b_csv_v1",
            )
        try:
            from io import BytesIO as _Bio
            bio = _Bio()
            with _pd.ExcelWriter(bio, engine="openpyxl") as _xw:
                export.to_excel(_xw, index=False, sheet_name="Cycle94B")
            st.download_button(
                label="\U0001F4E5 Download Cycle 94C signals Excel",
                data=bio.getvalue(),
                file_name=f"{fname_base}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="dl_cycle94b_xlsx_v1",
            )
        except Exception:
            pass
    except Exception:
        return


# Cycle 274 (C274, December SECOND-BEST) signals table.
# C274 = the C20a walk VERBATIM (FB gate included),
# kept only where the BRIEF18 depth-10 confirmation
# stack passes. Discovery n31 / leftover 100.00; audit
# n5 / 100.00. Integrated 2026-10-25 under the user's
# waiver of the chain-floor and DSR terms. December's
# best/default system remains Cycle 94B (C20a); this
# panel is the selectable second-best alternative only.
# ============================================================================
_C274_SIG_STATE_KEY = "cycle274_signals_latest_v1"
_C274_SIG_AGE_KEY = "cycle274_candle_age_txt"
_C274_SIG_DIAG_KEY = "cycle274_signals_diag_v1"
_C274_SIG_FAIL_KEY = "cycle274_signals_fail_v1"


def _evaluate_c274_window(state, hour_utc, day=None):
    """Evaluate the 34 Cycle 274 (C274) equations for one entry window.

    Calls core.cycle274_best directly (not the signal router) so the result
    is always the C274 system regardless of the active mode. Exactly 1
    entry per check (top-1 by score). Stores the result in session state
    keyed by window; returns the payload dict or None.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle274_best import evaluate_cycle274_signals, select_cycle274_entries
    from core.cycle274_best import fetch_cycle274_m15_frames as _fetch_c274_m15
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        day = (_pd.Timestamp(day).normalize() if day is not None
               else _pd.Timestamp(now_utc).normalize())
        check_label = day + _pd.Timedelta(hours=int(hour_utc), minutes=30)
        need = [check_label - _pd.Timedelta(hours=1, minutes=30),
                check_label - _pd.Timedelta(minutes=30)]
        frames, latest_ts, diag = _fetch_c22_frames(state, need_candles=need)
        if latest_ts is not None:
            try:
                age_min = (now_utc - latest_ts.to_pydatetime()
                           if hasattr(latest_ts, "to_pydatetime") else now_utc - latest_ts
                           ).total_seconds() / 60.0
                if age_min >= 0:
                    state[_C274_SIG_AGE_KEY] = f"{age_min:.0f}m old"
            except Exception:
                pass
        if not frames:
            try:
                state[_C274_SIG_DIAG_KEY] = dict(diag or {})
            except Exception:
                pass
            return None
        try:
            _require_check_frames(frames, need)
            sig = evaluate_cycle274_signals(frames, check_label,
                                           m15_frames=_fetch_c274_m15(state))
            _require_evaluator_status(sig)
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            sig = _pd.DataFrame()
        try:
            if diag.get("evaluation_error"):
                raise ValueError("evaluation_incomplete")
            entries = select_cycle274_entries(sig, open_symbols=())
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            entries = _pd.DataFrame()
        if not isinstance(entries, _pd.DataFrame):
            entries = _pd.DataFrame()
        try:
            _need_set = set(_pd.Timestamp(c).tz_localize(None) for c in need)
            n_evaluable = sum(1 for f in frames.values()
                              if f is not None and _need_set.issubset(set(f.index)))
        except Exception:
            n_evaluable = 0
        if n_evaluable < len(_CYCLE22_REQUIRED_SYMBOLS) or diag.get("evaluation_error"):
            entries = _pd.DataFrame()
            if "disp" in locals():
                disp = _pd.DataFrame()
        payload = {
            "window_utc": day + _pd.Timedelta(hours=int(hour_utc)),
            "window_mmt": _c22_window_mmt_label(hour_utc),
            "evaluated_at_utc": now_utc,
            "n_symbols": len(frames),
            "n_evaluable": n_evaluable,
            "diag": diag,
            "signals": _c22_signals_to_display(entries),
        }
        try:
            payload["ranking"] = _c22_build_check_ranking(sig, entries, frames, need)
        except Exception:
            pass
        _record_eval_history("cycle274", payload)
        try:
            state[_C274_SIG_STATE_KEY] = payload
        except Exception:
            pass
        return payload
    except Exception:
        return None


def _c274_recent_fail(window_utc, state, cool_minutes=0.25):
    """True if this C274 window's evaluation failed within the cooldown."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C274_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            return False
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        ts = fails.get(key)
        if ts is None:
            return False
        failed_at = _pd.Timestamp(ts)
        now = _pd.Timestamp(_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None))
        return (now - failed_at).total_seconds() < cool_minutes * 60
    except Exception:
        return False


def _c274_mark_fail(window_utc, state):
    """Record a failed C274 evaluation for this window (starts the cooldown)."""
    import datetime as _dt
    import pandas as _pd
    try:
        fails = state.get(_C274_SIG_FAIL_KEY)
        if not isinstance(fails, dict):
            fails = {}
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        fails[key] = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None).isoformat()
        state[_C274_SIG_FAIL_KEY] = fails
    except Exception:
        pass


def _render_cycle274_signals_table(st, state):
    """Cycle 274 signals table: backfilled + persisted, exactly 1 entry/check.

    Mirrors the C27 renderer: on EVERY render, computes the
    latest C274 entry window <= now (hours 15/17/18 UTC); if no signals
    are stored for it and H1 data is loaded, the window is evaluated
    IMMEDIATELY (backtest-identical), stored, displayed. The most recent
    stored window stays visible for NO TIME LIMIT after the window time,
    or until a newer window arrives -- whichever is first.
    Returns the payload dict (or None) for the download buttons.
    """
    import datetime as _dt
    import pandas as _pd
    from core.cycle274_best import CYCLE274_CHECK_HOURS as _C274_CHECK_HOURS
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        payload = state.get(_C274_SIG_STATE_KEY)
        if not isinstance(payload, dict):
            payload = None

        stored_win = None
        if payload is not None:
            try:
                stored_win = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                stored_win = None

        latest_win = _latest_entry_window_utc(now_utc, hours=_C274_CHECK_HOURS)
        fresh_this_window = False
        if (latest_win is not None
                and (stored_win is None or stored_win != latest_win
                or _payload_data_failed(payload))
                and not _c274_recent_fail(latest_win, state)
                and _c22_data_loaded(state)):
            with st.spinner("Evaluating Cycle 274 signals..."):
                new_payload = _evaluate_c274_window(
                    state, int(latest_win.hour), day=latest_win.normalize())
            if new_payload is not None:
                payload = new_payload
                fresh_this_window = True
                if _payload_data_failed(new_payload):
                    _c274_mark_fail(latest_win, state)
            else:
                _c274_mark_fail(latest_win, state)

        st.markdown("### \U0001F3AF Cycle 274 signals \u2014 December SECOND-BEST system")
        win_ts = None
        if payload is not None:
            try:
                win_ts = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                win_ts = None
        if payload is None or win_ts is None:
            st.info("Waiting for the first Cycle 274 entry window -- signals will "
                    "appear here and stay visible until a newer window arrives.")
            try:
                diag = state.get(_C274_SIG_DIAG_KEY)
            except Exception:
                diag = None
            if isinstance(diag, dict) and diag.get("frames", 0) == 0 and \
                    (diag.get("cache", 0) or diag.get("live", 0) or diag.get("live_errors")):
                errs = diag.get("live_errors") or []
                detail = (f" Provider notes: {'; '.join(errs)}" if errs else "")
                st.warning(
                    f"\u26a0\ufe0f Last Cycle 274 evaluation built 0 price frames "
                    f"(local cache {diag.get('cache', 0)}/{_C22_N_FETCH}, live {diag.get('live', 0)}/{_C22_N_FETCH})."
                    f"{detail} Retrying automatically.")
            return None
        age_min = int((now_utc - win_ts).total_seconds() // 60)
        # UNLIMITED VISIBILITY (user order 2026-10-21): the former
        # 2-hour expiry is removed -- the latest stored window (its
        # check time + entries) stays visible until a newer window
        # replaces it. age_min now only feeds the header age text.
        try:
            mins_ago = max(0, int((now_utc - payload["evaluated_at_utc"]).total_seconds() // 60))
        except Exception:
            mins_ago = 0
        live_tag = " \u00b7 <b style='color:#16a34a;'>LIVE</b>" if fresh_this_window else ""
        st.markdown(
            _window_header_html(payload, win_ts, age_min, mins_ago,
                                "cycle274", live_tag),
            unsafe_allow_html=True,
        )
        st.caption(f"Check candles ready: {payload.get('n_evaluable', 0)}/{_C22_N_REQ}" + _basis_caption(payload))
        disp = payload.get("signals")
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                _ql_items = [str(_v) for _v in disp["Quick look"].tolist()
                             if str(_v).strip()]
                if _ql_items:
                    st.markdown("### \U0001F4CC ENTRY: "
                                + " \u00b7 ".join(_ql_items))
                    st.write("")
                    st.write("")
            except Exception:
                pass
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            try:
                state[_C274_SIG_STATE_KEY + ":last_entry"] = {
                    "window_mmt": payload.get("window_mmt"),
                    "window_utc": payload.get("window_utc"),
                    "signals": disp,
                }
            except Exception:
                pass
        _ranking = payload.get("ranking")
        _has_ranking = isinstance(_ranking, _pd.DataFrame) and not _ranking.empty
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            n_eval = payload.get("n_evaluable", 20)
            if _payload_data_failed(payload):
                st.error(f"\u26a0\ufe0f Price data incomplete for this window -- only {n_eval}/{_C22_N_REQ} symbols "
                         f"are ready. Check calculation is incomplete. "
                         f"Refreshing automatically; if it persists, check the data connection. {_diag_notes(payload)}")
            elif _has_ranking:
                # User order 2026-10-22 (round 2): bare text must NEVER
                # replace the table -- one status line, then the full
                # ranking of every evaluated symbol below.
                st.info("No Cycle 274 equations fired in this window \u2014 "
                        "every evaluated symbol is ranked in the table below.")
            else:
                _last_entry = state.get(_C274_SIG_STATE_KEY + ":last_entry")
                if (isinstance(_last_entry, dict)
                        and isinstance(_last_entry.get("signals"), _pd.DataFrame)
                        and not _last_entry["signals"].empty):
                    st.info("No Cycle 274 equations fired in this window \u2014 "
                            "showing the last entry (Window "
                            f"{_last_entry.get('window_mmt', '\u2014')} MMT):")
                    st.dataframe(_last_entry["signals"],
                                 use_container_width=True, hide_index=True)
                else:
                    st.info("No Cycle 274 equations fired in this window.")
        else:
            st.table(_entry_row_colors(disp))
        if _has_ranking:
            st.markdown("**All evaluated symbols \u2014 latest check ranking**")
            st.table(_entry_row_colors(_ranking))
        return payload
    except Exception:
        return state.get(_C274_SIG_STATE_KEY) if isinstance(state.get(_C274_SIG_STATE_KEY), dict) else None


def render_cycle274_download_buttons(st, payload):
    """CSV + Excel downloads for the displayed Cycle 274 signals."""
    try:
        import pandas as _pd
        if not isinstance(payload, dict):
            return
        disp = payload.get("signals")
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            return
        export = disp.copy()
        export["Window MMT"] = payload.get("window_mmt", "")
        try:
            export["Evaluated (UTC)"] = _pd.Timestamp(
                payload.get("evaluated_at_utc")).strftime("%Y-%m-%d %H:%M")
        except Exception:
            export["Evaluated (UTC)"] = ""
        fname_base = f"cycle274_signals_{payload.get('window_mmt', 'na').replace(':', '')}MMT"
        try:
            csv = export.to_csv(index=False, encoding="utf-8")
        except Exception as exc:
            st.error(f"Cycle 274 CSV could not be prepared: {type(exc).__name__}: {exc}")
            csv = None
        if csv is not None:
            st.download_button(
                label="\U0001F4E5 Download Cycle 274 signals CSV",
                data=csv,
                file_name=f"{fname_base}.csv",
                mime="text/csv",
                key="dl_cycle274_csv_v1",
            )
        try:
            from io import BytesIO as _Bio
            bio = _Bio()
            with _pd.ExcelWriter(bio, engine="openpyxl") as _xw:
                export.to_excel(_xw, index=False, sheet_name="Cycle274")
            st.download_button(
                label="\U0001F4E5 Download Cycle 274 signals Excel",
                data=bio.getvalue(),
                file_name=f"{fname_base}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="dl_cycle274_xlsx_v1",
            )
        except Exception:
            pass
    except Exception:
        return


def _visible_panel_month(st: Any) -> int:
    """The month whose panel is on screen (the Signal system
    selection), falling back to the current calendar month."""
    try:
        import datetime as _dtm
        sel = None
        try:
            sel = st.session_state.get("signal_system")
        except Exception:
            sel = None
        for i, _row in enumerate(_MONTH_PANEL_ORDER):
            if _row[1] == sel:
                return i + 1
        return _dtm.datetime.now(_dtm.timezone.utc).month
    except Exception:
        return 1


def _auto_refresh_field3(st: Any, interval_ms: int = 60_000) -> None:
    """Window-confined auto-refresh (user order 2026-11-16,
    updated 23:11 MMT the same day).

    The page reruns itself ONLY inside the visible panel's precheck
    window (check - 30 min -> check, on the 1-minute cadence points
    check-25 .. check-3, continuously until the check) and its
    check window (check - 15 min -> check + 30 min). In BOTH
    windows the interval is EVERY 1 MINUTE (60 seconds) -- the
    in-window refresh interval / cap goes from 300 s to 60 s -- and
    each refresh recalculates on fresh data exactly as the current
    cadence does; only the interval changes. At every other time NO
    auto-refresh is installed at all -- an idle open page spends
    no Twelve Data API tokens. The previous behaviour (a rerun at
    least every 30 s around the clock) is removed.

    Preferred: ``streamlit_autorefresh`` (pinned in requirements.txt).
    Fallback inside a window only: a ``<meta http-equiv="refresh">``
    tag with the same interval.
    """
    # DISABLED by user order 2026-11-27 ~20:00 MMT: the user does not
    # want the page auto-refreshing every 1 minute. No auto-refresh is
    # installed at any time now; the manual Refresh button remains.
    return
    try:
        month = _visible_panel_month(st)
        sched = _precheck_schedule(month)
        if sched is None:
            return
        if sched["phase"] == "live" or in_check_window(month):
            # CHECK window: fixed 1-minute refresh (user order
            # 2026-11-16 23:11 MMT).
            wait_ms = 60_000
        elif sched["phase"] == "precheck":
            wait_s = sched.get("to_refresh_s")
            if wait_s is None:
                return
            wait_ms = max(5_000, int(wait_s * 1000))
            # 1-minute cadence cap (user order 2026-11-16 23:11
            # MMT: the in-window refresh interval / cap goes from
            # 300 s to 60 s): the cap applies BETWEEN scheduled
            # reads, where the gap is 60 s. The wait to the FIRST
            # read (up to 5 min after the window opens) and from
            # the LAST read to the check itself (up to 3 min) pass
            # through unclamped, so the refresh lands exactly on
            # the advertised read / check time.
            try:
                import datetime as _dt_ar
                _now_ar = _as_utc_dt(None)
                _first_ar = sched["next_check"] - _dt_ar.timedelta(
                    minutes=_PRECHECK_FIRST_READ_MINUTES)
                _last_ar = sched["next_check"] - _dt_ar.timedelta(
                    minutes=_PRECHECK_LAST_READ_MINUTES)
                if _first_ar <= _now_ar <= _last_ar:
                    wait_ms = min(60_000, wait_ms)
            except Exception:
                wait_ms = min(60_000, wait_ms)
        else:
            return
    except Exception:
        return
    try:
        from streamlit_autorefresh import st_autorefresh

        st_autorefresh(interval=int(wait_ms), limit=None,
                       key="field3_c22_refresh")
    except Exception:
        try:
            st.markdown(
                f'<meta http-equiv="refresh" content="{max(5, int(wait_ms // 1000))}">',
                unsafe_allow_html=True,
            )
        except Exception:
            pass



# ============================================================================
# Month BEST panels (originally "combined" panels, 2026-10-26).
#
# BEST-ONLY since the 2026-11-06 update (user order, path-fix
# programme Rounds 17-24): the second-best registry and the
# best-first fallback are REMOVED. These panels evaluate the
# month's current registry BEST cycle through
# core.signal_mode.evaluate_combined_entries (now best-only) and
# label every pick "BEST". The _COMBINED_CFG name is kept for
# session-state compatibility; its entries now carry the CURRENT
# registry cycle ids/labels/hours and no second-best fields.
#
# 2026-11-16 migration (user order): every entry was re-pointed at the
# CURRENT RR 1:3 registry cycle (ids, labels and CHECK_HOURS modules) --
# the old entries named pre-RR-1:3 cycles and, for Apr/May/Aug/Sep/Nov/
# Dec, resolved to outdated check-hour grids. February and July gained
# combined panels here and evaluate the current registry best through
# core.signal_mode like the other ten months (their legacy in-app
# renderers remain in this file but are no longer wired to the page).
# ============================================================================

_COMBINED_CFG = {
    1: {
        "sysid": "cycle60bcombined",
        "month_name": "January",
        "best_id": "cycle60k",
        "best_label": "Cycle 60K (JSTACK-WPC-B0W40-{NDC,BMRNB,NF}-NR-MRP15-3TF-ECE-F30, RR 1:3, EXT9)",
        "hours_mod": "core.cycle60k_best",
        "hours_attr": "CYCLE60K_CHECK_HOURS",
        "state_key": "combined_jan_signals_latest_v1",
        "age_key": "combined_jan_candle_age_txt",
        "diag_key": "combined_jan_signals_diag_v1",
        "fail_key": "combined_jan_signals_fail_v1",
        "dl_base": "january_combined_signals",
        "sheet": "JanCombined",
    },
    3: {
        "sysid": "cycle86bcombined",
        "month_name": "March",
        "best_id": "cycle86o",
        "best_label": "Cycle 86O (CELLEXC-F30, RR 1:3, VALIDATED)",
        "hours_mod": "core.cycle86o_best",
        "hours_attr": "CYCLE86O_CHECK_HOURS",
        "state_key": "combined_mar_signals_latest_v1",
        "age_key": "combined_mar_candle_age_txt",
        "diag_key": "combined_mar_signals_diag_v1",
        "fail_key": "combined_mar_signals_fail_v1",
        "dl_base": "march_combined_signals",
        "sheet": "MarCombined",
    },
    4: {
        "sysid": "cycle87bcombined",
        "month_name": "April",
        "best_id": "cycle87p",
        "best_label": "Cycle 87P (ASTACK-F18, RR 1:3, VALIDATED)",
        "hours_mod": "core.cycle87p_best",
        "hours_attr": "CYCLE87P_CHECK_HOURS",
        "state_key": "combined_apr_signals_latest_v1",
        "age_key": "combined_apr_candle_age_txt",
        "diag_key": "combined_apr_signals_diag_v1",
        "fail_key": "combined_apr_signals_fail_v1",
        "dl_base": "april_combined_signals",
        "sheet": "AprCombined",
    },
    9: {
        "sysid": "cycle91combined",
        "month_name": "September",
        "best_id": "cycle91z",
        "best_label": "Cycle 91Z (SSTACK-F10, RR 1:3, VALIDATED)",
        "hours_mod": "core.cycle91z_best",
        "hours_attr": "CYCLE91Z_CHECK_HOURS",
        "state_key": "combined_sep_signals_latest_v1",
        "age_key": "combined_sep_candle_age_txt",
        "diag_key": "combined_sep_signals_diag_v1",
        "fail_key": "combined_sep_signals_fail_v1",
        "dl_base": "september_combined_signals",
        "sheet": "SepCombined",
    },
    11: {
        "sysid": "cycle93pcombined",
        "month_name": "November",
        "best_id": "cycle93y",
        "best_label": "Cycle 93Y (Nov50B Round 17, 19:30/21:30/23:30, TP99/SL33 RR 1:3, DISC 79.69 / UNSEEN 86.67)",
        "hours_mod": "core.cycle93y_best",
        "hours_attr": "CYCLE93Y_CHECK_HOURS",
        "state_key": "combined_nov_signals_latest_v1",
        "age_key": "combined_nov_candle_age_txt",
        "diag_key": "combined_nov_signals_diag_v1",
        "fail_key": "combined_nov_signals_fail_v1",
        "dl_base": "november_combined_signals",
        "sheet": "NovCombined",
    },
    12: {
        "sysid": "cycle94combined",
        "month_name": "December",
        "best_id": "cycle94y",
        "best_label": "Cycle 94Y (Dec50B Round 4, 17:30/19:30/20:30, TP99/SL33 RR 1:3, DISC 93.61 / UNSEEN 90.91)",
        "hours_mod": "core.cycle94y_best",
        "hours_attr": "CYCLE94Y_CHECK_HOURS",
        "state_key": "combined_dec_signals_latest_v1",
        "age_key": "combined_dec_candle_age_txt",
        "diag_key": "combined_dec_signals_diag_v1",
        "fail_key": "combined_dec_signals_fail_v1",
        "dl_base": "december_combined_signals",
        "sheet": "DecCombined",
    },
    5: {
        "sysid": "cycle88ncombined",
        "month_name": "May",
        "best_id": "cycle88t",
        "best_label": "Cycle 88T (MSTACK-F10, RR 1:3, VALIDATED)",
        "hours_mod": "core.cycle88t_best",
        "hours_attr": "CYCLE88T_CHECK_HOURS",
        "state_key": "combined_may_signals_latest_v1",
        "age_key": "combined_may_candle_age_txt",
        "diag_key": "combined_may_signals_diag_v1",
        "fail_key": "combined_may_signals_fail_v1",
        "dl_base": "may_combined_signals",
        "sheet": "MayCombined",
    },
    6: {
        "sysid": "cycle89ncombined",
        "month_name": "June",
        "best_id": "cycle89y",
        "best_label": "Cycle 89Y (Jun100B Round 16, 07:30/21:30/00:30, TP99/SL33 RR 1:3, DISC 85.98 / UNSEEN 85.71)",
        "hours_mod": "core.cycle89y_best",
        "hours_attr": "CYCLE89Y_CHECK_HOURS",
        "state_key": "combined_jun_signals_latest_v1",
        "age_key": "combined_jun_candle_age_txt",
        "diag_key": "combined_jun_signals_diag_v1",
        "fail_key": "combined_jun_signals_fail_v1",
        "dl_base": "june_combined_signals",
        "sheet": "JunCombined",
    },
    8: {
        "sysid": "cycle67combined",
        "month_name": "August",
        "best_id": "cycle67y",
        "best_label": "Cycle 67Y (Aug50B Round 50, 07:30/22:30/23:30, TP99/SL33 RR 1:3, DISC 78.38 / UNSEEN 85.71)",
        "hours_mod": "core.cycle67y_best",
        "hours_attr": "CYCLE67Y_CHECK_HOURS",
        "state_key": "combined_aug_signals_latest_v1",
        "age_key": "combined_aug_candle_age_txt",
        "diag_key": "combined_aug_signals_diag_v1",
        "fail_key": "combined_aug_signals_fail_v1",
        "dl_base": "august_combined_signals",
        "sheet": "AugCombined",
    },
    10: {
        "sysid": "cycle92combined",
        "month_name": "October",
        "best_id": "cycle92y",
        "best_label": "Cycle 92Y (Oct50B Round 38, 21:30/23:30/00:30, TP99/SL33 RR 1:3, DISC 84.31 / UNSEEN 91.30 TARGET MET)",
        "hours_mod": "core.cycle92y_best",
        "hours_attr": "CYCLE92Y_CHECK_HOURS",
        "state_key": "combined_oct_signals_latest_v1",
        "age_key": "combined_oct_candle_age_txt",
        "diag_key": "combined_oct_signals_diag_v1",
        "fail_key": "combined_oct_signals_fail_v1",
        "dl_base": "october_combined_signals",
        "sheet": "OctCombined",
    },
    2: {
        "sysid": "cycle85pcombined",
        "month_name": "February",
        "best_id": "cycle85s",
        "best_label": "Cycle 85S (FSTACK-BMRNB0.00-3TF-NF15-ECE-F30, RR 1:3, EXT9)",
        "hours_mod": "core.cycle85s_best",
        "hours_attr": "CYCLE85S_CHECK_HOURS",
        "state_key": "combined_feb_signals_latest_v1",
        "age_key": "combined_feb_candle_age_txt",
        "diag_key": "combined_feb_signals_diag_v1",
        "fail_key": "combined_feb_signals_fail_v1",
        "dl_base": "february_combined_signals",
        "sheet": "FebCombined",
    },
    7: {
        "sysid": "cycle78lcombined",
        "month_name": "July",
        "best_id": "cycle78m",
        "best_label": "Cycle 78M (JSTACK-F10, RR 1:3, VALIDATED)",
        "hours_mod": "core.cycle78m_best",
        "hours_attr": "CYCLE78M_CHECK_HOURS",
        "state_key": "combined_jul_signals_latest_v1",
        "age_key": "combined_jul_candle_age_txt",
        "diag_key": "combined_jul_signals_diag_v1",
        "fail_key": "combined_jul_signals_fail_v1",
        "dl_base": "july_combined_signals",
        "sheet": "JulCombined",
    },
}

_COMBINED_CFG_BY_SYSID = {cfg["sysid"]: cfg for cfg in _COMBINED_CFG.values()}
_COMBINED_CFG_SYSIDS = frozenset(_COMBINED_CFG_BY_SYSID)


def _combined_check_hours(month):
    import importlib as _il
    cfg = _COMBINED_CFG[month]
    mod = _il.import_module(cfg["hours_mod"])
    return tuple(getattr(mod, cfg["hours_attr"]))


def _sb_display_dict(_sb):
    """Convert one raw nearest-candidate row (a cycle module's
    {sym, side, entry_px, sl_pips, near_pct, near_text, bar_s,
    fallback}) into the panel's second-best display dict, with
    entry/SL/TP levels at the design's fixed SL (TP = 3x SL).
    Shared by _compute_second_best and the ranked-candidate
    walk so every conversion is identical."""
    import pandas as _pd
    from core.cycle12_best import pip_size as _sb_pip
    _sym = str(_sb["sym"]).upper()
    _side = "BUY" if int(_sb["side"]) > 0 else "SELL"
    _entry = float(_sb["entry_px"])
    _sl_p = float(_sb["sl_pips"])
    _tp_p = 3.0 * _sl_p
    _pip = float(_sb_pip(_sym))
    if _side == "BUY":
        _tp_x = _entry + _tp_p * _pip
        _sl_x = _entry - _sl_p * _pip
    else:
        _tp_x = _entry - _tp_p * _pip
        _sl_x = _entry + _sl_p * _pip
    _dec = 3 if _pip >= 0.01 else 5
    _bar_txt = ""
    try:
        _bar_txt = _pd.Timestamp(
            int(_sb["bar_s"]), unit="s", tz="UTC").strftime(
                "%Y-%m-%d %H:%M UTC")
    except Exception:
        _bar_txt = ""
    return {"symbol": _sym, "direction": _side,
            "entry": round(_entry, _dec),
            "tp": round(_tp_x, _dec),
            "sl": round(_sl_x, _dec), "dec": _dec,
            "near_pct": _sb.get("near_pct"),
            "near_text": str(_sb.get("near_text") or ""),
            "fallback": bool(_sb.get("fallback")),
            "bar_utc": _bar_txt}


def _compute_second_best(month, frames, check_label, state=None):
    """CHECK-TIME FORCE-SHOW (user requirement, restated
    2026-11-16 19:52 MMT): for a window whose equation fired
    nothing, compute the second-best / nearest-met candidate
    from the month design's own scoring (each cycle module
    exposes nearest_candidate()). Returns a display dict or
    None (only when no candidate bar could be read at all).
    The panel's APP FILL rule (user order 2026-11-17) may
    promote this candidate to the window's filled entry; this
    computation itself is unchanged.
    FIX Dec 2: a month whose module exposes no
    nearest_candidate (December) must not mean no second-best.
    When the module has none (or it returns nothing), fall back
    to the replay section's admissible runner-up — the top
    in-band, cell-eligible, unrefused candidate row from the
    real M15 panel (needs state for the M15 fetch; without
    state, None is the honest answer)."""
    import importlib as _il_sb
    try:
        _row = _MONTH_PANEL_ORDER[int(month) - 1]
        _mod = _il_sb.import_module(f"core.cycle{_row[2]}_best")
        _fn = getattr(_mod, "nearest_candidate", None)
        if _fn is not None:
            _sb = _fn(frames, check_label)
            if _sb:
                return _sb_display_dict(_sb)
    except Exception:
        pass
    return _admissible_second_best_display(
        int(month), frames, check_label, state)


def _admissible_second_best_display(month, frames, check_label,
                                    state=None):
    """Second-best display dict from the replay section's
    admissible runner-up (FIX Dec 2): the top in-band,
    cell-eligible, unrefused candidate row, ranked by the
    books' own (-sMC, -score), built from the real M15 panel
    with the entry bar synthesized flat at the last completed
    M15 close (the precheck method). Shape matches
    _sb_display_dict so _render_second_best and the APP FILL
    rule read it unchanged. Never raises; None when no
    admissible row exists or the M15 panel cannot be read."""
    try:
        import pandas as _pd
        if not isinstance(state, dict):
            return None
        import importlib as _il
        _row = _MONTH_PANEL_ORDER[int(month) - 1]
        _mod = _il.import_module(f"core.cycle{_row[2]}_best")
        _slot = _pd.Timestamp(check_label)
        _slot_eval = _slot.floor("h")
        _entry_bar = _slot - _pd.Timedelta(minutes=15)
        from core.check_candle_runtime import (
            fetch_m15_frames as _fetch_m15)
        _m15 = _fetch_m15(state, list(_mod.SYMBOLS),
                          need_entry=_entry_bar)
        if not _m15:
            return None
        from core import replay_section as _rs
        _m15f = {}
        for _s, _f in _m15.items():
            try:
                _filled, _ok = _rs._synthesise_entry_bar(_f, _slot)
            except Exception:
                _filled, _ok = _f, False
            if _ok:
                _m15f[_s] = _filled
        if not _m15f:
            return None
        _bars = _rs._m15_bars(_mod, _m15f)
        _sb = _rs._admissible_second_best(
            _mod, frames, _bars, _slot_eval, set())
        if not _sb:
            return None
        from core.cycle12_best import pip_size as _sb_pip
        _sym = str(_sb["symbol"]).upper()
        _pip = float(_sb_pip(_sym))
        return {"symbol": _sym,
                "direction": str(_sb["direction"]),
                "entry": float(_sb["entry_px"]),
                "tp": float(_sb["tp_px"]),
                "sl": float(_sb["sl_px"]),
                "dec": 3 if _pip >= 0.01 else 5,
                "near_pct": None,
                "near_text": str(_sb.get("status") or ""),
                "fallback": False,
                "bar_utc": ""}
    except Exception:
        return None


def _render_second_best(st, sb):
    """Render the force-show second-best line. Labelled as
    second-best / NOT a signal throughout (the word SIGNAL
    stays reserved for main picks)."""
    if not sb:
        return
    try:
        _d = int(sb.get("dec", 5))
        _pct = sb.get("near_pct")
        _pct_txt = ""
        if isinstance(_pct, (int, float)):
            _pct_txt = f" -- nearly met: {_pct:.0f}%"
        _fb_txt = ""
        if sb.get("fallback"):
            _fb_txt = (" (the check bar could not be read "
                       "completely -- ranked from the last "
                       "completed bar, ending "
                       f"{sb.get('bar_utc', '')})")
        _sb_fn = _floating_net_text_safe(
            sb.get("symbol"), sb.get("direction"),
            sb.get("entry"))
        st.warning(
            "SECOND-BEST (nearest-met) -- NOT a signal: "
            f"{sb['direction']} {sb['symbol']} -- entry "
            f"{sb['entry']:.{_d}f} | SL {sb['sl']:.{_d}f} | TP "
            f"{sb['tp']:.{_d}f}{_pct_txt}{_fb_txt}"
            + (f" \u00b7 {_sb_fn}" if _sb_fn else ""))
        if sb.get("near_text"):
            st.caption(
                str(sb["near_text"]) + ". Shown because no "
                "equation fired at this check -- by rule the "
                "second-best is displayed.")
    except Exception:
        return


def _filled_quick(sb):
    """One-line quick-look string for a filled entry, mirroring
    the fired picks' 'BEST \u00b7 SYM-B-TP,SSL' shape with a
    FILLED tag so a filled entry is never mistaken for a fired
    pick in any list that shows quick-look strings."""
    try:
        _d = int(sb.get("dec", 5))
        _side = "B" if str(sb.get("direction")) == "BUY" else "S"
        return (f"FILLED \u00b7 {sb['symbol']}-{_side}-"
                f"T{float(sb['tp']):.{_d}f},S{float(sb['sl']):.{_d}f}")
    except Exception:
        return "FILLED"


def _ranked_second_bests(month, frames, check_label):
    """The month's ranked second-best candidates, best first --
    ONLY if the cycle module exposes a ranking through a
    nearest_candidates() function. Every current module exposes
    only the single nearest_candidate(), so this returns [] and
    the day-scope walk simply does not engage; no ranking is
    ever invented here."""
    import importlib as _il_r
    try:
        _row = _MONTH_PANEL_ORDER[int(month) - 1]
        _mod = _il_r.import_module(f"core.cycle{_row[2]}_best")
        _fn = getattr(_mod, "nearest_candidates", None)
        if _fn is None:
            return []
        _raw = _fn(frames, check_label)
        _out = []
        for _sb in (_raw or []):
            try:
                _out.append(_sb_display_dict(_sb))
            except Exception:
                continue
        return _out
    except Exception:
        return []


def _compute_filled_entry(state, cfg, month, payload, frames,
                          check_label, day):
    """APP FILL (user order 2026-11-17 00:06 MMT): promote a
    no-fire window's second-best to the window's FILLED ENTRY --
    the second-best is TAKEN as a real entry, so every check
    delivers an entry (3 entries per day). The caller invokes
    this only for windows whose data is complete (never for
    data-failure windows: the data was not there to take an
    entry from).

    Day-scope one-open rule: when the second-best's symbol was
    already today's entry for this month (fired or filled) at an
    earlier check -- read from the panel's own stored day state
    (the persistent eval history, this session's day record and
    the previously stored payload) -- walk to the next-ranked
    candidate IF the module exposes a ranking; when none is
    exposed (every current module), keep the second-best and
    flag it already_today, so the box carries the plain note
    'symbol already entered today'. Returns the filled-entry
    display dict (the second-best dict plus filled/quick and
    any flags), or None. Never raises."""
    import pandas as _pd
    try:
        sb = payload.get("second_best")
        if not isinstance(sb, dict) or not sb.get("symbol"):
            return None
        _day0 = _pd.Timestamp(day).normalize()
        _win = None
        try:
            _win = _pd.Timestamp(payload.get("window_utc"))
            if _win.tzinfo is not None:
                _win = _win.tz_localize(None)
        except Exception:
            _win = None
        used = set()
        # (a) the persistent eval history: today's earlier
        # windows for this system, fired and filled alike.
        try:
            for _r in _load_eval_history(cfg["sysid"], hours=24):
                try:
                    _rw = _pd.Timestamp(_r["window_utc"])
                    if _rw.tzinfo is not None:
                        _rw = _rw.tz_localize(None)
                except Exception:
                    continue
                if _win is not None and _rw == _win:
                    continue
                if _rw.normalize() != _day0:
                    continue
                for _e in (_r.get("entries") or []):
                    _s = str(_e.get("symbol", "")).upper()
                    if _s:
                        used.add(_s)
        except Exception:
            pass
        # (b) this session's day record for the system.
        try:
            _dr = (state.get(cfg["state_key"] + ":day_entries")
                   if isinstance(state, dict) else None)
            if (isinstance(_dr, dict)
                    and _dr.get("day") == _day0.strftime("%Y-%m-%d")):
                used.update(str(_s).upper()
                            for _s in (_dr.get("symbols") or []))
        except Exception:
            pass
        # (c) the previously stored payload, when it is an
        # earlier window of the same day.
        try:
            _prev = (state.get(cfg["state_key"])
                     if isinstance(state, dict) else None)
            if (isinstance(_prev, dict)
                    and _prev.get("window_utc") is not None):
                _pw = _pd.Timestamp(_prev["window_utc"])
                if _pw.tzinfo is not None:
                    _pw = _pw.tz_localize(None)
                if (_pw.normalize() == _day0
                        and (_win is None or _pw != _win)):
                    _d0 = _prev.get("signals")
                    if (isinstance(_d0, _pd.DataFrame)
                            and not _d0.empty
                            and "Symbol" in _d0.columns):
                        used.update(str(_s).upper()
                                    for _s in _d0["Symbol"])
                    _f0 = _prev.get("filled_entry")
                    if isinstance(_f0, dict) and _f0.get("symbol"):
                        used.add(str(_f0["symbol"]).upper())
        except Exception:
            pass
        filled = dict(sb)
        filled["filled"] = True
        filled["quick"] = _filled_quick(filled)
        if str(sb["symbol"]).upper() in used:
            _nxt = None
            for _cand in _ranked_second_bests(month, frames,
                                              check_label):
                if str(_cand.get("symbol", "")).upper() not in used:
                    _nxt = _cand
                    break
            if _nxt is not None:
                filled = dict(_nxt)
                filled["filled"] = True
                filled["quick"] = _filled_quick(filled)
                filled["walked_from"] = str(sb["symbol"])
            else:
                filled["already_today"] = True
        return filled
    except Exception:
        return None


def _evaluate_combined_window(state, month, hour_utc, day=None):
    """Evaluate one combined (best-first) window for September/December.

    Runs core.signal_mode.evaluate_combined_entries (best-only
    since 2026-11-06): the month's BEST system is evaluated and
    its selection stored (display signals tagged BEST). Returns
    the payload dict or None.
    """
    import datetime as _dt
    import pandas as _pd
    from core.signal_mode import evaluate_combined_entries
    cfg = _COMBINED_CFG[month]
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        day = (_pd.Timestamp(day).normalize() if day is not None
               else _pd.Timestamp(now_utc).normalize())
        check_label = day + _pd.Timedelta(hours=int(hour_utc), minutes=30)
        need = [check_label - _pd.Timedelta(hours=1, minutes=30),
                check_label - _pd.Timedelta(minutes=30)]
        frames, latest_ts, diag = _fetch_c22_frames(state, need_candles=need)
        if latest_ts is not None:
            try:
                age_min = (now_utc - latest_ts.to_pydatetime()
                           if hasattr(latest_ts, "to_pydatetime") else now_utc - latest_ts
                           ).total_seconds() / 60.0
                if age_min >= 0:
                    state[cfg["age_key"]] = f"{age_min:.0f}m old"
            except Exception:
                pass
        if not frames:
            try:
                state[cfg["diag_key"]] = dict(diag or {})
            except Exception:
                pass
            return None
        # FIX Dec 1 (app CHECK drops the M5 panel): the check
        # evaluation ranks from the real M5 panel -- fetch it
        # through the shared M5 route (repository-first, then
        # Twelve) and thread it to the evaluation below, so the
        # CHECK ranks from the same real M5 panel precheck and
        # replay use. A failed M5 fetch keeps the old neutral-sF
        # behaviour and is recorded on diag.
        m5_frames = None
        try:
            from core.check_candle_runtime import (
                fetch_m5_frames as _fetch_m5_dec1)
            m5_frames = _fetch_m5_dec1(
                state, _CYCLE22_PANEL_SYMBOLS)
            diag = dict(diag or {})
            diag["m5_symbols"] = len(m5_frames or {})
        except Exception as _m5_exc:
            diag = dict(diag or {})
            diag.setdefault("m5_error",
                            f"{type(_m5_exc).__name__}: {_m5_exc}")
        # Readiness (2026-11-16 fix, user order): count the symbols
        # carrying BOTH check candles up front. At or above the
        # _C22_MIN_EVALUABLE floor the window evaluates with the
        # symbols that have data -- a symbol without the candles
        # cannot fire and shows as "No data" in the ranking --
        # instead of the old all-28 gate, under which one symbol's
        # missing candle (GBPNZD, 2016-12-26) voided whole windows.
        # Below the floor the window is voided as a data failure,
        # exactly as before (same ValueError the strict gate raised).
        try:
            _need_set = set(_pd.Timestamp(c).tz_localize(None) for c in need)
            n_evaluable = sum(1 for f in frames.values()
                              if f is not None and _need_set.issubset(set(f.index)))
        except Exception:
            n_evaluable = 0
        try:
            if n_evaluable < _C22_MIN_EVALUABLE:
                raise ValueError("check_candles_incomplete")
            entries, source = evaluate_combined_entries(
                month, frames, check_label, open_symbols=(),
                m5_frames=m5_frames)
            _require_evaluator_status(entries)
        except Exception as exc:
            diag = dict(diag or {})
            diag.setdefault("evaluation_error", _eval_error_text(exc))
            entries, source = _pd.DataFrame(), "BEST"
        source_label = "BEST"
        source_system = cfg["best_id"]
        try:
            if isinstance(entries, _pd.DataFrame) and len(entries):
                source_system = str(entries["source_system"].iloc[0])
        except Exception:
            pass
        disp = _c22_signals_to_display(entries)
        if isinstance(disp, _pd.DataFrame) and not disp.empty:
            disp = disp.copy()
            disp.insert(1, "Source", source_label)
            try:
                disp["Quick look"] = source_label + " \u00b7 " + disp["Quick look"].astype(str)
            except Exception:
                pass
        if n_evaluable < _C22_MIN_EVALUABLE or diag.get("evaluation_error"):
            entries = _pd.DataFrame()
            if "disp" in locals():
                disp = _pd.DataFrame()
        payload = {
            "window_utc": day + _pd.Timedelta(hours=int(hour_utc)),
            "window_mmt": _c22_window_mmt_label(hour_utc),
            "evaluated_at_utc": now_utc,
            "n_symbols": len(frames),
            "n_evaluable": n_evaluable,
            "min_evaluable": _C22_MIN_EVALUABLE,
            "diag": diag,
            "signals": disp,
            "source": source,
            "source_label": source_label,
            "source_system": source_system,
        }
        payload["ranking"] = _c22_build_check_ranking(entries, entries, frames, need)
        # Data-load honesty (user order 2026-11-16): stamp what the
        # data layer could not load (per field/timeframe) onto the
        # payload, so the check view shows it WITH this signal.
        payload["data_load_status"] = _load_status_summary(state)
        if not (isinstance(disp, _pd.DataFrame)
                and not disp.empty):
            # CHECK-TIME FORCE-SHOW (user requirement, restated
            # 2026-11-16 19:52 MMT): no equation fired -- the
            # payload must carry the second-best / nearest-met
            # candidate, never a bare no-entry. Also computed
            # when the window was voided as a data failure: the
            # module then falls back to the last completed bar
            # and the line is labelled as from that bar.
            payload["second_best"] = _compute_second_best(
                month, frames, check_label, state)
            # APP FILL (user order 2026-11-17 00:06 MMT): a
            # no-fire window with COMPLETE data takes its
            # second-best as a real FILLED ENTRY, stamped on the
            # payload (filled=True + the filled_entry dict), so
            # the stored result and every re-render keep the
            # label. Data-failure windows are NOT filled -- the
            # data was not there to take an entry from; they keep
            # the force-show line only.
            if not _payload_data_failed(payload):
                try:
                    _fill = _compute_filled_entry(
                        state, cfg, month, payload, frames,
                        check_label, day)
                except Exception:
                    _fill = None
                if _fill:
                    payload["filled"] = True
                    payload["filled_entry"] = _fill
        # Session day record (APP FILL day-scope): the symbols
        # this system has entered today (fired or filled), kept
        # in session state so a later window today can apply the
        # one-open day rule even before the persistent history
        # is read back.
        try:
            _dr_key = cfg["state_key"] + ":day_entries"
            _dr = state.get(_dr_key)
            _today = _pd.Timestamp(day).strftime("%Y-%m-%d")
            if not isinstance(_dr, dict) or _dr.get("day") != _today:
                _dr = {"day": _today, "symbols": []}
            _syms = list(_dr.get("symbols") or [])
            if (isinstance(disp, _pd.DataFrame) and not disp.empty
                    and "Symbol" in disp.columns):
                for _s in disp["Symbol"]:
                    _su = str(_s).upper()
                    if _su not in _syms:
                        _syms.append(_su)
            _fe_dr = payload.get("filled_entry")
            if isinstance(_fe_dr, dict) and _fe_dr.get("symbol"):
                _su = str(_fe_dr["symbol"]).upper()
                if _su not in _syms:
                    _syms.append(_su)
            _dr["symbols"] = _syms
            state[_dr_key] = _dr
        except Exception:
            pass
        _record_eval_history(cfg["sysid"], payload)
        try:
            state[cfg["state_key"]] = payload
        except Exception:
            pass
        return payload
    except Exception:
        return None


def _combined_recent_fail(window_utc, state, month, cool_minutes=0.25):
    """True if this combined window's evaluation failed within the cooldown."""
    import datetime as _dt
    import pandas as _pd
    cfg = _COMBINED_CFG[month]
    try:
        fails = state.get(cfg["fail_key"])
        if not isinstance(fails, dict):
            return False
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        ts = fails.get(key)
        if ts is None:
            return False
        failed_at = _pd.Timestamp(ts)
        now = _pd.Timestamp(_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None))
        return (now - failed_at).total_seconds() < cool_minutes * 60
    except Exception:
        return False


def _combined_mark_fail(window_utc, state, month):
    """Record a failed combined evaluation for this window (starts cooldown)."""
    import datetime as _dt
    import pandas as _pd
    cfg = _COMBINED_CFG[month]
    try:
        fails = state.get(cfg["fail_key"])
        if not isinstance(fails, dict):
            fails = {}
        key = _pd.Timestamp(window_utc).strftime("%Y-%m-%dT%H:%M")
        fails[key] = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None).isoformat()
        state[cfg["fail_key"]] = fails
    except Exception:
        pass


# Glass box-card style shared by the CHECK signal boxes and the
# precheck day cards (user order 2026-11-16 23:26 MMT: the check
# signal shows like the precheck -- in a box, not a table).
_CHECK_BOX_CARD_STYLE = (
    "background:rgba(255,255,255,.55);"
    "border:1px solid rgba(255,255,255,.65);"
    "border-radius:12px;box-shadow:0 4px 14px "
    "rgba(15,23,42,.06);backdrop-filter:blur(10px) "
    "saturate(150%);-webkit-backdrop-filter:blur(10px) "
    "saturate(150%);padding:10px 12px;flex:1 1 230px;"
    "min-width:210px;color:#0f172a;")


def _render_check_signal_boxes(st, disp, window_mmt, system_label):
    """Render a check signals frame as glass BOX CARDS (user order
    2026-11-16 23:26 MMT): one box per row (one per check time in
    the normal single-pick case), the row's fields as stacked
    lines -- the one-line 'Quick look' summary FIRST (it is the
    first line of the box now that the table column carrying it is
    gone), then check time, system, and the ENTRY line. Same data,
    same renderers, same evaluation -- only the presentation
    changes from table to boxes. Never raises."""
    try:
        import html as _html
        import pandas as _pd
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            return
        _cards = []
        for _, _r in disp.iterrows():
            try:
                _ql = str(_r.get("Quick look", "") or "")
                _sym = str(_r.get("Symbol", "") or "")
                _dir = str(_r.get("Direction", "") or "")
                _strat = str(_r.get("Strategy", "") or "")
                _ent = str(_r.get("Entry", "") or "")
                _tp = str(_r.get("TP", "") or "")
                _sl = str(_r.get("SL", "") or "")
                _sc = str(_r.get("Score", "") or "")
                # Moved since entry (user order 2026-11-28):
                # against the latest locally stored price.
                _mv = _moved_text_safe(_sym, _dir,
                                       _r.get("Entry"))
                # Floating net (Dec 1, Liam): moved pips net
                # of the 2.5-pip cost, at the latest price.
                _fn = _floating_net_text_safe(
                    _sym, _dir, _r.get("Entry"))
            except Exception:
                continue
            _cards.append(
                "<div style='" + _CHECK_BOX_CARD_STYLE + "'>"
                f"<div style='font-size:16px;font-weight:800;'>"
                f"{_html.escape(_ql)}</div>"
                f"<div style='margin-top:2px;'>Check time: <b>"
                f"{_html.escape(str(window_mmt))} MMT</b></div>"
                f"<div style='margin-top:2px;'>System: <b>"
                f"{_html.escape(str(system_label))}</b></div>"
                f"<div style='margin-top:2px;'>ENTRY \u2014 <b>"
                f"{_html.escape(_dir)} {_sym}</b> \u00b7 Entry "
                f"{_html.escape(_ent)} | TP {_html.escape(_tp)} | "
                f"SL {_html.escape(_sl)} \u00b7 Score "
                f"{_html.escape(_sc)} \u00b7 "
                f"{_html.escape(_mv)}"
                + (f" \u00b7 {_html.escape(_fn)}"
                   if _fn else "")
                + "</div>"
                f"<div style='margin-top:2px;font-size:12px;"
                f"color:#475569;'>Strategy: "
                f"{_html.escape(_strat)}</div>"
                "</div>")
        if not _cards:
            return
        st.markdown(
            "<div style='display:flex;flex-wrap:wrap;gap:8px;margin:4px 0;'>"
            + "".join(_cards) + "</div>",
            unsafe_allow_html=True)
    except Exception:
        return


def _render_check_empty_box(st, window_mmt, system_label, headline,
                            result_line):
    """One glass box card for a check window with no fired pick
    (user order 2026-11-16 23:26 MMT): the box carries the same
    stacked lines as a fired box -- first line the result headline
    (NOSIGNAL / DATA INCOMPLETE), then check time, system, and the
    result wording. The second-best force-show line (no-fire) rides
    underneath the box, exactly as it rode under the old table's
    no-entry note. Never raises."""
    try:
        import html as _html
        st.markdown(
            "<div style='display:flex;flex-wrap:wrap;gap:8px;margin:4px 0;'>"
            "<div style='" + _CHECK_BOX_CARD_STYLE + "'>"
            f"<div style='font-size:16px;font-weight:800;'>"
            f"{_html.escape(str(headline))}</div>"
            f"<div style='margin-top:2px;'>Check time: <b>"
            f"{_html.escape(str(window_mmt))} MMT</b></div>"
            f"<div style='margin-top:2px;'>System: <b>"
            f"{_html.escape(str(system_label))}</b></div>"
            f"<div style='margin-top:2px;'>{_html.escape(str(result_line))}</div>"
            "</div></div>",
            unsafe_allow_html=True)
    except Exception:
        return


def _render_check_filled_box(st, filled, window_mmt, system_label):
    """One glass box card for a FILLED check entry (APP FILL,
    user order 2026-11-17 00:06 MMT): the window's second-best
    TAKEN as the entry because no equation fired. Same
    stacked-line shape as a fired pick's box -- the quick-look
    line FIRST (tagged FILLED), then check time, system, and
    the ENTRY line, whose headline reads 'ENTRY \u2014 FILLED
    (second-best)' where a fired pick's reads 'ENTRY'. The
    second-best information (nearly-met %) stays visible on
    the box: the force-show line has become the entry itself.
    Never raises."""
    try:
        import html as _html
        if not isinstance(filled, dict) or not filled.get("symbol"):
            return
        _d = int(filled.get("dec", 5))
        _quick = str(filled.get("quick") or _filled_quick(filled))
        _lines = [
            f"<div style='font-size:16px;font-weight:800;'>"
            f"{_html.escape(_quick)}</div>",
            f"<div style='margin-top:2px;'>Check time: <b>"
            f"{_html.escape(str(window_mmt))} MMT</b></div>",
            f"<div style='margin-top:2px;'>System: <b>"
            f"{_html.escape(str(system_label))}</b></div>",
            f"<div style='margin-top:2px;'>ENTRY \u2014 FILLED "
            f"(second-best) \u2014 <b>"
            f"{_html.escape(str(filled.get('direction', '')))} "
            f"{_html.escape(str(filled.get('symbol', '')))}</b> "
            f"\u00b7 Entry {float(filled['entry']):.{_d}f} | TP "
            f"{float(filled['tp']):.{_d}f} | SL "
            f"{float(filled['sl']):.{_d}f}</div>",
            # Moved since entry (user order 2026-11-28).
            f"<div style='margin-top:2px;'>"
            f"{_html.escape(_moved_text_safe(filled.get('symbol'), filled.get('direction'), filled.get('entry')))}</div>",
            # Floating net (Dec 1, Liam): moved pips net of
            # the 2.5-pip cost, at the latest price.
            f"<div style='margin-top:2px;'>"
            f"{_html.escape(_floating_net_text_safe(filled.get('symbol'), filled.get('direction'), filled.get('entry')))}</div>",
        ]
        _pct = filled.get("near_pct")
        if isinstance(_pct, (int, float)):
            _lines.append(
                f"<div style='margin-top:2px;'>Second-best "
                f"\u00b7 nearly met: {_pct:.0f}%</div>")
        if filled.get("near_text"):
            _lines.append(
                f"<div style='margin-top:2px;font-size:12px;"
                f"color:#475569;'>"
                f"{_html.escape(str(filled['near_text']))}</div>")
        if filled.get("fallback"):
            _lines.append(
                f"<div style='margin-top:2px;font-size:12px;"
                f"color:#475569;'>Ranked from the last completed "
                f"bar, ending "
                f"{_html.escape(str(filled.get('bar_utc', '')))} "
                f"\u2014 the check bar could not be read "
                f"completely.</div>")
        if filled.get("already_today"):
            _lines.append(
                f"<div style='margin-top:2px;'>\u26a0\ufe0f "
                f"Symbol already entered today \u2014 kept as "
                f"this check's filled entry.</div>")
        st.markdown(
            "<div style='display:flex;flex-wrap:wrap;gap:8px;"
            "margin:4px 0;'>"
            "<div style='" + _CHECK_BOX_CARD_STYLE + "'>"
            + "".join(_lines) + "</div></div>",
            unsafe_allow_html=True)
    except Exception:
        return


# ----------------------------------------------------------------
# Manual CHOOSE + CALCULATE for sections 1 & 2 (user order
# 2026-11-27): the live sections evaluate on their own and can
# disagree with the walked memory, and gave no way to pick a
# slot, force a calculation, or see the memory comparison.
# These blocks add, UNDER each live section: a date + check-time
# picker, a Calculate button that runs the app's stateless
# Twelve calculation for the chosen slot (28/28 gate unchanged,
# walked ledgers read-only), a staged progress bar, and a
# COMPARE block against the walked memory's recorded result.
# The live-window automatic behaviour is untouched.

def _manual_check_calculate(month, slot, state=None):
    """Section 1 Calculate: the stateless CHECK for one chosen
    slot (core.replay_section.replay_check — Twelve route,
    28/28 gate). If the full entry-bar data is not available
    for the slot (replay_check DATA ERROR — e.g. the H1 entry
    bar is not in the loaded data yet), fall back to the
    check-moment method: the stateless evaluation on the
    signal-close frames with the entry synthesized
    (replay_precheck's evaluation — the same method as the
    proven live final), and label it via "method". Returns the
    result, the walked memory's recorded past for the slot and
    the compare text."""
    import pandas as _pd
    from core.replay_section import (
        _compare, _month_module, _recorded_past, replay_check,
        replay_precheck)
    slot = _pd.Timestamp(slot)
    # FIX Dec 1 (freeze): progress callback rides in the detached
    # state when this runs on a background job thread.
    _cb = None
    try:
        _cb = (state or {}).get("_check_async_progress_cb_20261201")
    except Exception:
        _cb = None
    chk = replay_check(int(month), slot, state=state, progress_cb=_cb)
    method = "full"
    if chk.get("status") == "DATA ERROR":
        # EARLY CALCULATE (Dec 1): the check-moment fallback
        # below runs ONLY once the slot's early window has
        # opened (now >= slot - 10 min) or the slot has passed.
        # Before that the DATA ERROR above is the honest
        # answer ("check time not yet reached") — falling back
        # to the precheck read for a far-future slot would
        # calculate it from today's bars and mislabel it as
        # that slot's signal.
        from core.replay_section import (
            slot_reached_or_early as _slot_ok)
        if _slot_ok(slot):
            pre = replay_precheck(int(month), slot, state=state,
                                  progress_cb=_cb)
            if pre.get("status") != "DATA ERROR":
                chk = {"status": pre["status"],
                       "picks": pre.get("picks", []),
                       "basis": "twelve",
                       "missing": chk.get("missing", "")}
                method = "synthesized"
    if chk.get("early"):
        method = "early"
    # NET (Dec 1): once the slot has passed, attach the
    # settled/floating net to the pick + second-best.
    try:
        from core.replay_section import (
            attach_signal_nets as _attach_nets)
        _attach_nets(chk, slot, state=state)
    except Exception:
        pass
    _system, mod = _month_module(int(month))
    past = _recorded_past(mod, slot)
    compare = _compare(chk, past)
    # Finnhub verification (user order 2026-11-28): when a
    # Finnhub key is configured, cross-check the signal bar's
    # closes — the Twelve bars this calculation used (served
    # from the section's own per-window cache, so no extra
    # Twelve credits) against Finnhub's. Dormant without the
    # key; never blocks or alters the signal.
    verification = None
    try:
        from core.data import finnhub_verify as _fv_calc
        if _fv_calc.is_configured() \
                and chk.get("status") != "DATA ERROR":
            from core.replay_section import (
                _twelve_frames, _twelve_pool)
            _sig = slot - _pd.Timedelta(hours=1, minutes=30)
            _ent = slot - _pd.Timedelta(minutes=30)
            _frames = _twelve_frames(
                _twelve_pool(state), list(mod.SYMBOLS), "H1",
                _ent, [])
            _closes = {}
            for _s, _f in _frames.items():
                try:
                    _col = ("Close" if "Close" in _f.columns
                            else "close")
                    _closes[_s] = float(_f.loc[_sig, _col])
                except Exception:
                    continue
            verification = _fv_calc.verify_gate_bars(
                list(mod.SYMBOLS), _sig, _closes)
    except Exception:
        verification = None
    # Record into the synced eval-history store (user order
    # 2026-11-28: EVERY evaluation records, manual Calculate
    # included, so the result lives in the persistent memory
    # — GitHub-synced, restored on boot — not only in this
    # session). Gap-filling (replace=False): a live window
    # record for the same slot is never overwritten.
    try:
        _sysid = (_COMBINED_CFG.get(int(month))
                  or {}).get("sysid")
        if _sysid:
            import datetime as _dt_mc
            _rows = []
            for _p in chk.get("picks") or []:
                _rows.append({
                    "Symbol": _p.get("symbol", ""),
                    "Direction": _p.get("direction", ""),
                    "Entry": _p.get("entry_px"),
                    "TP": _p.get("tp_px"),
                    "SL": _p.get("sl_px"),
                    "Quick look": (
                        "\U0001F9EE "
                        + str(_p.get("entry_line") or ""))})
            if verification is not None \
                    and verification.get("status") in (
                        "AGREE", "DISAGREE"):
                _rows.append({
                    "Symbol": "", "Direction": "",
                    "Entry": "", "TP": "", "SL": "",
                    "Quick look": (
                        "\U0001F50E "
                        + _fv_calc.verdict_text(verification))})
            _tst_mc, _tsr_mc = _eval_test_status(chk)
            _record_eval_history(_sysid, {
                "window_utc": slot,
                "window_mmt": _c22_window_mmt_label(
                    int(slot.hour)),
                "evaluated_at_utc": _dt_mc.datetime.now(
                    _dt_mc.timezone.utc).replace(tzinfo=None),
                "n_symbols": len(mod.SYMBOLS),
                "n_evaluable": (
                    0 if chk.get("status") == "DATA ERROR"
                    else len(mod.SYMBOLS)),
                "test_status": _tst_mc,
                "test_reason": _tsr_mc,
                "signals": (_pd.DataFrame(_rows)
                            if _rows else None)},
                replace=False)
    except Exception:
        pass
    # FIX Dec 1: publish Section 1 to the ONE shared
    # signal bus — same signal Replay shows.
    try:
        from core.shared_signal_20261201 import (
            publish_signal as _pub_s1)
        _pub_s1(state, "check", chk, slot, slot.date(),
                "manual-check")
    except Exception:
        pass
    return {"slot": slot, "check": chk, "past": past,
            "compare": compare, "method": method,
            "verification": verification}


def _manual_precheck_compare_text(pre, past):
    """Compare text for section 2: the calculated precheck vs
    the walked memory's recorded CHECK for the same slot."""
    if pre.get("status") == "DATA ERROR":
        return ("Not compared — the precheck calculation did "
                "not run.")
    calc = (pre.get("picks") or [None])[0]
    calc_txt = ("NO SIGNAL" if calc is None else
                f"{calc['symbol']} {calc['direction']} @ "
                f"{calc['entry_px']:.5f}")
    if past.get("kind") == "none":
        return ("No recorded check for this slot in the walked "
                "memory — nothing to compare.")
    if past.get("kind") == "pick":
        rec = (f"{past['symbol']} {past['direction']} @ "
               f"{past['entry_px']:.5f}")
        if calc is not None \
                and calc["symbol"] == past["symbol"] \
                and calc["direction"] == past["direction"]:
            return (f"✅ AGREES with the walked memory — its "
                    f"recorded check is {rec}; this precheck "
                    f"gives {calc_txt} (the entry can differ "
                    f"by a few pips: the precheck synthesizes "
                    f"it).")
        return (f"⚠️ DIFFERENT — the walked memory's "
                f"recorded check is {rec}; this precheck "
                f"gives {calc_txt}.")
    if calc is None:
        return ("✅ AGREES with the walked memory — its "
                "recorded check is NO SIGNAL, and this "
                "precheck also gives NO SIGNAL.")
    return (f"⚠️ DIFFERENT — the walked memory's recorded "
            f"check is NO SIGNAL; this precheck gives "
            f"{calc_txt}.")


def _manual_precheck_calculate(month, slot, state=None):
    """Section 2 Calculate: the stateless PRECHECK for one
    chosen slot (core.replay_section.replay_precheck — frames
    cut at the signal close, entry synthesized), compared with
    the walked memory's recorded check for the slot."""
    import pandas as _pd
    from core.replay_section import (
        _month_module, _recorded_past, replay_precheck)
    slot = _pd.Timestamp(slot)
    # FIX Dec 1 (freeze): progress callback rides in the detached
    # state when this runs on a background job thread.
    _cb = None
    try:
        _cb = (state or {}).get("_check_async_progress_cb_20261201")
    except Exception:
        _cb = None
    pre = replay_precheck(int(month), slot, state=state,
                          progress_cb=_cb)
    _system, mod = _month_module(int(month))
    past = _recorded_past(mod, slot)
    # NET (Dec 1): once the slot has passed, attach the
    # settled/floating net to the pick + second-best.
    try:
        from core.replay_section import (
            attach_signal_nets as _attach_nets_pre)
        _attach_nets_pre(pre, slot, state=state)
    except Exception:
        pass
    # PRECHECK TP/SL DISPLAY (Dec 1 entry rule — this
    # reverses the earlier check - 1 min rule): the precheck
    # signal is ENTERED AT CHECK TIME, TP/SL from the
    # check-time price. Before the check, TP/SL from the last
    # available price, labelled as precheck price. Display
    # only — the stored precheck memory convention is NOT
    # changed (the day log below still records symbol + side
    # only).
    _pre_tpsl = None
    try:
        _pick0_pre = (pre.get("picks") or [None])[0]
        if _pick0_pre is not None:
            from core.replay_section import (
                precheck_tpsl_display as _ptd)
            _pre_tpsl = _ptd(_pick0_pre, slot, state=state)
    except Exception:
        _pre_tpsl = None
    # Record into the synced precheck day log (user order
    # 2026-11-28: EVERY evaluation records, manual Calculate
    # included — the same store the live precheck writes,
    # GitHub-synced and restored on boot). Symbol + side
    # only, per the precheck delivery law. Never raises.
    try:
        if pre.get("status") != "DATA ERROR":
            from core.precheck_day_log import (
                record_precheck as _rpc_man)
            _pick0 = (pre.get("picks") or [None])[0]
            _rpc_man(
                int(month), _system,
                _c22_window_mmt_label(int(slot.hour)),
                "pick" if _pick0 else "none",
                symbol=(_pick0 or {}).get("symbol"),
                direction=(_pick0 or {}).get("direction"),
                note="manual Calculate")
            try:
                from core.data import (
                    github_saveback as _gsb_man)
                _gsb_man.saveback_history_files()
            except Exception:
                pass
    except Exception:
        pass
    # FIX Dec 1: publish Section 2 to the ONE shared
    # signal bus — same signal Replay shows.
    try:
        from core.shared_signal_20261201 import (
            publish_signal as _pub_s2)
        _pub_s2(state, "precheck", pre, slot, slot.date(),
                "manual-precheck")
    except Exception:
        pass
    return {"slot": slot, "precheck": pre, "past": past,
            "precheck_tpsl": _pre_tpsl,
            "compare": _manual_precheck_compare_text(pre, past)}


def _render_manual_result_block(st, result, kind):
    """Shared display for the manual Calculate results: the
    calculated signal, then the COMPARE WITH MEMORY block.
    kind is "check" or "precheck"."""
    from core.replay_section import _basis_label
    res = (result["check"] if kind == "check"
           else result["precheck"])
    past = result["past"]
    st.markdown("**CALCULATED CHECK**" if kind == "check"
                else "**CALCULATED PRECHECK**")
    # Early label (Dec 1): an early calculation says so.
    if res.get("early"):
        st.caption(
            f"⏰ {res.get('early_label', 'early — last closed bars, check time not yet reached')}")
    # FIX Dec 1: BIG coloured card (entry 32px, TP green /
    # SL red 20px) at the top of every manual result.
    try:
        from core.shared_signal_20261201 import (
            big_signal_card_html as _card_m)
        _res_m = result.get("check" if kind == "check"
                            else "precheck") or {}
        _pk_m = (_res_m.get("picks") or [None])[0]
        if _pk_m:
            st.markdown(_card_m(
                _pk_m, _res_m.get("second_best"),
                "CALCULATED CHECK" if kind == "check"
                else "CALCULATED PRECHECK"),
                unsafe_allow_html=True)
    except Exception:
        pass
    if res.get("status") == "DATA ERROR":
        st.error(f"DATA ERROR — {res.get('missing', '')}")
    elif res.get("status") == "NO SIGNAL" \
            or not res.get("picks"):
        st.markdown("**NO SIGNAL** — no entry at this slot.")
        sb = res.get("second_best")
        if sb:
            _sb_net = _net_line_safe(sb)
            st.markdown(
                f"Second best (closest real candidate): "
                f"**{sb['symbol']} {sb['direction']}**"
                + (f" · {_sb_net}" if _sb_net else ""))
        nm = res.get("near_miss")
        if nm:
            _nm_net = _floating_net_text_safe(
                nm.get("symbol"), nm.get("direction"),
                nm.get("entry_px"))
            st.markdown(
                f"Near miss: **{nm['symbol']} "
                f"{nm['direction']}** — {nm['reason']}"
                + (f" · {_nm_net}" if _nm_net else ""))
    else:
        for p in res["picks"]:
            if p.get("entry_line"):
                st.markdown(f"### {p['entry_line']}")
                st.markdown(
                    f"TP {p['tp_px']:.5f} · SL "
                    f"{p['sl_px']:.5f} (TP {p['tp_pips']:.0f} "
                    f"/ SL {p['sl_pips']:.0f} pips) · "
                    f"{_moved_text_safe(p.get('symbol'), p.get('direction'), p.get('entry_px'))}")
                _nl = _net_line_safe(p)
                if _nl:
                    st.markdown(f"**{_nl}**")
            else:
                st.markdown(
                    f"### {p['symbol']} {p['direction']} @ "
                    f"{p['entry_px']:.5f}")
                # TP and SL beside the entry (user order
                # 2026-11-28): the pick's own values when it
                # carries them, else the standing 90/30 rule.
                _tpsl = _tpsl_text(
                    p.get("symbol"), p.get("direction"),
                    p.get("entry_px"), p.get("tp_px"),
                    p.get("sl_px"), p.get("tp_pips"),
                    p.get("sl_pips"))
                # Moved since entry (user order 2026-11-28).
                _mv_m = _moved_text_safe(
                    p.get("symbol"), p.get("direction"),
                    p.get("entry_px"))
                if _tpsl:
                    st.markdown(f"{_tpsl} · {_mv_m}")
                else:
                    st.markdown(_mv_m)
                _nl = _net_line_safe(p)
                if _nl:
                    st.markdown(f"**{_nl}**")
    # Precheck TP/SL rule (Dec 1 entry rule — this reverses
    # the earlier check - 1 min rule: entered AT CHECK TIME,
    # TP/SL from the check-time price). Before the check the
    # label alone rides here; at/after the check the
    # re-calculated TP/SL ride with it.
    if kind == "precheck":
        _pt = result.get("precheck_tpsl")
        if isinstance(_pt, dict) and _pt.get("label"):
            if _pt.get("basis") == "precheck_price":
                st.caption(f"⏰ Entry at check time — "
                           f"{_pt['label']}.")
            else:
                st.markdown(
                    f"**Entry at check time — TP "
                    f"{float(_pt['tp_px']):.5f} · SL "
                    f"{float(_pt['sl_px']):.5f}** · "
                    f"{_pt['label']}")
    # Full-way test verdict beside the signal (user order
    # 2026-11-28): PASS for a completed evaluation (a
    # NO SIGNAL with PASS is a valid, different statement
    # from DATA ERROR), FAIL with the reason for a DATA
    # ERROR. Nothing is shown when there is no verdict.
    _tst_b, _tsr_b = _eval_test_status(res)
    if _tst_b == "PASS":
        st.caption(
            "✅ Full-way test: PASS — the full signal "
            "chain evaluated all 28 symbols for this slot.")
    elif _tst_b == "FAIL":
        st.caption(
            f"⛔ Full-way test: FAIL — {_tsr_b}")
    if res.get("basis"):
        st.caption(
            f"Data basis: {_basis_label(res['basis'])}")
    if result.get("method") == "synthesized":
        st.caption(
            "Check-moment method: the H1 entry bar was not "
            "in the loaded data, so the entry was synthesized "
            "from the signal close — the same method as the "
            "live final at the check moment.")
    if result.get("method") == "early":
        st.caption(
            "Early read: the M15 entry bar has not closed yet, "
            "so this uses the last closed M15 bar with the "
            "entry synthesized flat at its close — the same "
            "method as the precheck. Re-calculate at the check "
            "time for the final read.")
    # Finnhub verification stamp (user order 2026-11-28):
    # the cross-check verdict under a calculated check,
    # worded by OpenRouter when configured, else the plain
    # verdict text. Cached on the result dict, so re-renders
    # never re-call. Absent entirely when Finnhub is not
    # configured — the block then renders exactly as before.
    _ver = result.get("verification") if kind == "check" \
        else None
    if _ver and _ver.get("status") in ("AGREE", "DISAGREE"):
        if "verification_line" not in result:
            try:
                from core.data import narration as _narr_v
                from core.data.finnhub_verify import (
                    verdict_text as _vtext)
                result["verification_line"] = _narr_v.one_line(
                    "verification_stamp",
                    {"verdict": _ver.get("status"),
                     "compared": _ver.get("compared"),
                     "worst": [s for s, _d in
                               (_ver.get("worst") or [])]},
                    fallback=_vtext(_ver))
            except Exception:
                result["verification_line"] = None
        if result.get("verification_line"):
            st.caption(
                f"\U0001F50E {result['verification_line']}")
    st.markdown("**COMPARE WITH MEMORY**")
    if past.get("kind") == "pick":
        _tpsl_p = _tpsl_text(
            past.get("symbol"), past.get("direction"),
            past.get("entry_px"), tp_pips=past.get("tp_pips"),
            sl_pips=past.get("sl_pips"))
        _past_net = _floating_net_text_safe(
            past.get("symbol"), past.get("direction"),
            past.get("entry_px"))
        st.markdown(
            f"Recorded in the walked memory: "
            f"**{past['symbol']} {past['direction']} @ "
            f"{past['entry_px']:.5f}**"
            + (f" \u00b7 {_tpsl_p}" if _tpsl_p else "")
            + f" \u00b7 {_moved_text_safe(past.get('symbol'), past.get('direction'), past.get('entry_px'))}"
            + (f" \u00b7 {_past_net}" if _past_net else ""))
    elif past.get("kind") == "no_signal":
        st.markdown(
            "Recorded in the walked memory: **NO SIGNAL**")
    else:
        st.markdown(
            "Recorded in the walked memory: — (no result "
            "recorded for this slot)")
    st.markdown(result["compare"])


def _render_manual_check_calculate(st, state, month):
    """Section 1 add-on: CHOOSE a slot + CALCULATE button +
    progress bar + memory compare, under the live check
    table."""
    from core.replay_section import (
        _default_replay_date, _next_slot_index, slots_for_date)
    st.markdown("---")
    st.markdown("**🧮 Calculate a chosen check**")
    st.caption(
        "Pick a date and check time, then Calculate: the app "
        "loads that slot's candles, calculates the check for "
        "it, and compares the result with the walked memory's "
        "recorded result for the same slot. The live table "
        "above is unchanged. From 10 minutes before a check "
        "time, Calculate runs on the last closed bars (early "
        "read).")
    d = st.date_input("Date", value=_default_replay_date(),
                      key=f"manual_check_date_{month}")
    slots = slots_for_date(d)
    if not slots:
        st.caption("No check times on this date (weekend).")
        return
    labels = [lbl for _ts, lbl in slots]
    # Dec 1: default to the next upcoming check time today.
    choice = st.selectbox("Check time", labels,
                          index=_next_slot_index(slots),
                          key=f"manual_check_slot_{month}")
    slot = {lbl: ts for ts, lbl in slots}[choice]
    res_key = f"manual_check_result_{month}"
    _mjob_key = f"manual_check_job_{month}"
    if st.button("Calculate check",
                 key=f"manual_check_btn_{month}"):
        # FIX Dec 1 (freeze): Calculate NO LONGER runs on the UI
        # thread — it starts a background job. The page stays
        # live; the result appears below (via the 5 s poll) when
        # the job finishes. Same calculation, same compare.
        from core.check_async_20261201 import (
            ensure_job as _mc_ensure, job_key as _mc_key)
        _mk = _mc_key("manual-check", month, str(slot))
        try:
            state[_mjob_key] = _mk
        except Exception:
            pass
        _mc_ensure(
            state, key=_mk,
            target=lambda _detached, _m=month, _s=slot: (
                _manual_check_calculate(_m, _s, state=_detached)),
            restart_terminal=True)
    # Job status / claim — runs on every render, never fetches.
    try:
        from core.check_async_20261201 import (
            claim_result as _mc_claim, get_job as _mc_get,
            mark_claimed as _mc_mark,
            progress_frac as _mc_frac, progress_text as _mc_text)
        _mk2 = state.get(_mjob_key)
        if _mk2:
            _mjob = _mc_get(_mk2)
            _mclaimed = _mc_claim(state, _mk2)
            if _mclaimed is not None:
                _mres = _mclaimed.get("result")
                _merr = _mclaimed.get("error")
                if _merr is not None:
                    st.session_state[res_key] = {
                        "slot": slot,
                        "check": {"status": "DATA ERROR",
                                  "missing": (f"calculation failed: "
                                              f"{_merr}")},
                        "past": {"kind": "none"},
                        "compare": ("Not compared — the calculation "
                                    "did not run."),
                        "method": "full"}
                elif _mres is not None:
                    st.session_state[res_key] = _mres
                    # The worker published to its detached state —
                    # re-publish on the UI thread so Sections 1/2
                    # and Replay share the ONE signal.
                    try:
                        from core.shared_signal_20261201 import (
                            publish_signal as _mc_pub)
                        _mc_pub(state, "check", _mres.get("check"),
                                slot, slot.date(), "manual-check")
                    except Exception:
                        pass
                _mc_mark(state, _mk2, _mclaimed.get("run_id"))
            elif _mjob is not None \
                    and _mjob.get("status") == "running":
                _mfrac = _mc_frac(_mjob)
                st.caption(
                    f"⏳ Calculating check in background — "
                    f"{_mc_text(_mjob)}. The dashboard stays "
                    f"live; the result appears below when ready.")
                if _mfrac is not None:
                    st.progress(_mfrac)
    except Exception:
        pass
    result = st.session_state.get(res_key)
    if result and str(result.get("slot")) == str(slot):
        _render_manual_result_block(st, result, "check")


def _last_passed_check_slot(month):
    """(slot_ts, label) of the most recent check time that has
    already passed (weekday slots, scan back 21 days), or None.
    Liam Dec 14, 5:13 PM: clicking precheck signal ALWAYS gives
    a signal, even outside the check-time range -- the signal
    of the LAST check time."""
    import datetime as _dt_lc
    import pandas as _pd_lc
    try:
        from core.replay_section import slots_for_date as _sfd_lc
        now = _pd_lc.Timestamp(
            _dt_lc.datetime.now(_dt_lc.timezone.utc)).tz_localize(None)
        d = now.date()
        for _ in range(21):
            passed = [(ts, lbl) for ts, lbl in _sfd_lc(d)
                      if _pd_lc.Timestamp(ts) <= now]
            if passed:
                return passed[-1]
            d = d - _dt_lc.timedelta(days=1)
    except Exception:
        pass
    return None


def _render_live_exit_together(st):
    """Dashboard live exit countdown TOGETHER with the precheck
    signal (Liam Dec 14, 5:13 PM): EXIT FIRST + STILL OPEN,
    48h exit symbol + countdown, shown from 30 min before the
    check and after the precheck signal -- not separate.
    Reads the AUTO LIVE cache only; never fetches here."""
    try:
        from core.auto_replay_section import (
            render_live_exit_countdown as _rlec)
        _rlec(st)
    except Exception:
        pass


def _render_precheck_last_check_button(st, state, month):
    """Always-available precheck signal button (Liam Dec 14,
    5:13 PM): click any time, even outside the check range,
    and get the LAST check time's precheck signal, with the
    dashboard live exit countdown together under it."""
    found = _last_passed_check_slot(month)
    if not found:
        st.caption("No past check time found for the last-check "
                   "precheck signal.")
        return
    slot, label = found
    res_key = f"lastcheck_pre_result_{month}"
    job_key_state = f"lastcheck_pre_job_{month}"
    if st.button(f"🔵 Precheck signal — last check ({label})",
                 key=f"lastcheck_pre_btn_{month}"):
        from core.check_async_20261201 import (
            ensure_job as _lc_ensure, job_key as _lc_key)
        _pk = _lc_key("lastcheck-precheck", month, str(slot))
        try:
            state[job_key_state] = _pk
        except Exception:
            pass
        _lc_ensure(
            state, key=_pk,
            target=lambda _detached, _m=int(month), _s=slot: (
                _manual_precheck_calculate(_m, _s, state=_detached)),
            restart_terminal=True,
            serialize_key="precheck-day-log-20261201")
    try:
        from core.check_async_20261201 import (
            claim_result as _lc_claim, get_job as _lc_get,
            mark_claimed as _lc_mark,
            progress_frac as _lc_frac, progress_text as _lc_text)
        _pk2 = state.get(job_key_state)
        if _pk2:
            _job = _lc_get(_pk2)
            _claimed = _lc_claim(state, _pk2)
            if _claimed is not None:
                _res = _claimed.get("result")
                _err = _claimed.get("error")
                if _err is not None:
                    st.session_state[res_key] = {
                        "slot": slot,
                        "precheck": {"status": "DATA ERROR",
                                     "missing": (f"calculation failed: "
                                                 f"{_err}")},
                        "past": {"kind": "none"},
                        "compare": ("Not compared — the calculation "
                                    "did not run.")}
                elif _res is not None:
                    st.session_state[res_key] = _res
                _lc_mark(state, _pk2, _claimed.get("run_id"))
            elif _job is not None and _job.get("status") == "running":
                st.caption(
                    f"⏳ Last-check precheck calculating in "
                    f"background — {_lc_text(_job)}. The signal "
                    f"appears below when ready.")
                _frac = _lc_frac(_job)
                if _frac is not None:
                    st.progress(_frac)
    except Exception:
        pass
    result = st.session_state.get(res_key)
    if result and str(result.get("slot")) == str(slot):
        st.markdown(f"**Last check precheck signal — {label}**")
        _render_manual_result_block(st, result, "precheck")
        # Dashboard live together, not separate (Dec 14 order).
        _render_live_exit_together(st)


def _render_precheck_manual_calculate(st, state, month):
    """Section 2 add-on: CHOOSE a slot + CALCULATE button +
    progress bar + memory compare, under the live precheck
    blocks."""
    from core.replay_section import (
        _default_replay_date, _next_slot_index, slots_for_date)
    st.markdown("---")
    st.markdown("**🧮 Calculate a chosen precheck**")
    st.caption(
        "Pick a date and check time, then Calculate: the app "
        "calculates the precheck for that slot (candles cut "
        "at the signal close, entry synthesized — the early "
        "read) and compares it with the walked memory's "
        "recorded check for the same slot. The automatic "
        "precheck above is unchanged. The precheck signal is "
        "entered at check time; its TP/SL are re-calculated "
        "at the check-time price.")
    d = st.date_input("Date", value=_default_replay_date(),
                      key=f"manual_pre_date_{month}")
    slots = slots_for_date(d)
    if not slots:
        st.caption("No check times on this date (weekend).")
        return
    labels = [lbl for _ts, lbl in slots]
    # Dec 1: default to the next upcoming check time today.
    choice = st.selectbox("Check time", labels,
                          index=_next_slot_index(slots),
                          key=f"manual_pre_slot_{month}")
    slot = {lbl: ts for ts, lbl in slots}[choice]
    res_key = f"manual_pre_result_{month}"
    _pjob_key = f"manual_pre_job_{month}"
    if st.button("Calculate precheck",
                 key=f"manual_pre_btn_{month}"):
        # FIX Dec 1 (freeze): Calculate NO LONGER runs on the UI
        # thread — it starts a background job. The page stays
        # live; the result appears below (via the 5 s poll) when
        # the job finishes. Same calculation, same compare.
        from core.check_async_20261201 import (
            ensure_job as _mp_ensure, job_key as _mp_key)
        _pk = _mp_key("manual-precheck", month, str(slot))
        try:
            state[_pjob_key] = _pk
        except Exception:
            pass
        _mp_ensure(
            state, key=_pk,
            target=lambda _detached, _m=month, _s=slot: (
                _manual_precheck_calculate(_m, _s, state=_detached)),
            restart_terminal=True,
            serialize_key="precheck-day-log-20261201")
    # Job status / claim — runs on every render, never fetches.
    try:
        from core.check_async_20261201 import (
            claim_result as _mp_claim, get_job as _mp_get,
            mark_claimed as _mp_mark,
            progress_frac as _mp_frac, progress_text as _mp_text)
        _pk2 = state.get(_pjob_key)
        if _pk2:
            _pjob = _mp_get(_pk2)
            _pclaimed = _mp_claim(state, _pk2)
            if _pclaimed is not None:
                _pres = _pclaimed.get("result")
                _perr = _pclaimed.get("error")
                if _perr is not None:
                    st.session_state[res_key] = {
                        "slot": slot,
                        "precheck": {"status": "DATA ERROR",
                                     "missing": (f"calculation failed: "
                                                 f"{_perr}")},
                        "past": {"kind": "none"},
                        "compare": ("Not compared — the calculation "
                                    "did not run.")}
                elif _pres is not None:
                    st.session_state[res_key] = _pres
                    # The worker published to its detached state —
                    # re-publish on the UI thread so Sections 1/2
                    # and Replay share the ONE signal.
                    try:
                        from core.shared_signal_20261201 import (
                            publish_signal as _mp_pub)
                        _mp_pub(state, "precheck",
                                _pres.get("precheck"),
                                slot, slot.date(), "manual-precheck")
                    except Exception:
                        pass
                _mp_mark(state, _pk2, _pclaimed.get("run_id"))
            elif _pjob is not None \
                    and _pjob.get("status") == "running":
                _pfrac = _mp_frac(_pjob)
                st.caption(
                    f"⏳ Calculating precheck in background — "
                    f"{_mp_text(_pjob)}. The dashboard stays "
                    f"live; the result appears below when ready.")
                if _pfrac is not None:
                    st.progress(_pfrac)
    except Exception:
        pass
    result = st.session_state.get(res_key)
    if result and str(result.get("slot")) == str(slot):
        _render_manual_result_block(st, result, "precheck")


def _render_combined_signals_table(st, state, month):
    """Live month signals table (unchanged) + the manual
    CHOOSE/CALCULATE block appended underneath (user order
    2026-11-27). Returns the live payload (or None)."""
    payload = _render_combined_signals_table_live(st, state,
                                                  month)
    # FIX Dec 1: a failed Section 1 Calculate must SAY so,
    # never vanish silently.
    try:
        _render_manual_check_calculate(st, state, month)
    except Exception as _s1_exc:
        st.error(f"Section 1 Calculate failed: "
                 f"{type(_s1_exc).__name__}: {_s1_exc}")
    return payload


def _render_combined_signals_table_live(st, state, month):
    """Month signals table (best-only since 2026-11-06).

    Shows the month's BEST system's pick at the latest check.
    Mirrors the incumbent panels' persistence: the most recent
    stored window stays visible until a newer window arrives.
    Returns the payload dict (or None) for the download buttons.
    """
    import datetime as _dt
    import pandas as _pd
    cfg = _COMBINED_CFG[month]
    try:
        hours = _combined_check_hours(month)
    except Exception:
        # Last-resort grid = the CURRENT registry check hours (UTC),
        # one triple per month (2026-11-16 migration).
        hours = {1: (11, 13, 17), 2: (11, 13, 16), 3: (11, 16, 17),
                 4: (16, 17, 18), 5: (0, 16, 18), 6: (1, 15, 18),
                 7: (15, 17, 18), 8: (1, 16, 17), 9: (1, 11, 18),
                 10: (15, 17, 18), 11: (13, 15, 17), 12: (11, 13, 14)}[month]
    try:
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        payload = state.get(cfg["state_key"])
        if not isinstance(payload, dict):
            payload = None
        stored_win = None
        if payload is not None:
            try:
                stored_win = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                stored_win = None
        latest_win = _latest_entry_window_utc(now_utc, hours=hours)
        live_ok = in_check_window(month, now_utc)
        # AUTO-CALCULATE ON OPEN (user order 2026-11-25), narrowed
        # by the speed order 2026-11-28: opening the app must reach
        # the dashboard in seconds with NO network fetch outside a
        # check/precheck window, so the on-open evaluation now runs
        # ONLY inside the live check window (where it is scoped to
        # that window's symbols/timeframes, as before). Outside the
        # window the stored payload below renders unchanged -- the
        # last-known state -- and the Refresh button remains the
        # explicit way to force a fresh fetch. Inside the live
        # window the old rule is unchanged: evaluate the latest
        # check once per session per window (session flag), so
        # reruns do not re-fetch again and again.
        _open_key = f"auto_calc_on_open::{month}::{latest_win}"
        _auto_on_open = (
            latest_win is not None
            and (stored_win is None or stored_win != latest_win
                 or _payload_data_failed(payload))
            and not state.get(_open_key))
        fresh_this_window = False
        _ck_job = None
        # FIX Dec 1 (freeze): the Refresh button's forced refresh
        # is honoured here (peek, do not pop yet — the job below
        # pops it once the forced job has started).
        _force_refresh = False
        try:
            _force_refresh = bool(
                state.get("force_signal_refresh", False))
        except Exception:
            _force_refresh = False
        if (live_ok
                and latest_win is not None
                and (stored_win is None or stored_win != latest_win
                or _payload_data_failed(payload) or _force_refresh)
                and (_force_refresh
                     or not _combined_recent_fail(
                         latest_win, state, month))
                and _c22_data_loaded(state)):
            # The check evaluation NEVER runs on the UI thread any
            # more: it runs on a background daemon thread
            # (core.check_async_20261201). This render only
            # starts/claims the job and shows live progress — the
            # page stays responsive while the Twelve load runs.
            # If it is slow, the progress line below moves and the
            # signal appears when ready. Same evaluation, same
            # payload, same fail marking as before.
            from core.check_async_20261201 import (
                claim_result as _ck_claim,
                ensure_job as _ck_ensure,
                get_job as _ck_get,
                job_key as _ck_key,
                mark_claimed as _ck_mark,
            )
            _ck_key = _ck_key("check", month, str(latest_win))
            _ck_job = _ck_ensure(
                state, key=_ck_key,
                target=_evaluate_combined_window,
                args=(month, int(latest_win.hour)),
                kwargs={"day": latest_win.normalize()},
                restart_terminal=True,
                force_refresh=_force_refresh)
            if _force_refresh:
                try:
                    state.pop("force_signal_refresh", None)
                except Exception:
                    pass
            _claimed = _ck_claim(state, _ck_key)
            if _claimed is not None:
                _res, _err = (_claimed.get("result"),
                              _claimed.get("error"))
                if _err is not None:
                    _combined_mark_fail(latest_win, state, month)
                    try:
                        state[_open_key] = True
                    except Exception:
                        pass
                    _ck_mark(state, _ck_key, _claimed.get("run_id"))
                    _ck_job = _ck_get(_ck_key)
                elif _res is not None:
                    _stored = False
                    try:
                        state[cfg["state_key"]] = _res
                        state[_open_key] = True
                        _stored = True
                    except Exception:
                        _stored = False
                    if _stored:
                        _ck_mark(state, _ck_key,
                                 _claimed.get("run_id"))
                        payload = _res
                        fresh_this_window = True
                        if _payload_data_failed(_res):
                            _combined_mark_fail(
                                latest_win, state, month)
                else:
                    _combined_mark_fail(latest_win, state, month)
                    try:
                        state[_open_key] = True
                    except Exception:
                        pass

        # CHECK SIGNAL IN BOXES, NOT A TABLE (user order 2026-11-16
        # 23:26 MMT): the check signals show like the precheck -- as
        # glass box cards, one per check time, the row's fields as
        # stacked lines. Same data, same renderers, same evaluation
        # -- only the presentation changes. No st.table is used
        # here anymore.
        st.markdown(
            f"<div style='border:2px solid #0f172a;border-radius:10px;"
            f"padding:10px 14px;margin:6px 0;'>"
            f"<span style='font-size:1.35rem;font-weight:700;'>"
            f"\U0001F3AF {cfg['month_name']} signals \u2014 "
            f"{cfg['best_label']} (Best only)</span></div>",
            unsafe_allow_html=True)
        # FIX Dec 1 (freeze): live progress while the background
        # check job runs — the page never sits dead. The stored
        # signal above (if any) stays visible meanwhile.
        try:
            if _ck_job is not None \
                    and _ck_job.get("status") == "running":
                from core.check_async_20261201 import (
                    progress_frac as _ck_frac,
                    progress_text as _ck_text)
                st.caption(
                    f"⏳ Check calculating in background — "
                    f"{_ck_text(_ck_job)}. The dashboard stays "
                    f"live; the signal appears below when ready.")
                _ck_frac = _ck_frac(_ck_job)
                if _ck_frac is not None:
                    st.progress(_ck_frac)
        except Exception:
            pass
        if not live_ok:
            st.caption(_check_window_note(month, now_utc))
        win_ts = None
        if payload is not None:
            try:
                win_ts = _pd.Timestamp(payload.get("window_utc")).tz_localize(None)
            except Exception:
                win_ts = None
        if payload is None or win_ts is None:
            st.info(f"Waiting for the first {cfg['month_name']} entry "
                    "window -- signals will appear here and stay visible until "
                    "a newer window arrives.")
            return None
        age_min = int((now_utc - win_ts).total_seconds() // 60)
        try:
            mins_ago = max(0, int((now_utc - payload["evaluated_at_utc"]).total_seconds() // 60))
        except Exception:
            mins_ago = 0
        live_tag = " \u00b7 <b style='color:#16a34a;'>LIVE</b>" if fresh_this_window else ""
        st.markdown(
            _window_header_html(payload, win_ts, age_min, mins_ago,
                                cfg["best_id"], live_tag),
            unsafe_allow_html=True,
        )
        # Data-load honesty (user order 2026-11-16): if anything the
        # signal stands on could not be loaded (e.g. Volume), say so
        # here, with the signal -- never silently. The payload's own
        # stamped status describes the data THIS window was built
        # from; fall back to the live state summary for payloads
        # stored before the stamp existed.
        _render_data_load_status(
            st, payload.get("data_load_status")
            or _load_status_summary(state))
        disp = payload.get("signals")
        has_disp = isinstance(disp, _pd.DataFrame) and not disp.empty
        if has_disp:
            try:
                state[cfg["state_key"] + ":last_entry"] = {
                    "window_mmt": payload.get("window_mmt"),
                    "window_utc": payload.get("window_utc"),
                    "signals": disp,
                }
            except Exception:
                pass
            st.success(
                f"\U0001F7E2 BEST pick -- shown from the Best system "
                f"({cfg['best_label']}).")
            _render_check_signal_boxes(
                st, disp, payload.get("window_mmt"), cfg["best_label"])
        else:
            n_eval = payload.get("n_evaluable", 20)
            if _payload_data_failed(payload):
                st.error(f"\u26a0\ufe0f Price data incomplete for this window -- only {n_eval}/{_C22_N_REQ} symbols "
                         f"are ready. Check calculation is incomplete. "
                         f"Refreshing automatically; if it persists, check the data connection. {_diag_notes(payload)}")
                _render_check_empty_box(
                    st, payload.get("window_mmt"), cfg["best_label"],
                    "\u26a0\ufe0f DATA INCOMPLETE",
                    f"Price data incomplete for this window \u2014 only "
                    f"{n_eval}/{_C22_N_REQ} symbols are ready. Check "
                    f"calculation is incomplete.")
                # CHECK-TIME FORCE-SHOW: the second-best line
                # rides under the data-failure error (labelled
                # with its bar when it came from the last
                # completed bar). A data-failure window is NOT
                # filled -- no entry is taken from it.
                _render_second_best(st, payload.get("second_best"))
            elif payload.get("filled_entry"):
                # APP FILL (user order 2026-11-17 00:06 MMT): no
                # equation fired, so the second-best is TAKEN as
                # this check's entry -- the force-show line has
                # become the filled entry itself, shown as an
                # entry box with its levels and nearly-met %.
                st.success(
                    f"\U0001F7E2 ENTRY \u2014 FILLED (second-best) "
                    f"-- no equation fired at this check, so the "
                    f"second-best is taken as the entry "
                    f"(fill rule).")
                _render_check_filled_box(
                    st, payload.get("filled_entry"),
                    payload.get("window_mmt"), cfg["best_label"])
                st.caption(
                    "Filled entry (user order 2026-11-17): the "
                    "second-best is traded as a real entry, so "
                    "every check delivers an entry \u2014 3 "
                    "entries per day. Filled entries are NOT part "
                    "of the validated books; the validated record "
                    "is the fired picks.")
            else:
                st.info(f"No entry at this check -- the Best system "
                        f"({cfg['best_label']}) fired nothing.")
                _render_check_empty_box(
                    st, payload.get("window_mmt"), cfg["best_label"],
                    "NOSIGNAL \u2014 no entry at this check",
                    "No entry at this check \u2014 the Best system "
                    "fired nothing.")
                # CHECK-TIME FORCE-SHOW (user requirement,
                # restated 2026-11-16 19:52 MMT): a bare
                # no-entry is never the whole output -- the
                # second-best / nearest-met line rides under the
                # plain no-entry note (this branch remains for
                # windows with no candidate to fill from).
                _render_second_best(st, payload.get("second_best"))
        # 28-symbol readiness grid for this window (user
        # order 2026-11-28): coloured cells from the stored
        # ranking — display only.
        _render_readiness_grid(st, payload)
        return payload
    except Exception:
        _p = state.get(_COMBINED_CFG[month]["state_key"])
        return _p if isinstance(_p, dict) else None


def _render_sep_combined_signals_table(st, state):
    return _render_combined_signals_table(st, state, 9)


def _render_dec_combined_signals_table(st, state):
    return _render_combined_signals_table(st, state, 12)


def _render_nov_combined_signals_table(st, state):
    return _render_combined_signals_table(st, state, 11)


def _render_jan_combined_signals_table(st, state):
    return _render_combined_signals_table(st, state, 1)


def _render_apr_combined_signals_table(st, state):
    return _render_combined_signals_table(st, state, 4)


def _render_may_combined_signals_table(st, state):
    return _render_combined_signals_table(st, state, 5)


def _render_jun_combined_signals_table(st, state):
    return _render_combined_signals_table(st, state, 6)


def _render_mar_combined_signals_table(st, state):
    return _render_combined_signals_table(st, state, 3)


def _render_aug_combined_signals_table(st, state):
    return _render_combined_signals_table(st, state, 8)


def _render_oct_combined_signals_table(st, state):
    return _render_combined_signals_table(st, state, 10)


def _render_feb_combined_signals_table(st, state):
    return _render_combined_signals_table(st, state, 2)


def _render_jul_combined_signals_table(st, state):
    return _render_combined_signals_table(st, state, 7)


def _render_combined_download_buttons(st, payload, month):
    """CSV + Excel downloads for the displayed combined signals."""
    cfg = _COMBINED_CFG[month]
    try:
        import pandas as _pd
        if not isinstance(payload, dict):
            return
        disp = payload.get("signals")
        if disp is None or not isinstance(disp, _pd.DataFrame) or disp.empty:
            return
        export = disp.copy()
        export["Window MMT"] = payload.get("window_mmt", "")
        export["Source"] = payload.get("source_label", "")
        export["Source system"] = payload.get("source_system", "")
        try:
            export["Evaluated (UTC)"] = _pd.Timestamp(
                payload.get("evaluated_at_utc")).strftime("%Y-%m-%d %H:%M")
        except Exception:
            export["Evaluated (UTC)"] = ""
        fname_base = f"{cfg['dl_base']}_{payload.get('window_mmt', 'na').replace(':', '')}MMT"
        try:
            csv = export.to_csv(index=False, encoding="utf-8")
        except Exception as exc:
            st.error(f"{cfg['month_name']} combined CSV could not be prepared: {type(exc).__name__}: {exc}")
            csv = None
        if csv is not None:
            st.download_button(
                label=f"\U0001F4E5 Download {cfg['month_name']} signals CSV",
                data=csv,
                file_name=f"{fname_base}.csv",
                mime="text/csv",
                key=f"dl_{cfg['sysid']}_csv_v1",
            )
        try:
            from io import BytesIO as _Bio
            bio = _Bio()
            with _pd.ExcelWriter(bio, engine="openpyxl") as _xw:
                export.to_excel(_xw, index=False, sheet_name=cfg["sheet"])
            st.download_button(
                label=f"\U0001F4E5 Download {cfg['month_name']} signals Excel",
                data=bio.getvalue(),
                file_name=f"{fname_base}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key=f"dl_{cfg['sysid']}_xlsx_v1",
            )
        except Exception:
            pass
    except Exception:
        return


def render_sep_combined_download_buttons(st, payload):
    return _render_combined_download_buttons(st, payload, 9)


def render_dec_combined_download_buttons(st, payload):
    return _render_combined_download_buttons(st, payload, 12)


def render_nov_combined_download_buttons(st, payload):
    return _render_combined_download_buttons(st, payload, 11)


def render_jan_combined_download_buttons(st, payload):
    return _render_combined_download_buttons(st, payload, 1)


def render_apr_combined_download_buttons(st, payload):
    return _render_combined_download_buttons(st, payload, 4)


def render_mar_combined_download_buttons(st, payload):
    return _render_combined_download_buttons(st, payload, 3)


def render_may_combined_download_buttons(st, payload):
    return _render_combined_download_buttons(st, payload, 5)


def render_jun_combined_download_buttons(st, payload):
    return _render_combined_download_buttons(st, payload, 6)


def render_aug_combined_download_buttons(st, payload):
    return _render_combined_download_buttons(st, payload, 8)


def render_oct_combined_download_buttons(st, payload):
    return _render_combined_download_buttons(st, payload, 10)


def render_feb_combined_download_buttons(st, payload):
    return _render_combined_download_buttons(st, payload, 2)


def render_jul_combined_download_buttons(st, payload):
    return _render_combined_download_buttons(st, payload, 7)


# ============================================================================
# POSSIBLE (pre-check) -- additive display only (user order 2026-10-28).
#
# Mirrors the chat prep reads (live_trader/prep_check.py) inside the app:
# for the visible panel's NEXT upcoming check, evaluate the panel's own
# combined system (core.signal_mode.evaluate_combined_entries -- the
# exact path the combined panels use; best-only months run best-only)
# with the still-forming signal candle treated as final plus a
# synthetic entry bar (open = current price). Stress-test: shift the
# signal candle close by +/-25% and +/-50% of that candle's range
# (expanding high/low to include the shifted close), re-evaluate, and
# count how many of the 4 stress versions keep the same top pick.
# This block NEVER feeds the panels' own signal output; every failure
# inside it is swallowed so the panel renders exactly as before.
# ============================================================================

_PRECHECK_STATE_KEY = "precheck_possible_v1"
_PRECHECK_PCT = {4: (85, "high"), 3: (70, "medium-high"),
                 2: (55, "medium"), 1: (45, "low-medium"),
                 0: (35, "low")}


def _precheck_next_check(check_hours, now_utc):
    """Next pre-check label (day + hour:30, naive UTC).

    The first check whose ENTRY candle (label - 30m) has not opened
    yet: once the entry candle opens, that check is the panel's own
    live window, so the pre-check targets the following one. Scans
    8 days ahead, skipping weekends -- the app's entry windows are
    weekday-only (see check_refresh_interval_ms)."""
    import pandas as _pd
    horizon = now_utc + _pd.Timedelta(minutes=30)
    for offset in range(8):
        day = now_utc.normalize() + _pd.Timedelta(days=offset)
        if day.weekday() >= 5:
            continue
        for hour in sorted(int(h) for h in check_hours):
            label = day + _pd.Timedelta(hours=int(hour), minutes=30)
            if label > horizon:
                return label
    return None


def _precheck_build_frames(frames, sig_stamp, ent_stamp, delta_frac):
    """Copies of frames prepared for one pre-check evaluation.

    For every symbol whose frame holds the signal candle: the signal
    close is shifted by delta_frac of the candle's own range (0.0 for
    the base read) with high/low expanded to include it, and the entry
    bar is set to a synthetic bar at that close (created when the real
    entry candle has not opened yet). Symbols without the signal
    candle pass through as plain copies (their equations cannot fire,
    exactly as in the panel's own evaluation)."""
    import pandas as _pd
    out = {}
    for sym, frame in (frames or {}).items():
        if frame is None:
            out[sym] = frame
            continue
        g = frame.copy()
        try:
            if sig_stamp in g.index:
                rng = (float(g.loc[sig_stamp, "High"])
                       - float(g.loc[sig_stamp, "Low"]))
                close = float(g.loc[sig_stamp, "Close"]) + float(delta_frac) * rng
                g.loc[sig_stamp, "Close"] = close
                g.loc[sig_stamp, "High"] = max(
                    float(g.loc[sig_stamp, "High"]), close)
                g.loc[sig_stamp, "Low"] = min(
                    float(g.loc[sig_stamp, "Low"]), close)
                if ent_stamp in g.index:
                    g.loc[ent_stamp, ["Open", "High", "Low", "Close"]] = close
                else:
                    row = g.iloc[[-1]].copy()
                    row.index = _pd.DatetimeIndex([ent_stamp])
                    for _col in ("Open", "High", "Low", "Close"):
                        row[_col] = close
                    g = _pd.concat([g, row]).sort_index(kind="stable")
        except Exception:
            pass
        out[sym] = g
    return out


def _precheck_top(entries):
    """(symbol, direction, entry_px, tp_pips, sl_pips, is_second) of
    the first selected entry, or None when nothing was selected (or
    the evaluator flagged incomplete feature data)."""
    import pandas as _pd
    if entries is None or not isinstance(entries, _pd.DataFrame) or entries.empty:
        return None
    try:
        if entries.attrs.get("status"):
            return None
        r = entries.iloc[0]
        second = False
        try:
            second = bool(r.get("is_second_best"))
        except Exception:
            second = False
        return (str(r["symbol"]).upper(), str(r["direction"]).upper(),
                float(r["entry_px"]), float(r["tp_pips"]),
                float(r["sl_pips"]), second)
    except Exception:
        return None


def _precheck_gate_20261201(month):
    """(check_label) if the precheck may run NOW, else None.

    FIX Dec 1 (freeze): the gate from _compute_precheck_possible,
    extracted so the renderer can test it on the UI thread WITHOUT
    fetching — the fetch itself now runs on a background job.
    Never fetches, never raises."""
    import datetime as _dt
    import importlib as _il
    import pandas as _pd
    try:
        _mname, _sysid, _nn, _code = _MONTH_PANEL_ORDER[int(month) - 1]
        _mod = _il.import_module(f"core.cycle{_nn}_best")
        check_hours = getattr(_mod, f"CYCLE{str(_nn).upper()}_CHECK_HOURS")
        now_utc = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        check_label = _precheck_next_check(check_hours, _pd.Timestamp(now_utc))
        if check_label is None:
            return None
        # Gate (extended, user order 2026-11-16): the precheck runs
        # from 30 minutes BEFORE the check (the precheck window --
        # live fetching for precheck purposes starts at T-30) as well
        # as inside the check window itself, exactly as before. At
        # all other times it stays silent and fetches nothing.
        if not in_check_window(int(month)):
            _entry_naive = check_label - _pd.Timedelta(minutes=30)
            if not (_entry_naive - _pd.Timedelta(minutes=_PRECHECK_LEAD_MINUTES)
                    <= _pd.Timestamp(now_utc) < _entry_naive):
                return None
        return check_label
    except Exception:
        return None


def _compute_precheck_possible(month, state):
    """POSSIBLE (pre-check) result dict for one month panel, or None.

    Keys: status ('pick' | 'none' | 'no_data'), check_label, and for
    'pick' also symbol/direction/entry/sl/tp/pct/grade/second.
    Cached in session state against a fingerprint of the loaded
    candles, so re-renders recompute only when the data moved.
    Never raises."""
    import datetime as _dt
    import importlib as _il
    import pandas as _pd
    try:
        from core.signal_mode import evaluate_combined_entries
        # FIX Dec 1 (freeze): gate extracted (no fetch) — see
        # _precheck_gate_20261201. The rest is unchanged.
        check_label = _precheck_gate_20261201(int(month))
        if check_label is None:
            return None
        sig_stamp = check_label - _pd.Timedelta(hours=1, minutes=30)
        ent_stamp = check_label - _pd.Timedelta(minutes=30)
        frames, _latest_ts, _diag = _fetch_c22_frames(
            state, need_candles=[sig_stamp])
        if not frames:
            return {"status": "no_data", "check_label": check_label,
                    "data_load_status": _load_status_summary(state)}
        try:
            fp = (int(month), str(check_label), tuple(
                (sym, str(frames[sym].index.max()),
                 round(float(frames[sym]["Close"].iloc[-1]), 6))
                for sym in sorted(frames)
                if frames[sym] is not None and len(frames[sym])))
            cache = state.get(_PRECHECK_STATE_KEY)
            if isinstance(cache, dict):
                hit = cache.get(int(month))
                if isinstance(hit, dict) and hit.get("fp") == fp:
                    return hit.get("result")
        except Exception:
            fp = None
        # FIX Dec 2 (POSSIBLE ranks from the real M5 panel):
        # the precheck evaluation used to run with no M5, so its
        # strength read neutral (the same defect the Dec 1 check
        # fix removed from the CHECK path). Fetch the real M5
        # panel once (repository-first, then Twelve) and thread
        # it to the base + stress evaluations below; a failed
        # fetch keeps the old neutral behaviour.
        _m5_pc = None
        try:
            from core.check_candle_runtime import (
                fetch_m5_frames as _fetch_m5_pc)
            _m5_pc = _fetch_m5_pc(state, _CYCLE22_PANEL_SYMBOLS)
        except Exception:
            _m5_pc = None
        entries, _source = evaluate_combined_entries(
            int(month),
            _precheck_build_frames(frames, sig_stamp, ent_stamp, 0.0),
            check_label, open_symbols=(), m5_frames=_m5_pc)
        top = _precheck_top(entries)
        if top is None:
            result = {"status": "none", "check_label": check_label}
            # CHECK-TIME FORCE-SHOW (user requirement, restated
            # 2026-11-16 19:52 MMT): a bare "none yet" is never
            # the whole output -- attach the second-best /
            # nearest-met candidate, computed on the same
            # synthetic frames this precheck evaluated.
            result["second_best"] = _compute_second_best(
                int(month),
                _precheck_build_frames(frames, sig_stamp,
                                       ent_stamp, 0.0),
                check_label, state)
        else:
            same = 0
            for _d in (-0.5, -0.25, 0.25, 0.5):
                _e2, _s2 = evaluate_combined_entries(
                    int(month),
                    _precheck_build_frames(frames, sig_stamp, ent_stamp, _d),
                    check_label, open_symbols=(), m5_frames=_m5_pc)
                _t2 = _precheck_top(_e2)
                if _t2 is not None and _t2[0] == top[0] and _t2[1] == top[1]:
                    same += 1
            pct, grade = _PRECHECK_PCT[same]
            from core.cycle12_best import pip_size as _pip_size
            _pip = _pip_size(top[0])
            if top[1] == "BUY":
                _tp_x, _sl_x = top[2] + top[3] * _pip, top[2] - top[4] * _pip
            else:
                _tp_x, _sl_x = top[2] - top[3] * _pip, top[2] + top[4] * _pip
            result = {"status": "pick", "check_label": check_label,
                      "symbol": top[0], "direction": top[1],
                      "entry": top[2], "tp": _tp_x, "sl": _sl_x,
                      "dec": 3 if _pip >= 0.01 else 5,
                      "pct": pct, "grade": grade, "second": top[5],
                      # Dec 1 entry rule (reverses the earlier
                      # check - 1 min rule): entered AT CHECK
                      # TIME; TP/SL from the check-time price.
                      # Before the check the tp/sl above are
                      # from the precheck (last available)
                      # price.
                      "entry_rule": "enter_at_check_time",
                      "tpsl_basis": "precheck_price"}
        # Data-load honesty (user order 2026-11-16): stamp what
        # could not be loaded onto the fresh result (cached copies
        # carry it too; a fingerprint hit means the data has not
        # moved, so the stamp stays accurate).
        result["data_load_status"] = _load_status_summary(state)
        if fp is not None:
            try:
                cache = state.get(_PRECHECK_STATE_KEY)
                if not isinstance(cache, dict):
                    cache = {}
                cache[int(month)] = {"fp": fp, "result": result}
                state[_PRECHECK_STATE_KEY] = cache
            except Exception:
                pass
        # All-day precheck log (user order 2026-11-16): every fresh
        # precheck computation is recorded to the persistent day log
        # behind the "Today's precheck signals" table. Symbol + side
        # only for a pick (no prices, no score). Never raises.
        try:
            from core.precheck_day_log import record_precheck as _record_pc
            from core.signal_mode import MONTH_SYSTEMS as _MS_PC
            # Check-name unification (2026-11-16 fix, user order):
            # record the check by its locked grid label -- the entry
            # hour converted to MMT by _c22_window_mmt_label, the
            # same label the signals table uses -- NOT by the :30
            # evaluation label + 6:30, which recorded November's
            # 19:30 check as "20:00".
            _chk_mmt = _c22_window_mmt_label(
                int(_pd.Timestamp(check_label).hour))
            # Second-best into the day-log entry (user order
            # 2026-11-16 ~20:56 MMT): a no-entry precheck records
            # its force-shown second-best (symbol + side +
            # nearly-met %) on the row, so the day card's result
            # includes it. Going forward only -- old rows keep
            # their history untouched.
            _sb_log = None
            if result.get("status") == "none":
                _sb_r = result.get("second_best") or {}
                if _sb_r.get("symbol"):
                    _sb_log = (f"{_sb_r.get('direction', '')} "
                               f"{_sb_r['symbol']}").strip()
                    _pct_r = _sb_r.get("near_pct")
                    if isinstance(_pct_r, (int, float)):
                        _sb_log += f" \u00b7 nearly met {_pct_r:.0f}%"
                    elif _sb_r.get("near_text"):
                        _sb_log += f" \u00b7 {str(_sb_r['near_text'])}"
            # FIX Dec 2 (8:35 PM day-log mis-read): a 'no_data'
            # precheck (frames could not load) must NOT be
            # recorded -- record_precheck maps any non-pick status
            # to "No entry", so recording it would log a failed
            # load as a clean no-signal day. Only pick/none rows
            # are real evaluations.
            if result.get("status") in ("pick", "none"):
                _record_pc(
                    int(month), _MS_PC[int(month)], _chk_mmt,
                    result.get("status"),
                    symbol=result.get("symbol"),
                    direction=result.get("direction"),
                    second_best=_sb_log)
            # History save-back (user order 2026-11-27): the
            # precheck day log persists to GitHub like the
            # walk ledgers, so today's precheck signals
            # survive a redeploy.
            try:
                from core.data import github_saveback as _gsb2
                _gsb2.saveback_history_files()
            except Exception:
                pass
        except Exception:
            pass
        return result
    except Exception:
        return None


def _render_precheck_timer_box(st, month):
    """Clear glass timer box for the pre-check (user order
    2026-11-16): the next check time, the precheck start time
    (check - 30 min), and a live countdown -- to the precheck start
    before the window, to the next 1-minute refresh inside it, and
    a live marker during the check window. The countdown moves
    because the page auto-refreshes inside the precheck/check
    windows only. Display only; never raises."""
    try:
        import pandas as _pd
        sched = _precheck_schedule(month)
        if sched is None:
            return

        def _mmt(ts, fmt="%H:%M"):
            t = _pd.Timestamp(ts)
            try:
                return t.tz_convert("Asia/Yangon").strftime(fmt)
            except Exception:
                return (t.tz_convert("UTC")
                        + _pd.Timedelta(hours=6, minutes=30)).strftime(fmt)

        def _cd(s):
            s = max(0, int(s))
            return f"{s // 3600:02d}:{(s % 3600) // 60:02d}:{s % 60:02d}"

        chk = sched["next_check"]
        chk_txt = (f"{_mmt(chk)} MMT<br>"
                   f"<span style='font-size:11px;'>{_mmt(chk, '%a %d %b')}</span>")
        start_txt = (f"{_mmt(sched['precheck_start'])} MMT<br>"
                     f"<span style='font-size:11px;'>30 min before the check</span>")
        if sched["phase"] == "precheck":
            status = (f"<b>\U0001f7e2 PRECHECK LIVE</b><br>"
                      f"<span style='font-size:11px;'>next refresh in "
                      f"{_cd(sched.get('to_refresh_s') or 0)} · check in "
                      f"{_cd(sched['to_check_s'])}</span>")
        elif sched["phase"] == "live":
            status = (f"<b>\U0001f7e2 CHECK WINDOW LIVE</b><br>"
                      f"<span style='font-size:11px;'>the final signal is "
                      f"computed in the panel above</span>")
        else:
            status = (f"<b>⏳ PRECHECK STARTS IN</b><br>"
                      f"<span style='font-size:11px;'>{_cd(sched['to_start_s'])}"
                      f" · then refreshes every 1 min</span>")
        # Expected-times line (user order 2026-11-16 23:08 MMT):
        # for the next upcoming check -- opens (check - 30 min),
        # first read (~check - 25 min), every 1 min, last read
        # (check - 3 min). It sits directly under the timer boxes,
        # inside the same glass box.
        _exp_line = _expected_precheck_line(month)
        _exp_html = ""
        if _exp_line:
            _exp_html = (
                "<div style='margin-top:8px;font-size:13px;"
                "color:#0f172a;text-align:left;'>"
                f"{_exp_line}</div>")
        box = ("<div style='background:rgba(255,255,255,.55);"
               "border:1px solid rgba(255,255,255,.65);border-radius:12px;"
               "box-shadow:0 4px 14px rgba(15,23,42,.06);"
               "backdrop-filter:blur(10px) saturate(150%);"
               "-webkit-backdrop-filter:blur(10px) saturate(150%);"
               "padding:6px 10px;text-align:center;min-width:110px;flex:1 1 0;'>"
               "<span style='font-size:13px;color:#0f172a;'>{}</span></div>")
        st.markdown(
            "<div style='background:rgba(255,255,255,.38);"
            "border:1px solid rgba(148,163,184,.55);border-radius:14px;"
            "box-shadow:0 8px 24px rgba(15,23,42,.07);"
            "backdrop-filter:blur(14px) saturate(160%);"
            "-webkit-backdrop-filter:blur(14px) saturate(160%);"
            "padding:10px 12px;margin:10px 0 8px 0;'>"
            "<div style='font-size:15px;font-weight:800;color:#0f172a;"
            "margin-bottom:8px;'>\U0001f50e Pre-check timer</div>"
            "<div style='display:flex;flex-wrap:wrap;gap:6px;'>"
            + box.format(f"<b>NEXT CHECK</b><br>{chk_txt}")
            + box.format(f"<b>PRECHECK STARTS</b><br>{start_txt}")
            + box.format(status)
            + "</div>" + _exp_html + "</div>",
            unsafe_allow_html=True,
        )
    except Exception:
        return


def _render_precheck_result(st, result):
    """Render one precheck RESULT (pick / none / no_data) with the
    exact lines the live precheck block shows -- the POSSIBLE
    headline with chance % for a pick, the none-yet headline with
    the second-best + nearly-met % for a no-fire (probability
    beside the result, user order 2026-11-16 ~20:56 MMT), and the
    full force-show second-best line underneath a no-fire.
    Shared by the live block and the TEST / PRECHECK TEST samples
    (user order 2026-11-16 23:10 MMT: the samples use the same
    renderer calls the live block uses). No data-load status here
    -- the live caller adds it. Never raises."""
    import pandas as _pd
    try:
        if result is None:
            return
        _check = _pd.Timestamp(result["check_label"])
        # Check-name unification (2026-11-16 fix, user order): name
        # the check by its locked grid label -- the entry hour
        # converted to MMT via _c22_window_mmt_label, exactly as
        # the signals table names the same window -- not by the
        # :30 evaluation label + 6:30 (which read "20:00" for the
        # 19:30 check).
        _mmt = _c22_window_mmt_label(int(_check.hour))
        if result["status"] == "pick":
            _d = int(result.get("dec", 5))
            _src = ""
            # Moved since entry (user order 2026-11-28).
            _mv_pc = _moved_text_safe(
                result.get("symbol"), result.get("direction"),
                result.get("entry"))
            # Floating net (Dec 1, Liam).
            _fn_pc = _floating_net_text_safe(
                result.get("symbol"), result.get("direction"),
                result.get("entry"))
            st.markdown(
                f"**\U0001f50e POSSIBLE (pre-check \u2014 not the final signal): "
                f"{result['direction']} {result['symbol']}** \u2014 entry "
                f"~{result['entry']:.{_d}f} | SL {result['sl']:.{_d}f} | "
                f"TP {result['tp']:.{_d}f} \u00b7 {_mv_pc}"
                + (f" \u00b7 {_fn_pc}" if _fn_pc else "")
                + f" \u2014 chance ~{result['pct']}% "
                f"({result['grade']}){_src}")
            st.caption(f"Pre-check for the {_mmt} MMT check, read from the "
                       "still-forming signal candle. Entry at check time "
                       "— precheck price — TP/SL re-calculated at "
                       "check-time price. The final signal is computed "
                       "at the check time and can differ.")
        elif result["status"] == "none":
            # Probability beside the result (user order 2026-11-16
            # ~20:56 MMT): with no candidate, the headline itself
            # carries the second-best and its nearly-met % -- the
            # full force-show line still rides underneath.
            _sb_h = result.get("second_best") or {}
            _sb_head = ""
            if _sb_h.get("symbol"):
                _sb_head = (f" \u2014 second-best: "
                            f"{_sb_h.get('direction', '')} "
                            f"{_sb_h['symbol']}").rstrip()
                _pct_h = _sb_h.get("near_pct")
                if isinstance(_pct_h, (int, float)):
                    _sb_head += f" \u00b7 nearly met {_pct_h:.0f}%"
            st.markdown("**\U0001f50e POSSIBLE (pre-check \u2014 not the "
                        f"final signal): none yet{_sb_head}**")
            st.caption(f"No equation fires yet for the {_mmt} MMT check on "
                       "the still-forming signal candle.")
            if _sb_h.get("symbol"):
                # APP FILL (user order 2026-11-17 00:06 MMT): the
                # no-fire precheck read presents its second-best
                # as the POSSIBLE FILLED ENTRY -- the same
                # candidate, with its levels and nearly-met %,
                # that becomes the check's filled entry if no
                # equation fires at the check.
                try:
                    _d_pf = int(_sb_h.get("dec", 5))
                    _pct_pf = _sb_h.get("near_pct")
                    _fn_pf = _floating_net_text_safe(
                        _sb_h.get("symbol"),
                        _sb_h.get("direction"),
                        _sb_h.get("entry"))
                    _pct_pf_txt = (
                        f" \u00b7 nearly met {_pct_pf:.0f}%"
                        if isinstance(_pct_pf, (int, float)) else "")
                    st.markdown(
                        f"**\U0001f50e Possible filled entry "
                        f"\u2014 second-best: "
                        f"{_sb_h.get('direction', '')} "
                        f"{_sb_h['symbol']}** \u2014 entry "
                        f"~{float(_sb_h['entry']):.{_d_pf}f} | SL "
                        f"{float(_sb_h['sl']):.{_d_pf}f} | TP "
                        f"{float(_sb_h['tp']):.{_d_pf}f}"
                        f" \u00b7 {_moved_text_safe(_sb_h.get('symbol'), _sb_h.get('direction'), _sb_h.get('entry'))}"
                        + (f" \u00b7 {_fn_pf}" if _fn_pf else "")
                        + f"{_pct_pf_txt} \u2014 taken as the "
                        f"filled entry if no equation fires at "
                        f"the {_mmt} check.")
                except Exception:
                    pass
            # CHECK-TIME FORCE-SHOW (user requirement, restated
            # 2026-11-16 19:52 MMT): the second-best / nearest-met
            # line rides under the "none yet" note -- never a
            # bare none.
            _render_second_best(st, result.get("second_best"))
        else:
            st.markdown("**\U0001f50e POSSIBLE (pre-check): no data "
                        "loaded yet**")
            st.caption(f"The pre-check for the {_mmt} MMT check appears "
                       "once candle data is loaded.")
    except Exception:
        return


def _render_precheck_possible(st, state, month):
    """POSSIBLE (pre-check) display block for the visible panel.

    Display only -- labelled as a pre-check, never the final signal.
    Never raises.

    FIX Dec 1 (freeze): the precheck NEVER computes on the UI
    thread any more. It runs on a background daemon thread
    (core.check_async_20261201); this render shows the last
    cached result for this check + live progress while the job
    runs, and claims the finished result into the fingerprint
    cache. The job re-runs at most once a minute inside the
    window (same cadence as before, same credits) — just
    off-thread, so the page never freezes."""
    try:
        from core.check_async_20261201 import (
            claim_result as _pc_claim,
            ensure_job as _pc_ensure,
            get_job as _pc_get,
            job_key as _pc_key,
            mark_claimed as _pc_mark,
            progress_frac as _pc_frac,
            progress_text as _pc_text,
        )
        _cl = _precheck_gate_20261201(int(month))
        if _cl is None:
            return

        def _pc_target(_detached, _month=int(month)):
            _r = _compute_precheck_possible(_month, _detached)
            _fp = None
            try:
                _cache = _detached.get(_PRECHECK_STATE_KEY) or {}
                _hit = _cache.get(int(_month)) or {}
                _fp = _hit.get("fp")
            except Exception:
                _fp = None
            return {"result": _r, "fp": _fp}

        _pkey = _pc_key("precheck", month, str(_cl))
        _pjob = _pc_ensure(
            state, key=_pkey, target=_pc_target,
            restart_after_s=60.0,
            serialize_key="precheck-day-log-20261201")
        _pclaimed = _pc_claim(state, _pkey)
        if _pclaimed is not None and _pclaimed.get("error") is None:
            _pres = (_pclaimed.get("result") or {}).get("result")
            _pfp = (_pclaimed.get("result") or {}).get("fp")
            if _pres is not None:
                _stored = False
                try:
                    _cache = state.get(_PRECHECK_STATE_KEY)
                    if not isinstance(_cache, dict):
                        _cache = {}
                    _cache[int(month)] = {"fp": _pfp, "result": _pres}
                    state[_PRECHECK_STATE_KEY] = _cache
                    _stored = True
                except Exception:
                    _stored = False
                if _stored:
                    _pc_mark(state, _pkey,
                             _pclaimed.get("run_id"))
        # Last cached result for THIS check (stale labels never
        # render — a new check starts a new job above).
        result = None
        try:
            _hit = (state.get(_PRECHECK_STATE_KEY) or {}).get(
                int(month)) or {}
            _cand = _hit.get("result")
            if isinstance(_cand, dict) \
                    and str(_cand.get("check_label")) == str(_cl):
                result = _cand
        except Exception:
            result = None
        _snap = _pc_get(_pkey)
        if _snap is not None and _snap.get("status") == "running":
            st.caption(
                f"⏳ Precheck calculating in background — "
                f"{_pc_text(_snap)}. The dashboard stays live; "
                f"the signal appears below when ready.")
            _pfrac = _pc_frac(_snap)
            if _pfrac is not None:
                st.progress(_pfrac)
        if result is None:
            if _snap is not None and _snap.get("status") == "running":
                st.caption("First precheck for this check is "
                           "calculating — it will appear here when "
                           "ready.")
            return
        _render_precheck_result(st, result)
        # Data-load honesty (user order 2026-11-16): the precheck
        # block shows the same load-failure warning as the check
        # view when anything it stands on could not be loaded.
        _render_data_load_status(st, result.get("data_load_status"))
    except Exception:
        return


def _render_precheck_day_table(st):
    """Today's precheck signals -- every precheck run recorded today
    (Myanmar date), in check-time order.

    Read back from the persistent day log (core.precheck_day_log) on
    every render, so the record never disappears within the day: it
    survives page refreshes and Streamlit reruns, and it starts empty
    on a new Myanmar date. Display only; never raises.

    CARDS, NOT A TABLE (user order 2026-11-16 ~20:56 MMT): the table
    was hard to read on his screen, so each check time is now one
    small glass BOX CARD with the same fields as clear stacked
    lines (check time, system, result, runs, last run). A no-entry
    card's result includes the second-best line recorded on the
    row at evaluation time (rows recorded before that carry their
    history unchanged)."""
    try:
        import html as _html
        from core.precheck_day_log import load_day, mmt_today
        _today = mmt_today()
        st.markdown(f"### \U0001F4CB Today's precheck signals "
                    f"\u2014 {_today} (MMT)")
        rows = load_day(_today)
        if not rows:
            st.caption("No precheck runs recorded yet today \u2014 each "
                       "precheck the app computes is added here and "
                       "stays for the whole day.")
            return
        _cards = []
        for r in rows:
            _sb_line = ""
            if r.get("second_best"):
                _sb_line = (
                    "<div style='margin-top:3px;'>Second-best: <b>"
                    + _html.escape(str(r["second_best"])) + "</b></div>")
            _cards.append(
                "<div style='background:rgba(255,255,255,.55);"
                "border:1px solid rgba(255,255,255,.65);"
                "border-radius:12px;box-shadow:0 4px 14px "
                "rgba(15,23,42,.06);backdrop-filter:blur(10px) "
                "saturate(150%);-webkit-backdrop-filter:blur(10px) "
                "saturate(150%);padding:10px 12px;flex:1 1 230px;"
                "min-width:210px;color:#0f172a;'>"
                f"<div style='font-size:17px;font-weight:800;'>"
                f"\U0001f558 {_html.escape(str(r.get('check', '')))} MMT</div>"
                f"<div style='margin-top:2px;'>System: <b>"
                f"{_html.escape(str(r.get('system', '')))}</b></div>"
                f"<div style='margin-top:2px;'>Result: <b>"
                f"{_html.escape(str(r.get('result', '')))}</b></div>"
                + _sb_line
                + f"<div style='margin-top:4px;font-size:12px;"
                  f"color:#475569;'>Runs: "
                  f"{_html.escape(str(r.get('runs', 1)))} \u00b7 Last run "
                  f"{_html.escape(str(r.get('last_run', '')))} MMT</div>"
                "</div>")
        st.markdown(
            "<div style='display:flex;flex-wrap:wrap;gap:8px;margin:4px 0;'>"
            + "".join(_cards) + "</div>",
            unsafe_allow_html=True)
        st.caption("Precheck reads only \u2014 the final signal is "
                   "computed at the check time and can differ. Kept "
                   "for the whole day; a new day starts empty.")
    except Exception:
        pass


# ============================================================================
# The 12 standing monthly systems (2026-10-22 purge): panel wiring table.
# Month order Jan..Dec. The renderers/download buttons/state keys for every
# other cycle were deleted; only these 12 panels exist.
# ============================================================================

_MONTH_PANEL_ORDER = [
    # 12-system rebuild (2026-10-27): exactly ONE panel per month,
    # in month order. BEST-ONLY since 2026-11-06: all twelve panels
    # evaluate the month's CURRENT registry best cycle via
    # signal_mode (see _COMBINED_CFG). The third element names the
    # CURRENT best cycle module (core.cycle<nn>_best /
    # CYCLE<NN>_CHECK_HOURS) used by the check-time reminders and
    # the precheck computation.
    # 2026-11-16 migration (user order): module codes re-pointed at
    # the RR 1:3 registry cycles; February and July moved from their
    # legacy in-app panels to combined panels.
    ("January", "cycle60bcombined", "60k", "C60K"),
    ("February", "cycle85pcombined", "85s", "C85S"),
    ("March", "cycle86bcombined", "86o", "C86O"),
    ("April", "cycle87bcombined", "87p", "C87P"),
    ("May", "cycle88ncombined", "88t", "C88T"),
    ("June", "cycle89ncombined", "89x", "C89X"),
    ("July", "cycle78lcombined", "78m", "C78M"),
    ("August", "cycle67combined", "67w", "C67W"),
    ("September", "cycle91combined", "91z", "C91Z"),
    ("October", "cycle92combined", "92l", "C92L"),
    ("November", "cycle93pcombined", "93aj", "C93AJ"),
    ("December", "cycle94combined", "94v", "C94V"),
]

_SIGNAL_PANELS = {
    # 2026-11-16 migration (user order): labels name the CURRENT RR 1:3
    # registry cycle of each month; February and July are combined
    # panels now (their legacy renderers are no longer wired here).
    "cycle85pcombined": {"render": _render_feb_combined_signals_table,
                "download": render_feb_combined_download_buttons,
                "state_key": _COMBINED_CFG[2]["state_key"], "age_key": _COMBINED_CFG[2]["age_key"],
                "diag_key": _COMBINED_CFG[2]["diag_key"], "fail_key": _COMBINED_CFG[2]["fail_key"],
                "label": "Cycle 85S (FSTACK-BMRNB0.00-3TF-NF15-ECE-F30, RR 1:3, EXT9) \u2014 February system (Best only)"},
    "cycle86bcombined": {"render": _render_mar_combined_signals_table,
                "download": render_mar_combined_download_buttons,
                "state_key": _COMBINED_CFG[3]["state_key"], "age_key": _COMBINED_CFG[3]["age_key"],
                "diag_key": _COMBINED_CFG[3]["diag_key"], "fail_key": _COMBINED_CFG[3]["fail_key"],
                "label": "Cycle 86O (CELLEXC-F30, RR 1:3, VALIDATED) \u2014 March system (Best only)"},
    "cycle88ncombined": {"render": _render_may_combined_signals_table,
                "download": render_may_combined_download_buttons,
                "state_key": _COMBINED_CFG[5]["state_key"], "age_key": _COMBINED_CFG[5]["age_key"],
                "diag_key": _COMBINED_CFG[5]["diag_key"], "fail_key": _COMBINED_CFG[5]["fail_key"],
                "label": "Cycle 88T (MSTACK-F10, RR 1:3, VALIDATED) \u2014 May system (Best only)"},
    "cycle89ncombined": {"render": _render_jun_combined_signals_table,
                "download": render_jun_combined_download_buttons,
                "state_key": _COMBINED_CFG[6]["state_key"], "age_key": _COMBINED_CFG[6]["age_key"],
                "diag_key": _COMBINED_CFG[6]["diag_key"], "fail_key": _COMBINED_CFG[6]["fail_key"],
                "label": "Cycle 89X (JuneStack-DPF20C25-F20, RR 1:3, VALIDATED) \u2014 June system (Best only)"},
    "cycle78lcombined": {"render": _render_jul_combined_signals_table,
                "download": render_jul_combined_download_buttons,
                "state_key": _COMBINED_CFG[7]["state_key"], "age_key": _COMBINED_CFG[7]["age_key"],
                "diag_key": _COMBINED_CFG[7]["diag_key"], "fail_key": _COMBINED_CFG[7]["fail_key"],
                "label": "Cycle 78M (JSTACK-F10, RR 1:3, VALIDATED) \u2014 July system (Best only)"},
    "cycle67combined": {"render": _render_aug_combined_signals_table,
                "download": render_aug_combined_download_buttons,
                "state_key": _COMBINED_CFG[8]["state_key"], "age_key": _COMBINED_CFG[8]["age_key"],
                "diag_key": _COMBINED_CFG[8]["diag_key"], "fail_key": _COMBINED_CFG[8]["fail_key"],
                "label": "Cycle 67W (WSTACK-D15-F40, RR 1:3, VALIDATED) \u2014 August system (Best only)"},
    "cycle92combined": {"render": _render_oct_combined_signals_table,
                "download": render_oct_combined_download_buttons,
                "state_key": _COMBINED_CFG[10]["state_key"], "age_key": _COMBINED_CFG[10]["age_key"],
                "diag_key": _COMBINED_CFG[10]["diag_key"], "fail_key": _COMBINED_CFG[10]["fail_key"],
                "label": "Cycle 92L (OSTACK-N5-F10, RR 1:3, VALIDATED) \u2014 October system (Best only)"},
    "cycle91combined": {"render": _render_sep_combined_signals_table,
                "download": render_sep_combined_download_buttons,
                "state_key": _COMBINED_CFG[9]["state_key"], "age_key": _COMBINED_CFG[9]["age_key"],
                "diag_key": _COMBINED_CFG[9]["diag_key"], "fail_key": _COMBINED_CFG[9]["fail_key"],
                "label": "Cycle 91Z (SSTACK-F10, RR 1:3, VALIDATED) \u2014 September system (Best only)"},
    "cycle94combined": {"render": _render_dec_combined_signals_table,
                "download": render_dec_combined_download_buttons,
                "state_key": _COMBINED_CFG[12]["state_key"], "age_key": _COMBINED_CFG[12]["age_key"],
                "diag_key": _COMBINED_CFG[12]["diag_key"], "fail_key": _COMBINED_CFG[12]["fail_key"],
                "label": "Cycle 94V (combined: 94U 17:30 + 94W 19:30 + 94X 20:30, RR 1:3) \u2014 December system (Best only)"},
    "cycle93pcombined": {"render": _render_nov_combined_signals_table,
                "download": render_nov_combined_download_buttons,
                "state_key": _COMBINED_CFG[11]["state_key"], "age_key": _COMBINED_CFG[11]["age_key"],
                "diag_key": _COMBINED_CFG[11]["diag_key"], "fail_key": _COMBINED_CFG[11]["fail_key"],
                "label": "Cycle 93AJ (NovStack-DFC-PARB-3TF-F30, RR 1:3, EXT10) \u2014 November system (Best only)"},
    "cycle60bcombined": {"render": _render_jan_combined_signals_table,
                "download": render_jan_combined_download_buttons,
                "state_key": _COMBINED_CFG[1]["state_key"], "age_key": _COMBINED_CFG[1]["age_key"],
                "diag_key": _COMBINED_CFG[1]["diag_key"], "fail_key": _COMBINED_CFG[1]["fail_key"],
                "label": "Cycle 60K (JSTACK-WPC-B0W40-{NDC,BMRNB,NF}-NR-MRP15-3TF-ECE-F30, RR 1:3, EXT9) \u2014 January system (Best only)"},
    "cycle87bcombined": {"render": _render_apr_combined_signals_table,
                "download": render_apr_combined_download_buttons,
                "state_key": _COMBINED_CFG[4]["state_key"], "age_key": _COMBINED_CFG[4]["age_key"],
                "diag_key": _COMBINED_CFG[4]["diag_key"], "fail_key": _COMBINED_CFG[4]["fail_key"],
                "label": "Cycle 87P (ASTACK-F18, RR 1:3, VALIDATED) \u2014 April system (Best only)"},
}

def render_multisymbol_regime_summary(
    st: Any,
    state: MutableMapping[str, Any],
) -> None:
    """Slim Field 3 page: banner + symbols box + signals table + reminders.

    Only the 12 standing monthly systems remain (2026-10-22 purge);
    BEST-ONLY since 2026-11-06 (second-best removed entirely).
    The "Signal system" dropdown offers the 12 month panels and
    auto-defaults to the current month's system. All twelve cfg
    panels evaluate the month's CURRENT registry best cycle
    (EXT35+EXT6+EXT7 set: Jan 60K, Feb 85S, Mar 86O, Apr 87P, May 88T,
    Jun 89X, Jul 78M, Aug 67W, Sep 91Z, Oct 92L, Nov 93AJ,
    Dec 94V) through core.signal_mode (2026-11-16 migration;
    February and July were legacy in-app renderers before it).
    Each system runs its winner equations at its
    own check hours with exactly 1 entry per check. Each entry window's
    signals are persisted in session state and stay visible until the next
    window arrives. The page top is exactly two sections -- CHECK
    SIGNAL, then PRECHECK SIGNAL (user order 2026-11-16 ~20:56 MMT);
    the CHECK section shows its signals as glass box cards, one per
    check time (user order 2026-11-16 23:26 MMT), and the PRECHECK
    section carries its own expected-times line inside its timer box
    while the CHECK section carries its expected-finish line (user
    order 2026-11-16 23:08 MMT). A floating control bar pinned to
    the TOP-RIGHT carries the Refresh button (forces a fresh H1 +
    M15 fetch and re-evaluation), the TEST preview toggle, the
    PRECHECK TEST toggle (precheck samples only) and the check-time
    reminders with their persistent checkbox toggles (user order
    2026-11-16 23:10 MMT). A clock box shows the current Myanmar
    time (weekday + 12-hour AM/PM), and inside the precheck/check
    windows the page auto-refreshes every 1 minute (user order
    2026-11-16 23:11 MMT).
    """
    _auto_refresh_field3(st)
    # FIX Dec 1 (freeze): while a background check/precheck job
    # is running for this session, poll every 5 s so progress
    # moves and the finished signal appears without a click.
    # The poll rerun fetches NOTHING — the render reads stored
    # results only — it only repaints. It stops by itself when
    # the job finishes.
    try:
        from core.check_async_20261201 import (
            install_poll_refresh as _ck_poll)
        _ck_poll(st.session_state)
    except Exception:
        pass
    # History restore on boot (user order 2026-11-27): if this
    # deployment's local history files are missing (fresh
    # redeploy), pull the save-backed copies back from GitHub
    # once, on a background thread, so the history sections
    # below show exactly what was recorded before.
    try:
        from core.data import github_saveback as _gsb_boot
        _gsb_boot.restore_history_files_async()
    except Exception:
        pass
    # MT5 Live snapshot restore (user order 2026-11-28):
    # same pattern — a background thread keeps the local
    # data/mt5_live.json fresh from the synced copy so
    # Section 6 below renders from disk only.
    try:
        from core.data import mt5_live as _mt5_boot
        _mt5_boot.ensure_snapshot_async()
    except Exception:
        pass
    from ui.monthly_equation_panel import render_monthly_panel
    # Shared data pipeline only (its expander UI is hidden); the signal
    # panels fetch their own H1/M15 frames via the provider chain.
    render_monthly_panel(st, state)
    _load_saved_if_needed(state)
    # Speed fix 2026-11-28: when the startup data load is running
    # in the background, say so plainly -- everything below is the
    # last saved state and fills in when the load lands.
    try:
        _al = state.get("auto_load_outcome_20261125")
        if isinstance(_al, dict) and str(_al.get("reason") or "") in (
                "auto_load_started_in_background",
                "auto_load_running_in_background"):
            st.caption("⏳ Fresh market data is loading in the "
                       "background — showing the last saved state; "
                       "the tables fill in when it lands.")
    except Exception:
        pass
    context = get_global_symbol_context(state)

    # Floating control bar (user orders 2026-11-16 + 2026-11-28):
    # rendered BEFORE the selector resolution below because the
    # Signal-system (month/cycle) selector widget now lives
    # inside it (collapsed by default), beside Refresh, the TEST
    # toggles and the check-time reminders. The bar is CSS-fixed
    # to the top-right, so its position in the render order does
    # not change where it appears.
    _render_floating_controls(st, state)

    # Signal-system selector: the 12 standing monthly systems ONLY
    # (best-only since 2026-11-06; the cfg panels evaluate the
    # current registry best via core.signal_mode). The widget
    # itself renders inside the floating control box above; this
    # block only resolves the session value, exactly as before.
    _combined_choice = None
    try:
        import datetime as _dtm
        from core.signal_mode import (MONTH_SYSTEMS as _MONTH_SYSTEMS,
                                      set_active_system as _set_active_system)
        _valid_sysids = [_row[1] for _row in _MONTH_PANEL_ORDER]
        if st.session_state.get("signal_system") not in _valid_sysids:
            # Default to the current month's ONE panel; also resets a
            # stale pre-migration panel id held by an open session
            # (e.g. the removed legacy February/July panels).
            _mnow = _dtm.datetime.now(_dtm.timezone.utc).month
            st.session_state["signal_system"] = (
                _MONTH_PANEL_ORDER[_mnow - 1][1]
                if 1 <= _mnow <= 12 else _valid_sysids[0])
        _sys_choice = st.session_state.get("signal_system")
        if _sys_choice in _COMBINED_CFG_SYSIDS:
            # Month cfg panel: keep the router's active system on
            # the month's current BEST system (banner/hours stay
            # the best's); the panel evaluates that best only.
            _combined_choice = _sys_choice
            _set_active_system(_COMBINED_CFG_BY_SYSID[_sys_choice]["best_id"])
        else:
            _set_active_system(_sys_choice)
    except Exception:
        pass

    if _combined_choice in _SIGNAL_PANELS:
        _active = _combined_choice
    else:
        try:
            from core.signal_mode import active_system as _active_system
            _active = _active_system()
        except Exception:
            _active = None
    _panel = _SIGNAL_PANELS.get(_active)
    if _panel is None:
        import datetime as _dtm3
        _mnow3 = _dtm3.datetime.now(_dtm3.timezone.utc).month
        _panel = _SIGNAL_PANELS[_MONTH_PANEL_ORDER[_mnow3 - 1][1]]
    _render_cycle12_check_banner(st, state.get(_panel["age_key"]))
    _render_symbols_loaded_box(st, context, state)
    # Colour legend (user order 2026-11-25): one short line, at the top.
    st.markdown(
        "<div style='font-size:13px;line-height:1.9;margin:4px 0;'>"
        "🟢 <b>Green = REAL check</b> &nbsp;|&nbsp; "
        "🔵 <b>Blue = REAL precheck</b> &nbsp;|&nbsp; "
        "🟧 <b>Orange = TEST only, NOT real</b> &nbsp;|&nbsp; "
        "⚪ <b>Grey = History</b></div>"
        "<div style='border-top:3px solid #0f172a;margin:4px 0 8px 0;'></div>",
        unsafe_allow_html=True)

    # Clock box (user order 2026-11-16 23:11 MMT): current Myanmar
    # time, WEEKDAY + 12-hour AM/PM, in a glass box on the main
    # dashboard. It moves on every rerun / refresh.
    _render_clock_box(st)

    _active_month = next(
        (i + 1 for i, _row in enumerate(_MONTH_PANEL_ORDER)
         if _row[1] == _active), None)

    # (The floating control bar renders earlier in this
    # function — before the selector resolution — since
    # 2026-11-28; see the note there.)

    # ===== SECTION 1 -- REAL CHECK SIGNAL =====
    # Colour + line law (user order 2026-11-25): every section has
    # its own colour and a thick line, so REAL and TEST can never
    # be confused. GREEN = real check. BLUE = real precheck.
    # ORANGE = test only. GREY = history. Text is short.
    st.markdown(
        "<div style='border-top:8px solid #16a34a;margin:18px 0 8px 0;'></div>"
        "<div style='background:#16a34a;color:#fff;border-radius:10px;"
        "padding:10px 14px;font-size:20px;font-weight:800;'>"
        "🟢 REAL — CHECK SIGNAL</div>"
        "<div style='font-size:14px;margin:6px 2px;'>"
        "The final signal. This is REAL — you can trade this.</div>",
        unsafe_allow_html=True)
    # Expected-finish line (user order 2026-11-16 23:08 MMT): the
    # next check's time, or 'Evaluating now' while a check window
    # is being evaluated. One line per section -- the PRECHECK
    # section has its own, inside its timer box.
    try:
        if _active_month is not None:
            _chk_line = _check_expected_line(_active_month)
            if _chk_line:
                st.markdown(
                    "<div style='background:rgba(255,255,255,.55);"
                    "border:1px solid rgba(255,255,255,.65);"
                    "border-radius:12px;box-shadow:0 4px 14px "
                    "rgba(15,23,42,.06);backdrop-filter:blur(10px) "
                    "saturate(150%);-webkit-backdrop-filter:blur(10px) "
                    "saturate(150%);padding:8px 12px;margin:6px 0;"
                    "font-size:14px;color:#0f172a;'>"
                    f"\u23f1\ufe0f {_chk_line}</div>",
                    unsafe_allow_html=True)
    except Exception:
        pass
    # APP INDEPENDENT (Liam Dec 13, 11:45 PM): no
    # canonical/publisher feed panel. The app's own
    # live calculation below is the signal.
    _feed = None
    payload = _panel["render"](st, state)

    # Downloads sit BELOW the signals table (full-width, mobile-friendly).
    if payload is not None:
        st.markdown("<div style='margin-top:4px;'></div>", unsafe_allow_html=True)
        _panel["download"](st, payload)

    # ===== SECTION 2 -- REAL PRECHECK SIGNAL =====
    st.markdown(
        "<div style='border-top:8px solid #2563eb;margin:22px 0 8px 0;'></div>"
        "<div style='background:#2563eb;color:#fff;border-radius:10px;"
        "padding:10px 14px;font-size:20px;font-weight:800;'>"
        "🔵 REAL — PRECHECK SIGNAL</div>"
        "<div style='font-size:14px;margin:6px 2px;'>"
        "Dec20 ship best 90.91/81.25, 20 symbols, signal 10 min before check, entry at check. Early read, REAL data, "
        "but NOT final — the check can change it.</div>",
        unsafe_allow_html=True)
    # POSSIBLE (pre-check) block for this panel's next check
    # (additive display only, user order 2026-10-28). The timer box
    # (user order 2026-11-16) heads the section: next check time,
    # precheck start (check - 30 min) and the countdown, always
    # visible; the pre-check signal itself appears inside its
    # window (T-30 -> check + 30).
    try:
        if _active_month is not None:
            _render_precheck_timer_box(st, _active_month)
            # FIX Dec 1: precheck always renders too.
            _render_precheck_possible(st, state, _active_month)
            # Liam Dec 14, 5:13 PM: dashboard live 48h exit
            # countdown TOGETHER with the precheck signal --
            # visible from 30 min before the check (the
            # precheck window) and after the signal, in this
            # same section, not separate.
            _render_live_exit_together(st)
            # Liam Dec 14, 5:13 PM: click precheck signal any
            # time, even outside the check range, and always
            # get the LAST check time's signal.
            _render_precheck_last_check_button(
                st, state, _active_month)
    except Exception as _pc_exc:
        st.error(f"Precheck section failed: "
                 f"{type(_pc_exc).__name__}: {_pc_exc}")

    # Today's precheck signals -- all-day CARDS under the precheck
    # section (user order 2026-11-16): every precheck run of the
    # day, kept for the whole Myanmar day. (Skipped for the
    # canonical-feed month: the History section below carries
    # the chain's precheck rows.)
    # Manual CHOOSE + CALCULATE for the precheck (user order
    # 2026-11-27): pick any slot, force the precheck
    # calculation, compare with the walked memory. Additive —
    # the automatic precheck above is unchanged.
    # FIX Dec 1: a failed Section 2 Calculate must SAY so.
    try:
        if _active_month is not None:
            _render_precheck_manual_calculate(st, state,
                                              _active_month)
    except Exception as _s2_exc:
        st.error(f"Section 2 Calculate failed: "
                 f"{type(_s2_exc).__name__}: {_s2_exc}")

    if not (_feed is not None and _active_month == _cur_month):
        _render_precheck_day_table(st)

    # ===== SECTION 3 -- TEST ONLY (orange) =====
    _cfg_t = _COMBINED_CFG.get(_active_month or 0) or {}
    _any_test = bool(st.session_state.get("fx_show_test_preview")
                     or st.session_state.get("fx_show_precheck_test"))
    if _any_test:
        st.markdown(
            "<div style='border-top:8px dashed #ea580c;margin:22px 0 8px 0;'></div>"
            "<div style='background:#ea580c;color:#fff;border-radius:10px;"
            "padding:10px 14px;font-size:20px;font-weight:800;'>"
            "🟧 TEST ONLY — NOT REAL</div>"
            "<div style='font-size:14px;margin:6px 2px;'>"
            "Samples only. Do NOT trade these.</div>",
            unsafe_allow_html=True)
    if st.session_state.get("fx_show_test_preview"):
        _render_test_preview(st, _cfg_t.get("month_name", ""),
                             _cfg_t.get("best_label", ""),
                             month=_active_month)
    if st.session_state.get("fx_show_precheck_test"):
        _render_precheck_test_preview(st, _active_month,
                                      _cfg_t.get("month_name", ""),
                                      _cfg_t.get("best_label", ""))
    if _any_test:
        st.markdown(
            "<div style='border-top:8px dashed #ea580c;margin:8px 0 4px 0;'></div>"
            "<div style='font-size:14px;font-weight:700;'>🟧 END OF TEST — above was NOT real.</div>",
            unsafe_allow_html=True)

    _render_eval_history(st, state, _active)

    # ===== Replay (user order 2026-11-25) =====
    # Immediately before History: pick a past date + check
    # time and re-run the raw calculation from candles
    # (stateless — no walked memory used or touched).
    try:
        from core.replay_section import (
            render_replay_section as _render_replay)
        _render_replay(st)
        # Record the Replay calculation into the synced
        # eval-history store (user order 2026-11-28), once
        # per calculation, so it accumulates in the
        # persistent memory and shows in History above.
        try:
            _record_replay_history_from_state(state)
        except Exception:
            pass
    except Exception as _replay_exc:
        # Never vanish silently (fix 2026-11-26): the old bare
        # `except: pass` made ANY app-environment failure look
        # like the section simply did not exist. Show the error
        # in place instead.
        try:
            st.error(f"🟣 REPLAY section failed to render: "
                     f"{type(_replay_exc).__name__}: {_replay_exc}")
        except Exception:
            pass

    # ===== AUTO LIVE REPLAY (user order 2026-12-09) =====
    # Directly under REPLAY: auto-runs the last 3 days'
    # precheck replay on open, shows holding net, the
    # time left before each entry's 48h exit and the
    # day + check time it exits at. Hourly auto-refresh
    # + a manual run button inside the section. Never
    # breaks the dashboard: failures show in place.
    try:
        from core.auto_replay_section import (
            render_auto_replay_section as _render_auto_replay)
        _render_auto_replay(st)
    except Exception as _auto_replay_exc:
        try:
            st.error(f"🟢 AUTO LIVE REPLAY section failed to render: "
                     f"{type(_auto_replay_exc).__name__}: {_auto_replay_exc}")
        except Exception:
            pass

    # Memory Building section deleted (Liam Dec 14, 5:13 PM).

    # History from canonical feed removed Dec 13:
    # app independent, no publisher dependency.
    # ===== Section 6: MT5 Live Result (user order
    # 2026-11-28) =====
    # The laptop bridge's snapshot, rendered from the local
    # synced file only — zero fetches in the section.
    try:
        from core.mt5_live_section import (
            render_mt5_live_section as _render_mt5)
        _render_mt5(st)
    except Exception as _mt5_exc:
        try:
            st.error(f"📟 MT5 LIVE RESULT section failed to "
                     f"render: {type(_mt5_exc).__name__}: "
                     f"{_mt5_exc}")
        except Exception:
            pass

    # ===== Section 7: Performance Analytics (user order
    # 2026-11-28) =====
    # Statistics + visualization from the app's own stored
    # records only — zero fetches in the section.
    try:
        from core.performance_analytics import (
            render_performance_analytics as _render_perf)
        _render_perf(st)
    except Exception as _perf_exc:
        try:
            st.error(f"📈 PERFORMANCE ANALYTICS section "
                     f"failed to render: "
                     f"{type(_perf_exc).__name__}: {_perf_exc}")
        except Exception:
            pass

    # Check-time reminders: rendered inside the floating control
    # bar above (migrated from the page bottom, user order
    # 2026-11-16 ~20:56 MMT).


# ============================================================================
# Public exports
# ============================================================================

__all__ = [
    "render_multisymbol_regime_summary",
    "render_middle_regime_download_button",


    "_age_only_ranking",
    "_middle_age_ranking",

    "get_ras_status",
    "get_strategy_decision",

    "_add_ras_decision_column",
    "_add_strategy_decision_column",
    "_add_weighted_risk_score",
    "_add_hourly_capped_risk_filter",

    "AGE_ONLY_RANK_COLUMN",
    "HIGHER_AGE_RANK_COLUMN",
    "HIGHER_AGE_DISPLAY_COLUMN",
    "FIELD3_CANONICAL_TABLES_KEY",
    "MIDDLE_AGE_RANK_COLUMN",
    "MIDDLE_AGE_DISPLAY_COLUMN",
    "MIDDLE_AVG_SOURCE_COLUMN",
    "AVG_REGIME_CANDLE_COLUMN",
    "MIDDLE_COMPLETED_SAMPLE_COLUMN",
    "COMPLETED_SAMPLE_DISPLAY_COLUMN",
    "CANDLE_STATISTICS_COLUMN",
    "RISK_SCORE_COLUMN",
    "IS_POTENTIAL_BLOCK_COLUMN",
    "HOURLY_BLOCK_COUNT_COLUMN",
    "FINAL_ACTION_COLUMN",
    "RISK_SCORE_THRESHOLD",
    "HOURLY_BLOCK_QUOTA",
    "WEIGHTED_RISK_SCORE_COLUMN",
    "WEIGHTED_RISK_DECISION_COLUMN",
    "WEIGHTED_RISK_THRESHOLD",
    "SL_DECISION_COLUMN",

    "RAS_DECISION_COLUMN",
    "STRATEGY_DECISION_COLUMN",
]

# Retained unrelated display/API constants from the original app.
S1_LABEL = "S1"
S2_LABEL = "S2"
S3_LABEL = "S3"
S4_LABEL = "S4"
NONE_LABEL = "None"
MIDDLE_HISTORY_STATE_KEY = (
    "field3_middle_regime_history_20260722"
)
FIELD_CLOSE_HIGHER_RANKING_KEY = (
    "field_close_higher_standard_regime_ranking"
)
FIELD_OPEN_HIGHER_RANKING_KEY = (
    "field_open_higher_standard_regime_ranking"
)
FIELD_CLOSE_HIGHER_MOBILE_KEY = (
    "field_close_higher_standard_regime_mobile"
)
FIELD_OPEN_HIGHER_MOBILE_KEY = (
    "field_open_higher_standard_regime_mobile"
)
FIELD_SECTION_ORDER_KEY = (
    "field3_field_section_order"
)
MIDDLE_NUMERIC_HIGHLIGHT_COLUMNS = [
    CANDLE_AGE_COLUMN,
    STARTING_PRICE_COLUMN,
    CANDLE_STATISTICS_COLUMN,
    RISK_SCORE_COLUMN,
    HOURLY_BLOCK_COUNT_COLUMN,
    WEIGHTED_RISK_SCORE_COLUMN,
    AVG_REGIME_CANDLE_COLUMN,
    COMPLETED_SAMPLE_DISPLAY_COLUMN,
]
