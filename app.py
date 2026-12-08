"""PlaceTrends – AI-Powered Placement Intelligence Platform (Render Free 512 MB Optimized)."""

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
    build_markdown_report,
    company_intelligence,
    compute_kpis,
    data_quality_summary,
    department_analytics,
    diagnose_empty_filter,
    exploratory_forecast,
    generate_auto_insights,
    what_if_simulation,
    year_over_year_growth,
)
from generate import generate_insights  # noqa: E402
from retrieve import get_dataframe  # noqa: E402

st.set_page_config(
    page_title="PlaceTrends – Placement Intelligence Platform",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAV_SECTIONS = [
    "Overview",
    "Placement Analytics",
    "Department Insights",
    "Company Intelligence",
    "AI Assistant",
    "Innovation Lab",
    "Records & Reports",
]

EXAMPLE_PROMPTS = [
    "Which company recruited the highest number of students?",
    "Compare CSE and ECE placements across four years.",
    "Which companies recruited continuously across all four years?",
    "Which companies are new recruiters in 2025–26?",
    "Which department shows the strongest placement performance?",
    "How has placement performance changed over four years?",
    "Show the top 10 recruiting companies.",
    "What is the average package across academic years?",
]

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Manrope', -apple-system, BlinkMacSystemFont, sans-serif;
}

.stApp {
    background-color: #F8F9FF;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #00142F 0%, #0B1C30 100%);
    color: #EAF1FF;
}

section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] .stMarkdown,
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] p {
    color: #EAF1FF !important;
}

.hero-card {
    background: linear-gradient(135deg, #00142F 0%, #0F294A 55%, #1D4ED8 100%);
    color: #FFFFFF;
    padding: 2rem 2.25rem;
    border-radius: 16px;
    box-shadow: 0 12px 32px rgba(0, 20, 47, 0.14);
    margin-bottom: 1.25rem;
}

.hero-badge {
    display: inline-block;
    background: rgba(13, 148, 136, 0.22);
    color: #9CF2E8;
    border: 1px solid rgba(156, 242, 232, 0.35);
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.03em;
    margin-bottom: 0.75rem;
}

.hero-title {
    font-size: 2.15rem;
    font-weight: 800;
    line-height: 1.18;
    margin: 0 0 0.5rem 0;
    color: #FFFFFF;
}

.hero-sub {
    font-size: 1.02rem;
    color: #D5E3FF;
    max-width: 760px;
    margin: 0;
}

@keyframes fadeSlideUp {
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
}

.kpi-card {
    background: #FFFFFF;
    border: 1px solid #DCE9FF;
    border-radius: 14px;
    padding: 1.1rem 1.2rem;
    box-shadow: 0 2px 10px rgba(11, 28, 48, 0.04);
    transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
    animation: fadeSlideUp 0.35s ease-out both;
    height: 100%;
}

.kpi-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 10px 24px rgba(29, 78, 216, 0.10);
    border-color: #1D4ED8;
}

.kpi-label {
    font-size: 0.78rem;
    font-weight: 700;
    color: #44474E;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}

.kpi-value {
    font-size: 1.85rem;
    font-weight: 800;
    color: #00142F;
    margin: 0.25rem 0;
    font-variant-numeric: tabular-nums;
}

.kpi-note {
    font-size: 0.78rem;
    color: #0F766E;
    font-weight: 600;
}

.insight-pill {
    background: #FFFFFF;
    border-left: 4px solid #0D9488;
    border-radius: 10px;
    padding: 0.85rem 1rem;
    margin-bottom: 0.6rem;
    box-shadow: 0 2px 8px rgba(11, 28, 48, 0.04);
    color: #0B1C30;
    font-size: 0.92rem;
}

.filter-banner {
    background: #EFF4FF;
    border: 1px solid #C4C6CF;
    border-radius: 10px;
    padding: 0.6rem 1rem;
    margin-bottom: 1rem;
    font-size: 0.86rem;
    color: #00142F;
}
</style>
"""


@st.cache_data(show_spinner=False)
def load_dataset() -> pd.DataFrame:
    return get_dataframe().copy()


def _kpi_card(col, icon: str, label: str, value: str | int, note: str) -> None:
    col.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{icon} {label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _style_fig(fig: go.Figure) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        font=dict(family="Manrope, sans-serif", color="#0B1C30"),
        title_font=dict(size=16, color="#00142F"),
        margin=dict(l=20, r=20, t=50, b=20),
        hovermode="x unified",
    )
    return fig


def render_overview(filtered_df: pd.DataFrame, full_df: pd.DataFrame, kpis: dict) -> None:
    st.markdown(
        """
        <div class="hero-card">
            <div class="hero-badge">LIVE DATASET · 4 ACADEMIC YEARS (2022–23 TO 2025–26)</div>
            <h1 class="hero-title">Placement Intelligence. Powered by Data.</h1>
            <p class="hero-sub">
                Welcome to PlaceTrends – Turning Placement Data Into Career Intelligence.
                Discover placement patterns, understand recruitment trends, compare departments,
                and make smarter institutional decisions backed exclusively by verified PDF placement records.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c_btn1, c_btn2, _ = st.columns([1.2, 1.2, 4])
    if c_btn1.button("Explore Analytics →", type="primary", use_container_width=True):
        st.session_state.nav_section = "Placement Analytics"
        st.rerun()
    if c_btn2.button("Ask AI Assistant ✨", use_container_width=True):
        st.session_state.nav_section = "AI Assistant"
        st.rerun()

    st.markdown("#### Key Performance Indicators")
    r1 = st.columns(4)
    _kpi_card(r1[0], "📄", "Placement Records", f"{kpis['total_records']:,}", "Total offer records in scope")
    _kpi_card(r1[1], "🎓", "Unique Students Placed", f"{kpis['unique_students']:,}", f"{kpis['multiple_offers']} multi-offer records")
    _kpi_card(r1[2], "🏢", "Unique Companies", f"{kpis['unique_companies']:,}", "Distinct recruiting organizations")
    _kpi_card(r1[3], "🔁", "Continuous Recruiters", len(kpis["continuous_recruiters"]), "Active in all 4 academic years")

    st.write("")
    r2 = st.columns(4)
    _kpi_card(r2[0], "🆕", "New Recruiters (2025–26)", len(kpis["new_recruiters_2025_26"]), "First-time in latest cycle")
    _kpi_card(r2[1], "📅", "Academic Years", kpis["academic_years_count"], "2025–26 cycle is in progress")
    _kpi_card(r2[2], "🏛️", "Departments in Scope", kpis["branches_count"], "Standardized from PDFs")
    _kpi_card(r2[3], "💼", "Salary / Placement %", "N/A", "Not present in source PDFs")

    st.write("")
    st.markdown("#### Automatic Analytical Insights")
    for ins in generate_auto_insights(filtered_df):
        st.markdown(f'<div class="insight-pill">✓ {ins}</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    yoy = year_over_year_growth(filtered_df)
    with c1:
        if not yoy.empty:
            fig = px.bar(
                yoy,
                x="academic_year",
                y="records",
                color="status",
                text="records",
                color_discrete_map={"Completed": "#00142F", "In Progress": "#0D9488"},
                title="Year-wise Placement Records (2025–26 In Progress)",
            )
            fig.update_traces(textposition="outside")
            st.plotly_chart(_style_fig(fig), use_container_width=True)
    with c2:
        dept = department_analytics(filtered_df).head(10)
        if not dept.empty:
            fig = px.bar(
                dept,
                x="records",
                y="branch",
                orientation="h",
                text="records",
                color="records",
                color_continuous_scale=["#B0C8F1", "#1D4ED8", "#00142F"],
                title="Top Departments by Placement Records",
            )
            fig.update_layout(yaxis={"categoryorder": "total ascending"}, coloraxis_showscale=False)
            st.plotly_chart(_style_fig(fig), use_container_width=True)


def render_placement_analytics(filtered_df: pd.DataFrame) -> None:
    st.header("Placement Analytics")
    yoy = year_over_year_growth(filtered_df)

    c1, c2 = st.columns(2)
    with c1:
        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=yoy["academic_year"],
                y=yoy["records"],
                mode="lines+markers+text",
                text=yoy["records"],
                textposition="top center",
                name="Placement Records",
                line=dict(color="#1D4ED8", width=3),
            )
        )
        fig.add_trace(
            go.Scatter(
                x=yoy["academic_year"],
                y=yoy["unique_students"],
                mode="lines+markers",
                name="Unique Students",
                line=dict(color="#0D9488", width=2.5, dash="dot"),
            )
        )
        fig.update_layout(title="Year-wise Records vs. Unique Students")
        st.plotly_chart(_style_fig(fig), use_container_width=True)

    with c2:
        fig_co = px.bar(
            yoy,
            x="academic_year",
            y="unique_companies",
            text="unique_companies",
            color_discrete_sequence=["#0D9488"],
            title="Unique Recruiting Companies per Academic Year",
        )
        fig_co.update_traces(textposition="outside")
        st.plotly_chart(_style_fig(fig_co), use_container_width=True)

    st.subheader("Year-over-Year Growth Table")
    st.dataframe(yoy, use_container_width=True, hide_index=True)

    st.info(
        "**Salary Analytics & Placement Percentage Transparency:** The four source placement PDFs contain "
        "`Sl. No.`, `Student Name`, `Department`, and `Company Name`. Package/CTC figures and total eligible-student "
        "denominators are not included in the source PDFs, so PlaceTrends does not fabricate salary or percentage metrics."
    )


def render_department_insights(filtered_df: pd.DataFrame) -> None:
    st.header("Department Insights")
    dept_df = department_analytics(filtered_df)
    st.dataframe(dept_df, use_container_width=True, hide_index=True)

    all_depts = dept_df["branch"].tolist()
    default_compare = [d for d in ["CSE", "ECE", "ISE", "MECH", "CIVIL"] if d in all_depts][:4]
    selected = st.multiselect("Select departments to compare across years", all_depts, default=default_compare)

    if selected:
        sub = filtered_df.copy()
        sub["branch_label"] = sub["branch"].fillna("Unknown")
        sub = sub[sub["branch_label"].isin(selected)]
        trend = sub.groupby(["academic_year", "branch_label"]).size().reset_index(name="records")
        fig = px.line(
            trend,
            x="academic_year",
            y="records",
            color="branch_label",
            markers=True,
            title="Department-wise Year-over-Year Comparison",
        )
        st.plotly_chart(_style_fig(fig), use_container_width=True)

        # Strongest growth between 2022–23 and 2024–25 (completed years)
        piv = trend.pivot(index="branch_label", columns="academic_year", values="records").fillna(0)
        if "2022–23" in piv.columns and "2024–25" in piv.columns:
            piv["completed_growth"] = piv["2024–25"] - piv["2022–23"]
            best = piv["completed_growth"].idxmax()
            diff = int(piv.loc[best, "completed_growth"])
            st.success(f"**Strongest Completed-Cycle Growth (2022–23 → 2024–25):** `{best}` (`{diff:+d}` placement records).")


def render_company_intelligence(filtered_df: pd.DataFrame) -> None:
    st.header("Company Intelligence")
    comp_df = company_intelligence(filtered_df)
    if comp_df.empty:
        st.warning("Insufficient data for company intelligence.")
        return

    c1, c2 = st.columns([1.3, 1])
    with c1:
        top10 = comp_df.head(10)
        fig = px.bar(
            top10,
            x="recruitment_count",
            y="company_name",
            orientation="h",
            text="recruitment_count",
            color="consistency_score_pct",
            color_continuous_scale=["#B0C8F1", "#1D4ED8", "#0D9488"],
            title="Top 10 Recruiting Companies (Colored by Consistency Score %)",
        )
        fig.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(_style_fig(fig), use_container_width=True)

    with c2:
        tier_counts = comp_df["recruiter_tier"].value_counts().reset_index()
        tier_counts.columns = ["Recruiter Tier", "Companies"]
        fig_pie = px.pie(
            tier_counts,
            names="Recruiter Tier",
            values="Companies",
            hole=0.45,
            color_discrete_sequence=["#00142F", "#1D4ED8", "#0D9488", "#94A3B8"],
            title="Recruiter Consistency Distribution",
        )
        st.plotly_chart(_style_fig(fig_pie), use_container_width=True)

    st.caption(
        "**Recruiter Consistency Score** = `(Active Academic Years / 4 Available Years) × 100%`. "
        "This measures multi-year presence independently of recruitment volume."
    )

    search_co = st.text_input("Search company table", placeholder="Type company name, branch, or tier...")
    view_df = comp_df
    if search_co.strip():
        q = search_co.strip().lower()
        view_df = comp_df[
            comp_df["company_name"].str.lower().str.contains(q, na=False)
            | comp_df["branches_hired"].str.lower().str.contains(q, na=False)
            | comp_df["recruiter_tier"].str.lower().str.contains(q, na=False)
        ]
    st.dataframe(view_df, use_container_width=True, hide_index=True)


def render_ai_assistant(selected_years: list[str], selected_branches: list[str], selected_companies: list[str]) -> None:
    st.header("Ask Your Placement Data.")
    st.caption("Ask questions. Discover patterns. Make data-driven decisions—grounded in ChromaDB + Pandas + Groq.")

    ui_year = selected_years[0] if len(selected_years) == 1 and selected_years[0] != "ALL" else "ALL"
    ui_branch = selected_branches[0] if len(selected_branches) == 1 and selected_branches[0] != "ALL" else "ALL"
    ui_company = selected_companies[0] if len(selected_companies) == 1 and selected_companies[0] != "ALL" else "ALL"

    st.markdown("##### Clickable Example Questions")
    q_cols = st.columns(2)
    for idx, prompt in enumerate(EXAMPLE_PROMPTS):
        if q_cols[idx % 2].button(prompt, key=f"ex_{idx}", use_container_width=True):
            st.session_state.query_text = prompt

    with st.form("ask_placetrends_form", clear_on_submit=False):
        q_text = st.text_input(
            "Ask PlaceTrends",
            value=st.session_state.query_text,
            placeholder="e.g., Which company recruited the most students in 2024–25?",
        )
        submitted = st.form_submit_button("Analyse with AI", type="primary")

    if submitted:
        st.session_state.query_text = q_text
        with st.spinner("Retrieving placement evidence and synthesizing insights..."):
            res = generate_insights(
                query=q_text,
                ui_year=ui_year,
                ui_branch=ui_branch,
                ui_company=ui_company,
                chat_history=st.session_state.chat_history,
            )
            st.session_state.last_result = res
            st.session_state.chat_history.append({"role": "user", "content": q_text})
            st.session_state.chat_history.append({"role": "assistant", "content": res["answer"]})

    if st.session_state.last_result:
        res = st.session_state.last_result
        if res["status"] in {"blocked_input", "no_match"}:
            st.warning(res["answer"])
        elif res["status"] in {"missing_api_key", "llm_error"}:
            st.info(res["answer"])
        else:
            st.markdown(res["answer"])

        stats = res.get("retrieved", {}).get("stats", {})
        if stats.get("total_placements", 0) > 0 and stats.get("top_10_recruiters"):
            top_df = pd.DataFrame(
                {"Company": list(stats["top_10_recruiters"].keys()), "Placements": list(stats["top_10_recruiters"].values())}
            )
            st.dataframe(top_df, use_container_width=True, hide_index=True)

        evidence = res.get("retrieved", {}).get("results", [])
        if evidence:
            with st.expander("View Retrieved ChromaDB Evidence", expanded=False):
                for i, ev in enumerate(evidence, start=1):
                    st.markdown(f"**Evidence {i}** · Similarity `{ev['score']}` · `{ev['chunk_id']}`")
                    st.code(ev["document"], language="text")

    followup = st.chat_input("Ask a follow-up question about college placements...")
    if followup:
        with st.spinner("Analysing follow-up..."):
            f_res = generate_insights(
                query=followup,
                ui_year=ui_year,
                ui_branch=ui_branch,
                ui_company=ui_company,
                chat_history=st.session_state.chat_history,
            )
            st.session_state.last_result = f_res
            st.session_state.chat_history.append({"role": "user", "content": followup})
            st.session_state.chat_history.append({"role": "assistant", "content": f_res["answer"]})
            st.rerun()


def render_innovation_lab(filtered_df: pd.DataFrame) -> None:
    st.header("Innovation Lab: Simulations & Exploratory Trends")
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("What-If Recruiter Simulator")
        st.caption("Clearly labeled **hypothetical simulation**—not actual placement outcomes.")
        extra_co = st.slider("Additional Recruiting Companies", 0, 50, 5)
        avg_hires = st.slider("Average Hires per New Company", 1, 25, 4)
        sim = what_if_simulation(filtered_df, extra_co, avg_hires)
        m1, m2, m3 = st.columns(3)
        m1.metric("Baseline Records", sim["base_records"])
        m2.metric("Simulated Records", sim["simulated_records"], f"+{sim['added_records']}")
        m3.metric("Simulated Lift", f"+{sim['pct_lift']}%")

    with c2:
        st.subheader("Exploratory Trend Baseline (Forecast)")
        fc = exploratory_forecast(filtered_df)
        if not fc["available"]:
            st.warning(fc["reason"])
        else:
            fc_df = pd.DataFrame(
                {
                    "Academic Year": fc["historical_years"],
                    "Actual Records": fc["historical_counts"],
                    "Linear Baseline": fc["fitted_counts"],
                }
            )
            fig = px.line(
                fc_df,
                x="Academic Year",
                y=["Actual Records", "Linear Baseline"],
                markers=True,
                title=f"Completed-Year Linear Baseline (MAE: {fc['mae']})",
            )
            st.plotly_chart(_style_fig(fig), use_container_width=True)
            st.info(f"**Next Completed-Cycle Estimate:** `{fc['estimated_next_completed']}` records.  \n{fc['limitation']}")


def render_records_and_reports(filtered_df: pd.DataFrame, full_df: pd.DataFrame, kpis: dict) -> None:
    st.header("Placement Records Explorer & Reports")

    tab1, tab2, tab3 = st.tabs(["Records Explorer", "Automated Report", "Data Quality & Trust"])

    with tab1:
        show_names = st.checkbox("Show student names (hidden by default for privacy)", value=False)
        cols = ["academic_year", "branch", "company_name", "source_file", "page_number"]
        if show_names:
            cols = ["academic_year", "student_name", "branch", "company_name", "source_file", "page_number"]

        view = filtered_df[cols].copy()
        page_size = 25
        total_pages = max(1, math.ceil(len(view) / page_size))
        page_num = st.number_input("Page", min_value=1, max_value=total_pages, value=1, step=1)
        start = (page_num - 1) * page_size
        st.caption(f"Showing rows {start + 1}–{min(start + page_size, len(view))} of {len(view)} (Page {page_num}/{total_pages})")
        st.dataframe(view.iloc[start : start + page_size], use_container_width=True, hide_index=True)

        csv_bytes = view.to_csv(index=False).encode("utf-8-sig")
        st.download_button("Download Filtered Records (CSV)", data=csv_bytes, file_name="placetrends_filtered.csv", mime="text/csv")

    with tab2:
        yoy = year_over_year_growth(filtered_df)
        dept = department_analytics(filtered_df)
        comp = company_intelligence(filtered_df)
        insights = generate_auto_insights(filtered_df)
        ai_ans = st.session_state.last_result["answer"] if st.session_state.last_result else None
        report_md = build_markdown_report(kpis, yoy, dept, comp, insights, ai_ans)
        st.download_button(
            "Download PlaceTrends Intelligence Report (.md)",
            data=report_md.encode("utf-8"),
            file_name="placetrends_intelligence_report.md",
            mime="text/markdown",
            type="primary",
        )
        with st.expander("Preview Report", expanded=True):
            st.markdown(report_md)

    with tab3:
        dq = data_quality_summary(full_df, BASE_DIR / "data" / "processed" / "extraction_checkpoint.json")
        d1, d2, d3, d4 = st.columns(4)
        d1.metric("Source PDFs", dq["source_pdfs"])
        d2.metric("Pages Processed", dq["pages_processed"])
        d3.metric("Raw Extracted Rows", dq["raw_extracted_rows"])
        d4.metric("Valid Cleaned Rows", dq["valid_cleaned_rows"])
        st.write(
            f"- **Missing Branch Values:** `{dq['missing_branch_rows']}`  \n"
            f"- **Missing Company Values:** `{dq['missing_company_rows']}`  \n"
            f"- **Extraction Errors:** `{dq['extraction_errors']}`"
        )


def main() -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    df = load_dataset()

    if "nav_section" not in st.session_state:
        st.session_state.nav_section = "Overview"
    if "query_text" not in st.session_state:
        st.session_state.query_text = ""
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "last_result" not in st.session_state:
        st.session_state.last_result = None

    with st.sidebar:
        st.markdown("## 📊 PlaceTrends")
        st.caption("Turning Placement Data Into Career Intelligence")
        nav = st.radio("Navigation", NAV_SECTIONS, key="nav_section")
        st.divider()
        st.markdown("### Intelligent Filters")

        years_opts = ["ALL"] + sorted(df["academic_year"].dropna().unique().tolist())
        branch_opts = ["ALL"] + sorted(df["branch"].fillna("Unknown").unique().tolist())
        comp_opts = ["ALL"] + sorted(df["company_name"].fillna("Unknown").unique().tolist())

        if st.button("Clear All Filters", use_container_width=True):
            st.session_state.f_years = ["ALL"]
            st.session_state.f_branches = ["ALL"]
            st.session_state.f_companies = ["ALL"]
            st.session_state.f_search = ""
            st.rerun()

        sel_years = st.multiselect("Academic Year", years_opts, default=["ALL"], key="f_years")
        sel_branches = st.multiselect("Department / Branch", branch_opts, default=["ALL"], key="f_branches")
        sel_companies = st.multiselect("Recruiting Company", comp_opts, default=["ALL"], key="f_companies")
        search_txt = st.text_input("Quick Search", value="", key="f_search", placeholder="Filter company, branch, PDF...")

    filtered_df = apply_filters(df, sel_years, sel_branches, sel_companies, search_txt)
    st.markdown(
        f'<div class="filter-banner"><strong>Active Scope:</strong> '
        f'Years: <code>{", ".join(sel_years) or "ALL"}</code> · '
        f'Branches: <code>{", ".join(sel_branches) or "ALL"}</code> · '
        f'Companies: <code>{", ".join(sel_companies) or "ALL"}</code> · '
        f'Matching Records: <strong>{len(filtered_df):,}</strong> / {len(df):,}</div>',
        unsafe_allow_html=True,
    )

    if filtered_df.empty and nav != "AI Assistant":
        st.warning("Insufficient data: No placement records match the selected filters.")
        st.markdown("**Diagnostic Breakdown (Why 0 records matched):**")
        for note in diagnose_empty_filter(df, sel_years, sel_branches, sel_companies):
            st.write(f"- {note}")
        return

    kpis = compute_kpis(filtered_df, df)

    if nav == "Overview":
        render_overview(filtered_df, df, kpis)
    elif nav == "Placement Analytics":
        render_placement_analytics(filtered_df)
    elif nav == "Department Insights":
        render_department_insights(filtered_df)
    elif nav == "Company Intelligence":
        render_company_intelligence(filtered_df)
    elif nav == "AI Assistant":
        render_ai_assistant(sel_years, sel_branches, sel_companies)
    elif nav == "Innovation Lab":
        render_innovation_lab(filtered_df)
    elif nav == "Records & Reports":
        render_records_and_reports(filtered_df, df, kpis)

    st.divider()
    st.caption(
        "PlaceTrends – AI-Powered College Placement Analytics Assistant. "
        "Insights are generated exclusively from the supplied college placement dataset."
    )


if __name__ == "__main__":
    main()
