"""Router / Orchestrator: routes typed or voice queries through specialized agents and Verifier."""

from __future__ import annotations

import re
import pandas as pd

from agents.forecast import compute_trend_forecast
from agents.retention import build_action_plan, compute_recruiter_health, draft_outreach_email, get_top_at_risk
from agents.rootcause import analyze_yoy_root_cause
from agents.tools import ALL_YEARS, SRC_DIR, load_placements_df
from agents.verifier import Verifier

import sys
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))


def classify_intent(query: str) -> str:
    q = (query or "").lower()
    if re.search(r"\b(draft|invite|invitation|outreach|email)\b", q):
        return "outreach"
    if re.search(r"\b(action\s*plan|actions?|this\s*month|priorit\w*|what\s+should\s+we\s+do)\b", q):
        return "action-plan"
    if re.search(r"\b(at[\s-]*risk|retention|loyal|lapsed|health\s*score|stopped\s+recruiting)\b", q):
        return "retention"
    if re.search(r"\b(why\s+did|drop|dropped|root[\s-]*cause|decline|surge|2023[\s–-]24\s+drop)\b", q):
        return "root-cause"
    if re.search(r"\b(forecast|project|projection|next\s+year|range|estimate)\b", q):
        return "forecast"
    if re.search(r"\b(salary|lpa|package|ctc|highest[\s-]*paying|pay)\b", q):
        return "salary"
    return "rag"


def _extract_company_from_query(query: str, df: pd.DataFrame) -> str | None:
    q_low = query.lower()
    known = sorted(df["company_name"].dropna().unique().tolist(), key=len, reverse=True)
    for comp in known:
        if len(comp) >= 3 and re.search(rf"\b{re.escape(comp.lower())}\b", q_low):
            return comp
    # Also check quoted or trailing "for <company>"
    m = re.search(r"(?:for|to)\s+([A-Za-z0-9&\.\-\s]{2,40})$", query.strip(), re.IGNORECASE)
    if m:
        return m.group(1).strip(" .?!")
    return None


def _extract_year_from_query(query: str) -> str:
    q_norm = query.replace("-", "–")
    for yr in ALL_YEARS:
        if yr in q_norm:
            return yr
    return "2023–24"


def route_query(
    query: str,
    ui_year: str = "ALL",
    ui_branch: str = "ALL",
    ui_company: str = "ALL",
    chat_history: list[dict[str, str]] | None = None,
) -> dict:
    """Route query -> specialized agent -> Verifier."""
    df = load_placements_df()
    trace = ["Router: intent classification", "Verifier: input guardrails"]

    allowed, reason = Verifier.validate_query(query, df)
    if not allowed:
        verified = Verifier.verify_response(reason, df)
        return {
            "status": "blocked_input",
            "intent": "blocked",
            "answer": verified["answer"],
            "badge": verified["badge"],
            "agent_trace": trace + ["Verifier: blocked input"],
            "data": None,
            "retrieved": {"matched": False, "filters": {}, "stats": {"total_placements": 0}, "results": []},
        }

    intent = classify_intent(query)
    trace.append(f"Intent: {intent}")

    if intent == "retention":
        at_risk = get_top_at_risk(df, limit=10)
        health = compute_recruiter_health(df)
        counts = health["status"].value_counts().to_dict() if not health.empty else {}
        top_lines = "\n".join(
            f"- {r['company_name']} (Score: {r['health_score']}/100, {r['total_offers']} offers): {r['reason']}"
            for _, r in at_risk.head(5).iterrows()
        )
        raw_ans = (
            f"Recruiter Retention Summary — Loyal: {counts.get('Loyal', 0)}, "
            f"At Risk: {counts.get('At Risk', 0)}, Lapsed: {counts.get('Lapsed', 0)}, "
            f"New (AY 2025–26 in progress): {counts.get('New', 0)}.\n\n"
            f"Top At-Risk Recruiters:\n{top_lines}"
        )
        verified = Verifier.verify_response(raw_ans, df, require_in_progress_note=True)
        return {
            "status": "ok",
            "intent": intent,
            "answer": verified["answer"],
            "badge": verified["badge"],
            "agent_trace": trace + ["RecruiterRetentionAgent: compute_recruiter_health", "Verifier: approved"],
            "data": at_risk,
            "retrieved": {"matched": True, "filters": {}, "stats": {"total_placements": len(df)}, "results": []},
        }

    if intent == "root-cause":
        target_yr = ui_year if ui_year != "ALL" else _extract_year_from_query(query)
        rc = analyze_yoy_root_cause(df, target_year=target_yr)
        if not rc["available"]:
            verified = Verifier.verify_response(rc["message"], df)
            return {
                "status": "no_match",
                "intent": intent,
                "answer": verified["answer"],
                "badge": verified["badge"],
                "agent_trace": trace + ["RootCauseAgent: no data", "Verifier: approved"],
                "data": rc,
                "retrieved": {"matched": False, "filters": {}, "stats": {"total_placements": 0}, "results": []},
            }
        verified = Verifier.verify_response(rc["explanation"], df, require_in_progress_note=(target_yr == "2025–26"))
        return {
            "status": "ok",
            "intent": intent,
            "answer": verified["answer"],
            "badge": verified["badge"],
            "agent_trace": trace + [f"RootCauseAgent: {rc['from_year']} -> {rc['to_year']}", "Verifier: approved"],
            "data": rc,
            "retrieved": {"matched": True, "filters": {"academic_year": target_yr}, "stats": {"total_placements": rc["to_offers"]}, "results": []},
        }

    if intent == "forecast":
        fc = compute_trend_forecast(df, branch=ui_branch)
        if not fc["available"]:
            raw_ans = f"{fc['message']}\n{fc['notice']}"
        else:
            raw_ans = (
                f"Exploratory Projection Range for Next Complete AY ({fc['branch']}): "
                f"Low = {fc['low']} offers, Middle = {fc['middle']} offers, High = {fc['high']} offers.\n"
                f"Fitted on complete years only ({', '.join(fc['complete_years'])}: {fc['complete_counts']}). "
                f"AY {fc['in_progress_year']} ({fc['in_progress_offers']} offers) is in progress and excluded from fitting.\n"
                f"{fc['notice']}"
            )
        verified = Verifier.verify_response(raw_ans, df, require_in_progress_note=True)
        return {
            "status": "ok" if fc["available"] else "no_match",
            "intent": intent,
            "answer": verified["answer"],
            "badge": verified["badge"],
            "agent_trace": trace + ["TrendForecastAgent: 3-method range", "Verifier: approved"],
            "data": fc,
            "retrieved": {"matched": fc["available"], "filters": {}, "stats": {"total_placements": len(df)}, "results": []},
        }

    if intent == "outreach":
        comp = ui_company if ui_company != "ALL" else _extract_company_from_query(query, df)
        if not comp:
            verified = Verifier.verify_response("Please specify a recruiter name to draft an outreach email.", df)
            return {
                "status": "no_match",
                "intent": intent,
                "answer": verified["answer"],
                "badge": verified["badge"],
                "agent_trace": trace + ["RetentionAgent: missing company", "Verifier: approved"],
                "data": None,
                "retrieved": {"matched": False, "filters": {}, "stats": {"total_placements": 0}, "results": []},
            }
        draft_res = draft_outreach_email(df, comp)
        verified = Verifier.verify_response(draft_res["draft"], df, require_in_progress_note=True)
        return {
            "status": "ok" if draft_res["found"] else "no_match",
            "intent": intent,
            "answer": verified["answer"],
            "badge": verified["badge"],
            "agent_trace": trace + [f"RetentionAgent: draft_outreach({comp})", "Verifier: approved"],
            "data": draft_res,
            "retrieved": {"matched": draft_res["found"], "filters": {"company_name": comp}, "stats": {"total_placements": len(df) if draft_res["found"] else 0}, "results": []},
        }

    if intent == "action-plan":
        plan = build_action_plan(df)
        lines = "\n".join(f"{item['priority']}: {item['action']} ({item['citation']})" for item in plan)
        verified = Verifier.verify_response(f"This Month's Action Plan:\n{lines}", df, require_in_progress_note=True)
        return {
            "status": "ok",
            "intent": intent,
            "answer": verified["answer"],
            "badge": verified["badge"],
            "agent_trace": trace + ["RetentionAgent: build_action_plan", "Verifier: approved"],
            "data": plan,
            "retrieved": {"matched": True, "filters": {}, "stats": {"total_placements": len(df)}, "results": []},
        }

    if intent == "salary":
        from analytics import branch_salary_summary, company_salary_summary, compute_salary_kpis
        from pathlib import Path
        demo_csv = Path(__file__).resolve().parents[1] / "data" / "processed" / "processed_placements_with_demo_salary.csv"
        sal_df = pd.read_csv(demo_csv) if demo_csv.exists() else df
        skpis = compute_salary_kpis(sal_df)
        ver = skpis["verified"]
        syn = skpis["synthetic"]
        if re.search(r"\b(available|availability|whether|actual|verified)\b", query, re.IGNORECASE):
            if ver["count"]:
                raw_ans = (
                    "Verified salary data is available in the placement records.\n"
                    f"There are {ver['count']} verified salary entries.\n"
                    "Source: verified PlaceTrends placement records."
                )
            else:
                raw_ans = (
                    "Verified salary data is not available in the placement records.\n"
                    f"There are {ver['count']} verified salary entries; synthetic demo values are not actual compensation.\n"
                    "Source: verified PlaceTrends placement records."
                )
            verified = Verifier.verify_response(raw_ans, df)
            return {
                "status": "ok",
                "intent": intent,
                "answer": verified["answer"],
                "badge": verified["badge"],
                "agent_trace": trace + ["Analytics: verified_salary_availability", "Verifier: approved"],
                "data": {"verified_salary_records": ver["count"]},
                "retrieved": {"matched": True, "filters": {}, "stats": {"verified_salary_records": ver["count"]}, "results": []},
            }
        bsal = branch_salary_summary(sal_df, "Synthetic")
        csal = company_salary_summary(sal_df, "Synthetic")
        branch_lines = "\n".join(
            f"- {r['Branch']}: Avg ₹{r['Avg_LPA']} LPA (Range ₹{r['Min_LPA']}–₹{r['Max_LPA']} LPA, {r['Records']} records)"
            for _, r in bsal.head(6).iterrows()
        )
        comp_lines = "\n".join(
            f"- {r['Company']}: Avg ₹{r['Avg_LPA']} LPA (Max ₹{r['Max_LPA']} LPA, {r['Records']} records)"
            for _, r in csal.head(5).iterrows()
        )
        raw_ans = (
            f"These figures are based on synthetic demonstration salary data and are not actual company salary packages.\n\n"
            f"**Salary Data Classification:** Verified salary records: {ver['count']}. "
            f"**Synthetic Demo Data** (randomly generated ₹2.50–₹15.00 LPA): "
            f"{syn['count']} records — Avg ₹{syn['avg_lpa']} LPA, Highest ₹{syn['max_lpa']} LPA, Lowest ₹{syn['min_lpa']} LPA.\n\n"
            f"**Branch-wise Average (Synthetic Demo):**\n{branch_lines}\n\n"
            f"**Top Companies by Average (Synthetic Demo):**\n{comp_lines}"
        )
        verified = Verifier.verify_response(raw_ans, df)
        return {
            "status": "ok",
            "intent": intent,
            "answer": verified["answer"],
            "badge": verified["badge"],
            "agent_trace": trace + ["Analytics: salary_summary", "Verifier: approved"],
            "data": {"kpis": skpis, "branch": bsal, "company": csal},
            "retrieved": {"matched": True, "filters": {}, "stats": {"total_placements": len(df)}, "results": []},
        }

    # Default RAG pipeline (src/generate.py)
    from generate import generate_insights  # lazy import to keep memory low

    rag_res = generate_insights(
        query=query,
        ui_year=ui_year,
        ui_branch=ui_branch,
        ui_company=ui_company,
        chat_history=chat_history,
    )
    verified = Verifier.verify_response(rag_res["answer"], df)
    rag_res["answer"] = verified["answer"]
    rag_res["intent"] = "rag"
    rag_res["badge"] = verified["badge"]
    rag_res["agent_trace"] = trace + ["RetrievalAgent + GroqLLM", "Verifier: approved"]
    return rag_res
