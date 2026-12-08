"""PlaceTrends – Premium AI-Powered Placement Intelligence Platform (Render 512 MB RAM Optimized)."""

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
from ui_theme import get_theme_css, render_kpi_card  # noqa: E402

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

NAV_LABELS = {
    "Overview": "🏠  Overview",
    "Placement Analytics": "📈  Placement Analytics",
    "Department Insights": "🏛️  Department Insights",
    "Company Intelligence": "🏢  Company Intelligence",
    "AI Assistant": "🤖  AI Assistant",
    "Innovation Lab": "🧪  Innovation Lab",
    "Records & Reports": "📑  Records & Reports",
}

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

PALETTE = ["#1D4ED8", "#7C3AED", "#0D9488", "#06B6D4", "#EC4899", "#4F46E5"]


@st.cache_data(show_spinner=False)
def load_dataset() -> pd.DataFrame:
    return pd.read_csv(BASE_DIR / "data" / "processed" / "processed_placements.csv")


# ---- Safe Streamlit Callbacks (execute before widget instantiation) ----
def _navigate_to(section: str) -> None:
    st.session_state["nav_section"] = section


def _clear_filters() -> None:
    st.session_state["f_years"] = ["ALL"]
    st.session_state["f_branches"] = ["ALL"]
    st.session_state["f_companies"] = ["ALL"]
    st.session_state["f_search"] = ""


def _set_ai_prompt(prompt: str) -> None:
    st.session_state["pending_ai_prompt"] = prompt


def _clear_chat() -> None:
    st.session_state["chat_history"] = []
    st.session_state["last_result"] = None
    st.session_state["pending_ai_prompt"] = ""


def _style_fig(fig: go.Figure, dark_mode: bool) -> go.Figure:
    template = "plotly_dark" if dark_mode else "plotly_white"
    text_color = "#F8FAFC" if dark_mode else "#0F172A"
    fig.update_layout(
        template=template,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color=text_color),
        title_font=dict(family="Plus Jakarta Sans, sans-serif", size=16, color=text_color),
        margin=dict(l=16, r=16, t=48, b=16),
        hovermode="x unified",
    )
    return fig


def render_header(df: pd.DataFrame) -> bool:
    """Modern SaaS header with global search, status popover, profile, and Light/Dark toggle."""
    h1, h2, h3, h4 = st.columns([3.2, 2.2, 1.1, 1.0])
    with h1:
        st.markdown(
            """
            <div class="pt-header" style="margin-bottom:0;">
                <div style="font-family:'Plus Jakarta Sans',sans-serif;font-size:1.35rem;font-weight:800;">
                    Welcome to PlaceTrends
                </div>
                <div style="font-size:0.86rem;opacity:0.78;">
                    Turning Placement Data Into Career Intelligence
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with h2:
        st.text_input(
            "Global Search",
            key="f_search",
            placeholder="Search company, branch, year, PDF...",
            label_visibility="collapsed",
        )
    with h3:
        with st.popover("🔔 Status", use_container_width=True):
            st.markdown("**Dataset Health**")
            st.write(f"- **Records:** `{len(df):,}`")
            st.write("- **PDFs:** `4` (`39` pages)")
            st.write("- **2025–26:** `In Progress`")
            st.write("- **Guardrails:** `Active`")
    with h4:
        dark_mode = st.toggle("🌙 Dark", key="dark_mode")
    return dark_mode


def render_overview(filtered_df: pd.DataFrame, kpis: dict, dark_mode: bool) -> None:
    st.markdown(
        """
        <div class="pt-hero">
            <div class="pt-badge">AI PLACEMENT INTELLIGENCE · 2022–23 TO 2025–26</div>
            <h1 style="font-size:2.05rem;font-weight:800;margin:0 0 0.45rem 0;color:#FFFFFF;">
                Placement Intelligence. Powered by Data.
            </h1>
            <p style="font-size:0.98rem;color:#E0E7FF;max-width:760px;margin:0;">
                Discover placement patterns, compare departments, evaluate recruiter consistency,
                and query verified PDF placement records with deterministic analytics and Groq AI.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    b1, b2, _ = st.columns([1.3, 1.3, 4])
    b1.button("Explore Analytics →", type="primary", use_container_width=True, key="ov_analytics", on_click=_navigate_to, args=("Placement Analytics",))
    b2.button("Ask AI Assistant ✨", use_container_width=True, key="ov_ai", on_click=_navigate_to, args=("AI Assistant",))

    st.markdown("#### Executive KPIs")
    r1 = st.columns(4)
    render_kpi_card(r1[0], "linear-gradient(90deg,#1D4ED8,#06B6D4)", "📄", "Placement Records", f"{kpis['total_records']:,}", f"{kpis['unique_students']:,} unique students")
    render_kpi_card(r1[1], "linear-gradient(90deg,#7C3AED,#EC4899)", "🏢", "Recruiting Companies", f"{kpis['unique_companies']:,}", f"{len(kpis['continuous_recruiters'])} continuous (4/4 yrs)")
    render_kpi_card(r1[2], "linear-gradient(90deg,#0D9488,#06B6D4)", "🏛️", "Departments", kpis["branches_count"], f"{kpis['new_recruiters_2025_26'].__len__()} new recruiters in 2025–26")
    render_kpi_card(r1[3], "linear-gradient(90deg,#4F46E5,#1D4ED8)", "📅", "Academic Years", kpis["academic_years_count"], "2025–26 cycle in progress")

    st.write("")
    r2 = st.columns(2)
    render_kpi_card(r2[0], "linear-gradient(90deg,#64748B,#94A3B8)", "💼", "Highest Placement Package", "N/A", "CTC values not present in source PDFs")
    render_kpi_card(r2[1], "linear-gradient(90deg,#64748B,#94A3B8)", "📊", "Average Placement Package", "N/A", "CTC values not present in source PDFs")

    st.write("")
    st.markdown("#### Automatic Analytical Insights")
    for ins in generate_auto_insights(filtered_df):
        st.markdown(f'<div class="pt-insight">✨ {ins}</div>', unsafe_allow_html=True)

    yoy = year_over_year_growth(filtered_df)
    dept = department_analytics(filtered_df)
    c1, c2 = st.columns(2)
    with c1:
        if not yoy.empty:
            fig = px.area(
                yoy,
                x="academic_year",
                y="records",
                markers=True,
                text="records",
                color_discrete_sequence=["#4F46E5"],
                title="Year-wise Placement Trajectory (2025–26 In Progress)",
            )
            fig.update_traces(textposition="top center")
            st.plotly_chart(_style_fig(fig, dark_mode), use_container_width=True)
    with c2:
        if not dept.empty:
            fig_d = px.pie(
                dept.head(8),
                names="branch",
                values="records",
                hole=0.52,
                color_discrete_sequence=PALETTE,
                title="Department Share (Top 8 Branches)",
            )
            st.plotly_chart(_style_fig(fig_d, dark_mode), use_container_width=True)


def render_placement_analytics(filtered_df: pd.DataFrame, dark_mode: bool) -> None:
    st.header("Placement Analytics")
    yoy = year_over_year_growth(filtered_df)
    comp = company_intelligence(filtered_df)

    c1, c2 = st.columns(2)
    with c1:
        fig = go.Figure()
        fig.add_trace(go.Bar(x=yoy["academic_year"], y=yoy["records"], name="Placement Records", marker_color="#1D4ED8"))
        fig.add_trace(go.Scatter(x=yoy["academic_year"], y=yoy["unique_students"], name="Unique Students", mode="lines+markers", line=dict(color="#0D9488", width=3)))
        fig.update_layout(title="Placement Records vs. Unique Students by Year")
        st.plotly_chart(_style_fig(fig, dark_mode), use_container_width=True)

    with c2:
        fig_co = px.line(
            yoy,
            x="academic_year",
            y="unique_companies",
            markers=True,
            text="unique_companies",
            color_discrete_sequence=["#7C3AED"],
            title="Recruiting Company Participation Across Years",
        )
        fig_co.update_traces(textposition="top center")
        st.plotly_chart(_style_fig(fig_co, dark_mode), use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        if not comp.empty:
            top10 = comp.head(10)
            fig_t = px.bar(
                top10,
                x="recruitment_count",
                y="company_name",
                orientation="h",
                color="recruitment_count",
                color_continuous_scale=["#06B6D4", "#1D4ED8", "#7C3AED"],
                title="Top 10 Highest Recruiting Companies",
            )
            fig_t.update_layout(yaxis={"categoryorder": "total ascending"}, coloraxis_showscale=False)
            st.plotly_chart(_style_fig(fig_t, dark_mode), use_container_width=True)
    with c4:
        dept = department_analytics(filtered_df).head(10)
        if not dept.empty:
            fig_b = px.bar(
                dept,
                x="branch",
                y="records",
                color="unique_companies",
                color_continuous_scale=["#0D9488", "#4F46E5"],
                title="Department Comparison (Records & Company Diversity)",
            )
            st.plotly_chart(_style_fig(fig_b, dark_mode), use_container_width=True)

    st.subheader("Year-over-Year Growth Analysis")
    st.dataframe(yoy, use_container_width=True, hide_index=True)

    st.info(
        "**Average & Highest Package Notice:** The 4 source PDFs contain `Sl. No.`, `Student Name`, `Department`, and "
        "`Company Name`. Because CTC/package values and eligible-student denominators are absent, PlaceTrends does not "
        "fabricate salary or placement-percentage figures."
    )


def render_department_insights(filtered_df: pd.DataFrame, dark_mode: bool) -> None:
    st.header("Department Insights")
    dept_df = department_analytics(filtered_df)
    if dept_df.empty:
        st.warning("No department records match the current filters.")
        return

    # Highlight cards for top 4 departments in scope
    top_depts = dept_df.head(4)
    cols = st.columns(len(top_depts))
    gradients = [
        "linear-gradient(90deg,#1D4ED8,#06B6D4)",
        "linear-gradient(90deg,#7C3AED,#EC4899)",
        "linear-gradient(90deg,#0D9488,#06B6D4)",
        "linear-gradient(90deg,#4F46E5,#7C3AED)",
    ]
    for idx, (_, row) in enumerate(top_depts.iterrows()):
        br_name = row["branch"]
        br_sub = filtered_df[filtered_df["branch"].fillna("Unknown") == br_name]
        top_rec = br_sub["company_name"].dropna().value_counts()
        top_co_str = f"Top: {top_rec.index[0]} ({top_rec.iloc[0]})" if not top_rec.empty else "Top: N/A"
        render_kpi_card(
            cols[idx],
            gradients[idx % len(gradients)],
            "🏛️",
            f"{br_name} ({row['share_pct']}%)",
            f"{row['records']:,}",
            f"{row['unique_companies']} companies · {top_co_str}",
        )

    st.write("")
    all_depts = dept_df["branch"].tolist()
    default_compare = [d for d in ["CSE", "ECE", "ISE", "MECH", "MBA"] if d in all_depts][:4]
    selected = st.multiselect("Select departments to compare across academic years", all_depts, default=default_compare)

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
            color_discrete_sequence=PALETTE,
            title="Department Year-wise Performance Comparison",
        )
        st.plotly_chart(_style_fig(fig, dark_mode), use_container_width=True)

        piv = trend.pivot(index="branch_label", columns="academic_year", values="records").fillna(0)
        if "2022–23" in piv.columns and "2024–25" in piv.columns:
            piv["completed_growth"] = piv["2024–25"] - piv["2022–23"]
            best = piv["completed_growth"].idxmax()
            diff = int(piv.loc[best, "completed_growth"])
            st.success(f"**Strongest Completed-Cycle Growth (2022–23 → 2024–25):** `{best}` (`{diff:+d}` records).")

    st.subheader("Full Department Ranking")
    st.dataframe(dept_df, use_container_width=True, hide_index=True)


def render_company_intelligence(filtered_df: pd.DataFrame, dark_mode: bool) -> None:
    st.header("Company Intelligence")
    comp_df = company_intelligence(filtered_df)
    if comp_df.empty:
        st.warning("Insufficient data for company intelligence.")
        return

    # Top 4 company cards
    top4 = comp_df.head(4)
    cols = st.columns(len(top4))
    for idx, (_, row) in enumerate(top4.iterrows()):
        render_kpi_card(
            cols[idx],
            "linear-gradient(90deg,#1D4ED8,#7C3AED)",
            "🏢",
            row["company_name"][:24],
            f"{row['recruitment_count']} hires",
            f"{row['recruiter_tier']} · {row['consistency_score_pct']}% consistency",
        )

    st.write("")
    c1, c2 = st.columns([1.2, 1])
    with c1:
        tiers = ["ALL"] + sorted(comp_df["recruiter_tier"].unique().tolist())
        sel_tier = st.selectbox("Filter by Recruiter Tier", tiers, index=0)
        search_co = st.text_input("Search company, branch, or active year", placeholder="e.g., IBM, Teachnook, CSE...")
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
        selected_company = st.selectbox("Inspect Company Trend", comp_df["company_name"].tolist(), index=0)
        co_sub = filtered_df[filtered_df["company_name"] == selected_company]
        co_yr = co_sub.groupby("academic_year").size().reset_index(name="hires")
        fig_co = px.bar(
            co_yr,
            x="academic_year",
            y="hires",
            text="hires",
            color_discrete_sequence=["#7C3AED"],
            title=f"{selected_company} – Year-wise Hires",
        )
        fig_co.update_traces(textposition="outside")
        st.plotly_chart(_style_fig(fig_co, dark_mode), use_container_width=True)


def render_ai_assistant(
    selected_years: list[str],
    selected_branches: list[str],
    selected_companies: list[str],
    dark_mode: bool,
) -> None:
    top_l, top_r = st.columns([4, 1])
    with top_l:
        st.header("Ask Your Placement Data.")
        st.caption("ChatGPT-style placement intelligence powered by ChromaDB + deterministic Pandas + Groq.")
    with top_r:
        st.button("🗑️ Clear Chat", use_container_width=True, key="clear_chat_btn", on_click=_clear_chat)

    ui_year = selected_years[0] if len(selected_years) == 1 and selected_years[0] != "ALL" else "ALL"
    ui_branch = selected_branches[0] if len(selected_branches) == 1 and selected_branches[0] != "ALL" else "ALL"
    ui_company = selected_companies[0] if len(selected_companies) == 1 and selected_companies[0] != "ALL" else "ALL"

    if not st.session_state.chat_history:
        st.markdown(
            """
            <div class="pt-glass-card">
                <h3 style="margin:0 0 0.35rem 0;">👋 Welcome to PlaceTrends AI</h3>
                <p style="margin:0;opacity:0.85;">
                    Ask any question about college placements across 2022–23 to 2025–26. Every answer is grounded
                    in verified dataset records with zero hallucinated numbers.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Clickable example cards
    st.markdown("##### Try an Example Question")
    q_cols = st.columns(2)
    for idx, prompt in enumerate(EXAMPLE_PROMPTS):
        q_cols[idx % 2].button(prompt, key=f"ex_{idx}", use_container_width=True, on_click=_set_ai_prompt, args=(prompt,))

    # Render chat bubbles
    for turn in st.session_state.chat_history:
        if turn["role"] == "user":
            st.markdown(f'<div class="chat-user"><strong>👤 You:</strong> {turn["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-ai"><strong>✨ PlaceTrends AI:</strong><br/>{turn["content"]}</div>', unsafe_allow_html=True)

    # Render supporting stats/chart for latest result
    last_res = st.session_state.get("last_result")
    if last_res:
        res = last_res
        stats = res.get("retrieved", {}).get("stats", {})
        if stats.get("total_placements", 0) > 0 and stats.get("top_10_recruiters"):
            top_df = pd.DataFrame(
                {"Company": list(stats["top_10_recruiters"].keys()), "Placements": list(stats["top_10_recruiters"].values())}
            )
            c1, c2 = st.columns([1, 1.2])
            with c1:
                st.dataframe(top_df, use_container_width=True, hide_index=True)
            with c2:
                fig_ai = px.bar(top_df.head(6), x="Placements", y="Company", orientation="h", color_discrete_sequence=["#1D4ED8"], title="Top Recruiters in Query Scope")
                fig_ai.update_layout(yaxis={"categoryorder": "total ascending"})
                st.plotly_chart(_style_fig(fig_ai, dark_mode), use_container_width=True)

        evidence = res.get("retrieved", {}).get("results", [])
        if evidence:
            with st.expander("View Retrieved ChromaDB Evidence", expanded=False):
                for i, ev in enumerate(evidence, start=1):
                    st.markdown(f"**Evidence {i}** · Similarity `{ev['score']}` · `{ev['chunk_id']}`")
                    st.code(ev["document"], language="text")

    # Chat input (Enter to submit) + queued example prompt execution
    user_msg = st.chat_input("Ask PlaceTrends a placement question...")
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
                chat_history=st.session_state.chat_history,
            )
            st.session_state.last_result = res
            st.session_state.chat_history.append({"role": "user", "content": active_query})
            st.session_state.chat_history.append({"role": "assistant", "content": res["answer"]})
            st.rerun()


def render_innovation_lab(filtered_df: pd.DataFrame, dark_mode: bool) -> None:
    st.header("Innovation Lab")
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
        st.markdown('<div class="pt-glass-card"><h3 style="margin:0;">🔮 Exploratory Trend Baseline</h3><p style="margin:0.25rem 0 0 0;opacity:0.8;">Linear baseline on completed cycles (2022–23 to 2024–25) with uncertainty note.</p></div>', unsafe_allow_html=True)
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
            fig = px.line(fc_df, x="Academic Year", y=["Actual Records", "Linear Baseline"], markers=True, color_discrete_sequence=["#1D4ED8", "#EC4899"], title=f"Completed-Year Baseline (MAE: {fc['mae']})")
            st.plotly_chart(_style_fig(fig, dark_mode), use_container_width=True)
            st.info(f"**Next Completed-Cycle Estimate:** `{fc['estimated_next_completed']}` records.  \n{fc['limitation']}")


def render_records_and_reports(filtered_df: pd.DataFrame, full_df: pd.DataFrame, kpis: dict) -> None:
    st.header("Records & Reports")
    tab1, tab2, tab3 = st.tabs(["📋 Placement Records", "📄 Automated Report", "🛡️ Data Quality & Trust"])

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

        st.download_button("⬇️ Download Filtered Records (CSV)", data=view.to_csv(index=False).encode("utf-8-sig"), file_name="placetrends_filtered.csv", mime="text/csv")

    with tab2:
        yoy = year_over_year_growth(filtered_df)
        dept = department_analytics(filtered_df)
        comp = company_intelligence(filtered_df)
        insights = generate_auto_insights(filtered_df)
        last_res = st.session_state.get("last_result")
        ai_ans = last_res["answer"] if last_res else None
        report_md = build_markdown_report(kpis, yoy, dept, comp, insights, ai_ans)

        r1, r2, r3 = st.columns(3)
        render_kpi_card(r1, "linear-gradient(90deg,#1D4ED8,#06B6D4)", "📄", "Records in Report", kpis["total_records"], "Filtered scope")
        render_kpi_card(r2, "linear-gradient(90deg,#7C3AED,#EC4899)", "🏢", "Companies Covered", kpis["unique_companies"], "Ranked by volume")
        render_kpi_card(r3, "linear-gradient(90deg,#0D9488,#06B6D4)", "🏛️", "Departments Covered", kpis["branches_count"], "Standardized labels")

        st.write("")
        st.download_button("⬇️ Download PlaceTrends Intelligence Report (.md)", data=report_md.encode("utf-8"), file_name="placetrends_intelligence_report.md", mime="text/markdown", type="primary")
        with st.expander("Preview Report", expanded=True):
            st.markdown(report_md)

    with tab3:
        dq = data_quality_summary(full_df, BASE_DIR / "data" / "processed" / "extraction_checkpoint.json")
        d1, d2, d3, d4 = st.columns(4)
        render_kpi_card(d1, "linear-gradient(90deg,#1D4ED8,#4F46E5)", "📑", "Source PDFs", dq["source_pdfs"], "2022–23 to 2025–26")
        render_kpi_card(d2, "linear-gradient(90deg,#0D9488,#06B6D4)", "📃", "Pages Processed", dq["pages_processed"], "100% page coverage")
        render_kpi_card(d3, "linear-gradient(90deg,#7C3AED,#EC4899)", "🔍", "Raw Extracted Rows", dq["raw_extracted_rows"], "Before deduplication")
        render_kpi_card(d4, "linear-gradient(90deg,#15803D,#0D9488)", "✅", "Valid Cleaned Rows", dq["valid_cleaned_rows"], f"{dq['extraction_errors']} extraction errors")
        st.write(f"- **Missing Branch Values:** `{dq['missing_branch_rows']}`  \n- **Missing Company Values:** `{dq['missing_company_rows']}`")


def main() -> None:
    df = load_dataset()

    defaults = {
        "nav_section": "Overview",
        "dark_mode": False,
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
        st.markdown("## 📊 PlaceTrends")
        st.caption("AI Placement Intelligence")
        nav = st.radio(
            "Navigation",
            NAV_SECTIONS,
            format_func=lambda x: NAV_LABELS[x],
            key="nav_section",
            label_visibility="collapsed",
        )
        st.divider()
        st.markdown("### Intelligent Filters")

        years_opts = ["ALL"] + sorted(df["academic_year"].dropna().unique().tolist())
        branch_opts = ["ALL"] + sorted(df["branch"].fillna("Unknown").unique().tolist())
        comp_opts = ["ALL"] + sorted(df["company_name"].fillna("Unknown").unique().tolist())

        st.button("Clear All Filters", use_container_width=True, key="clear_filters_btn", on_click=_clear_filters)

        sel_years = st.multiselect("Academic Year", years_opts, key="f_years")
        sel_branches = st.multiselect("Department / Branch", branch_opts, key="f_branches")
        sel_companies = st.multiselect("Recruiting Company", comp_opts, key="f_companies")

        st.divider()
        st.caption("PlaceTrends v2.0 · Grounded in Verified PDF Records · Free-Tier Render Ready")

    dark_mode = render_header(df)
    if dark_mode != st.session_state.get("_applied_dark", dark_mode):
        st.session_state["_applied_dark"] = dark_mode
        st.rerun()

    search_txt = st.session_state.get("f_search", "")
    filtered_df = apply_filters(df, sel_years, sel_branches, sel_companies, search_txt)

    # Active filter chips
    chips_html = (
        f'<span class="pt-chip">📅 Years: {", ".join(sel_years) or "ALL"}</span>'
        f'<span class="pt-chip">🏛️ Branches: {", ".join(sel_branches) or "ALL"}</span>'
        f'<span class="pt-chip">🏢 Companies: {", ".join(sel_companies) or "ALL"}</span>'
        f'<span class="pt-chip">📊 Matching: {len(filtered_df):,} / {len(df):,}</span>'
    )
    if search_txt.strip():
        chips_html += f'<span class="pt-chip">🔎 Search: {search_txt.strip()}</span>'
    st.markdown(f'<div style="margin-bottom:0.85rem;">{chips_html}</div>', unsafe_allow_html=True)

    if filtered_df.empty and nav != "AI Assistant":
        st.warning("Insufficient data: No placement records match the selected filters.")
        st.markdown("**Diagnostic Breakdown:**")
        for note in diagnose_empty_filter(df, sel_years, sel_branches, sel_companies):
            st.write(f"- {note}")
        return

    kpis = compute_kpis(filtered_df, df)

    if nav == "Overview":
        render_overview(filtered_df, kpis, dark_mode)
    elif nav == "Placement Analytics":
        render_placement_analytics(filtered_df, dark_mode)
    elif nav == "Department Insights":
        render_department_insights(filtered_df, dark_mode)
    elif nav == "Company Intelligence":
        render_company_intelligence(filtered_df, dark_mode)
    elif nav == "AI Assistant":
        render_ai_assistant(sel_years, sel_branches, sel_companies, dark_mode)
    elif nav == "Innovation Lab":
        render_innovation_lab(filtered_df, dark_mode)
    elif nav == "Records & Reports":
        render_records_and_reports(filtered_df, df, kpis)

    st.divider()
    st.caption(
        "PlaceTrends – AI-Powered College Placement Analytics Assistant. "
        "Insights are generated exclusively from the supplied college placement dataset."
    )


if __name__ == "__main__":
    main()
