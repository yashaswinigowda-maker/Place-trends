"""PlaceTrends v2.0 – College Placement Analytics Portal (MIT Mysore · Training & Placement Cell)."""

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
    four_year_overview_metrics,
    generate_auto_insights,
    year_over_year_growth,
    compute_salary_kpis,
    branch_salary_summary,
    company_salary_summary,
    year_salary_trends,
)
from ui_theme import BRANCH_COLOR_MAP, CHART_PALETTE, HERO_AI_SVG, LUCIDE_ICONS, get_theme_css, render_kpi_card  # noqa: E402
from voice_assistant import render_voice_controls  # noqa: E402
from agents.router import route_query  # noqa: E402

st.set_page_config(
    page_title="PlaceTrends · College Placement Analytics",
    page_icon="chart_with_upwards_trend",
    layout="wide",
    initial_sidebar_state="collapsed",
)

NAV_GROUPS = [
    (
        "Main",
        [
            "Home",
            "Analytics",
            "Companies",
            "Students",
            "Departments",
            "Salaries",
            "AI Insights",
            "About",
        ],
    ),
]

NAV_SECTIONS = [sec for _, secs in NAV_GROUPS for sec in secs]

SUGGESTED_QUESTIONS = [
    ("Companies", "Which company recruited the most students?"),
    ("Branches", "Which branch had the highest placements?"),
    ("Companies", "Which companies recruited across all four years?"),
    ("Companies", "Which companies are new this year?"),
    ("Trends", "How have placements changed over the years?"),
    ("Salary", "What is the average salary for CSE?"),
    ("Salary", "Which companies have the highest reported salary?"),
]

FOLLOWUP_SUGGESTIONS = [
    "Show the top 10 recruiters in AY 2024–25.",
    "How did ECE perform compared to CSE in AY 2025–26?",
    "Which departments did IBM recruit from?",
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


def _open_year_detail(yr: str) -> None:
    st.session_state["f_years"] = [yr]
    st.session_state["top_year_pick"] = yr
    st.session_state["nav_section"] = "Year-wise Placements"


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
        st.text_input("Global Search", key="f_search", placeholder="Search recruiter, department, AY...", label_visibility="collapsed")
    with c3:
        yr_opts = ["ALL"] + sorted(df["academic_year"].dropna().unique().tolist())
        st.selectbox("Academic Year (AY)", yr_opts, key="top_year_pick", on_change=_on_top_year_change, label_visibility="collapsed")
    with c4:
        with st.popover("Alerts", use_container_width=True):
            from agents.retention import get_top_at_risk
            from agents.rootcause import detect_yoy_anomalies

            at_risk_cnt = len(get_top_at_risk(df, limit=50))
            anom = detect_yoy_anomalies(df, threshold_pct=20.0)
            st.markdown("**Placement Cell Alerts**")
            st.write(f"- `{at_risk_cnt}` recruiters flagged **At Risk**")
            for _, ar in anom[anom["exceeds_threshold"]].iterrows():
                st.write(f"- Large change in **AY {ar['to_year']}**: `{ar['pct_change']:+.1f}%` ({ar['delta']:+d} offers)")
            st.write(f"- `{len(df):,}` verified offers · **AY 2025–26 is in progress**")
    with c5:
        dark_mode = st.toggle("Dark mode", key="dark_mode")
    with c6:
        with st.popover("T&P Cell", use_container_width=True):
            st.markdown("**MIT Mysore**")
            st.caption("Training & Placement Cell")
            st.caption("Dept. of CSE-AI&ML Mini-Project")
    return dark_mode


def render_overview(filtered_df: pd.DataFrame, full_df: pd.DataFrame, kpis: dict, dark_mode: bool) -> None:
    k1, k2, k3, k4 = st.columns(4)
    kpi_specs = [
        (k1, "Total Offers", f"{kpis['total_records']:,}", "#2563EB"),
        (k2, "Students Placed", f"{kpis['unique_students']:,}", "#14B8A6"),
        (k3, "Recruiters", f"{kpis['unique_companies']:,}", "#8B5CF6"),
        (k4, "Departments", f"{kpis['branches_count']}", "#F59E0B"),
    ]
    for col, label, val, accent in kpi_specs:
        col.markdown(
            f'<div style="background:#F1F5F9;border:1px solid #E2E8F0;border-bottom:4px solid {accent};border-radius:12px;padding:18px 20px;box-shadow:0 2px 8px rgba(15,23,42,0.05);">'
            f'<div style="font-size:13px;font-weight:600;color:#64748B;margin-bottom:6px;">{label}</div>'
            f'<div style="font-size:28px;font-weight:800;color:#0F172A;">{val}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.write("")
    st.markdown("#### Academic Year (AY) Snapshot")
    yoy_full = year_over_year_growth(full_df)
    yr_cols = st.columns(4)
    for idx, yr in enumerate(ALL_YEARS):
        row = yoy_full[yoy_full["academic_year"] == yr]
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
            f"{stu_cnt} students placed · {co_cnt} recruiters · {badge}",
            delta_pct=delta_val,
        )


def render_year_placements(filtered_df: pd.DataFrame, dark_mode: bool) -> None:
    _page_header("Year-wise Placements", "Offers, students placed, and recruiter counts across AY 2022–23 to 2025–26 (AY 2025–26 is in progress).")
    available_yrs = sorted(filtered_df["academic_year"].dropna().unique().tolist())
    sel_compare = st.multiselect("Compare Academic Years (AY)", available_yrs, default=available_yrs)
    cmp_df = filtered_df[filtered_df["academic_year"].isin(sel_compare)] if sel_compare else filtered_df

    yoy = year_over_year_growth(cmp_df)
    c1, c2 = st.columns(2)
    with c1:
        if not yoy.empty:
            fig_line = px.line(
                yoy,
                x="academic_year",
                y=["records", "unique_students"],
                markers=True,
                color_discrete_sequence=[CHART_PALETTE[0], CHART_PALETTE[2]],
                labels={"value": "Count", "academic_year": "Academic Year (AY)", "variable": "Metric"},
                title="Offers vs. Students Placed by Academic Year",
            )
            _plot(fig_line, dark_mode, "AY 2025–26 is in progress.")
    with c2:
        if not yoy.empty:
            fig_co = px.bar(
                yoy,
                x="academic_year",
                y="unique_companies",
                text="unique_companies",
                color_discrete_sequence=[CHART_PALETTE[1]],
                labels={"unique_companies": "Recruiters", "academic_year": "Academic Year (AY)"},
                title="Recruiters Visiting per Academic Year",
            )
            fig_co.update_traces(textposition="outside")
            _plot(fig_co, dark_mode, "Distinct recruiting companies per academic year.")

    st.subheader("Year-over-Year Summary")
    st.dataframe(yoy, use_container_width=True, hide_index=True)


def render_branch_placements(filtered_df: pd.DataFrame, dark_mode: bool) -> None:
    _page_header("Branch-wise Placements", "Department placement volume, trends, and top recruiters across CSE, ISE/IT, ECE, EEE, MECH, and other departments.")
    dept_df = department_analytics(filtered_df)
    if dept_df.empty:
        st.warning("No department records match the selected filters.")
        return

    c1, c2 = st.columns(2)
    with c1:
        fig_d = px.bar(
            dept_df.head(10),
            x="records",
            y="branch",
            color="branch",
            orientation="h",
            color_discrete_map=BRANCH_COLOR_MAP,
            labels={"records": "Offers", "branch": "Department"},
            title="Offers by Department",
        )
        fig_d.update_layout(yaxis={"categoryorder": "total ascending"}, showlegend=False)
        _plot(fig_d, dark_mode, "Consistent colour mapping per department.")
    with c2:
        fig_p = px.pie(
            dept_df.head(8),
            names="branch",
            values="records",
            color="branch",
            hole=0.50,
            color_discrete_map=BRANCH_COLOR_MAP,
            title="Department Share of Offers (Top 8)",
        )
        _plot(fig_p, dark_mode, "Share of total offers in active scope.")

    all_depts = dept_df["branch"].tolist()
    default_cmp = [d for d in ["CSE", "ISE", "ECE", "EEE", "MECH"] if d in all_depts][:5]
    selected = st.multiselect("Compare Departments Across Academic Years", all_depts, default=default_cmp)
    if selected:
        sub = filtered_df.copy()
        sub["branch_label"] = sub["branch"].fillna("Unknown")
        sub = sub[sub["branch_label"].isin(selected)]
        trend = sub.groupby(["academic_year", "branch_label"]).size().reset_index(name="offers")
        fig_cmp = px.line(
            trend,
            x="academic_year",
            y="offers",
            color="branch_label",
            markers=True,
            color_discrete_map=BRANCH_COLOR_MAP,
            labels={"offers": "Offers", "academic_year": "Academic Year (AY)", "branch_label": "Department"},
            title="Department Placement Trends (AY 2022–23 to 2025–26)",
        )
        _plot(fig_cmp, dark_mode, "AY 2025–26 is in progress.")

    st.subheader("Department 4-Year Matrix")
    st.dataframe(department_four_year_matrix(filtered_df), use_container_width=True, hide_index=True)


def render_recruiters_company(filtered_df: pd.DataFrame, dark_mode: bool) -> None:
    _page_header("Recruiters (Company)", "Searchable recruiter directory, hiring history, and department hiring mix.")
    comp_df = company_intelligence(filtered_df)
    if comp_df.empty:
        st.warning("No recruiter records match the selected filters.")
        return

    c1, c2 = st.columns([1.25, 1])
    with c1:
        search_co = st.text_input("Search recruiter or department", placeholder="e.g., IBM, Teachnook, CSE...")
        view_df = comp_df
        if search_co.strip():
            q = search_co.strip().lower()
            view_df = comp_df[
                comp_df["company_name"].str.lower().str.contains(q, na=False)
                | comp_df["branches_hired"].str.lower().str.contains(q, na=False)
                | comp_df["active_years"].str.lower().str.contains(q, na=False)
            ]
        st.dataframe(view_df, use_container_width=True, hide_index=True)

    with c2:
        selected_company = st.selectbox("Inspect Recruiter Profile", comp_df["company_name"].tolist(), index=0)
        co_sub = filtered_df[filtered_df["company_name"] == selected_company]
        co_yr = co_sub.groupby("academic_year").size().reset_index(name="offers")
        fig_co = px.bar(
            co_yr,
            x="academic_year",
            y="offers",
            text="offers",
            color_discrete_sequence=[CHART_PALETTE[0]],
            labels={"offers": "Offers", "academic_year": "Academic Year (AY)"},
            title=f"{selected_company} – Offers by Academic Year",
        )
        fig_co.update_traces(textposition="outside")
        _plot(fig_co, dark_mode)

        co_br = co_sub["branch"].fillna("Unknown").value_counts().reset_index()
        co_br.columns = ["Department", "Offers"]
        if not co_br.empty:
            fig_cb = px.pie(
                co_br,
                names="Department",
                values="Offers",
                color="Department",
                hole=0.45,
                color_discrete_map=BRANCH_COLOR_MAP,
                title=f"{selected_company} – Department Hiring Mix",
            )
            _plot(fig_cb, dark_mode)


def render_top10_recruiters(filtered_df: pd.DataFrame, dark_mode: bool) -> None:
    _page_header("Top 10 Recruiters", "Highest-volume recruiting companies ranked strictly from verified placement records.")
    comp_df = company_intelligence(filtered_df)
    if comp_df.empty:
        st.warning("No recruiter records match the selected filters.")
        return

    top10 = comp_df.head(10)
    fig = px.bar(
        top10,
        x="recruitment_count",
        y="company_name",
        orientation="h",
        text="recruitment_count",
        color_discrete_sequence=[CHART_PALETTE[0]],
        labels={"recruitment_count": "Offers", "company_name": "Recruiter"},
        title="Top 10 Recruiting Companies",
    )
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    _plot(fig, dark_mode, "Total offers across selected academic years and departments.", height=360)
    st.dataframe(top10, use_container_width=True, hide_index=True)


def render_continuous_and_new(filtered_df: pd.DataFrame) -> None:
    _page_header("Continuous & New Recruiters", "Recruiters active across all 4 academic years vs. first-time visitors in AY 2025–26 (in progress).")
    fy = four_year_overview_metrics(filtered_df)
    c1, c2, c3 = st.columns(3)
    render_kpi_card(c1, "sparkles", CHART_PALETTE[0], "Continuous Recruiters", len(fy["continuous_recruiters"]), "Active in all 4 AY (2022–26)")
    render_kpi_card(c2, "building", CHART_PALETTE[2], "New Recruiters (2025–26)", len(fy["new_recruiters_2025_26"]), "First appearance in AY 2025–26")
    render_kpi_card(c3, "layers", CHART_PALETTE[3], "Absent in AY 2024–26", len(fy["stopped_recruiters"]), "Visited in 2022–24 only")

    st.write("")
    b1, b2, b3 = st.columns(3)
    b1.info(f"**Continuous (4/4 AY):** {', '.join(fy['continuous_recruiters']) or 'None'}")
    b2.success(f"**New in AY 2025–26:** {', '.join(fy['new_recruiters_2025_26'][:25]) or 'None'}")
    b3.warning(f"**Absent in AY 2024–26:** {', '.join(fy['stopped_recruiters'][:25]) or 'None'}")


def render_ai_assistant(
    selected_years: list[str],
    selected_branches: list[str],
    selected_companies: list[str],
    dark_mode: bool,
) -> None:
    top_l, top_r = st.columns([4, 1])
    with top_l:
        _page_header("Ask PlaceTrends (AI Assistant)", "Answers are grounded in verified MIT Mysore placement records. No personal student data is exposed.")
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

    show_all = st.session_state.get("show_all_prompts", False)
    visible_prompts = SUGGESTED_QUESTIONS if show_all else SUGGESTED_QUESTIONS[:4]
    st.markdown("**Suggested Questions**")
    q_cols = st.columns(2)
    for idx, (cat, prompt) in enumerate(visible_prompts):
        q_cols[idx % 2].button(f"[{cat}] {prompt}", key=f"ex_{idx}", use_container_width=True, on_click=_set_ai_prompt, args=(prompt,))
    st.button("Show fewer" if show_all else "Show more questions", key="toggle_prompts_btn", on_click=_toggle_more_prompts)

    chat_box = st.container(height=340, border=True)
    with chat_box:
        if not st.session_state["chat_history"]:
            st.caption("Ask a placement question below or pick a suggested question. Grounded in ChromaDB + Pandas + Groq.")
        for turn in st.session_state["chat_history"]:
            if turn["role"] == "user":
                st.markdown(f'<div class="chat-user"><strong>You</strong><br/>{html.escape(turn["content"])}</div>', unsafe_allow_html=True)
            else:
                src = turn.get("citation", "Source: processed_placements.csv + ChromaDB")
                st.markdown(
                    f'<div class="chat-ai"><strong>PlaceTrends Assistant</strong><br/>{html.escape(turn["content"])}'
                    f'<div><span class="pt-citation">{html.escape(src)}</span></div></div>',
                    unsafe_allow_html=True,
                )

    last_res = st.session_state.get("last_result")
    voice_summary = last_res["answer"] if last_res else ""
    from voice_assistant import render_voice_controls

    render_voice_controls(summary_to_read=voice_summary, widget_id="ai_voice_widget")

    if last_res:
        if last_res.get("badge"):
            st.success(f"{last_res['badge']} · Intent: `{last_res.get('intent', 'rag')}`")
        if last_res.get("agent_trace"):
            with st.expander("Agent Trace", expanded=False):
                for step in last_res["agent_trace"]:
                    st.write(f"- {step}")
        if last_res.get("status") == "llm_error":
            st.error(last_res["answer"])
            if st.session_state.get("last_query_sent"):
                st.button("Retry Last Query", type="primary", key="retry_ai_btn", on_click=_set_ai_prompt, args=(st.session_state["last_query_sent"],))

        with st.expander("Copyable Response Text", expanded=False):
            st.code(last_res["answer"], language="markdown")

        stats = last_res.get("retrieved", {}).get("stats", {})
        if stats.get("total_placements", 0) > 0 and stats.get("top_10_recruiters"):
            top_df = pd.DataFrame({"Recruiter": list(stats["top_10_recruiters"].keys()), "Offers": list(stats["top_10_recruiters"].values())})
            c1, c2 = st.columns([1, 1.2])
            with c1:
                st.dataframe(top_df, use_container_width=True, hide_index=True)
            with c2:
                fig_ai = px.bar(top_df.head(6), x="Offers", y="Recruiter", orientation="h", color_discrete_sequence=[CHART_PALETTE[0]], title="Top Recruiters in Query Scope")
                fig_ai.update_layout(yaxis={"categoryorder": "total ascending"})
                _plot(fig_ai, dark_mode, height=270)

        f_cols = st.columns(len(FOLLOWUP_SUGGESTIONS))
        for idx, fp in enumerate(FOLLOWUP_SUGGESTIONS):
            f_cols[idx].button(fp, key=f"fu_{idx}", use_container_width=True, on_click=_set_ai_prompt, args=(fp,))

    user_msg = st.chat_input("Ask PlaceTrends a placement question...")
    active_query = user_msg or st.session_state.get("pending_ai_prompt", "")
    if active_query:
        st.session_state["pending_ai_prompt"] = ""
        st.session_state["last_query_sent"] = active_query
        with st.spinner("Waking up retrieval & analysing placement records..."):
            from agents.router import route_query

            res = route_query(
                query=active_query,
                ui_year=ui_year,
                ui_branch=ui_branch,
                ui_company=ui_company,
                chat_history=st.session_state["chat_history"],
            )
            ev_ids = [r["chunk_id"] for r in res.get("retrieved", {}).get("results", [])[:2]]
            citation = f"Source: processed_placements.csv · {', '.join(ev_ids)}" if ev_ids else f"Source: {res.get('badge', 'Verified against dataset')}"
            st.session_state["last_result"] = res
            st.session_state["chat_history"].append({"role": "user", "content": active_query})
            st.session_state["chat_history"].append({"role": "assistant", "content": res["answer"], "citation": citation})
            st.rerun()


def render_placement_copilot(filtered_df: pd.DataFrame, full_df: pd.DataFrame, dark_mode: bool) -> None:
    _page_header(
        "Placement Copilot",
        "AI-assisted retention scoring, root-cause drill-down, 3-method forecast ranges, action plans, and outreach drafts.",
    )
    from agents.forecast import compute_trend_forecast
    from agents.retention import build_action_plan, compute_recruiter_health, draft_outreach_email, get_top_at_risk
    from agents.rootcause import analyze_yoy_root_cause
    from voice_assistant import render_voice_controls

    render_voice_controls(summary_to_read="Placement Copilot ready. Ask about at-risk recruiters, AY 2023-24 drop, or next year projection.", widget_id="copilot_voice")

    t1, t2, t3, t4, t5 = st.tabs(["Recruiter Health", "Root-Cause Analysis", "Forecast", "Action Plan", "Draft Outreach"])

    with t1:
        health = compute_recruiter_health(filtered_df)
        if health.empty:
            st.warning("Not available in the dataset for the active filters.")
        else:
            st.caption(f"Formula: {health['formula'].iloc[0]}")
            counts = health["status"].value_counts().to_dict()
            s1, s2, s3, s4 = st.columns(4)
            render_kpi_card(s1, "award", CHART_PALETTE[2], "Loyal", counts.get("Loyal", 0), "All 4 AY or 3+ AY")
            render_kpi_card(s2, "layers", CHART_PALETTE[3], "At Risk", counts.get("At Risk", 0), "Missing in 2025–26 or declining")
            render_kpi_card(s3, "building", CHART_PALETTE[5], "Lapsed", counts.get("Lapsed", 0), "Absent in 2024–26")
            render_kpi_card(s4, "sparkles", CHART_PALETTE[1], "New (2025–26)", counts.get("New", 0), "AY 2025–26 is in progress")

            st.subheader("Top 10 At-Risk Recruiters")
            at_risk = get_top_at_risk(filtered_df, limit=10)
            if at_risk.empty:
                st.info("No At-Risk recruiters in the active filter scope.")
            else:
                st.dataframe(
                    at_risk[["company_name", "status", "health_score", "total_offers", "branches_hired", "reason"]],
                    column_config={"health_score": st.column_config.ProgressColumn("Health (0-100)", min_value=0, max_value=100, format="%.1f")},
                    use_container_width=True,
                    hide_index=True,
                )

            st.subheader("Recruiter Detail Timeline")
            sel_co = st.selectbox("Select recruiter to inspect", health["company_name"].tolist(), key="cop_co_sel")
            co_row = health[health["company_name"] == sel_co].iloc[0]
            yr_df = pd.DataFrame(
                {
                    "Academic Year": ["2022–23", "2023–24", "2024–25", "2025–26 (in progress)"],
                    "Offers": [co_row["2022–23"], co_row["2023–24"], co_row["2024–25"], co_row["2025–26 (in progress)"]],
                }
            )
            fig_tl = px.bar(yr_df, x="Academic Year", y="Offers", text="Offers", color_discrete_sequence=[CHART_PALETTE[0]], title=f"{sel_co} ({co_row['status']} · Health {co_row['health_score']}/100)")
            fig_tl.update_traces(textposition="outside")
            _plot(fig_tl, dark_mode, co_row["reason"])

    with t2:
        thresh = st.slider("YoY Change Threshold (%)", min_value=5, max_value=50, value=20, step=5)
        target_yr = st.selectbox("Target Academic Year", ["2023–24", "2024–25", "2025–26"], index=0)
        rc = analyze_yoy_root_cause(full_df, target_year=target_yr, threshold_pct=float(thresh))
        if not rc["available"]:
            st.warning(rc["message"])
        else:
            st.info(rc["explanation"])
            br_c = rc["branch_contributors"]
            if not br_c.empty:
                fig_wf = go.Figure(
                    go.Waterfall(
                        name="Offers",
                        orientation="v",
                        measure=["absolute"] + ["relative"] * len(br_c) + ["total"],
                        x=[rc["from_year"]] + br_c["branch"].tolist() + [rc["to_year"]],
                        y=[rc["from_offers"]] + br_c["offers_delta"].tolist() + [rc["to_offers"]],
                        connector={"line": {"color": CHART_PALETTE[5]}},
                    )
                )
                fig_wf.update_layout(title=f"Branch Contribution Waterfall: {rc['from_year']} to {rc['to_year']} ({rc['pct_change']:+.1f}%)")
                _plot(fig_wf, dark_mode, "Correlated branch-level offer changes in the dataset.")
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**Branch Contributors**")
                st.dataframe(br_c, use_container_width=True, hide_index=True)
            with c2:
                st.markdown("**Top Recruiter Contributors**")
                st.dataframe(rc["company_contributors"].head(15), use_container_width=True, hide_index=True)

    with t3:
        br_opts = ["ALL"] + sorted(full_df["branch"].dropna().unique().tolist())
        fc_br = st.selectbox("Projection Scope (Branch)", br_opts, index=0, key="cop_fc_br")
        fc = compute_trend_forecast(full_df, branch=fc_br)
        st.warning(fc["notice"])
        if not fc["available"]:
            st.info(fc["message"])
        else:
            f1, f2, f3 = st.columns(3)
            render_kpi_card(f1, "layers", CHART_PALETTE[5], "Low Projection", fc["low"], "Conservative bound")
            render_kpi_card(f2, "award", CHART_PALETTE[0], "Middle Projection", fc["middle"], "Median across 3 methods")
            render_kpi_card(f3, "sparkles", CHART_PALETTE[2], "High Projection", fc["high"], "Upper bound")

            # Fan chart: Complete history + hatched 2025-26 (in progress) + projection band
            fig_fan = go.Figure()
            fig_fan.add_trace(go.Bar(x=fc["complete_years"], y=fc["complete_counts"], name="Complete Years", marker_color=CHART_PALETTE[0]))
            fig_fan.add_trace(
                go.Bar(
                    x=[f"{fc['in_progress_year']} (in progress)"],
                    y=[fc["in_progress_offers"]],
                    name="In Progress (Excluded)",
                    marker=dict(color=CHART_PALETTE[3], pattern_shape="/"),
                )
            )
            fig_fan.add_trace(
                go.Scatter(
                    x=["Next Complete AY", "Next Complete AY", "Next Complete AY"],
                    y=[fc["low"], fc["middle"], fc["high"]],
                    mode="markers+text",
                    text=[f"Low {fc['low']}", f"Mid {fc['middle']}", f"High {fc['high']}"],
                    textposition="middle right",
                    name="Projection Range",
                    marker=dict(size=10, color=CHART_PALETTE[2]),
                )
            )
            fig_fan.update_layout(title=f"Projection Fan Chart ({fc['branch']})")
            _plot(fig_fan, dark_mode, "Fitted on complete years only; AY 2025–26 is in progress and excluded.")

            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**Method Table**")
                st.dataframe(fc["methods_table"], use_container_width=True, hide_index=True)
            with c2:
                st.markdown("**Branch Projections**")
                st.dataframe(fc["branch_projections"], use_container_width=True, hide_index=True)

    with t4:
        st.subheader("This Month's Action Plan")
        for item in build_action_plan(full_df):
            st.markdown(
                f'<div class="pt-insight"><strong>{item["priority"]}</strong> — {html.escape(item["action"])}'
                f'<div><span class="pt-citation">{html.escape(item["citation"])}</span></div></div>',
                unsafe_allow_html=True,
            )

    with t5:
        co_list = sorted(full_df["company_name"].dropna().unique().tolist())
        sel_out = st.selectbox("Select Recruiter for Outreach Draft", co_list, index=0, key="cop_out_co")
        draft_res = draft_outreach_email(full_df, sel_out)
        if draft_res["found"]:
            st.caption("Draft only - review before sending. PlaceTrends never sends emails automatically.")
            st.code(draft_res["draft"], language="text")
        else:
            st.warning(draft_res["draft"])


def render_home(df: pd.DataFrame, full_df: pd.DataFrame, kpis: dict) -> None:
    st.markdown(
        '<div class="pt-page-head">'
        '<h1>PlaceTrends · College Placement Analytics</h1>'
        '<p>MIT Mysore · Training &amp; Placement Cell — Explore four years of verified placement records (AY 2022–23 to 2025–26) and salary insights.</p>'
        '</div>',
        unsafe_allow_html=True,
    )
    c1, c2 = st.columns(2)
    with c1:
        st.button("Explore Placement Data", type="primary", use_container_width=True, key="home_explore_btn",
                  on_click=_set_nav, args=("Dashboard",))
    with c2:
        st.button("Ask AI Assistant", use_container_width=True, key="home_ai_btn",
                  on_click=_set_nav, args=("AI Placement Assistant",))

    st.info(
        "**Salary Data Notice:** Official MIT Mysore placement PDFs do not include salary packages. "
        "Where verified salary is unavailable, **Synthetic Salary Data** (2.00–20.00 LPA) is generated for demonstration only and kept strictly separate from verified records."
    )

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Placement Records", f"{kpis['total_records']:,}")
    k2.metric("Recruiting Companies", f"{kpis['unique_companies']:,}")
    k3.metric("Engineering Branches", f"{len(ALL_BRANCHES)}")
    k4.metric("Academic Years Covered", f"{len(ALL_YEARS)} (2022–26)")

    st.subheader("Quick Placement Preview")
    for ins in generate_auto_insights(full_df)[:4]:
        st.markdown(f"- {ins}")


def render_salary_insights(df: pd.DataFrame, dark_mode: bool) -> None:
    st.markdown(
        '<div class="pt-page-head">'
        '<h1>Salary Insights</h1>'
        '<p>Compare average, highest, and lowest salary packages across branches, companies, and academic years.</p>'
        '</div>',
        unsafe_allow_html=True,
    )
    sal_type = st.radio(
        "Select Salary Data Type",
        ["Synthetic", "Verified"],
        horizontal=True,
        key="sal_type_radio",
        help="Verified and Synthetic salary statistics are always kept separate.",
    )
    if sal_type == "Synthetic":
        st.markdown(
            '<span style="display:inline-block;background:#FEF3C7;color:#92400E;border:1px solid #F59E0B;padding:3px 10px;border-radius:999px;font-size:12px;font-weight:600;margin-bottom:8px;">Illustrative Data</span>',
            unsafe_allow_html=True,
        )
    else:
        st.info("Showing **Verified Salary Data** from official placement records only.")

    skpis = compute_salary_kpis(df)["verified" if sal_type == "Verified" else "synthetic"]
    if skpis["count"] == 0:
        st.info("No verified salary records are available in the current selection.")
        return

    c1, c2, c3, c4 = st.columns(4)
    c1.metric(f"Average Salary ({sal_type})", f"{skpis['avg_lpa']:.2f} LPA")
    c2.metric(f"Highest Salary ({sal_type})", f"{skpis['max_lpa']:.2f} LPA")
    c3.metric(f"Lowest Salary ({sal_type})", f"{skpis['min_lpa']:.2f} LPA")
    c4.metric("Records with Salary", f"{skpis['count']:,}")

    col_a, col_b = st.columns(2)
    with col_a:
        bsal = branch_salary_summary(df, sal_type)
        if not bsal.empty:
            fig = px.bar(
                bsal, x="Branch", y="Avg_LPA", color="Branch",
                color_discrete_map=BRANCH_COLOR_MAP,
                title=f"Branch-wise Average Salary ({sal_type} LPA)",
                text="Avg_LPA",
            )
            fig.update_layout(showlegend=False)
            st.plotly_chart(_style_fig(fig, dark_mode), use_container_width=True)
    with col_b:
        ysal = year_salary_trends(df, sal_type)
        if not ysal.empty:
            fig2 = px.line(
                ysal, x="Academic_Year", y="Avg_LPA", markers=True,
                title=f"Academic-Year Average Salary Trend ({sal_type} LPA)",
            )
            st.plotly_chart(_style_fig(fig2, dark_mode), use_container_width=True)

    csal = company_salary_summary(df, sal_type)
    if not csal.empty:
        fig3 = px.bar(
            csal.head(12), x="Avg_LPA", y="Company", orientation="h",
            title=f"Top 12 Highest-Paying Companies ({sal_type} Avg LPA)",
            text="Avg_LPA",
        )
        fig3.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(_style_fig(fig3, dark_mode), use_container_width=True)
        st.dataframe(csal.head(25), use_container_width=True, hide_index=True)


def render_about() -> None:
    st.markdown(
        '<div class="pt-page-head">'
        '<h1>About PlaceTrends</h1>'
        '<p>AI-Powered College Placement Analytics and Insights Assistant for MIT Mysore.</p>'
        '</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        **PlaceTrends** transforms four years of official MIT Mysore placement PDFs (`2022–23` to `2025–26`) into an interactive analytics and AI assistant platform.

        - **Verified Placement Records:** Extracted directly from official college placement PDFs (`1,561` records across `CSE`, `IT`, `ECE`, `EEE`, `MECH`, and `CIVIL`).
        - **AY 2025–26 Status:** Clearly labeled as **in progress** and excluded from decline/trend-fit calculations.
        - **Verified vs Synthetic Salary:** Official PDFs do not contain salary packages; synthetic salary values (`2.00–20.00 LPA`) are generated for demonstration only and kept strictly separate.
        - **AI Assistant:** Grounded in deterministic Pandas calculations, ChromaDB retrieval, and Groq LLM explanations.
        """
    )


def render_records_and_reports(filtered_df: pd.DataFrame, full_df: pd.DataFrame, kpis: dict) -> None:
    _page_header("Records & Reports", "Anonymized placement records, downloadable T&P Cell reports, and PDF extraction quality metrics.")
    tab1, tab2, tab3 = st.tabs(["Placement Records", "Reports & Exports", "Data Quality"])

    with tab1:
        sort_col = st.selectbox("Sort by", ["academic_year", "branch", "company_name", "page_number"], index=0)
        # No student names or personal data exposed anywhere
        cols = ["academic_year", "branch", "company_name", "source_file", "page_number"]
        view = filtered_df[cols].sort_values(sort_col, na_position="last").copy()

        page_size = 25
        total_pages = max(1, math.ceil(len(view) / page_size))
        page_num = st.number_input("Page", min_value=1, max_value=total_pages, value=1, step=1)
        start = (page_num - 1) * page_size
        st.caption(f"Showing rows {start + 1}–{min(start + page_size, len(view))} of {len(view)} (Page {page_num}/{total_pages})")
        st.dataframe(view.iloc[start : start + page_size], use_container_width=True, hide_index=True)

        st.download_button("Download Anonymized Records (CSV)", data=view.to_csv(index=False).encode("utf-8-sig"), file_name="placetrends_anonymized_records.csv", mime="text/csv")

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
        render_kpi_card(d1, "records", CHART_PALETTE[0], "Source PDFs", dq["source_pdfs"], "AY 2022–23 to 2025–26")
        render_kpi_card(d2, "layers", CHART_PALETTE[1], "Pages Processed", dq["pages_processed"], "100% page coverage")
        render_kpi_card(d3, "building", CHART_PALETTE[5], "Raw Extracted Rows", dq["raw_extracted_rows"], "Before deduplication")
        render_kpi_card(d4, "award", CHART_PALETTE[2], "Valid Cleaned Rows", dq["valid_cleaned_rows"], f"{dq['extraction_errors']} extraction errors")


def _set_nav(section: str) -> None:
    st.session_state["nav_section"] = section


def main() -> None:
    df = load_dataset()

    defaults = {
        "nav_section": "Overview",
        "dark_mode": True,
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
            f'<div><div style="font-size:1.0rem;font-weight:700;color:#FFFFFF;line-height:1.15;">PlaceTrends</div>'
            f'<div style="font-size:0.70rem;color:#AEB6CC;font-weight:500;">MIT Mysore · Training &amp; Placement Cell</div></div></div>',
            unsafe_allow_html=True,
        )

        if st.session_state["nav_section"] not in NAV_SECTIONS:
            st.session_state["nav_section"] = "Home"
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

        st.markdown(f'<div class="pt-nav-group">Filters ({active_cnt} active)</div>', unsafe_allow_html=True)
        years_opts = ["ALL"] + sorted(df["academic_year"].dropna().unique().tolist())
        branch_opts = ["ALL"] + sorted(df["branch"].fillna("Unknown").unique().tolist())
        comp_opts = ["ALL"] + sorted(df["company_name"].fillna("Unknown").unique().tolist())

        sel_years = st.multiselect("Academic Year (AY)", years_opts, key="f_years")
        sel_branches = st.multiselect("Department", branch_opts, key="f_branches")
        sel_companies = st.multiselect("Recruiter", comp_opts, key="f_companies")
        st.button("Reset All Filters", use_container_width=True, key="clear_filters_btn", on_click=_clear_filters)

        st.divider()
        st.caption("MIT Mysore · Dept. of CSE-AI&ML")
        st.caption("PlaceTrends v2.0 · AY 2025–26 is in progress")

    dark_mode = render_topbar(df, nav)
    if dark_mode != st.session_state.get("_applied_dark", dark_mode):
        st.session_state["_applied_dark"] = dark_mode
        st.rerun()

    st.markdown(
        '<div style="background:rgba(15,20,52,0.88);border:1px solid rgba(139,92,246,0.35);padding:12px 20px;border-radius:16px;display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;">'
        '<div style="display:flex;align-items:center;gap:10px;">'
        '<span style="background:linear-gradient(135deg,#8B5CF6,#38BDF8);color:#FFFFFF;padding:6px 10px;border-radius:10px;font-size:16px;">📈</span>'
        '<div><div style="color:#FFFFFF;font-size:17px;font-weight:700;line-height:1.1;">PlaceTrends</div>'
        '<div style="color:#94A3B8;font-size:11px;">Explore · Analyse · Achieve</div></div>'
        '</div>'
        '<div style="display:flex;align-items:center;gap:10px;">'
        '<span style="background:#1E293B;color:#38BDF8;border:1px solid rgba(56,189,248,0.4);padding:4px 10px;border-radius:999px;font-size:11px;font-weight:600;">AY 2025–26 (In Progress)</span>'
        '<span style="background:linear-gradient(135deg,#6366F1,#EC4899);color:#FFFFFF;padding:5px 10px;border-radius:999px;font-size:11px;font-weight:700;">MIT Mysore · T&amp;P Cell</span>'
        '</div></div>',
        unsafe_allow_html=True,
    )
    nav_cols = st.columns(len(NAV_SECTIONS))
    for idx, item in enumerate(NAV_SECTIONS):
        with nav_cols[idx]:
            st.button(
                item,
                key=f"top_nav_{idx}",
                type="primary" if nav == item else "secondary",
                use_container_width=True,
                on_click=_set_nav,
                args=(item,),
            )

    search_txt = st.session_state.get("f_search", "")
    filtered_df = apply_filters(df, sel_years, sel_branches, sel_companies, search_txt)

    search_chip = f'<span class="pt-chip">Search: {html.escape(search_txt.strip())}</span>' if search_txt.strip() else ""
    st.markdown(
        f'<div class="pt-filter-row">'
        f'<div>'
        f'<span class="pt-chip">AY: {html.escape(", ".join(sel_years) or "ALL")}</span>'
        f'<span class="pt-chip">Department: {html.escape(", ".join(sel_branches) or "ALL")}</span>'
        f'<span class="pt-chip">Recruiter: {html.escape(", ".join(sel_companies) or "ALL")}</span>'
        f'{search_chip}'
        f'</div>'
        f'<span class="pt-match-badge">Showing {len(filtered_df):,} of {len(df):,} placement records</span>'
        f'</div>',
        unsafe_allow_html=True,
    )

    if filtered_df.empty and nav != "About Project":
        st.warning("No placement records match the selected filters.")
        for note in diagnose_empty_filter(df, sel_years, sel_branches, sel_companies):
            st.write(f"- {note}")
        st.button("Reset Filters", type="primary", key="empty_reset_btn", on_click=_clear_filters)
        return

    kpis = compute_kpis(filtered_df, df)

    main_col, ai_col = st.columns([2.6, 1.05], gap="large")

    with ai_col:
        if "dock_chat_history" not in st.session_state:
            st.session_state["dock_chat_history"] = [
                {
                    "role": "assistant",
                    "content": "Hello! Welcome to **PlaceTrends AI**. Ask me anything about placements, companies, departments, or salaries.",
                }
            ]

        import base64
        robot_b64 = ""
        robot_path = BASE_DIR / "assets" / "robot_mascot.png"
        if robot_path.exists():
            robot_b64 = base64.b64encode(robot_path.read_bytes()).decode("ascii")
        robot_img = (
            f'<img src="data:image/png;base64,{robot_b64}" alt="PlaceTrends AI Robot" '
            f'style="width:58px;height:58px;border-radius:50%;object-fit:cover;border:2px solid #00D9FF;'
            f'box-shadow:0 0 18px rgba(139,92,246,0.55);animation:ptFloat 3s ease-in-out infinite;" />'
            if robot_b64
            else '<span style="font-size:28px;">🤖</span>'
        )
        avatar_img = (
            f'<img src="data:image/png;base64,{robot_b64}" alt="AI" '
            f'style="width:24px;height:24px;border-radius:50%;object-fit:cover;border:1px solid #38BDF8;flex-shrink:0;" />'
            if robot_b64
            else '<span style="background:#1E293B;border:1px solid #38BDF8;border-radius:50%;width:24px;height:24px;display:inline-flex;align-items:center;justify-content:center;font-size:12px;flex-shrink:0;">✦</span>'
        )

        st.markdown(
            '<style>@keyframes ptFloat{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}</style>'
            '<div style="background:linear-gradient(165deg,#0B1238 0%,#121B4D 100%);border:1px solid rgba(135,60,255,0.45);border-radius:16px;padding:12px 14px;margin-bottom:8px;display:flex;align-items:center;justify-content:space-between;gap:10px;">'
            '<div style="display:flex;align-items:center;gap:10px;">'
            f'{robot_img}'
            '<div><div style="font-weight:700;font-size:14px;color:#FFFFFF;">✦ PlaceTrends AI</div>'
            '<div style="color:#34D399;font-size:11px;font-weight:600;">● Online</div></div>'
            '</div>'
            '</div>',
            unsafe_allow_html=True,
        )

        c_new, c_clr = st.columns(2)
        if c_new.button("New Chat", key="dock_new_chat", use_container_width=True):
            st.session_state["dock_chat_history"] = [
                {"role": "assistant", "content": "New chat started. Ask me about placements, recruiters, or branches!"}
            ]
            st.session_state["dock_ai_answer"] = ""
            st.rerun()
        if c_clr.button("Clear Chat", key="dock_clear_chat", use_container_width=True):
            st.session_state["dock_chat_history"] = []
            st.session_state["dock_ai_answer"] = ""
            st.rerun()

        chat_box = st.container(height=320)
        with chat_box:
            for msg in st.session_state["dock_chat_history"]:
                if msg["role"] == "user":
                    st.markdown(
                        f'<div style="display:flex;justify-content:flex-end;margin:6px 0;">'
                        f'<div style="background:linear-gradient(135deg,#7C3AED,#2563EB);color:#FFFFFF;padding:8px 12px;border-radius:14px 14px 2px 14px;max-width:85%;font-size:12.5px;">{html.escape(msg["content"])}</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        f'<div style="display:flex;align-items:flex-start;gap:6px;margin:6px 0;">'
                        f'{avatar_img}'
                        f'<div style="background:rgba(30,41,59,0.85);border:1px solid rgba(139,92,246,0.3);color:#F8FAFC;padding:8px 12px;border-radius:14px 14px 14px 2px;max-width:88%;font-size:12.5px;">{msg["content"]}</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )

        def _send_dock_message(q_text: str) -> None:
            q_clean = (q_text or "").strip()
            if not q_clean:
                return
            st.session_state["dock_chat_history"].append({"role": "user", "content": q_clean})
            with st.spinner("PlaceTrends AI is thinking..."):
                dres = route_query(q_clean, chat_history=st.session_state["dock_chat_history"])
            ans = dres.get("answer", "No response available.")
            st.session_state["dock_chat_history"].append({"role": "assistant", "content": ans})
            st.session_state["dock_ai_answer"] = ans
            st.session_state["dock_ai_badge"] = dres.get("badge", "Verified against dataset")

        for chip_idx, chip_q in enumerate([
            "What's the average package?",
            "Top recruiters this year?",
            "CSE placement trend?",
            "Show me placement statistics.",
        ]):
            if st.button(chip_q, key=f"dock_chip_{chip_idx}", use_container_width=True):
                _send_dock_message(chip_q)
                st.rerun()

        dock_q = st.text_input(
            "Ask PlaceTrends AI",
            key="dock_ai_query",
            placeholder="Message PlaceTrends AI...",
            label_visibility="collapsed",
        )
        if st.button("Send", type="primary", key="dock_ai_send", use_container_width=True) and dock_q.strip():
            _send_dock_message(dock_q)
            st.rerun()

        render_voice_controls(summary_to_read=st.session_state.get("dock_ai_answer", ""), widget_id="pt_dock_voice")

    with main_col:
        if nav == "Home":
            hero_robot = (
                f'<img src="data:image/png;base64,{robot_b64}" alt="PlaceTrends AI" '
                f'style="width:118px;height:118px;border-radius:50%;object-fit:cover;border:2px solid #00E5FF;'
                f'box-shadow:0 0 28px rgba(0,229,255,0.45),0 0 48px rgba(139,92,255,0.35);animation:ptFloat 3s ease-in-out infinite;" />'
                if robot_b64
                else ""
            )
            st.markdown(
                '<div style="background:linear-gradient(120deg,#090F25 0%,#101831 55%,#1D1445 100%);border:1px solid rgba(0,229,255,0.4);color:#F5F7FF;padding:24px 28px;border-radius:18px;margin-bottom:16px;display:flex;align-items:center;justify-content:space-between;gap:16px;">'
                '<div>'
                '<div style="font-size:11px;letter-spacing:0.1em;color:#00E5FF;font-weight:700;margin-bottom:6px;">NEXT-GENERATION PLACEMENT INTELLIGENCE</div>'
                '<h1 style="color:#F5F7FF;font-size:34px;font-weight:800;margin:0 0 6px 0;">PlaceTrends AI</h1>'
                '<p style="color:#A8B4D0;font-size:14px;margin:0 0 8px 0;">Transform placement data into intelligent career insights.</p>'
                '<div style="font-size:12px;color:#00E6A0;font-weight:600;">Explore. Analyse. Achieve.</div>'
                '</div>'
                f'<div>{hero_robot}</div>'
                '</div>',
                unsafe_allow_html=True,
            )
            skpis = compute_salary_kpis(filtered_df)["verified"]
            k1, k2, k3, k4 = st.columns(4)
            for col, label, val, accent in [
                (k1, "Total Students Placed", f"{kpis['unique_students']:,}", "#8B5CF6"),
                (k2, "Top Recruiters", f"{kpis['unique_companies']:,}", "#3B82F6"),
                (k3, "Highest Package", f"{skpis['max_lpa']:.2f} LPA" if skpis["max_lpa"] else "Salary data unavailable", "#14B8A6"),
                (k4, "Average Package", f"{skpis['avg_lpa']:.2f} LPA" if skpis["avg_lpa"] else "Salary data unavailable", "#EC4899"),
            ]:
                col.markdown(
                    f'<div style="background:rgba(17,22,56,0.82);border:1px solid {accent};border-radius:14px;padding:14px 16px;">'
                    f'<div style="font-size:12px;color:#CBD5E1;margin-bottom:4px;">{label}</div>'
                    f'<div style="font-size:22px;font-weight:800;color:#FFFFFF;">{val}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
            st.write("")
            g_left, g_right = st.columns([1.15, 1], gap="medium")
            with g_left:
                yoy_home = year_over_year_growth(filtered_df)
                if not yoy_home.empty:
                    fig_pt = px.bar(
                        yoy_home,
                        x="academic_year",
                        y="records",
                        color="academic_year",
                        color_discrete_sequence=PALETTE,
                        title="Placement Trends (Year-wise Offers)",
                        text="records",
                    )
                    fig_pt.update_layout(showlegend=False, height=340)
                    st.plotly_chart(_style_fig(fig_pt, dark_mode), use_container_width=True)
            with g_right:
                top_cos = company_intelligence(filtered_df).head(5)
                if not top_cos.empty:
                    st.markdown("**Top Recruiting Companies**")
                    c_cols = st.columns(len(top_cos))
                    for c_idx, (_, crow) in enumerate(top_cos.iterrows()):
                        c_cols[c_idx].markdown(
                            f'<div style="background:rgba(17,22,56,0.85);border:1px solid rgba(139,92,246,0.35);border-radius:12px;padding:10px 8px;text-align:center;">'
                            f'<div style="font-size:12px;font-weight:700;color:#FFFFFF;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{html.escape(str(crow["company_name"]))}</div>'
                            f'<div style="font-size:11px;color:#38BDF8;">{int(crow["recruitment_count"])} Offers</div>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )
                d_col, s_col = st.columns(2)
                with d_col:
                    dept_home = department_analytics(filtered_df).sort_values("records", ascending=False).head(5)
                    if not dept_home.empty:
                        fig_dn = px.pie(
                            dept_home,
                            names="branch",
                            values="records",
                            hole=0.55,
                            color="branch",
                            color_discrete_map=BRANCH_COLOR_MAP,
                            title="Department-wise Placement",
                        )
                        fig_dn.update_layout(height=250, margin=dict(l=8, r=8, t=36, b=8))
                        st.plotly_chart(_style_fig(fig_dn, dark_mode), use_container_width=True)
                with s_col:
                    bsal_home = branch_salary_summary(filtered_df, "Verified").head(5)
                    if not bsal_home.empty:
                        fig_sd = px.bar(
                            bsal_home,
                            x="Branch",
                            y="Avg_LPA",
                            color="Branch",
                            color_discrete_map=BRANCH_COLOR_MAP,
                            title="Salary Distribution (Verified Avg LPA)",
                        )
                        fig_sd.update_layout(showlegend=False, height=250, margin=dict(l=8, r=8, t=36, b=8))
                        st.plotly_chart(_style_fig(fig_sd, dark_mode), use_container_width=True)
                    else:
                        st.info("Salary data unavailable in verified placement PDFs.")
        elif nav == "Analytics":
            render_year_placements(filtered_df, dark_mode)
        elif nav == "Companies":
            render_recruiters_company(filtered_df, dark_mode)
            st.divider()
            render_top10_recruiters(filtered_df, dark_mode)
            st.divider()
            render_continuous_and_new(filtered_df)
        elif nav == "Students":
            demo_csv = BASE_DIR / "data" / "processed" / "processed_placements_with_demo_salary.csv"
            rec_df = pd.read_csv(demo_csv) if demo_csv.exists() else filtered_df
            render_records_and_reports(rec_df, df, kpis)
        elif nav == "Departments":
            render_branch_placements(filtered_df, dark_mode)
        elif nav == "Salaries":
            demo_csv = BASE_DIR / "data" / "processed" / "processed_placements_with_demo_salary.csv"
            sal_df = pd.read_csv(demo_csv) if demo_csv.exists() else filtered_df
            render_salary_insights(sal_df, dark_mode)
        elif nav == "AI Insights":
            tab_chat, tab_copilot = st.tabs(["PlaceTrends AI Analyst", "Copilot Tools (Retention, Root-Cause & Forecast)"])
            with tab_chat:
                render_ai_assistant(sel_years, sel_branches, sel_companies, dark_mode)
            with tab_copilot:
                render_placement_copilot(filtered_df, df, dark_mode)
        elif nav == "About":
            render_about()

    st.divider()
    st.caption(
        "PlaceTrends · College Placement Analytics (MIT Mysore · Training & Placement Cell). "
        "Insights are generated exclusively from official college placement PDFs. AY 2025–26 is in progress."
    )


if __name__ == "__main__":
    main()
