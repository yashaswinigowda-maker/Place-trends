"""PlaceTrends – 4-Year Enterprise AI Placement Intelligence Platform."""

from __future__ import annotations

import math
import sys
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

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
from ui_theme import HERO_AI_SVG, LUCIDE_ICONS, get_theme_css, render_kpi_card  # noqa: E402

st.set_page_config(
    page_title="PlaceTrends – 4-Year Enterprise Placement Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAV_SECTIONS = [
    "Overview",
    "4-Year Insights",
    "Year-wise Analytics",
    "Department Intelligence",
    "Company Intelligence",
    "Placement Trends",
    "AI Placement Analyst",
    "Records & Reports",
]

NAV_MENU_LABELS = {
    "Overview": "⊞  Overview",
    "4-Year Insights": "📊  4-Year Insights",
    "Year-wise Analytics": "📈  Year-wise Analytics",
    "Department Intelligence": "🎓  Department Intelligence",
    "Company Intelligence": "🏢  Company Intelligence",
    "Placement Trends": "⚡  Placement Trends",
    "AI Placement Analyst": "🧠  AI Placement Analyst",
    "Records & Reports": "📁  Records & Reports",
}

EXAMPLE_PROMPTS = [
    "Compare placements across all four years.",
    "Which year recorded the highest placements?",
    "Which department improved the most?",
    "Which department has a declining trend?",
    "Which companies recruited continuously for four years?",
    "Which companies are new in 2025–26?",
    "Compare CSE, ECE and MBA placements.",
    "Give me a complete four-year placement summary.",
    "Identify important recruitment trends.",
    "Generate a department-wise comparison.",
]

FOLLOWUP_SUGGESTIONS = [
    "Show the top 10 recruiting companies in 2024–25.",
    "How did ECE perform compared to CSE in 2025–26?",
    "Which branches did IBM recruit from?",
]

PALETTE = ["#7655FF", "#35D5E8", "#A17BFF", "#F2B84B", "#10B981", "#EC4899"]


@st.cache_data(show_spinner=False)
def load_dataset() -> pd.DataFrame:
    return pd.read_csv(BASE_DIR / "data" / "processed" / "processed_placements.csv")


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
    st.toast("All filters reset to ALL.", icon="🧹")


def _on_top_year_change() -> None:
    val = st.session_state.get("top_year_pick", "ALL")
    st.session_state["f_years"] = ["ALL"] if val == "ALL" else [val]


def _set_ai_prompt(prompt: str) -> None:
    st.session_state["pending_ai_prompt"] = prompt


def _clear_chat() -> None:
    st.session_state["chat_history"] = []
    st.session_state["last_result"] = None
    st.session_state["pending_ai_prompt"] = ""
    st.toast("Conversation cleared.", icon="🗑️")


def _style_fig(fig: go.Figure, dark_mode: bool, height: int = 320) -> go.Figure:
    template = "plotly_dark" if dark_mode else "plotly_white"
    text_color = "#E6E8F0" if dark_mode else "#0B1020"
    grid_color = "rgba(163, 170, 192, 0.14)"
    fig.update_layout(
        template=template,
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color=text_color, size=12),
        title_font=dict(family="Plus Jakarta Sans, sans-serif", size=15, color=text_color),
        margin=dict(l=12, r=12, t=42, b=12),
        hovermode="x unified",
        xaxis=dict(gridcolor=grid_color, zeroline=False),
        yaxis=dict(gridcolor=grid_color, zeroline=False),
    )
    return fig


def _plot(fig: go.Figure, dark_mode: bool, height: int = 320) -> None:
    st.plotly_chart(_style_fig(fig, dark_mode, height=height), use_container_width=True, config={"displayModeBar": False})


def render_topbar(df: pd.DataFrame, nav: str) -> bool:
    c1, c2, c3, c4, c5, c6 = st.columns([2.4, 2.0, 1.25, 0.75, 1.0, 0.75], gap="small")
    with c1:
        st.markdown(
            f'<div class="pt-topbar">'
            f'<div style="font-size:0.74rem;opacity:0.75;font-weight:600;">PlaceTrends &nbsp;/&nbsp; {nav}</div>'
            f'<div style="font-family:\'Plus Jakarta Sans\',sans-serif;font-size:1.02rem;font-weight:800;">4-Year Placement Intelligence</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with c2:
        st.text_input("Global Search", key="f_search", placeholder="Search student, company, branch, PDF...", label_visibility="collapsed")
    with c3:
        yr_opts = ["ALL"] + sorted(df["academic_year"].dropna().unique().tolist())
        st.selectbox("Year", yr_opts, key="top_year_pick", on_change=_on_top_year_change, label_visibility="collapsed")
    with c4:
        with st.popover("🔔", use_container_width=True):
            st.markdown("**Dataset Verification**")
            st.write(f"- `{len(df):,}` verified records")
            st.write("- `4` PDFs (`39` pages) · `0` errors")
            st.write("- `2025–26` cycle is in progress")
    with c5:
        dark_mode = st.toggle("🌙 Dark", key="dark_mode")
    with c6:
        with st.popover("👤", use_container_width=True):
            st.markdown("**Placement Officer**")
            st.caption("MIT Mysore · Enterprise View")
            st.caption("Render Free-Tier Ready")
    return dark_mode


def render_overview(filtered_df: pd.DataFrame, full_df: pd.DataFrame, kpis: dict, dark_mode: bool) -> None:
    # 1. Cinematic VibeFinder-inspired Hero (Text Left + AI/Data SVG Right)
    h_left, h_right = st.columns([1.35, 1])
    with h_left:
        st.markdown(
            '<div class="pt-hero" style="margin-bottom:0.65rem;">'
            '<div class="pt-badge">4-YEAR ENTERPRISE PLACEMENT INTELLIGENCE · VERIFIED PDFs</div>'
            '<h1 style="font-size:2.05rem;font-weight:800;line-height:1.15;margin:0 0 0.45rem 0;color:#FFFFFF;">'
            'Four Years of Data.<br/>One Clear Placement Vision.'
            '</h1>'
            '<p style="font-size:0.94rem;color:#E6E8F0;margin:0;">'
            'Explore institutional placement performance, discover department trends, and understand company recruitment '
            'patterns across 2022–23 to 2025–26 through verified placement intelligence.'
            '</p></div>',
            unsafe_allow_html=True,
        )
        b1, b2 = st.columns(2)
        b1.button("Explore 4-Year Insights →", type="primary", use_container_width=True, key="ov_4yr", on_click=_navigate_to, args=("4-Year Insights",))
        b2.button("Ask AI Placement Analyst ✨", use_container_width=True, key="ov_ai", on_click=_navigate_to, args=("AI Placement Analyst",))
    with h_right:
        st.markdown(f'<div class="pt-glass-card" style="padding:0.75rem;margin-bottom:0.5rem;">{HERO_AI_SVG}</div>', unsafe_allow_html=True)

    # 2. Four Clickable Academic-Year Cards
    st.markdown("#### Academic Year Snapshot (Click a Year for Detailed Analytics)")
    yoy_full = year_over_year_growth(full_df)
    yr_cols = st.columns(4)
    for idx, yr in enumerate(ALL_YEARS):
        row = yoy_full[yoy_full["academic_year"] == yr]
        sub_yr = full_df[full_df["academic_year"] == yr]
        rec_cnt = int(row["records"].iloc[0]) if not row.empty else 0
        stu_cnt = int(row["unique_students"].iloc[0]) if not row.empty else 0
        co_cnt = int(row["unique_companies"].iloc[0]) if not row.empty else 0
        dept_cnt = int(sub_yr["branch"].dropna().nunique())
        pct_chg = row["pct_change"].iloc[0] if not row.empty else None
        badge = "In Progress" if yr == "2025–26" else (f"{pct_chg:+.1f}% YoY" if pd.notna(pct_chg) else "Baseline")
        accent = "#35D5E8" if yr == "2025–26" else "#7655FF"
        render_kpi_card(
            yr_cols[idx],
            "calendar",
            accent,
            f"AY {yr}",
            f"{rec_cnt:,}",
            f"{stu_cnt} students · {co_cnt} cos · {dept_cnt} depts ({badge})",
        )
        yr_cols[idx].button(f"Inspect {yr}", key=f"open_yr_{yr}", use_container_width=True, on_click=_open_year_insights, args=(yr,))

    st.write("")
    # 3. Core KPI Cards with Sparklines
    yoy = year_over_year_growth(filtered_df)
    rec_spark = yoy["records"].tolist() if len(yoy) >= 2 else None
    comp_spark = yoy["unique_companies"].tolist() if len(yoy) >= 2 else None
    k1, k2, k3, k4 = st.columns(4)
    render_kpi_card(k1, "records", "#7655FF", "Placement Records", f"{kpis['total_records']:,}", f"{kpis['unique_students']:,} unique students", rec_spark)
    render_kpi_card(k2, "building", "#35D5E8", "Recruiting Companies", f"{kpis['unique_companies']:,}", f"{len(kpis['continuous_recruiters'])} continuous (4/4)", comp_spark)
    render_kpi_card(k3, "layers", "#A17BFF", "Departments Covered", kpis["branches_count"], f"{len(kpis['new_recruiters_2025_26'])} new in 2025–26")
    render_kpi_card(k4, "award", "#F2B84B", "Package Data", "N/A", "CTC not in source PDFs")

    # 4. Quick Analytics Navigation Cards
    st.markdown("#### Quick Analytics")
    qa = [
        ("Year-wise Analytics", "Year-wise Analytics", "Multi-year growth & YoY deltas"),
        ("Department Comparison", "Department Intelligence", "Rankings & branch trajectories"),
        ("Company Recruitment", "Company Intelligence", "Continuous, new & stopped recruiters"),
        ("Placement Trends", "Placement Trends", "Observed changes & baselines"),
        ("AI Insights", "AI Placement Analyst", "Ask natural-language questions"),
        ("Detailed Reports", "Records & Reports", "CSV, Markdown & Print/PDF exports"),
    ]
    q_cols = st.columns(6)
    for idx, (title, target, desc) in enumerate(qa):
        q_cols[idx].button(f"{title}\n\n{desc}", key=f"qa_{idx}", use_container_width=True, on_click=_navigate_to, args=(target,))


def render_four_year_insights(filtered_df: pd.DataFrame, dark_mode: bool) -> None:
    st.header("4-Year Placement Insights (2022–23 to 2025–26)")
    st.caption("Compare any 2, 3, or 4 academic years. Note: 2025–26 is currently in progress.")

    fy = four_year_overview_metrics(filtered_df)
    r1 = st.columns(4)
    render_kpi_card(r1[0], "records", "#7655FF", "Total Placement Records", f"{fy['total_records']:,}", "Across selected scope")
    render_kpi_card(r1[1], "award", "#35D5E8", "Total Unique Students", f"{fy['unique_students']:,}", "Distinct student-year pairs")
    render_kpi_card(r1[2], "building", "#A17BFF", "Recruiting Companies", f"{fy['total_companies']:,}", "Distinct employers")
    render_kpi_card(r1[3], "calendar", "#F2B84B", "Best Completed Year", fy["best_completed_year"], f"{fy['best_completed_count']:,} records")

    st.write("")
    r2 = st.columns(3)
    render_kpi_card(r2[0], "layers", "#10B981", "Highest Growth Dept", fy["highest_growth_dept"], f"{fy['highest_growth_diff']:+d} (2022–23 → 2024–25)")
    render_kpi_card(r2[1], "sparkles", "#7655FF", "Continuous Recruiters", len(fy["continuous_recruiters"]), "Active all 4 academic years")
    render_kpi_card(r2[2], "building", "#35D5E8", "New Recruiters (2025–26)", len(fy["new_recruiters_2025_26"]), f"{len(fy['stopped_recruiters'])} absent in 2024–26")

    available_yrs = sorted(filtered_df["academic_year"].dropna().unique().tolist())
    sel_compare = st.multiselect("Select 2, 3, or 4 academic years to compare", available_yrs, default=available_yrs)
    cmp_df = filtered_df[filtered_df["academic_year"].isin(sel_compare)] if sel_compare else filtered_df

    yoy = year_over_year_growth(cmp_df)
    g1, g2 = st.columns(2)
    with g1:
        if not yoy.empty:
            fig_line = px.line(yoy, x="academic_year", y=["records", "unique_students"], markers=True, color_discrete_sequence=["#7655FF", "#35D5E8"], title="Placement Records vs. Unique Students")
            _plot(fig_line, dark_mode)
    with g2:
        if not yoy.empty:
            fig_co = px.bar(yoy, x="academic_year", y="unique_companies", text="unique_companies", color_discrete_sequence=["#F2B84B"], title="Recruiting Companies by Academic Year")
            fig_co.update_traces(textposition="outside")
            _plot(fig_co, dark_mode)

    st.subheader("Department Improvement & Decline Matrix")
    dept_mat = department_four_year_matrix(cmp_df)
    if not dept_mat.empty:
        st.dataframe(dept_mat, use_container_width=True, hide_index=True)

    st.subheader("Company Continuity Summary")
    b1, b2, b3 = st.columns(3)
    b1.info(f"**Continuous (4/4 Years, {len(fy['continuous_recruiters'])}):** {', '.join(fy['continuous_recruiters']) or 'None'}")
    b2.success(f"**New in 2025–26 ({len(fy['new_recruiters_2025_26'])}):** {', '.join(fy['new_recruiters_2025_26'][:15]) or 'None'}")
    b3.warning(f"**Absent in 2024–26 ({len(fy['stopped_recruiters'])}):** {', '.join(fy['stopped_recruiters'][:15]) or 'None'}")


def render_year_analytics(filtered_df: pd.DataFrame, dark_mode: bool) -> None:
    st.header("Year-wise Analytics")
    yoy = year_over_year_growth(filtered_df)
    comp = company_intelligence(filtered_df)
    dept = department_analytics(filtered_df)

    c1, c2 = st.columns(2)
    with c1:
        fig = px.area(yoy, x="academic_year", y="records", markers=True, text="records", color_discrete_sequence=["#7655FF"], title="Annual Placement Records Trajectory")
        fig.update_traces(textposition="top center")
        _plot(fig, dark_mode)
    with c2:
        if not comp.empty:
            fig_t = px.bar(comp.head(10), x="recruitment_count", y="company_name", orientation="h", color_discrete_sequence=["#35D5E8"], title="Top 10 Recruiting Companies")
            fig_t.update_layout(yaxis={"categoryorder": "total ascending"})
            _plot(fig_t, dark_mode)

    if not dept.empty:
        fig_d = px.pie(dept.head(8), names="branch", values="records", hole=0.52, color_discrete_sequence=PALETTE, title="Department Share Across Selected Scope")
        _plot(fig_d, dark_mode)

    st.subheader("Year-over-Year Growth Table")
    st.dataframe(yoy, use_container_width=True, hide_index=True)
    st.info("**Data Transparency:** Source PDFs do not include CTC/salary values or total eligible-student denominators, so salary and placement-percentage metrics are not fabricated.")


def render_department_insights(filtered_df: pd.DataFrame, dark_mode: bool) -> None:
    st.header("Department Intelligence")
    dept_df = department_analytics(filtered_df)
    if dept_df.empty:
        st.warning("No department records match the current filters.")
        return

    focus_dept = st.selectbox("Inspect Department Profile", dept_df["branch"].tolist(), index=0)
    f_sub = filtered_df[filtered_df["branch"].fillna("Unknown") == focus_dept]
    f_row = dept_df[dept_df["branch"] == focus_dept].iloc[0]

    d1, d2, d3, d4 = st.columns(4)
    render_kpi_card(d1, "records", "#7655FF", f"{focus_dept} Records", f"{f_row['records']:,}", f"{f_row['share_pct']}% of filtered total")
    render_kpi_card(d2, "award", "#35D5E8", "Unique Students", f"{f_row['unique_students']:,}", "Distinct students in branch")
    render_kpi_card(d3, "building", "#A17BFF", "Recruiting Companies", f"{f_row['unique_companies']:,}", "Companies hiring from branch")
    render_kpi_card(d4, "sparkles", "#F2B84B", "Placement %", "N/A", "No eligible denominator in PDFs")

    st.write("")
    c1, c2 = st.columns(2)
    with c1:
        yr_br = f_sub.groupby("academic_year").size().reset_index(name="records")
        fig_yb = px.bar(yr_br, x="academic_year", y="records", text="records", color_discrete_sequence=["#7655FF"], title=f"{focus_dept} – Year-wise Performance")
        fig_yb.update_traces(textposition="outside")
        _plot(fig_yb, dark_mode)
    with c2:
        top_co = f_sub["company_name"].dropna().value_counts().head(8).reset_index()
        top_co.columns = ["Company", "Hires"]
        if not top_co.empty:
            fig_tc = px.bar(top_co, x="Hires", y="Company", orientation="h", color_discrete_sequence=["#35D5E8"], title=f"{focus_dept} – Top Recruiting Companies")
            fig_tc.update_layout(yaxis={"categoryorder": "total ascending"})
            _plot(fig_tc, dark_mode)

    all_depts = dept_df["branch"].tolist()
    default_cmp = [d for d in ["CSE", "ECE", "ISE", "MECH", "MBA"] if d in all_depts][:4]
    selected = st.multiselect("Compare departments across academic years", all_depts, default=default_cmp)
    if selected:
        sub = filtered_df.copy()
        sub["branch_label"] = sub["branch"].fillna("Unknown")
        sub = sub[sub["branch_label"].isin(selected)]
        trend = sub.groupby(["academic_year", "branch_label"]).size().reset_index(name="records")
        fig_cmp = px.line(trend, x="academic_year", y="records", color="branch_label", markers=True, color_discrete_sequence=PALETTE, title="Department Year-wise Comparison")
        _plot(fig_cmp, dark_mode)

    st.dataframe(dept_df, use_container_width=True, hide_index=True)


def render_company_intelligence(filtered_df: pd.DataFrame, dark_mode: bool) -> None:
    st.header("Company Recruitment Intelligence")
    comp_df = company_intelligence(filtered_df)
    if comp_df.empty:
        st.warning("Insufficient data for company intelligence.")
        return

    top4 = comp_df.head(4)
    cols = st.columns(len(top4))
    accents = ["#7655FF", "#35D5E8", "#A17BFF", "#F2B84B"]
    for idx, (_, row) in enumerate(top4.iterrows()):
        render_kpi_card(
            cols[idx],
            "building",
            accents[idx % len(accents)],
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
        fig_co = px.bar(co_yr, x="academic_year", y="hires", text="hires", color_discrete_sequence=["#7655FF"], title=f"{selected_company} – Year-wise Hires")
        fig_co.update_traces(textposition="outside")
        _plot(fig_co, dark_mode)

        co_br = co_sub["branch"].fillna("Unknown").value_counts().reset_index()
        co_br.columns = ["Branch", "Hires"]
        if not co_br.empty:
            fig_cb = px.pie(co_br, names="Branch", values="Hires", hole=0.45, color_discrete_sequence=PALETTE, title=f"{selected_company} – Department Mix")
            _plot(fig_cb, dark_mode)


def render_placement_trends(filtered_df: pd.DataFrame, dark_mode: bool) -> None:
    st.header("Placement Trend Analysis")
    st.subheader("Observed Dataset Trends (Calculated Directly from Verified Records)")
    for ins in generate_auto_insights(filtered_df):
        st.markdown(f'<div class="pt-insight">✓ {ins}</div>', unsafe_allow_html=True)

    st.subheader("Exploratory Baselines & Hypothetical Simulations (Clearly Labeled)")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="pt-glass-card"><h3 style="margin:0;">🧪 What-If Recruiter Simulator</h3><p style="margin:0.25rem 0 0 0;opacity:0.8;">Hypothetical simulation only — not actual placement outcomes.</p></div>', unsafe_allow_html=True)
        extra_co = st.slider("Additional Recruiting Companies", 0, 50, 5)
        avg_hires = st.slider("Average Hires per New Company", 1, 25, 4)
        sim = what_if_simulation(filtered_df, extra_co, avg_hires)
        m1, m2, m3 = st.columns(3)
        m1.metric("Baseline Records", sim["base_records"])
        m2.metric("Simulated Records", sim["simulated_records"], f"+{sim['added_records']}")
        m3.metric("Simulated Lift", f"+{sim['pct_lift']}%")

    with c2:
        st.markdown('<div class="pt-glass-card"><h3 style="margin:0;">🔮 Exploratory Trend Baseline</h3><p style="margin:0.25rem 0 0 0;opacity:0.8;">Linear baseline on completed cycles (2022–23 to 2024–25).</p></div>', unsafe_allow_html=True)
        fc = exploratory_forecast(filtered_df)
        if not fc["available"]:
            st.warning(fc["reason"])
        else:
            fc_df = pd.DataFrame({"Academic Year": fc["historical_years"], "Actual Records": fc["historical_counts"], "Linear Baseline": fc["fitted_counts"]})
            fig = px.line(fc_df, x="Academic Year", y=["Actual Records", "Linear Baseline"], markers=True, color_discrete_sequence=["#7655FF", "#F2B84B"], title=f"Completed-Year Baseline (MAE: {fc['mae']})")
            _plot(fig, dark_mode)
            st.info(f"**Next Completed-Cycle Estimate:** `{fc['estimated_next_completed']}` records.  \n{fc['limitation']}")


def render_ai_assistant(
    selected_years: list[str],
    selected_branches: list[str],
    selected_companies: list[str],
    dark_mode: bool,
) -> None:
    top_l, top_r = st.columns([4, 1])
    with top_l:
        st.header("AI Four-Year Placement Analyst")
        st.caption("Grounded in ChromaDB + deterministic Pandas + Groq. Never fabricates figures.")
    with top_r:
        st.button("🗑️ Clear Chat", use_container_width=True, key="clear_chat_btn", on_click=_clear_chat)

    ui_year = selected_years[0] if len(selected_years) == 1 and selected_years[0] != "ALL" else "ALL"
    ui_branch = selected_branches[0] if len(selected_branches) == 1 and selected_branches[0] != "ALL" else "ALL"
    ui_company = selected_companies[0] if len(selected_companies) == 1 and selected_companies[0] != "ALL" else "ALL"

    if not st.session_state["chat_history"]:
        st.markdown(
            '<div class="pt-glass-card">'
            '<h3 style="margin:0 0 0.3rem 0;">✨ Ask Your 4-Year Placement Analyst</h3>'
            '<p style="margin:0;opacity:0.85;">Select a suggested prompt below or ask any question about 2022–23 to 2025–26 placement records.</p>'
            '</div>',
            unsafe_allow_html=True,
        )

    st.markdown("##### Suggested Questions")
    q_cols = st.columns(2)
    for idx, prompt in enumerate(EXAMPLE_PROMPTS):
        q_cols[idx % 2].button(prompt, key=f"ex_{idx}", use_container_width=True, on_click=_set_ai_prompt, args=(prompt,))

    for turn in st.session_state["chat_history"]:
        if turn["role"] == "user":
            st.markdown(f'<div class="chat-user"><strong>👤 You:</strong> {turn["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-ai"><strong>✨ PlaceTrends AI:</strong><br/>{turn["content"]}</div>', unsafe_allow_html=True)

    last_res = st.session_state.get("last_result")
    if last_res:
        with st.expander("📋 Copyable Response Text", expanded=False):
            st.code(last_res["answer"], language="markdown")

        stats = last_res.get("retrieved", {}).get("stats", {})
        if stats.get("total_placements", 0) > 0 and stats.get("top_10_recruiters"):
            top_df = pd.DataFrame({"Company": list(stats["top_10_recruiters"].keys()), "Placements": list(stats["top_10_recruiters"].values())})
            c1, c2 = st.columns([1, 1.2])
            with c1:
                st.dataframe(top_df, use_container_width=True, hide_index=True)
            with c2:
                fig_ai = px.bar(top_df.head(6), x="Placements", y="Company", orientation="h", color_discrete_sequence=["#7655FF"], title="Top Recruiters in Query Scope")
                fig_ai.update_layout(yaxis={"categoryorder": "total ascending"})
                _plot(fig_ai, dark_mode, height=290)

        evidence = last_res.get("retrieved", {}).get("results", [])
        if evidence:
            with st.expander("View Retrieved ChromaDB Evidence", expanded=False):
                for i, ev in enumerate(evidence, start=1):
                    st.markdown(f"**Evidence {i}** · Similarity `{ev['score']}` · `{ev['chunk_id']}`")
                    st.code(ev["document"], language="text")

        st.markdown("##### Follow-up Prompts")
        f_cols = st.columns(len(FOLLOWUP_SUGGESTIONS))
        for idx, fp in enumerate(FOLLOWUP_SUGGESTIONS):
            f_cols[idx].button(fp, key=f"fu_{idx}", use_container_width=True, on_click=_set_ai_prompt, args=(fp,))

    user_msg = st.chat_input("Ask PlaceTrends a 4-year placement question...")
    active_query = user_msg or st.session_state.get("pending_ai_prompt", "")
    if active_query:
        st.session_state["pending_ai_prompt"] = ""
        with st.spinner("Retrieving placement evidence and synthesizing insights..."):
            from generate import generate_insights

            res = generate_insights(
                query=active_query,
                ui_year=ui_year,
                ui_branch=ui_branch,
                ui_company=ui_company,
                chat_history=st.session_state["chat_history"],
            )
            st.session_state["last_result"] = res
            st.session_state["chat_history"].append({"role": "user", "content": active_query})
            st.session_state["chat_history"].append({"role": "assistant", "content": res["answer"]})
            st.rerun()


def render_records_and_reports(filtered_df: pd.DataFrame, full_df: pd.DataFrame, kpis: dict) -> None:
    st.header("Records & Reports")
    tab1, tab2, tab3 = st.tabs(["📋 Placement Records", "📄 Reports & Exports", "🛡️ Data Quality & Trust"])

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

        st.download_button("⬇️ Download Filtered Records (CSV / Excel-compatible)", data=view.to_csv(index=False).encode("utf-8-sig"), file_name="placetrends_filtered.csv", mime="text/csv")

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
        dl1.download_button("⬇️ Download 4-Year Report (.md)", data=report_md.encode("utf-8"), file_name="placetrends_4year_report.md", mime="text/markdown", type="primary", use_container_width=True)
        dl2.download_button("🖨️ Download Print / PDF-Ready Report (.html)", data=report_html.encode("utf-8"), file_name="placetrends_print_report.html", mime="text/html", use_container_width=True)
        with st.expander("Preview Report", expanded=True):
            st.markdown(report_md)

    with tab3:
        dq = data_quality_summary(full_df, BASE_DIR / "data" / "processed" / "extraction_checkpoint.json")
        d1, d2, d3, d4 = st.columns(4)
        render_kpi_card(d1, "records", "#7655FF", "Source PDFs", dq["source_pdfs"], "2022–23 to 2025–26")
        render_kpi_card(d2, "layers", "#35D5E8", "Pages Processed", dq["pages_processed"], "100% page coverage")
        render_kpi_card(d3, "building", "#A17BFF", "Raw Extracted Rows", dq["raw_extracted_rows"], "Before deduplication")
        render_kpi_card(d4, "award", "#10B981", "Valid Cleaned Rows", dq["valid_cleaned_rows"], f"{dq['extraction_errors']} extraction errors")
        st.write(f"- **Missing Branch Values:** `{dq['missing_branch_rows']}`  \n- **Missing Company Values:** `{dq['missing_company_rows']}`")


def main() -> None:
    df = load_dataset()

    defaults = {
        "nav_section": "Overview",
        "dark_mode": True,
        "top_year_pick": "ALL",
        "query_text": "",
        "pending_ai_prompt": "",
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
            f'<div style="display:flex;align-items:center;gap:12px;padding:4px 2px 10px 2px;">'
            f'<span style="display:inline-flex;align-items:center;justify-content:center;width:36px;height:36px;border-radius:10px;background:linear-gradient(135deg,#7957FF,#32D5F0);color:#FFFFFF;">{LUCIDE_ICONS["logo"]}</span>'
            f'<div><div style="font-family:\'Plus Jakarta Sans\',sans-serif;font-size:1.22rem;font-weight:800;color:#FFFFFF;line-height:1.15;">PlaceTrends</div>'
            f'<div style="font-size:0.72rem;color:#A3AAC0;font-weight:500;">4-Year Enterprise Intelligence</div></div></div>',
            unsafe_allow_html=True,
        )
        st.markdown('<div style="height:1px;background:rgba(121,87,255,0.25);margin:4px 0 10px 0;"></div>', unsafe_allow_html=True)

        nav = st.session_state["nav_section"]
        for idx, sec in enumerate(NAV_SECTIONS):
            st.button(
                NAV_MENU_LABELS[sec],
                key=f"side_nav_{idx}",
                type="primary" if nav == sec else "secondary",
                use_container_width=True,
                on_click=_navigate_to,
                args=(sec,),
            )

        st.markdown('<div style="height:1px;background:rgba(121,87,255,0.22);margin:12px 0;"></div>', unsafe_allow_html=True)

        sel_years = st.session_state["f_years"]
        sel_branches = st.session_state["f_branches"]
        sel_companies = st.session_state["f_companies"]
        active_cnt = sum(1 for grp in (sel_years, sel_branches, sel_companies) if grp and "ALL" not in grp)
        if st.session_state["f_search"].strip():
            active_cnt += 1

        st.markdown(
            f'<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:8px;">'
            f'<span style="font-size:0.82rem;font-weight:700;text-transform:uppercase;letter-spacing:0.05em;color:#E6E8F0;">Global Filters</span>'
            f'<span style="font-size:0.72rem;font-weight:700;padding:2px 8px;border-radius:999px;background:rgba(121,87,255,0.28);color:#32D5F0;">{active_cnt} active</span>'
            f'</div>',
            unsafe_allow_html=True,
        )
        years_opts = ["ALL"] + sorted(df["academic_year"].dropna().unique().tolist())
        branch_opts = ["ALL"] + sorted(df["branch"].fillna("Unknown").unique().tolist())
        comp_opts = ["ALL"] + sorted(df["company_name"].fillna("Unknown").unique().tolist())

        sel_years = st.multiselect("Academic Year", years_opts, key="f_years")
        sel_branches = st.multiselect("Department / Branch", branch_opts, key="f_branches")
        sel_companies = st.multiselect("Recruiting Company", comp_opts, key="f_companies")
        st.button("Reset All Filters", use_container_width=True, key="clear_filters_btn", on_click=_clear_filters)

        st.markdown('<div style="height:1px;background:rgba(121,87,255,0.22);margin:12px 0;"></div>', unsafe_allow_html=True)
        st.markdown('<div style="font-size:0.80rem;font-weight:700;color:#FFFFFF;">Placement Officer · MIT Mysore</div>', unsafe_allow_html=True)
        st.markdown('<div style="font-size:0.72rem;color:#A3AAC0;">PlaceTrends v4.1 · Render Free-Tier Ready</div>', unsafe_allow_html=True)

    dark_mode = render_topbar(df, nav)
    if dark_mode != st.session_state.get("_applied_dark", dark_mode):
        st.session_state["_applied_dark"] = dark_mode
        st.rerun()

    search_txt = st.session_state.get("f_search", "")
    filtered_df = apply_filters(df, sel_years, sel_branches, sel_companies, search_txt)

    chips_html = (
        f'<span class="pt-chip">📅 Years: {", ".join(sel_years) or "ALL"}</span>'
        f'<span class="pt-chip">🏛️ Branches: {", ".join(sel_branches) or "ALL"}</span>'
        f'<span class="pt-chip">🏢 Companies: {", ".join(sel_companies) or "ALL"}</span>'
        f'<span class="pt-chip">📊 Matching: {len(filtered_df):,} / {len(df):,}</span>'
    )
    if search_txt.strip():
        chips_html += f'<span class="pt-chip">🔎 Search: {search_txt.strip()}</span>'
    st.markdown(f'<div style="margin-bottom:0.8rem;">{chips_html}</div>', unsafe_allow_html=True)

    if filtered_df.empty and nav != "AI Placement Analyst":
        st.warning("Insufficient data: No placement records match the selected filters.")
        st.markdown("**Diagnostic Breakdown:**")
        for note in diagnose_empty_filter(df, sel_years, sel_branches, sel_companies):
            st.write(f"- {note}")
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
        "PlaceTrends – AI-Powered College Placement Analytics Assistant. "
        "Insights are generated exclusively from the supplied college placement dataset."
    )


if __name__ == "__main__":
    main()
