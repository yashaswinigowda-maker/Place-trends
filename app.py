"""PlaceTrends Streamlit Application (Optimized for Render Free 512 MB RAM Tier)."""

from __future__ import annotations

import sys
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from generate import generate_insights  # noqa: E402
from retrieve import compute_pandas_stats, get_dataframe  # noqa: E402

st.set_page_config(
    page_title="PlaceTrends – College Placement Analytics",
    page_icon="📊",
    layout="wide",
)

EXAMPLE_PROMPTS = [
    "Which company recruited the most students?",
    "Compare CSE and ECE placements across four years.",
    "Show the top 10 recruiting companies.",
    "Which companies recruited continuously for all four years?",
]


@st.cache_data(show_spinner=False)
def load_dataset() -> pd.DataFrame:
    return get_dataframe().copy()


def main() -> None:
    df = load_dataset()

    st.title("Welcome to PlaceTrends – Explore College Placement Trends with AI!")
    st.markdown(
        "Analyse historical college placement records across **2022–23 to 2025–26** "
        "using deterministic dataset statistics, ChromaDB retrieval, and Groq AI insights."
    )

    # Sidebar filters
    with st.sidebar:
        st.header("Placement Filters")
        years = ["ALL"] + sorted(df["academic_year"].dropna().unique().tolist())
        branches = ["ALL"] + sorted(df["branch"].dropna().unique().tolist())
        companies = ["ALL"] + sorted(df["company_name"].dropna().unique().tolist())

        selected_year = st.selectbox("Academic Year", years, index=0)
        selected_branch = st.selectbox("Engineering Branch", branches, index=0)
        selected_company = st.selectbox("Recruiting Company", companies, index=0)
        analysis_pref = st.text_input(
            "Optional Analysis Preference",
            placeholder="e.g., Compare CSE and ECE placement trends across all four academic years.",
        )

    # Session state for query & follow-up chat
    if "query_text" not in st.session_state:
        st.session_state.query_text = ""
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "last_result" not in st.session_state:
        st.session_state.last_result = None

    # Example prompt buttons
    st.subheader("Example Prompts")
    cols = st.columns(len(EXAMPLE_PROMPTS))
    for col, prompt in zip(cols, EXAMPLE_PROMPTS):
        if col.button(prompt, use_container_width=True):
            st.session_state.query_text = prompt

    query_input = st.text_area(
        "Ask a placement question",
        value=st.session_state.query_text,
        placeholder="e.g., Which company recruited the most students in 2024–25?",
        height=80,
    )

    analyse_clicked = st.button("Analyse", type="primary")

    # Deterministic overview stats for current sidebar filters (zero embedding RAM at boot)
    active_filters = {
        "academic_year": None if selected_year == "ALL" else selected_year,
        "branch": None if selected_branch == "ALL" else selected_branch,
        "company_name": None if selected_company == "ALL" else selected_company,
    }
    overview_stats = compute_pandas_stats(df, active_filters)

    # KPI Cards
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Placements (Scope)", overview_stats.get("total_placements", 0))
    k2.metric("Unique Companies", overview_stats.get("unique_companies", 0))
    k3.metric("Continuous Recruiters (4 Yrs)", len(overview_stats.get("continuous_recruiters", [])))
    k4.metric("New Recruiters (2025–26)", len(overview_stats.get("new_recruiters_2025_26", [])))

    if overview_stats.get("total_placements", 0) == 0:
        st.warning("Insufficient data: No placement records match the selected filters.")
    else:
        c1, c2 = st.columns(2)
        with c1:
            by_year = overview_stats.get("by_year", {})
            if by_year:
                yr_df = pd.DataFrame({"Academic Year": list(by_year.keys()), "Placements": list(by_year.values())})
                fig_yr = px.bar(yr_df, x="Academic Year", y="Placements", title="Year-wise Placement Trend (2025–26 In Progress)")
                st.plotly_chart(fig_yr, use_container_width=True)
        with c2:
            by_branch = overview_stats.get("by_branch", {})
            if by_branch:
                br_df = pd.DataFrame({"Branch": list(by_branch.keys()), "Placements": list(by_branch.values())})
                fig_br = px.bar(br_df, x="Branch", y="Placements", title="Branch-wise Placement Comparison")
                st.plotly_chart(fig_br, use_container_width=True)

        t1, t2 = st.columns(2)
        with t1:
            top10 = overview_stats.get("top_10_recruiters", {})
            st.markdown("#### Top 10 Recruiting Companies")
            if top10:
                st.dataframe(
                    pd.DataFrame({"Company": list(top10.keys()), "Students Placed": list(top10.values())}),
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.info("Insufficient data")
        with t2:
            st.markdown("#### Continuous & New Recruiters")
            cont = overview_stats.get("continuous_recruiters", [])
            new_co = overview_stats.get("new_recruiters_2025_26", [])
            st.write(f"**Continuous Recruiters (all 4 years, {len(cont)}):** {', '.join(cont[:20]) if cont else 'None'}")
            st.write(f"**Newly Visited in 2025–26 ({len(new_co)}):** {', '.join(new_co[:20]) if new_co else 'None'}")

    # Run RAG + Groq synthesis ONLY when user clicks Analyse (lazy-loads FastEmbed on first request)
    if analyse_clicked:
        effective_query = query_input.strip()
        if analysis_pref.strip():
            effective_query = f"{effective_query} ({analysis_pref.strip()})".strip()

        with st.spinner("Retrieving placement evidence and generating insights..."):
            result = generate_insights(
                query=effective_query,
                ui_year=selected_year,
                ui_branch=selected_branch,
                ui_company=selected_company,
                chat_history=st.session_state.chat_history,
            )
            st.session_state.last_result = result
            st.session_state.chat_history.append({"role": "user", "content": effective_query})
            st.session_state.chat_history.append({"role": "assistant", "content": result["answer"]})

    if st.session_state.last_result:
        res = st.session_state.last_result
        st.divider()
        st.subheader("AI Placement Insights & Supporting Evidence")
        if res["status"] in {"blocked_input", "no_match"}:
            st.warning(res["answer"])
        elif res["status"] in {"missing_api_key", "llm_error"}:
            st.info(res["answer"])
        else:
            st.markdown(res["answer"])

        evidence = res.get("retrieved", {}).get("results", [])
        if evidence:
            with st.expander("View Retrieved Dataset Evidence", expanded=False):
                for idx, item in enumerate(evidence, start=1):
                    st.markdown(f"**Evidence {idx}** (similarity: `{item['score']}`)")
                    st.code(item["document"], language="text")

    # Follow-up chat box
    st.divider()
    st.subheader("Follow-up Questions")
    followup = st.chat_input("Ask a follow-up question about college placements...")
    if followup:
        with st.spinner("Analysing follow-up question..."):
            f_res = generate_insights(
                query=followup,
                ui_year=selected_year,
                ui_branch=selected_branch,
                ui_company=selected_company,
                chat_history=st.session_state.chat_history,
            )
            st.session_state.last_result = f_res
            st.session_state.chat_history.append({"role": "user", "content": followup})
            st.session_state.chat_history.append({"role": "assistant", "content": f_res["answer"]})
            st.rerun()

    st.caption(
        "PlaceTrends – AI-Powered College Placement Analytics Assistant. "
        "Insights are generated exclusively from the supplied college placement dataset."
    )


if __name__ == "__main__":
    main()
