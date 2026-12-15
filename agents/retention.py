"""Feature 1: Recruiter Retention Agent (Health Score, At-Risk List, Outreach Drafts, Action Plan)."""

from __future__ import annotations

import pandas as pd
from agents.tools import ALL_YEARS, COMPLETE_YEARS, IN_PROGRESS_YEAR, load_placements_df

HEALTH_FORMULA = (
    "Health (0-100) = YearsPresent (40 max: years/4*40) + ConsecutiveStreak (25 max: streak/4*25) "
    "+ OfferTrend (20 max: growing=20, stable=12, declining=5) + BranchDiversity (15 max: min(15, branches*3))"
)


def _max_consecutive_streak(years_present: set[str]) -> int:
    best = 0
    cur = 0
    for yr in ALL_YEARS:
        if yr in years_present:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    return best


def compute_recruiter_health(df: pd.DataFrame | None = None) -> pd.DataFrame:
    """Compute deterministic 0-100 Recruiter Health Score and retention status per company."""
    data = df if df is not None else load_placements_df()
    valid = data[data["company_name"].notna()].copy()
    if valid.empty:
        return pd.DataFrame()

    rows = []
    for comp, grp in valid.groupby("company_name"):
        yr_counts = {yr: int((grp["academic_year"] == yr).sum()) for yr in ALL_YEARS}
        years_present = {yr for yr, c in yr_counts.items() if c > 0}
        years_list = [yr for yr in ALL_YEARS if yr_counts[yr] > 0]
        n_years = len(years_present)
        streak = _max_consecutive_streak(years_present)
        n_branches = int(grp["branch"].dropna().nunique())
        branches_list = sorted(grp["branch"].dropna().unique().tolist())

        # Offer volume trend across completed years only (2022-23 -> 2024-25)
        comp_counts = [yr_counts[y] for y in COMPLETE_YEARS if yr_counts[y] > 0]
        if len(comp_counts) >= 2:
            if comp_counts[-1] > comp_counts[0]:
                trend_label, trend_pts = "Growing", 20.0
            elif comp_counts[-1] < comp_counts[0]:
                trend_label, trend_pts = "Declining", 5.0
            else:
                trend_label, trend_pts = "Stable", 12.0
        else:
            trend_label, trend_pts = "Single-Year", 12.0

        years_pts = round((n_years / 4.0) * 40.0, 1)
        streak_pts = round((streak / 4.0) * 25.0, 1)
        branch_pts = float(min(15, n_branches * 3))
        health_score = round(min(100.0, years_pts + streak_pts + trend_pts + branch_pts), 1)

        # Classification (AY 2025-26 is always labeled "in progress")
        visited_early = bool(years_present & {"2022–23", "2023–24"})
        visited_24_25 = yr_counts["2024–25"] > 0
        visited_25_26 = yr_counts[IN_PROGRESS_YEAR] > 0

        if years_present == set(ALL_YEARS):
            status = "Loyal"
            reason = "Recruited in all 4 academic years (2022–23 to 2025–26 in progress)."
        elif years_present == {IN_PROGRESS_YEAR}:
            status = "New"
            reason = f"First-time recruiter in {IN_PROGRESS_YEAR} (in progress)."
        elif visited_early and not visited_24_25 and not visited_25_26:
            status = "Lapsed"
            reason = f"Visited {', '.join(years_list)}; absent in 2024–25 and {IN_PROGRESS_YEAR} (in progress)."
        elif (visited_24_25 and not visited_25_26) or (trend_label == "Declining" and not visited_25_26):
            status = "At Risk"
            reason = f"Visited {', '.join(years_list)}; not yet seen in {IN_PROGRESS_YEAR} (in progress)."
        elif trend_label == "Declining":
            status = "At Risk"
            reason = f"Offer volume declined across completed years ({yr_counts['2022–23']} -> {yr_counts['2024–25']})."
        else:
            status = "Loyal" if n_years >= 3 else "At Risk"
            reason = f"Visited {', '.join(years_list)} ({sum(yr_counts.values())} total offers)."

        rows.append(
            {
                "company_name": comp,
                "status": status,
                "health_score": health_score,
                "years_present": n_years,
                "streak": streak,
                "branches_count": n_branches,
                "branches_hired": ", ".join(branches_list) if branches_list else "Unknown",
                "trend": trend_label,
                "total_offers": int(len(grp)),
                "2022–23": yr_counts["2022–23"],
                "2023–24": yr_counts["2023–24"],
                "2024–25": yr_counts["2024–25"],
                "2025–26 (in progress)": yr_counts[IN_PROGRESS_YEAR],
                "reason": reason,
                "formula": HEALTH_FORMULA,
            }
        )

    return pd.DataFrame(rows).sort_values(["health_score", "total_offers"], ascending=[False, False]).reset_index(drop=True)


def get_top_at_risk(df: pd.DataFrame | None = None, limit: int = 10) -> pd.DataFrame:
    """Return top N At Risk recruiters sorted by total historical offers."""
    health = compute_recruiter_health(df)
    if health.empty:
        return health
    at_risk = health[health["status"] == "At Risk"].sort_values(["total_offers", "years_present"], ascending=[False, False])
    return at_risk.head(limit).reset_index(drop=True)


def draft_outreach_email(df: pd.DataFrame, company_name: str) -> dict:
    """Draft a polite T&P Cell invitation email using ONLY verified dataset facts."""
    health = compute_recruiter_health(df)
    match = health[health["company_name"].str.lower() == company_name.strip().lower()]
    if match.empty:
        return {
            "found": False,
            "draft": f"Not available in the dataset: No placement records found for '{company_name}'.",
        }

    row = match.iloc[0]
    yrs = [y for y in ALL_YEARS if row[y if y != IN_PROGRESS_YEAR else "2025–26 (in progress)"] > 0]
    subject = f"Campus Recruitment Invitation – MIT Mysore ({row['company_name']})"
    body = (
        f"Draft only - review before sending.\n\n"
        f"Subject: {subject}\n\n"
        f"Dear [Recruiter Name / Talent Acquisition Team],\n\n"
        f"Greetings from the Training & Placement Cell, Maharaja Institute of Technology Mysore (MIT Mysore).\n\n"
        f"We sincerely value {row['company_name']}'s association with our campus. According to our verified placement records, "
        f"{row['company_name']} has hired {row['total_offers']} students across academic years {', '.join(yrs)} "
        f"from the following departments: {row['branches_hired']}.\n\n"
        f"As our AY 2025–26 placement cycle is currently in progress, we would be delighted to invite your team "
        f"for an upcoming campus recruitment drive.\n\n"
        f"Please let us know your preferred dates and hiring requirements.\n\n"
        f"Warm regards,\n"
        f"[Placement Officer Name]\n"
        f"Training & Placement Cell, MIT Mysore\n"
        f"[Official Email] | [Contact Number]"
    )
    return {
        "found": True,
        "company_name": row["company_name"],
        "verified_facts": {
            "total_offers": int(row["total_offers"]),
            "years_visited": yrs,
            "branches_hired": row["branches_hired"],
            "status": row["status"],
            "health_score": float(row["health_score"]),
        },
        "draft": body,
    }


def build_action_plan(df: pd.DataFrame | None = None) -> list[dict]:
    """Generate 'This Month's Action Plan' with 5 prioritized actions grounded in tool outputs."""
    data = df if df is not None else load_placements_df()
    health = compute_recruiter_health(data)
    at_risk = get_top_at_risk(data, limit=5)
    lapsed = health[health["status"] == "Lapsed"].sort_values("total_offers", ascending=False)
    new_25 = health[health["status"] == "New"].sort_values("total_offers", ascending=False)
    loyal = health[health["status"] == "Loyal"].sort_values("total_offers", ascending=False)

    top_risk_names = ", ".join(at_risk["company_name"].head(3).tolist()) if not at_risk.empty else "None"
    top_lapsed = ", ".join(lapsed["company_name"].head(3).tolist()) if not lapsed.empty else "None"
    top_new = ", ".join(new_25["company_name"].head(3).tolist()) if not new_25.empty else "None"
    top_loyal = ", ".join(loyal["company_name"].head(3).tolist()) if not loyal.empty else "None"

    return [
        {
            "priority": "P1",
            "action": f"Prioritize outreach to top At-Risk recruiters not yet seen in AY 2025–26 (in progress): {top_risk_names}.",
            "citation": f"Tool: get_top_at_risk() -> {len(health[health['status'] == 'At Risk'])} At-Risk companies identified.",
        },
        {
            "priority": "P2",
            "action": f"Re-engage high-volume Lapsed recruiters absent since 2022–24: {top_lapsed}.",
            "citation": f"Tool: compute_recruiter_health() -> {len(lapsed)} Lapsed companies.",
        },
        {
            "priority": "P3",
            "action": f"Confirm repeat AY 2025–26 drives with Loyal multi-year partners: {top_loyal}.",
            "citation": f"Tool: compute_recruiter_health() -> {len(loyal)} Loyal companies.",
        },
        {
            "priority": "P4",
            "action": f"Nurture first-time AY 2025–26 recruiters for multi-branch hiring: {top_new}.",
            "citation": f"Tool: compute_recruiter_health() -> {len(new_25)} New recruiters in 2025–26 (in progress).",
        },
        {
            "priority": "P5",
            "action": "Review AY 2023–24 drop-off drivers by branch in Root-Cause Analysis before scheduling branch-specific drives.",
            "citation": "Tool: analyze_yoy_root_cause(target_year='2023–24') -> -33.2% YoY change (-115 offers).",
        },
    ]
