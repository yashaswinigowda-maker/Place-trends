"""PlaceTrends – Enterprise 4-Year Placement Intelligence Platform."""

from __future__ import annotations

import html
import logging
import math
import sys
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

logging.basicConfig(
    stream=sys.stdout,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("placetrends")

BASE_DIR = Path(__file__).resolve().parent
SRC_DIR = BASE_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from analytics import (  # noqa: E402
    ALL_YEARS,
    apply_filters,
    build_html_print_report,
    build_markdown_report,
    company_intelligence,
    compute_kpis,
    data_quality_summary,
    department_analytics,
    department_four_year_matrix,
    diagnose_empty_filter,
    exploratory_forecast,
    four_year_overview_metrics,
    generate_auto_insights,
    what_if_simulation,
    year_over_year_growth,
)
from ui_theme import CHART_PALETTE, HERO_AI_SVG, LUCIDE_ICONS, get_theme_css, render_kpi_card  # noqa: E402

st.set_page_config(
    page_title="PlaceTrends – Enterprise Placement Intelligence",
    page_icon="chart_with_upwards_trend",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAV_GROUPS = [
    ("Analytics", ["Overview", "4-Year Insights", "Year-wise Analytics"]),
    ("Intelligence", ["Department Intelligence", "Company Intelligence", "Placement Trends", "AI Placement Analyst"]),
    ("Data", ["Records & Reports"]),
]

NAV_SECTIONS = [sec for _, secs in NAV_GROUPS for sec in secs]

SUGGESTED_QUESTIONS = [
    ("Trends", "Compare placements across all four years."),
    ("Trends", "Which year recorded the highest placements?"),
    ("Department", "Which department improved the most?"),
    ("Department", "Which department has a declining trend?"),
    ("Company", "Which companies recruited continuously for four years?"),
    ("Company", "Which companies are new in 2025–26?"),
    ("Department", "Compare CSE, ECE and MBA placements."),
    ("Trends", "Give me a complete four-year placement summary."),
]

FOLLOWUP_SUGGESTIONS = [
    "Show the top 10 recruiting companies in 2024–25.",
    "How did ECE perform compared to CSE in 2025–26?",
    "Which branches did IBM recruit from?",
]

PALETTE = CHART_PALETTE


@st.cache_data(show_spinner="Waking up the server & loading placement dataset...")
def load_dataset() -> pd.DataFrame:
    csv_path = BASE_DIR / "data" / "processed" / "processed_placements.csv"
    if not csv_path.exists():
        logger.error("Required dataset missing at %s", csv_path)
        raise FileNotFoundError(f"Required placement dataset not found: {csv_path}")
    df = pd.read_csv(csv_path)
    logger.info("Loaded %d placement records from %s", len(df), csv_path.name)
    return df


# ---- Safe Pre-Widget Callbacks ----
def _navigate_to(section: str) -> None:
    st.session_state["nav_section"] = section


def _open_year_insights(yr: str) -> None:
    st.session_state["f_years"] = [yr]
    st.session_state["top_year_pick"] = yr
    st.session_state["nav_section"] = "4-Year Insights"


def _clear_filters() -> None:
    st.session_state["f_years"] = ["ALL"]
    st.session_state["f_branches"] = ["ALL"]
    st.session_state["f_companies"] = ["ALL"]
    st.session_state["f_search"] = ""
    st.session_state["top_year_pick"] = "ALL"
    st.toast("Filters reset to ALL.")


def _on_top_year_change() -> None:
    val = st.session_state.get("top_year_pick", "ALL")
    st.session_state["f_years"] = ["ALL"] if val == "ALL" else [val]


def _set_ai_prompt(prompt: str) -> None:
    st.session_state["pending_ai_prompt"] = prompt


def _toggle_more_prompts() -> None:
    st.session_state["show_all_prompts"] = not st.session_state.get("show_all_prompts", False)


def _request_clear_chat() -> None:
    st.session_state["confirm_clear_chat"] = True


def _confirm_clear_chat() -> None:
    st.session_state["chat_history"] = []
    st.session_state["last_result"] = None
    st.session_state["pending_ai_prompt"] = ""
    st.session_state["confirm_clear_chat"] = False
    st.toast("Conversation cleared.")


def _cancel_clear_chat() -> None:
    st.session_state["confirm_clear_chat"] = False


def _style_fig(fig: go.Figure, dark_mode: bool, height: int = 310) -> go.Figure:
    template = "plotly_dark" if dark_mode else "plotly_white"
    text_color = "#E8ECF6" if dark_mode else "#0F172A"
    grid_color = "rgba(148, 160, 188, 0.16)"
    fig.update_layout(
        template=template,
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color=text_color, size=12),
        title_font=dict(family="Inter, sans-serif", size=14, color=text_color),
        margin=dict(l=12, r=12, t=40, b=12),
        hovermode="x unified",
        xaxis=dict(gridcolor=grid_color, zeroline=False),
        yaxis=dict(gridcolor=grid_color, zeroline=False),
    )
    return fig


def _plot(fig: go.Figure, dark_mode: bool, caption: str = "", height: int = 310) -> None:
    st.plotly_chart(_style_fig(fig, dark_mode, height=height), use_container_width=True, config={"displayModeBar": False})
    if caption:
        st.caption(caption)


def _page_header(title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="pt-page-header">'
        f'<h2 class="pt-page-title">{html.escape(title)}</h2>'
        f'<p class="pt-page-sub">{html.escape(subtitle)}</p>'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_topbar(df: pd.DataFrame, nav: str) -> bool:
    c1, c2, c3, c4, c5, c6 = st.columns([2.4, 2.0, 1.2, 0.9, 1.0, 0.9], gap="small")
    with c1:
        st.markdown(
            f'<div class="pt-topbar">'
            f'<span style="font-size:0.80rem;font-weight:600;">PlaceTrends / {html.escape(nav)}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with c2:
        st.text_input("Global Search", key="f_search", placeholder="Search student, company, branch, PDF...", label_visibility="collapsed")
    with c3:
        yr_opts = ["ALL"] + sorted(df["academic_year"].dropna().unique().tolist())
        st.selectbox("Academic Year", yr_opts, key="top_year_pick", on_change=_on_top_year_change, label_visibility="collapsed")
    with c4:
        with st.popover("Alerts", use_container_width=True):
            st.markdown("**Dataset Verification**")
            st.write(f"- `{len(df):,}` verified records")
            st.write("- `4` PDFs (`39` pages), `0` errors")
            st.write("- `2025–26` cycle is in progress")
    with c5:
        dark_mode = st.toggle("Dark mode", key="dark_mode")
    with c6:
        with st.popover("Profile", use_container_width=True):
            st.markdown("**Placement Officer**")
            st.caption("MIT Mysore")
            st.caption("Enterprise Edition")
    return dark_mode


def render_overview(filtered_df: pd.DataFrame, full_df: pd.DataFrame, kpis: dict, dark_mode: bool) -> None:
    h_left, h_right = st.columns([1.4, 1], gap="medium")
    with h_left:
        st.markdown(
            '<div class="pt-surface">'
            '<div style="font-size:0.72rem;font-weight:600;color:var(--accent-primary);text-transform:uppercase;letter-spacing:0.06em;margin-bottom:6px;">'
            'Verified Dataset · 2022–23 to 2025–26 (In Progress)</div>'
            '<h1 style="font-size:1.85rem;font-weight:700;line-height:1.2;margin:0 0 8px 0;">'
            'Four Years of Data. One Clear Placement Vision.</h1>'
            '<p style="font-size:0.92rem;color:var(--text-secondary);margin:0;">'
            'Analyze institutional placement records, department growth, and recruiter continuity backed by verified college PDFs.'
            '</p></div>',
            unsafe_allow_html=True,
        )
        b1, b2 = st.columns(2)
        b1.button("Explore 4-Year Insights", type="primary", use_container_width=True, key="ov_4yr", on_click=_navigate_to, args=("4-Year Insights",))
        b2.button("Ask AI Placement Analyst", use_container_width=True, key="ov_ai", on_click=_navigate_to, args=("AI Placement Analyst",))
    with h_right:
        st.markdown(f'<div class="pt-surface" style="padding:12px;">{HERO_AI_SVG}</div>', unsafe_allow_html=True)

    st.markdown("#### Academic Year Snapshot")
    yoy_full = year_over_year_growth(full_df)
    yr_cols = st.columns(4)
    for idx, yr in enumerate(ALL_YEARS):
        row = yoy_full[yoy_full["academic_year"] == yr]
        sub_yr = full_df[full_df["academic_year"] == yr]
        rec_cnt = int(row["records"].iloc[0]) if not row.empty else 0
        stu_cnt = int(row["unique_students"].iloc[0]) if not row.empty else 0
        co_cnt = int(row["unique_companies"].iloc[0]) if not row.empty else 0
        pct_chg = row["pct_change"].iloc[0] if not row.empty else None
        delta_val = float(pct_chg) if (yr != "2025–26" and pd.notna(pct_chg)) else None
        badge = "In Progress" if yr == "2025–26" else ("Baseline" if delta_val is None else "YoY")
        render_kpi_card(
            yr_cols[idx],
            "calendar",
            CHART_PALETTE[0],
            f"AY {yr}",
            f"{rec_cnt:,}",
            f"{stu_cnt} students · {co_cnt} cos · {badge}",
            delta_pct=delta_val,
        )
        yr_cols[idx].button(f"Inspect {yr}", key=f"open_yr_{yr}", use_container_width=True, on_click=_open_year_insights, args=(yr,))

    st.write("")
    yoy = year_over_year_growth(filtered_df)
    rec_spark = yoy["records"].tolist() if len(yoy) >= 2 else None
    comp_spark = yoy["unique_companies"].tolist() if len(yoy) >= 2 else None
    k1, k2, k3, k4 = st.columns(4)
    render_kpi_card(k1, "records", CHART_PALETTE[0], "Placement Records", f"{kpis['total_records']:,}", f"{kpis['unique_students']:,} unique students", rec_spark)
    render_kpi_card(k2, "building", CHART_PALETTE[1], "Recruiting Companies", f"{kpis['unique_companies']:,}", f"{len(kpis['continuous_recruiters'])} continuous (4/4)", comp_spark)
    render_kpi_card(k3, "layers", CHART_PALETTE[2], "Departments Covered", kpis["branches_count"], f"{len(kpis['new_recruiters_2025_26'])} new in 2025–26")
    render_kpi_card(k4, "award", CHART_PALETTE[5], "Package Data", "N/A", "CTC not in source PDFs")

    st.markdown("#### Quick Analytics")
    qa = [
        ("Year-wise Analytics", "Year-wise Analytics", "Annual totals and YoY changes"),
        ("Department Comparison", "Department Intelligence", "Branch rankings and trajectories"),
        ("Company Recruitment", "Company Intelligence", "Continuous, new, and absent recruiters"),
        ("Placement Trends", "Placement Trends", "Observed trends and baselines"),
        ("AI Insights", "AI Placement Analyst", "Grounded natural-language Q&A"),
        ("Detailed Reports", "Records & Reports", "CSV, Markdown, and Print/PDF exports"),
    ]
    q_cols = st.columns(6)
    for idx, (title, target, desc) in enumerate(qa):
        q_cols[idx].button(f"{title}\n\n{desc}", key=f"qa_{idx}", use_container_width=True, on_click=_navigate_to, args=(target,))


def render_four_year_insights(filtered_df: pd.DataFrame, dark_mode: bool) -> None:
    _page_header("4-Year Placement Insights", "Multi-year comparison across 2022–23, 2023–24, 2024–25, and 2025–26 (in progress).")

    fy = four_year_overview_metrics(filtered_df)
    r1 = st.columns(4)
    render_kpi_card(r1[0], "records", "#4F46E5", "Total Placement Records", f"{fy['total_records']:,}", "Across selected scope")
    render_kpi_card(r1[1], "award", "#2563EB", "Total Unique Students", f"{fy['unique_students']:,}", "Distinct student-year pairs")
    render_kpi_card(r1[2], "building", "#4F46E5", "Recruiting Companies", f"{fy['total_companies']:,}", "Distinct employers")
    render_kpi_card(r1[3], "calendar", "#10B981", "Best Completed Year", fy["best_completed_year"], f"{fy['best_completed_count']:,} records")

    st.write("")
    r2 = st.columns(3)
    render_kpi_card(r2[0], "layers", "#10B981", "Highest Growth Dept", fy["highest_growth_dept"], f"{fy['highest_growth_diff']:+d} (2022–23 to 2024–25)")
    render_kpi_card(r2[1], "sparkles", "#4F46E5", "Continuous Recruiters", len(fy["continuous_recruiters"]), "Active all 4 academic years")
    render_kpi_card(r2[2], "building", "#64748B", "New Recruiters (2025–26)", len(fy["new_recruiters_2025_26"]), f"{len(fy['stopped_recruiters'])} absent in 2024–26")

    available_yrs = sorted(filtered_df["academic_year"].dropna().unique().tolist())
    sel_compare = st.multiselect("Select 2, 3, or 4 academic years to compare", available_yrs, default=available_yrs)
    cmp_df = filtered_df[filtered_df["academic_year"].isin(sel_compare)] if sel_compare else filtered_df

    yoy = year_over_year_growth(cmp_df)
    g1, g2 = st.columns(2)
    with g1:
        if not yoy.empty:
            fig_line = px.line(
                yoy,
                x="academic_year",
                y=["records", "unique_students"],
                markers=True,
                color_discrete_sequence=["#4F46E5", "#10B981"],
                labels={"value": "Count", "academic_year": "Academic Year", "variable": "Metric"},
                title="Placement Records vs. Unique Students",
            )
            _plot(fig_line, dark_mode, "Comparison of total offer records and distinct placed students per year.")
    with g2:
        if not yoy.empty:
            fig_co = px.bar(
                yoy,
                x="academic_year",
                y="unique_companies",
                text="unique_companies",
                color_discrete_sequence=["#2563EB"],
                labels={"unique_companies": "Companies", "academic_year": "Academic Year"},
                title="Recruiting Companies by Academic Year",
            )
            fig_co.update_traces(textposition="outside")
            _plot(fig_co, dark_mode, "Count of distinct recruiting organizations per academic year.")

    st.subheader("Department Improvement and Decline Matrix")
    dept_mat = department_four_year_matrix(cmp_df)
    if not dept_mat.empty:
        st.dataframe(dept_mat, use_container_width=True, hide_index=True)

    st.subheader("Company Continuity Summary")
    b1, b2, b3 = st.columns(3)
    b1.info(f"**Continuous (4/4 Years, {len(fy['continuous_recruiters'])}):** {', '.join(fy['continuous_recruiters']) or 'None'}")
    b2.success(f"**New in 2025–26 ({len(fy['new_recruiters_2025_26'])}):** {', '.join(fy['new_recruiters_2025_26'][:15]) or 'None'}")
    b3.warning(f"**Absent in 2024–26 ({len(fy['stopped_recruiters'])}):** {', '.join(fy['stopped_recruiters'][:15]) or 'None'}")


def render_year_analytics(filtered_df: pd.DataFrame, dark_mode: bool) -> None:
    _page_header("Year-wise Analytics", "Annual placement volume, top recruiters, and year-over-year deltas.")
    yoy = year_over_year_growth(filtered_df)
    comp = company_intelligence(filtered_df)
    dept = department_analytics(filtered_df)

    c1, c2 = st.columns(2)
    with c1:
        fig = px.area(
            yoy,
            x="academic_year",
            y="records",
            markers=True,
            text="records",
            color_discrete_sequence=["#4F46E5"],
            labels={"records": "Placement Records", "academic_year": "Academic Year"},
            title="Annual Placement Records Trajectory",
        )
        fig.update_traces(textposition="top center")
        _plot(fig, dark_mode, "2025–26 reflects in-progress placement records.")
    with c2:
        if not comp.empty:
            fig_t = px.bar(
                comp.head(10),
                x="recruitment_count",
                y="company_name",
                orientation="h",
                color_discrete_sequence=["#2563EB"],
                labels={"recruitment_count": "Students Placed", "company_name": "Company"},
                title="Top 10 Recruiting Companies",
            )
            fig_t.update_layout(yaxis={"categoryorder": "total ascending"})
            _plot(fig_t, dark_mode, "Ranked by total placement records in current filter scope.")

    if not dept.empty:
        fig_d = px.pie(dept.head(8), names="branch", values="records", hole=0.52, color_discrete_sequence=PALETTE, title="Department Share Across Selected Scope")
        _plot(fig_d, dark_mode, "Top 8 departments by placement record share.")

    st.subheader("Year-over-Year Growth Table")
    st.dataframe(yoy, use_container_width=True, hide_index=True)
    st.info("**Data Transparency:** Source PDFs do not include CTC/salary values or total eligible-student denominators.")


def render_department_insights(filtered_df: pd.DataFrame, dark_mode: bool) -> None:
    _page_header("Department Intelligence", "Department-level rankings, year-wise performance, and top hiring partners.")
    dept_df = department_analytics(filtered_df)
    if dept_df.empty:
        st.warning("No department records match the current filters.")
        return

    focus_dept = st.selectbox("Inspect Department Profile", dept_df["branch"].tolist(), index=0)
    f_sub = filtered_df[filtered_df["branch"].fillna("Unknown") == focus_dept]
    f_row = dept_df[dept_df["branch"] == focus_dept].iloc[0]

    d1, d2, d3, d4 = st.columns(4)
    render_kpi_card(d1, "records", "#4F46E5", f"{focus_dept} Records", f"{f_row['records']:,}", f"{f_row['share_pct']}% of filtered total")
    render_kpi_card(d2, "award", "#2563EB", "Unique Students", f"{f_row['unique_students']:,}", "Distinct students in branch")
    render_kpi_card(d3, "building", "#4F46E5", "Recruiting Companies", f"{f_row['unique_companies']:,}", "Companies hiring from branch")
    render_kpi_card(d4, "sparkles", "#64748B", "Placement %", "N/A", "No eligible denominator in PDFs")

    st.write("")
    c1, c2 = st.columns(2)
    with c1:
        yr_br = f_sub.groupby("academic_year").size().reset_index(name="records")
        fig_yb = px.bar(
            yr_br,
            x="academic_year",
            y="records",
            text="records",
            color_discrete_sequence=["#4F46E5"],
            labels={"records": "Placements", "academic_year": "Academic Year"},
            title=f"{focus_dept} – Year-wise Performance",
        )
        fig_yb.update_traces(textposition="outside")
        _plot(fig_yb, dark_mode, f"Annual placement records for {focus_dept}.")
    with c2:
        top_co = f_sub["company_name"].dropna().value_counts().head(8).reset_index()
        top_co.columns = ["Company", "Hires"]
        if not top_co.empty:
            fig_tc = px.bar(top_co, x="Hires", y="Company", orientation="h", color_discrete_sequence=["#2563EB"], title=f"{focus_dept} – Top Recruiting Companies")
            fig_tc.update_layout(yaxis={"categoryorder": "total ascending"})
            _plot(fig_tc, dark_mode, f"Top 8 employers hiring from {focus_dept}.")

    all_depts = dept_df["branch"].tolist()
    default_cmp = [d for d in ["CSE", "ECE", "ISE", "MECH", "MBA"] if d in all_depts][:4]
    selected = st.multiselect("Compare departments across academic years", all_depts, default=default_cmp)
    if selected:
        sub = filtered_df.copy()
        sub["branch_label"] = sub["branch"].fillna("Unknown")
        sub = sub[sub["branch_label"].isin(selected)]
        trend = sub.groupby(["academic_year", "branch_label"]).size().reset_index(name="records")
        fig_cmp = px.line(
            trend,
            x="academic_year",
            y="records",
            color="branch_label",
            markers=True,
            color_discrete_sequence=PALETTE,
            labels={"records": "Placements", "academic_year": "Academic Year", "branch_label": "Department"},
            title="Department Year-wise Comparison",
        )
        _plot(fig_cmp, dark_mode, "Multi-year comparison across selected departments.")

    st.dataframe(dept_df, use_container_width=True, hide_index=True)


def render_company_intelligence(filtered_df: pd.DataFrame, dark_mode: bool) -> None:
    _page_header("Company Intelligence", "Recruiter frequency, consistency scores, and department hiring mix.")
    comp_df = company_intelligence(filtered_df)
    if comp_df.empty:
        st.warning("Insufficient data for company intelligence.")
        return

    top4 = comp_df.head(4)
    cols = st.columns(len(top4))
    for idx, (_, row) in enumerate(top4.iterrows()):
        render_kpi_card(
            cols[idx],
            "building",
            "#4F46E5",
            row["company_name"][:24],
            f"{row['recruitment_count']} hires",
            f"{row['recruiter_tier']} · {row['consistency_score_pct']}%",
        )

    st.write("")
    c1, c2 = st.columns([1.25, 1])
    with c1:
        tiers = ["ALL"] + sorted(comp_df["recruiter_tier"].unique().tolist())
        sel_tier = st.selectbox("Filter by Recruiter Tier", tiers, index=0)
        search_co = st.text_input("Search company directory", placeholder="Search company, branch, or active year...")
        view_df = comp_df if sel_tier == "ALL" else comp_df[comp_df["recruiter_tier"] == sel_tier]
        if search_co.strip():
            q = search_co.strip().lower()
            view_df = view_df[
                view_df["company_name"].str.lower().str.contains(q, na=False)
                | view_df["branches_hired"].str.lower().str.contains(q, na=False)
                | view_df["active_years"].str.lower().str.contains(q, na=False)
            ]
        st.dataframe(view_df, use_container_width=True, hide_index=True)

    with c2:
        selected_company = st.selectbox("Company Profile & Timeline", comp_df["company_name"].tolist(), index=0)
        co_sub = filtered_df[filtered_df["company_name"] == selected_company]
        co_yr = co_sub.groupby("academic_year").size().reset_index(name="hires")
        fig_co = px.bar(
            co_yr,
            x="academic_year",
            y="hires",
            text="hires",
            color_discrete_sequence=["#4F46E5"],
            labels={"hires": "Students Placed", "academic_year": "Academic Year"},
            title=f"{selected_company} – Year-wise Hires",
        )
        fig_co.update_traces(textposition="outside")
        _plot(fig_co, dark_mode, f"Annual recruitment count for {selected_company}.")

        co_br = co_sub["branch"].fillna("Unknown").value_counts().reset_index()
        co_br.columns = ["Branch", "Hires"]
        if not co_br.empty:
            fig_cb = px.pie(co_br, names="Branch", values="Hires", hole=0.45, color_discrete_sequence=PALETTE, title=f"{selected_company} – Department Mix")
            _plot(fig_cb, dark_mode, f"Department distribution of offers from {selected_company}.")


def render_placement_trends(filtered_df: pd.DataFrame, dark_mode: bool) -> None:
    _page_header("Placement Trends", "Observed dataset trends separated from exploratory simulations.")
    st.subheader("Observed Dataset Trends")
    for ins in generate_auto_insights(filtered_df):
        st.markdown(f'<div class="pt-insight">{html.escape(ins)}</div>', unsafe_allow_html=True)

    st.subheader("Exploratory Baselines and Hypothetical Simulations")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="pt-surface"><strong>What-If Recruiter Simulator</strong><br/><span style="font-size:0.82rem;color:var(--text-muted);">Hypothetical simulation only — not actual placement outcomes.</span></div>', unsafe_allow_html=True)
        extra_co = st.slider("Additional Recruiting Companies", 0, 50, 5)
        avg_hires = st.slider("Average Hires per New Company", 1, 25, 4)
        sim = what_if_simulation(filtered_df, extra_co, avg_hires)
        m1, m2, m3 = st.columns(3)
        m1.metric("Baseline Records", sim["base_records"])
        m2.metric("Simulated Records", sim["simulated_records"], f"+{sim['added_records']}")
        m3.metric("Simulated Lift", f"+{sim['pct_lift']}%")

    with c2:
        st.markdown('<div class="pt-surface"><strong>Exploratory Trend Baseline</strong><br/><span style="font-size:0.82rem;color:var(--text-muted);">Linear baseline on completed cycles (2022–23 to 2024–25).</span></div>', unsafe_allow_html=True)
        fc = exploratory_forecast(filtered_df)
        if not fc["available"]:
            st.warning(fc["reason"])
        else:
            fc_df = pd.DataFrame({"Academic Year": fc["historical_years"], "Actual Records": fc["historical_counts"], "Linear Baseline": fc["fitted_counts"]})
            fig = px.line(
                fc_df,
                x="Academic Year",
                y=["Actual Records", "Linear Baseline"],
                markers=True,
                color_discrete_sequence=["#4F46E5", "#64748B"],
                labels={"value": "Records", "variable": "Series"},
                title=f"Completed-Year Baseline (MAE: {fc['mae']})",
            )
            _plot(fig, dark_mode, fc["limitation"])
            st.info(f"**Next Completed-Cycle Estimate:** `{fc['estimated_next_completed']}` records.")


def render_ai_assistant(
    selected_years: list[str],
    selected_branches: list[str],
    selected_companies: list[str],
    dark_mode: bool,
) -> None:
    top_l, top_r = st.columns([4, 1])
    with top_l:
        _page_header("AI Placement Analyst", "Ask natural-language questions grounded in verified placement records. No personal data is exposed.")
    with top_r:
        st.button("Clear Chat", use_container_width=True, key="clear_chat_btn", on_click=_request_clear_chat)

    if st.session_state.get("confirm_clear_chat"):
        st.warning("Clear the current conversation history?")
        y_col, n_col, _ = st.columns([1, 1, 4])
        y_col.button("Confirm Clear", type="primary", use_container_width=True, key="confirm_clear_yes", on_click=_confirm_clear_chat)
        n_col.button("Cancel", use_container_width=True, key="confirm_clear_no", on_click=_cancel_clear_chat)

    ui_year = selected_years[0] if len(selected_years) == 1 and selected_years[0] != "ALL" else "ALL"
    ui_branch = selected_branches[0] if len(selected_branches) == 1 and selected_branches[0] != "ALL" else "ALL"
    ui_company = selected_companies[0] if len(selected_companies) == 1 and selected_companies[0] != "ALL" else "ALL"

    # Suggested questions: 4 initially + Show more toggle
    show_all = st.session_state.get("show_all_prompts", False)
    visible_prompts = SUGGESTED_QUESTIONS if show_all else SUGGESTED_QUESTIONS[:4]
    st.markdown("**Suggested Questions**")
    q_cols = st.columns(2)
    for idx, (cat, prompt) in enumerate(visible_prompts):
        q_cols[idx % 2].button(f"[{cat}] {prompt}", key=f"ex_{idx}", use_container_width=True, on_click=_set_ai_prompt, args=(prompt,))
    st.button("Show fewer" if show_all else "Show more questions", key="toggle_prompts_btn", on_click=_toggle_more_prompts)

    # Scrollable chat history container
    chat_box = st.container(height=360, border=True)
    with chat_box:
        if not st.session_state["chat_history"]:
            st.caption("Ask a question below or pick a suggested prompt. Answers are grounded in verified dataset records and Pandas calculations.")
        for turn in st.session_state["chat_history"]:
            if turn["role"] == "user":
                st.markdown(f'<div class="chat-user"><strong>You</strong><br/>{html.escape(turn["content"])}</div>', unsafe_allow_html=True)
            else:
                src = turn.get("citation", "Source: processed_placements.csv + ChromaDB")
                st.markdown(
                    f'<div class="chat-ai"><strong>PlaceTrends Analyst</strong><br/>{html.escape(turn["content"])}'
                    f'<div><span class="pt-citation">{html.escape(src)}</span></div></div>',
                    unsafe_allow_html=True,
                )

    last_res = st.session_state.get("last_result")
    if last_res:
        if last_res.get("status") == "llm_error":
            st.error(last_res["answer"])
            if st.session_state.get("last_query_sent"):
                st.button("Retry Last Query", type="primary", key="retry_ai_btn", on_click=_set_ai_prompt, args=(st.session_state["last_query_sent"],))

        with st.expander("Copyable Response Text", expanded=False):
            st.code(last_res["answer"], language="markdown")

        stats = last_res.get("retrieved", {}).get("stats", {})
        if stats.get("total_placements", 0) > 0 and stats.get("top_10_recruiters"):
            top_df = pd.DataFrame({"Company": list(stats["top_10_recruiters"].keys()), "Placements": list(stats["top_10_recruiters"].values())})
            c1, c2 = st.columns([1, 1.2])
            with c1:
                st.dataframe(top_df, use_container_width=True, hide_index=True)
            with c2:
                fig_ai = px.bar(top_df.head(6), x="Placements", y="Company", orientation="h", color_discrete_sequence=["#4F46E5"], title="Top Recruiters in Query Scope")
                fig_ai.update_layout(yaxis={"categoryorder": "total ascending"})
                _plot(fig_ai, dark_mode, "Top companies matching the active query.", height=270)

        evidence = last_res.get("retrieved", {}).get("results", [])
        if evidence:
            with st.expander("Retrieved Dataset Evidence", expanded=False):
                for i, ev in enumerate(evidence, start=1):
                    st.markdown(f"**Evidence {i}** · Similarity `{ev['score']}` · `{ev['chunk_id']}`")
                    st.code(ev["document"], language="text")

        f_cols = st.columns(len(FOLLOWUP_SUGGESTIONS))
        for idx, fp in enumerate(FOLLOWUP_SUGGESTIONS):
            f_cols[idx].button(fp, key=f"fu_{idx}", use_container_width=True, on_click=_set_ai_prompt, args=(fp,))

    user_msg = st.chat_input("Ask PlaceTrends a 4-year placement question...")
    active_query = user_msg or st.session_state.get("pending_ai_prompt", "")
    if active_query:
        st.session_state["pending_ai_prompt"] = ""
        st.session_state["last_query_sent"] = active_query
        with st.spinner("Waking up retrieval & analysing placement records..."):
            from generate import generate_insights

            res = generate_insights(
                query=active_query,
                ui_year=ui_year,
                ui_branch=ui_branch,
                ui_company=ui_company,
                chat_history=st.session_state["chat_history"],
            )
            ev_ids = [r["chunk_id"] for r in res.get("retrieved", {}).get("results", [])[:2]]
            citation = f"Source: processed_placements.csv · {', '.join(ev_ids)}" if ev_ids else "Source: processed_placements.csv"
            st.session_state["last_result"] = res
            st.session_state["chat_history"].append({"role": "user", "content": active_query})
            st.session_state["chat_history"].append({"role": "assistant", "content": res["answer"], "citation": citation})
            st.rerun()


def render_records_and_reports(filtered_df: pd.DataFrame, full_df: pd.DataFrame, kpis: dict) -> None:
    _page_header("Records & Reports", "Searchable placement records, downloadable reports, and data quality metrics.")
    tab1, tab2, tab3 = st.tabs(["Placement Records", "Reports & Exports", "Data Quality & Trust"])

    with tab1:
        c_opt1, c_opt2 = st.columns([1.2, 1])
        show_names = c_opt1.checkbox("Show student names (hidden by default for privacy)", value=False)
        sort_col = c_opt2.selectbox("Sort by", ["academic_year", "branch", "company_name", "page_number"], index=0)

        cols = ["academic_year", "branch", "company_name", "source_file", "page_number"]
        if show_names:
            cols = ["academic_year", "student_name", "branch", "company_name", "source_file", "page_number"]

        view = filtered_df[cols].sort_values(sort_col, na_position="last").copy()
        page_size = 25
        total_pages = max(1, math.ceil(len(view) / page_size))
        page_num = st.number_input("Page", min_value=1, max_value=total_pages, value=1, step=1)
        start = (page_num - 1) * page_size
        st.caption(f"Showing rows {start + 1}–{min(start + page_size, len(view))} of {len(view)} (Page {page_num}/{total_pages})")
        st.dataframe(view.iloc[start : start + page_size], use_container_width=True, hide_index=True)

        st.download_button("Download Filtered Records (CSV)", data=view.to_csv(index=False).encode("utf-8-sig"), file_name="placetrends_filtered.csv", mime="text/csv")

    with tab2:
        yoy = year_over_year_growth(filtered_df)
        dept = department_analytics(filtered_df)
        comp = company_intelligence(filtered_df)
        insights = generate_auto_insights(filtered_df)
        last_res = st.session_state.get("last_result")
        ai_ans = last_res["answer"] if last_res else None
        report_md = build_markdown_report(kpis, yoy, dept, comp, insights, ai_ans)
        report_html = build_html_print_report(kpis, yoy, dept, comp, insights)

        dl1, dl2 = st.columns(2)
        dl1.download_button("Download 4-Year Report (.md)", data=report_md.encode("utf-8"), file_name="placetrends_4year_report.md", mime="text/markdown", type="primary", use_container_width=True)
        dl2.download_button("Download Print / PDF-Ready Report (.html)", data=report_html.encode("utf-8"), file_name="placetrends_print_report.html", mime="text/html", use_container_width=True)
        with st.expander("Preview Report", expanded=True):
            st.markdown(report_md)

    with tab3:
        dq = data_quality_summary(full_df, BASE_DIR / "data" / "processed" / "extraction_checkpoint.json")
        d1, d2, d3, d4 = st.columns(4)
        render_kpi_card(d1, "records", "#4F46E5", "Source PDFs", dq["source_pdfs"], "2022–23 to 2025–26")
        render_kpi_card(d2, "layers", "#2563EB", "Pages Processed", dq["pages_processed"], "100% page coverage")
        render_kpi_card(d3, "building", "#64748B", "Raw Extracted Rows", dq["raw_extracted_rows"], "Before deduplication")
        render_kpi_card(d4, "award", "#10B981", "Valid Cleaned Rows", dq["valid_cleaned_rows"], f"{dq['extraction_errors']} extraction errors")
        st.write(f"- **Missing Branch Values:** `{dq['missing_branch_rows']}`  \n- **Missing Company Values:** `{dq['missing_company_rows']}`")


def main() -> None:
    df = load_dataset()

    defaults = {
        "nav_section": "Overview",
        "dark_mode": False,
        "top_year_pick": "ALL",
        "query_text": "",
        "pending_ai_prompt": "",
        "last_query_sent": "",
        "show_all_prompts": False,
        "confirm_clear_chat": False,
        "chat_history": [],
        "last_result": None,
        "f_years": ["ALL"],
        "f_branches": ["ALL"],
        "f_companies": ["ALL"],
        "f_search": "",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

    st.markdown(get_theme_css(st.session_state["dark_mode"]), unsafe_allow_html=True)

    with st.sidebar:
        st.markdown(
            f'<div style="display:flex;align-items:center;gap:10px;padding:2px 2px 10px 2px;">'
            f'<span style="display:inline-flex;align-items:center;justify-content:center;width:32px;height:32px;border-radius:8px;background:#4F46E5;color:#FFFFFF;">{LUCIDE_ICONS["logo"]}</span>'
            f'<div><div style="font-size:1.05rem;font-weight:700;color:#FFFFFF;line-height:1.15;">PlaceTrends</div>'
            f'<div style="font-size:0.70rem;color:#94A3B8;font-weight:500;">Enterprise Analytics</div></div></div>',
            unsafe_allow_html=True,
        )

        nav = st.session_state["nav_section"]
        idx_counter = 0
        for group_name, sections in NAV_GROUPS:
            st.markdown(f'<div class="pt-nav-group">{html.escape(group_name)}</div>', unsafe_allow_html=True)
            for sec in sections:
                st.button(
                    sec,
                    key=f"side_nav_{idx_counter}",
                    type="primary" if nav == sec else "secondary",
                    use_container_width=True,
                    on_click=_navigate_to,
                    args=(sec,),
                )
                idx_counter += 1

        st.divider()
        sel_years = st.session_state["f_years"]
        sel_branches = st.session_state["f_branches"]
        sel_companies = st.session_state["f_companies"]
        active_cnt = sum(1 for grp in (sel_years, sel_branches, sel_companies) if grp and "ALL" not in grp)
        if st.session_state["f_search"].strip():
            active_cnt += 1

        st.markdown(f'<div class="pt-nav-group">Global Filters ({active_cnt} active)</div>', unsafe_allow_html=True)
        years_opts = ["ALL"] + sorted(df["academic_year"].dropna().unique().tolist())
        branch_opts = ["ALL"] + sorted(df["branch"].fillna("Unknown").unique().tolist())
        comp_opts = ["ALL"] + sorted(df["company_name"].fillna("Unknown").unique().tolist())

        sel_years = st.multiselect("Academic Year", years_opts, key="f_years")
        sel_branches = st.multiselect("Department / Branch", branch_opts, key="f_branches")
        sel_companies = st.multiselect("Recruiting Company", comp_opts, key="f_companies")
        st.button("Reset All Filters", use_container_width=True, key="clear_filters_btn", on_click=_clear_filters)

        st.divider()
        st.caption("Placement Officer · MIT Mysore")
        st.caption("PlaceTrends v5.0")

    dark_mode = render_topbar(df, nav)
    if dark_mode != st.session_state.get("_applied_dark", dark_mode):
        st.session_state["_applied_dark"] = dark_mode
        st.rerun()

    search_txt = st.session_state.get("f_search", "")
    filtered_df = apply_filters(df, sel_years, sel_branches, sel_companies, search_txt)

    search_chip = f'<span class="pt-chip">Search: {html.escape(search_txt.strip())}</span>' if search_txt.strip() else ""
    st.markdown(
        f'<div class="pt-filter-row">'
        f'<div>'
        f'<span class="pt-chip">Years: {html.escape(", ".join(sel_years) or "ALL")}</span>'
        f'<span class="pt-chip">Branches: {html.escape(", ".join(sel_branches) or "ALL")}</span>'
        f'<span class="pt-chip">Companies: {html.escape(", ".join(sel_companies) or "ALL")}</span>'
        f'{search_chip}'
        f'</div>'
        f'<span class="pt-match-badge">Matching: {len(filtered_df):,} / {len(df):,}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )

    if filtered_df.empty and nav != "AI Placement Analyst":
        st.warning("No placement records match the selected filters.")
        for note in diagnose_empty_filter(df, sel_years, sel_branches, sel_companies):
            st.write(f"- {note}")
        st.button("Reset Filters", type="primary", key="empty_reset_btn", on_click=_clear_filters)
        return

    kpis = compute_kpis(filtered_df, df)

    if nav == "Overview":
        render_overview(filtered_df, df, kpis, dark_mode)
    elif nav == "4-Year Insights":
        render_four_year_insights(filtered_df, dark_mode)
    elif nav == "Year-wise Analytics":
        render_year_analytics(filtered_df, dark_mode)
    elif nav == "Department Intelligence":
        render_department_insights(filtered_df, dark_mode)
    elif nav == "Company Intelligence":
        render_company_intelligence(filtered_df, dark_mode)
    elif nav == "Placement Trends":
        render_placement_trends(filtered_df, dark_mode)
    elif nav == "AI Placement Analyst":
        render_ai_assistant(sel_years, sel_branches, sel_companies, dark_mode)
    elif nav == "Records & Reports":
        render_records_and_reports(filtered_df, df, kpis)

    st.divider()
    st.caption(
        "PlaceTrends – Enterprise Placement Intelligence Platform. "
        "Insights are generated exclusively from the supplied college placement dataset."
    )


if __name__ == "__main__":
    main()
