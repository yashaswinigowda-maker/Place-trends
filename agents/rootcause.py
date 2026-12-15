"""Feature 2: Root-Cause Agent (YoY Anomaly Detection + Branch/Company Drill-Down + Waterfall)."""

from __future__ import annotations

import pandas as pd
from agents.tools import COMPLETE_YEARS, IN_PROGRESS_YEAR, load_placements_df


def detect_yoy_anomalies(df: pd.DataFrame, threshold_pct: float = 20.0, include_in_progress: bool = False) -> pd.DataFrame:
    """Detect academic-year transitions exceeding +/- threshold_pct (excluding 2025-26 by default)."""
    years = sorted(df["academic_year"].dropna().unique().tolist())
    if not include_in_progress:
        years = [y for y in years if y != IN_PROGRESS_YEAR]

    rows = []
    prev_yr, prev_cnt = None, None
    for yr in years:
        cnt = int((df["academic_year"] == yr).sum())
        if prev_yr is not None and prev_cnt:
            delta = cnt - prev_cnt
            pct = round((delta / prev_cnt) * 100.0, 1)
            rows.append(
                {
                    "from_year": prev_yr,
                    "to_year": yr,
                    "from_offers": prev_cnt,
                    "to_offers": cnt,
                    "delta": delta,
                    "pct_change": pct,
                    "exceeds_threshold": abs(pct) >= threshold_pct,
                }
            )
        prev_yr, prev_cnt = yr, cnt
    return pd.DataFrame(rows)


def analyze_yoy_root_cause(
    df: pd.DataFrame | None = None,
    target_year: str = "2023–24",
    threshold_pct: float = 20.0,
) -> dict:
    """Drill down by branch and company for a target academic year vs its prior year."""
    data = df if df is not None else load_placements_df()
    years = sorted(data["academic_year"].dropna().unique().tolist())
    if target_year not in years or years.index(target_year) == 0:
        return {"available": False, "message": f"Not available in the dataset for target year {target_year}."}

    prev_year = years[years.index(target_year) - 1]
    prev_df = data[data["academic_year"] == prev_year]
    curr_df = data[data["academic_year"] == target_year]
    prev_total = int(len(prev_df))
    curr_total = int(len(curr_df))
    total_delta = curr_total - prev_total
    pct_change = round((total_delta / prev_total) * 100.0, 1) if prev_total else 0.0

    # Branch drill-down
    all_branches = sorted(set(prev_df["branch"].fillna("Unknown")) | set(curr_df["branch"].fillna("Unknown")))
    branch_rows = []
    for br in all_branches:
        p_c = int((prev_df["branch"].fillna("Unknown") == br).sum())
        c_c = int((curr_df["branch"].fillna("Unknown") == br).sum())
        d = c_c - p_c
        share = round((d / total_delta) * 100.0, 1) if total_delta != 0 else 0.0
        branch_rows.append(
            {
                "branch": br,
                "prev_offers": p_c,
                "curr_offers": c_c,
                "offers_delta": d,
                "share_of_change_pct": share,
            }
        )
    branch_df = pd.DataFrame(branch_rows).sort_values("offers_delta", key=lambda s: s.abs(), ascending=False).reset_index(drop=True)

    # Company drill-down
    all_cos = sorted(set(prev_df["company_name"].dropna()) | set(curr_df["company_name"].dropna()))
    comp_rows = []
    for co in all_cos:
        p_c = int((prev_df["company_name"] == co).sum())
        c_c = int((curr_df["company_name"] == co).sum())
        d = c_c - p_c
        if d != 0:
            share = round((d / total_delta) * 100.0, 1) if total_delta != 0 else 0.0
            comp_rows.append(
                {
                    "company_name": co,
                    "prev_offers": p_c,
                    "curr_offers": c_c,
                    "offers_delta": d,
                    "share_of_change_pct": share,
                }
            )
    comp_df = pd.DataFrame(comp_rows).sort_values("offers_delta", key=lambda s: s.abs(), ascending=False).reset_index(drop=True)

    top_br = branch_df.head(2)
    top_co = comp_df.head(2)
    br_str = ", ".join(f"{r['branch']} ({r['offers_delta']:+d})" for _, r in top_br.iterrows()) if not top_br.empty else "N/A"
    co_str = ", ".join(f"{r['company_name']} ({r['offers_delta']:+d})" for _, r in top_co.iterrows()) if not top_co.empty else "N/A"
    in_prog_note = " (Note: AY 2025–26 is in progress.)" if target_year == IN_PROGRESS_YEAR else ""

    explanation = (
        f"In the data, total offers changed by {total_delta:+d} ({pct_change:+.1f}%) from {prev_year} ({prev_total}) to {target_year} ({curr_total}){in_prog_note}.\n"
        f"This change was most strongly correlated with branch shifts in {br_str}.\n"
        f"At the recruiter level, the largest offer changes in the data were driven by {co_str}."
    )

    return {
        "available": True,
        "from_year": prev_year,
        "to_year": target_year,
        "from_offers": prev_total,
        "to_offers": curr_total,
        "total_delta": total_delta,
        "pct_change": pct_change,
        "exceeds_threshold": abs(pct_change) >= threshold_pct,
        "branch_contributors": branch_df,
        "company_contributors": comp_df,
        "explanation": explanation,
    }
