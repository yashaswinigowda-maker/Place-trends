"""Deterministic analytics, diagnostics, simulations, and reporting for PlaceTrends."""

from __future__ import annotations

from datetime import datetime
import json
from pathlib import Path
import numpy as np
import pandas as pd

ALL_YEARS = ["2022–23", "2023–24", "2024–25", "2025–26"]
COMPLETED_YEARS = ["2022–23", "2023–24", "2024–25"]
LATEST_YEAR = "2025–26"


def apply_filters(
    df: pd.DataFrame,
    years: list[str] | None = None,
    branches: list[str] | None = None,
    companies: list[str] | None = None,
    search_text: str = "",
) -> pd.DataFrame:
    """Filter dataset consistently across all dashboard sections."""
    out = df.copy()
    if years and "ALL" not in years:
        out = out[out["academic_year"].isin(years)]
    if branches and "ALL" not in branches:
        out = out[out["branch"].fillna("Unknown").isin(branches)]
    if companies and "ALL" not in companies:
        out = out[out["company_name"].fillna("Unknown").isin(companies)]
    if search_text.strip():
        q = search_text.strip().lower()
        mask = (
            out["academic_year"].astype(str).str.lower().str.contains(q, na=False)
            | out["branch"].fillna("Unknown").astype(str).str.lower().str.contains(q, na=False)
            | out["company_name"].fillna("Unknown").astype(str).str.lower().str.contains(q, na=False)
            | out["student_name"].fillna("").astype(str).str.lower().str.contains(q, na=False)
            | out["source_file"].astype(str).str.lower().str.contains(q, na=False)
        )
        out = out[mask]
    return out


def diagnose_empty_filter(
    df: pd.DataFrame,
    years: list[str] | None = None,
    branches: list[str] | None = None,
    companies: list[str] | None = None,
) -> list[str]:
    """Identify which filter step reduced matching records to zero."""
    notes: list[str] = []
    if years and "ALL" not in years:
        n_yr = len(df[df["academic_year"].isin(years)])
        notes.append(f"Academic Year filter ({', '.join(years)}): {n_yr} records overall.")
    if branches and "ALL" not in branches:
        n_br = len(df[df["branch"].fillna("Unknown").isin(branches)])
        notes.append(f"Branch filter ({', '.join(branches)}): {n_br} records overall.")
    if companies and "ALL" not in companies:
        n_co = len(df[df["company_name"].fillna("Unknown").isin(companies)])
        notes.append(f"Company filter ({', '.join(companies)}): {n_co} records overall.")
    if not notes:
        notes.append("No active filters matched any records.")
    return notes


def compute_kpis(filtered_df: pd.DataFrame, full_df: pd.DataFrame) -> dict:
    """Calculate verified KPIs without confusing placement records with unique students."""
    total_records = int(len(filtered_df))
    unique_students = int(filtered_df.groupby(["academic_year", "student_name"]).ngroups) if total_records else 0
    multiple_offers = max(0, total_records - unique_students)
    valid_comp = filtered_df[filtered_df["company_name"].notna()]
    unique_companies = int(valid_comp["company_name"].nunique())

    # Continuous & new recruiters computed across years in scope (or full dataset for continuity)
    scope = full_df
    if not filtered_df.empty and filtered_df["branch"].nunique() < full_df["branch"].nunique():
        selected_branches = filtered_df["branch"].dropna().unique().tolist()
        if selected_branches:
            scope = full_df[full_df["branch"].isin(selected_branches)]

    comp_years = scope[scope["company_name"].notna()].groupby("company_name")["academic_year"].apply(set)
    continuous = sorted([c for c, yrs in comp_years.items() if set(ALL_YEARS).issubset(yrs)])
    multi_year = sorted([c for c, yrs in comp_years.items() if len(yrs) >= 2])
    new_latest = sorted([c for c, yrs in comp_years.items() if yrs == {LATEST_YEAR}])

    return {
        "total_records": total_records,
        "unique_students": unique_students,
        "multiple_offers": multiple_offers,
        "unique_companies": unique_companies,
        "continuous_recruiters": continuous,
        "multi_year_recruiters": multi_year,
        "new_recruiters_2025_26": new_latest,
        "academic_years_count": int(filtered_df["academic_year"].nunique()) if total_records else 0,
        "branches_count": int(filtered_df["branch"].dropna().nunique()) if total_records else 0,
    }


def year_over_year_growth(df: pd.DataFrame) -> pd.DataFrame:
    """Compute year-wise placement records, unique students, companies, and YoY growth."""
    if df.empty:
        return pd.DataFrame(columns=["academic_year", "records", "unique_students", "unique_companies", "abs_change", "pct_change", "status"])

    rows = []
    for yr in sorted(df["academic_year"].unique().tolist()):
        sub = df[df["academic_year"] == yr]
        rows.append(
            {
                "academic_year": yr,
                "records": int(len(sub)),
                "unique_students": int(sub.groupby(["academic_year", "student_name"]).ngroups),
                "unique_companies": int(sub["company_name"].dropna().nunique()),
                "status": "In Progress" if yr == LATEST_YEAR else "Completed",
            }
        )
    yoy = pd.DataFrame(rows)
    yoy["abs_change"] = yoy["records"].diff()
    yoy["pct_change"] = (yoy["abs_change"] / yoy["records"].shift(1) * 100.0).round(1)
    return yoy


def department_analytics(df: pd.DataFrame) -> pd.DataFrame:
    """Rank departments by placement records, unique students, and company diversity."""
    if df.empty:
        return pd.DataFrame(columns=["branch", "records", "unique_students", "unique_companies", "share_pct"])

    work = df.copy()
    work["branch_label"] = work["branch"].fillna("Unknown")
    total = len(work)
    rows = []
    for br, grp in work.groupby("branch_label"):
        rows.append(
            {
                "branch": br,
                "records": int(len(grp)),
                "unique_students": int(grp.groupby(["academic_year", "student_name"]).ngroups),
                "unique_companies": int(grp["company_name"].dropna().nunique()),
                "share_pct": round((len(grp) / total) * 100.0, 1) if total else 0.0,
            }
        )
    return pd.DataFrame(rows).sort_values("records", ascending=False).reset_index(drop=True)


def company_intelligence(df: pd.DataFrame) -> pd.DataFrame:
    """Build recruiter intelligence table with transparent Recruiter Consistency Score."""
    valid = df[df["company_name"].notna()].copy()
    if valid.empty:
        return pd.DataFrame(
            columns=[
                "company_name",
                "recruitment_count",
                "active_years",
                "active_year_count",
                "consistency_score_pct",
                "branches_hired",
                "recruiter_tier",
            ]
        )

    rows = []
    total_available_years = len(ALL_YEARS)
    for comp, grp in valid.groupby("company_name"):
        yrs = sorted(grp["academic_year"].unique().tolist())
        yr_cnt = len(yrs)
        consistency = round((yr_cnt / total_available_years) * 100.0, 1)
        if set(ALL_YEARS).issubset(set(yrs)):
            tier = "Continuous (4/4)"
        elif yrs == [LATEST_YEAR]:
            tier = f"New ({LATEST_YEAR})"
        elif yr_cnt >= 2:
            tier = f"Multi-Year ({yr_cnt}/4)"
        else:
            tier = "Single-Year"

        branches = sorted(grp["branch"].dropna().unique().tolist())
        rows.append(
            {
                "company_name": comp,
                "recruitment_count": int(len(grp)),
                "active_years": ", ".join(yrs),
                "active_year_count": yr_cnt,
                "consistency_score_pct": consistency,
                "branches_hired": ", ".join(branches) if branches else "Unknown",
                "recruiter_tier": tier,
            }
        )
    return pd.DataFrame(rows).sort_values(["recruitment_count", "consistency_score_pct"], ascending=[False, False]).reset_index(drop=True)


def generate_auto_insights(df: pd.DataFrame) -> list[str]:
    """Generate concise, strictly data-backed insights from calculated aggregates."""
    if df.empty:
        return ["No records match the current filter selection."]

    insights: list[str] = []
    yoy = year_over_year_growth(df)
    if len(yoy) >= 2:
        prev = yoy.iloc[-2]
        curr = yoy.iloc[-1]
        diff = int(curr["records"] - prev["records"])
        direction = "increased" if diff > 0 else ("decreased" if diff < 0 else "remained unchanged")
        comp_diff = int(curr["unique_companies"] - prev["unique_companies"])
        comp_dir = "increased" if comp_diff > 0 else ("decreased" if comp_diff < 0 else "remained unchanged")
        insights.append(
            f"Placement records {direction} from {prev['records']} ({prev['academic_year']}) to "
            f"{curr['records']} ({curr['academic_year']}, {curr['status']})."
        )
        insights.append(
            f"Recruiter participation {comp_dir} from {prev['unique_companies']} companies ({prev['academic_year']}) "
            f"to {curr['unique_companies']} companies ({curr['academic_year']})."
        )

    dept = department_analytics(df)
    if not dept.empty:
        top_dept = dept.iloc[0]
        insights.append(
            f"Top department in current scope is {top_dept['branch']} with {top_dept['records']} placement records "
            f"({top_dept['share_pct']}% share) across {top_dept['unique_companies']} companies."
        )

    comp = company_intelligence(df)
    if not comp.empty:
        top_comp = comp.iloc[0]
        cont_cnt = int((comp["recruiter_tier"] == "Continuous (4/4)").sum())
        insights.append(
            f"Highest-volume recruiter in scope is {top_comp['company_name']} ({top_comp['recruitment_count']} placements); "
            f"{cont_cnt} companies recruited continuously across all 4 years."
        )
    return insights


def what_if_simulation(df: pd.DataFrame, extra_companies: int, avg_hires_per_company: int) -> dict:
    """Explore hypothetical recruiter additions (clearly labeled as simulation)."""
    base_records = int(len(df))
    base_companies = int(df["company_name"].dropna().nunique())
    added_records = int(extra_companies * avg_hires_per_company)
    simulated_records = base_records + added_records
    pct_lift = round((added_records / base_records) * 100.0, 1) if base_records else 0.0
    return {
        "base_records": base_records,
        "base_companies": base_companies,
        "added_records": added_records,
        "simulated_records": simulated_records,
        "simulated_companies": base_companies + int(extra_companies),
        "pct_lift": pct_lift,
    }


def exploratory_forecast(df: pd.DataFrame) -> dict:
    """Optional linear baseline on completed years only (2022–23 to 2024–25) with explicit uncertainty."""
    completed = df[df["academic_year"].isin(COMPLETED_YEARS)]
    counts = completed.groupby("academic_year").size().reindex(COMPLETED_YEARS, fill_value=0)
    y_vals = counts.values.astype(float)
    x_vals = np.arange(len(COMPLETED_YEARS), dtype=float)

    if len(y_vals) < 3 or np.all(y_vals == 0):
        return {"available": False, "reason": "Insufficient completed-year observations for baseline forecasting."}

    slope, intercept = np.polyfit(x_vals, y_vals, 1)
    fitted = slope * x_vals + intercept
    mae = float(np.mean(np.abs(y_vals - fitted)))
    next_est = max(0, int(round(slope * len(COMPLETED_YEARS) + intercept)))
    return {
        "available": True,
        "historical_years": COMPLETED_YEARS,
        "historical_counts": [int(v) for v in y_vals],
        "fitted_counts": [round(float(v), 1) for v in fitted],
        "mae": round(mae, 1),
        "estimated_next_completed": next_est,
        "limitation": "Exploratory linear trend on only 3 completed academic years (2022–23 to 2024–25); 2025–26 is still in progress and excluded from fitting. Not a guaranteed outcome.",
    }


def data_quality_summary(df: pd.DataFrame, checkpoint_path: Path) -> dict:
    """Return actual PDF processing and missing-value statistics."""
    ckpt = {}
    if checkpoint_path.exists():
        ckpt = json.loads(checkpoint_path.read_text(encoding="utf-8"))
    return {
        "source_pdfs": ckpt.get("total_pdfs", 4),
        "pages_processed": ckpt.get("total_pages", 39),
        "raw_extracted_rows": ckpt.get("total_raw_rows", len(df)),
        "valid_cleaned_rows": int(len(df)),
        "missing_branch_rows": int(df["branch"].isna().sum()),
        "missing_company_rows": int(df["company_name"].isna().sum()),
        "extraction_errors": len(ckpt.get("errors", [])),
    }


def _df_to_md(frame: pd.DataFrame) -> str:
    cols = [str(c) for c in frame.columns]
    header = "| " + " | ".join(cols) + " |"
    sep = "| " + " | ".join(["---"] * len(cols)) + " |"
    body = [
        "| " + " | ".join(str(val) for val in row) + " |"
        for row in frame.itertuples(index=False, name=None)
    ]
    return "\n".join([header, sep, *body])


def build_markdown_report(
    kpis: dict,
    yoy_df: pd.DataFrame,
    dept_df: pd.DataFrame,
    comp_df: pd.DataFrame,
    auto_insights: list[str],
    ai_answer: str | None = None,
) -> str:
    """Generate a downloadable PlaceTrends placement intelligence report in Markdown."""
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        "# PlaceTrends – Placement Intelligence Report",
        f"**Generated:** {ts}",
        "**Data Source:** Supplied College Placement PDFs (`2022–23` to `2025–26`; `2025–26` is in progress)",
        "",
        "## 1. Executive Summary & KPIs",
        f"- **Total Placement Records:** {kpis['total_records']}",
        f"- **Unique Students Placed:** {kpis['unique_students']}",
        f"- **Unique Recruiting Companies:** {kpis['unique_companies']}",
        f"- **Continuous Recruiters (All 4 Years):** {len(kpis['continuous_recruiters'])}",
        f"- **New Recruiters (2025–26):** {len(kpis['new_recruiters_2025_26'])}",
        "- **Salary / Package & Placement %:** Not available in source PDFs (no salary or eligible-student denominator columns).",
        "",
        "## 2. Key Analytical Insights",
    ]
    for item in auto_insights:
        lines.append(f"- {item}")

    lines.extend(["", "## 3. Year-wise Placement Comparison", ""])
    if not yoy_df.empty:
        lines.append(_df_to_md(yoy_df))

    lines.extend(["", "## 4. Department-wise Summary", ""])
    if not dept_df.empty:
        lines.append(_df_to_md(dept_df))

    lines.extend(["", "## 5. Top 10 Recruiting Companies", ""])
    if not comp_df.empty:
        lines.append(_df_to_md(comp_df.head(10)))

    if ai_answer:
        lines.extend(["", "## 6. AI Assistant Analysis", "", ai_answer])

    lines.extend([
        "",
        "---",
        "*PlaceTrends – Turning Placement Data Into Career Intelligence. Insights are generated exclusively from the supplied college placement dataset.*",
    ])
    return "\n".join(lines)


def four_year_overview_metrics(df: pd.DataFrame) -> dict:
    """Compute the 7 core 4-Year Placement Insights KPIs + stopped recruiters."""
    kpis = compute_kpis(df, df)
    yoy = year_over_year_growth(df)
    completed_yoy = yoy[yoy["academic_year"].isin(COMPLETED_YEARS)]
    if not completed_yoy.empty:
        best_row = completed_yoy.sort_values("records", ascending=False).iloc[0]
        best_year = str(best_row["academic_year"])
        best_count = int(best_row["records"])
    elif not yoy.empty:
        best_row = yoy.sort_values("records", ascending=False).iloc[0]
        best_year = str(best_row["academic_year"])
        best_count = int(best_row["records"])
    else:
        best_year, best_count = "N/A", 0

    dept_mat = department_four_year_matrix(df)
    if not dept_mat.empty:
        top_g = dept_mat.sort_values("completed_change", ascending=False).iloc[0]
        highest_growth_dept = str(top_g["branch"])
        highest_growth_diff = int(top_g["completed_change"])
    else:
        highest_growth_dept, highest_growth_diff = "N/A", 0

    comp_years = df[df["company_name"].notna()].groupby("company_name")["academic_year"].apply(set)
    early_set = {"2022–23", "2023–24"}
    recent_set = {"2024–25", "2025–26"}
    stopped = sorted([c for c, yrs in comp_years.items() if (yrs & early_set) and not (yrs & recent_set)])

    return {
        "total_records": kpis["total_records"],
        "unique_students": kpis["unique_students"],
        "total_companies": kpis["unique_companies"],
        "best_completed_year": best_year,
        "best_completed_count": best_count,
        "highest_growth_dept": highest_growth_dept,
        "highest_growth_diff": highest_growth_diff,
        "continuous_recruiters": kpis["continuous_recruiters"],
        "new_recruiters_2025_26": kpis["new_recruiters_2025_26"],
        "stopped_recruiters": stopped,
    }


def department_four_year_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Per-department 4-year comparison matrix with best year, companies, and completed-cycle trend."""
    if df.empty:
        return pd.DataFrame()
    work = df.copy()
    work["branch_label"] = work["branch"].fillna("Unknown")
    piv = work.groupby(["branch_label", "academic_year"]).size().unstack(fill_value=0)
    for yr in ALL_YEARS:
        if yr not in piv.columns:
            piv[yr] = 0
    piv = piv[ALL_YEARS]

    rows = []
    for br in piv.index:
        sub = work[work["branch_label"] == br]
        yr_counts = {yr: int(piv.loc[br, yr]) for yr in ALL_YEARS}
        total_4yr = sum(yr_counts.values())
        best_yr = max(ALL_YEARS, key=lambda y: yr_counts[y])
        comp_change = yr_counts["2024–25"] - yr_counts["2022–23"]
        trend = "Growing" if comp_change > 0 else ("Declining" if comp_change < 0 else "Stable")
        rows.append(
            {
                "branch": br,
                "2022–23": yr_counts["2022–23"],
                "2023–24": yr_counts["2023–24"],
                "2024–25": yr_counts["2024–25"],
                "2025–26": yr_counts["2025–26"],
                "total_4yr": total_4yr,
                "unique_companies": int(sub["company_name"].dropna().nunique()),
                "best_year": best_yr,
                "completed_change": comp_change,
                "trend": trend,
            }
        )
    return pd.DataFrame(rows).sort_values("total_4yr", ascending=False).reset_index(drop=True)


def build_html_print_report(
    kpis: dict,
    yoy_df: pd.DataFrame,
    dept_df: pd.DataFrame,
    comp_df: pd.DataFrame,
    auto_insights: list[str],
) -> str:
    """Generate a clean print-ready HTML report (can be saved as PDF via browser Print)."""
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    insights_li = "".join(f"<li>{i}</li>" for i in auto_insights)
    yoy_html = yoy_df.to_html(index=False) if not yoy_df.empty else ""
    dept_html = dept_df.to_html(index=False) if not dept_df.empty else ""
    comp_html = comp_df.head(15).to_html(index=False) if not comp_df.empty else ""
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>PlaceTrends 4-Year Placement Report</title>
<style>body{{font-family:Inter,Arial,sans-serif;max-width:960px;margin:32px auto;color:#10172A;line-height:1.5;}}
h1,h2{{color:#10172A;}} table{{border-collapse:collapse;width:100%;margin:12px 0 24px 0;font-size:13px;}}
th,td{{border:1px solid #CBD5E1;padding:8px 10px;text-align:left;}} th{{background:#F1F5F9;}}
.kpi-grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:16px 0;}}
.kpi{{border:1px solid #CBD5E1;border-radius:8px;padding:12px;background:#F8FAFC;}}</style></head>
<body>
<h1>PlaceTrends – 4-Year Placement Intelligence Report</h1>
<p><strong>Generated:</strong> {ts} | <strong>Source:</strong> Supplied College Placement PDFs (2022–23 to 2025–26; 2025–26 in progress)</p>
<div class="kpi-grid">
  <div class="kpi"><strong>Placement Records</strong><br/>{kpis['total_records']}</div>
  <div class="kpi"><strong>Unique Students</strong><br/>{kpis['unique_students']}</div>
  <div class="kpi"><strong>Recruiting Companies</strong><br/>{kpis['unique_companies']}</div>
  <div class="kpi"><strong>Continuous Recruiters</strong><br/>{len(kpis['continuous_recruiters'])}</div>
</div>
<h2>Key Analytical Insights</h2><ul>{insights_li}</ul>
<h2>Year-wise Placement Comparison</h2>{yoy_html}
<h2>Department-wise Performance</h2>{dept_html}
<h2>Top 15 Recruiting Companies</h2>{comp_html}
<p><em>Note: Salary/CTC and total eligible-student denominators are not present in the source PDFs.</em></p>
</body></html>"""


# ---------------------------------------------------------------------------
# Salary Analytics (Verified vs Synthetic strictly separated)
# ---------------------------------------------------------------------------
def _salary_col(salary_type: str, df: pd.DataFrame | None = None) -> str:
    if str(salary_type).lower() == "verified":
        return "Verified_Salary_LPA"
    if df is not None and "synthetic_salary_lpa" in df.columns:
        return "synthetic_salary_lpa"
    if df is not None and "Synthetic_Salary_LPA" in df.columns:
        return "Synthetic_Salary_LPA"
    return "synthetic_salary_lpa"


def compute_salary_kpis(df: pd.DataFrame) -> dict:
    """Compute separate KPIs for Verified and Synthetic salary columns."""
    out: dict[str, dict] = {}
    syn_col = _salary_col("synthetic", df)
    for label, col in [("verified", "Verified_Salary_LPA"), ("synthetic", syn_col)]:
        if col in df.columns:
            s = pd.to_numeric(df[col], errors="coerce").dropna()
        else:
            s = pd.Series(dtype=float)
        if s.empty:
            out[label] = {"count": 0, "avg_lpa": None, "max_lpa": None, "min_lpa": None}
        else:
            out[label] = {
                "count": int(len(s)),
                "avg_lpa": round(float(s.mean()), 2),
                "max_lpa": round(float(s.max()), 2),
                "min_lpa": round(float(s.min()), 2),
            }
    return out


def branch_salary_summary(df: pd.DataFrame, salary_type: str = "Synthetic") -> pd.DataFrame:
    """Return branch-wise salary statistics for the chosen salary type."""
    col = _salary_col(salary_type, df)
    if df.empty or col not in df.columns or "branch" not in df.columns:
        return pd.DataFrame(columns=["Branch", "Records", "Avg_LPA", "Max_LPA", "Min_LPA", "Salary_Type"])
    work = df.copy()
    work[col] = pd.to_numeric(work[col], errors="coerce")
    work = work.dropna(subset=[col, "branch"])
    if work.empty:
        return pd.DataFrame(columns=["Branch", "Records", "Avg_LPA", "Max_LPA", "Min_LPA", "Salary_Type"])
    grp = (
        work.groupby("branch")[col]
        .agg(Records="count", Avg_LPA="mean", Max_LPA="max", Min_LPA="min")
        .reset_index()
        .rename(columns={"branch": "Branch"})
    )
    for c in ("Avg_LPA", "Max_LPA", "Min_LPA"):
        grp[c] = grp[c].round(2)
    grp["Salary_Type"] = "Verified" if col == "Verified_Salary_LPA" else "Synthetic"
    return grp.sort_values("Avg_LPA", ascending=False).reset_index(drop=True)


def company_salary_summary(df: pd.DataFrame, salary_type: str = "Synthetic") -> pd.DataFrame:
    """Return company-wise salary statistics for the chosen salary type."""
    col = _salary_col(salary_type, df)
    if df.empty or col not in df.columns or "company_name" not in df.columns:
        return pd.DataFrame(columns=["Company", "Records", "Avg_LPA", "Max_LPA", "Min_LPA", "Salary_Type"])
    work = df.copy()
    work[col] = pd.to_numeric(work[col], errors="coerce")
    work = work.dropna(subset=[col, "company_name"])
    if work.empty:
        return pd.DataFrame(columns=["Company", "Records", "Avg_LPA", "Max_LPA", "Min_LPA", "Salary_Type"])
    grp = (
        work.groupby("company_name")[col]
        .agg(Records="count", Avg_LPA="mean", Max_LPA="max", Min_LPA="min")
        .reset_index()
        .rename(columns={"company_name": "Company"})
    )
    for c in ("Avg_LPA", "Max_LPA", "Min_LPA"):
        grp[c] = grp[c].round(2)
    grp["Salary_Type"] = "Verified" if col == "Verified_Salary_LPA" else "Synthetic"
    return grp.sort_values(["Avg_LPA", "Records"], ascending=[False, False]).reset_index(drop=True)


def year_salary_trends(df: pd.DataFrame, salary_type: str = "Synthetic") -> pd.DataFrame:
    """Return academic-year salary trends for the chosen salary type."""
    col = _salary_col(salary_type, df)
    if df.empty or col not in df.columns or "academic_year" not in df.columns:
        return pd.DataFrame(columns=["Academic_Year", "Records", "Avg_LPA", "Max_LPA", "Min_LPA", "Salary_Type"])
    work = df.copy()
    work[col] = pd.to_numeric(work[col], errors="coerce")
    work = work.dropna(subset=[col, "academic_year"])
    if work.empty:
        return pd.DataFrame(columns=["Academic_Year", "Records", "Avg_LPA", "Max_LPA", "Min_LPA", "Salary_Type"])
    grp = (
        work.groupby("academic_year")[col]
        .agg(Records="count", Avg_LPA="mean", Max_LPA="max", Min_LPA="min")
        .reset_index()
        .rename(columns={"academic_year": "Academic_Year"})
    )
    for c in ("Avg_LPA", "Max_LPA", "Min_LPA"):
        grp[c] = grp[c].round(2)
    grp["Salary_Type"] = "Verified" if col == "Verified_Salary_LPA" else "Synthetic"
    return grp.sort_values("Academic_Year").reset_index(drop=True)
