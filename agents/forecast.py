"""Feature 3: Trend Forecast Agent (Complete Years Only, Range Output + Mandatory Uncertainty Notice)."""

from __future__ import annotations

import numpy as np
import pandas as pd
from agents.tools import COMPLETE_YEARS, IN_PROGRESS_YEAR, load_placements_df

MANDATORY_NOTICE = (
    "Projection from only 3 complete years; wide uncertainty. "
    "Not a prediction. Use for planning discussion only."
)


def _project_series(counts: list[int]) -> dict:
    """Compute linear trend, average growth rate, and 3-year mean on complete years."""
    if len(counts) < 3 or sum(counts) == 0 or any(c == 0 for c in counts):
        return {"available": False, "message": "Not enough data to project."}

    y = np.array(counts, dtype=float)
    x = np.arange(len(y), dtype=float)

    # 1. Linear trend (next index = len(y))
    slope, intercept = np.polyfit(x, y, 1)
    linear_next = max(0, int(round(slope * len(y) + intercept)))

    # 2. Average YoY growth rate
    g_rates = [(y[i] - y[i - 1]) / y[i - 1] for i in range(1, len(y)) if y[i - 1] > 0]
    avg_g = float(np.mean(g_rates)) if g_rates else 0.0
    growth_next = max(0, int(round(y[-1] * (1.0 + avg_g))))

    # 3. 3-year mean
    mean_next = max(0, int(round(float(np.mean(y)))))

    vals = sorted([linear_next, growth_next, mean_next])
    return {
        "available": True,
        "inputs": {yr: int(c) for yr, c in zip(COMPLETE_YEARS, counts)},
        "methods": [
            {"method": "Linear Trend", "projected_offers": linear_next, "detail": f"slope={slope:.1f}/yr"},
            {"method": "Average Growth Rate", "projected_offers": growth_next, "detail": f"avg_yoy={avg_g * 100:.1f}%"},
            {"method": "3-Year Mean", "projected_offers": mean_next, "detail": f"mean={float(np.mean(y)):.1f}"},
        ],
        "low": vals[0],
        "middle": vals[1],
        "high": vals[2],
    }


def compute_trend_forecast(df: pd.DataFrame | None = None, branch: str | None = None) -> dict:
    """Forecast next complete AY range using COMPLETE_YEARS only (never fits on 2025-26 in progress)."""
    data = df if df is not None else load_placements_df()
    scope = data if not branch or branch == "ALL" else data[data["branch"].fillna("Unknown") == branch]

    counts = [int((scope["academic_year"] == yr).sum()) for yr in COMPLETE_YEARS]
    in_prog_count = int((scope["academic_year"] == IN_PROGRESS_YEAR).sum())
    proj = _project_series(counts)

    if not proj["available"]:
        return {
            "available": False,
            "branch": branch or "ALL",
            "message": "Not enough data to project.",
            "notice": MANDATORY_NOTICE,
            "in_progress_year": IN_PROGRESS_YEAR,
            "in_progress_offers": in_prog_count,
        }

    # Per-branch projections
    branch_rows = []
    for br in sorted(data["branch"].dropna().unique().tolist()):
        br_sub = data[data["branch"] == br]
        br_counts = [int((br_sub["academic_year"] == yr).sum()) for yr in COMPLETE_YEARS]
        br_proj = _project_series(br_counts)
        if br_proj["available"]:
            branch_rows.append(
                {
                    "branch": br,
                    "2022–23": br_counts[0],
                    "2023–24": br_counts[1],
                    "2024–25": br_counts[2],
                    "low": br_proj["low"],
                    "middle": br_proj["middle"],
                    "high": br_proj["high"],
                }
            )
        else:
            branch_rows.append(
                {
                    "branch": br,
                    "2022–23": br_counts[0],
                    "2023–24": br_counts[1],
                    "2024–25": br_counts[2],
                    "low": None,
                    "middle": None,
                    "high": "Not enough data to project.",
                }
            )

    return {
        "available": True,
        "branch": branch or "ALL",
        "complete_years": COMPLETE_YEARS,
        "complete_counts": counts,
        "in_progress_year": IN_PROGRESS_YEAR,
        "in_progress_offers": in_prog_count,
        "methods_table": pd.DataFrame(proj["methods"]),
        "low": proj["low"],
        "middle": proj["middle"],
        "high": proj["high"],
        "branch_projections": pd.DataFrame(branch_rows),
        "notice": MANDATORY_NOTICE,
    }
